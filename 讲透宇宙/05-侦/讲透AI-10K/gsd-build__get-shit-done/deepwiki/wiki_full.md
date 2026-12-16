# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



## Purpose and Scope

This document introduces GSD (Get Shit Done), explaining what it is, its core purpose (AI-driven spec-driven development), and its high-level architecture. GSD provides a structured context engineering layer for AI coding assistants, moving away from unstructured "vibecoding" toward reliable, verifiable engineering processes. This overview provides the conceptual foundation for understanding the system's components and data flow.

---

## What is GSD?

GSD (Get Shit Done) is a **meta-prompting, context engineering, and spec-driven development system** for AI runtimes like Claude Code, OpenCode, Gemini, and Codex [package.json:1-4](). It is distributed as an npm package (`get-shit-done-cc`) and supports a wide array of AI runtimes, including Claude Code, OpenCode, Gemini CLI, Kilo, Codex, Copilot, Cursor, Windsurf, Antigravity, Trae, Qwen Code, Cline, and Augment [README.md:7-8]().

The system solves **context rot** — the quality degradation that occurs as AI models fill their context windows — by using a thin orchestrator pattern that spawns specialized agents with fresh contexts for specific tasks [README.md:9-10](). All project state is persisted in structured Markdown files with YAML frontmatter, creating a file-based architecture that is both human-readable and machine-processable [README.md:174-178]().

**Sources:** [package.json:1-52](), [README.md:1-100]()

---

## Core Features

| Feature | Description |
|---------|-------------|
| **Multi-Runtime Support** | Single codebase deploys to 15+ AI runtimes via a transformation engine [README.md:131-137]() |
| **Phase-Based Workflow** | Strict discuss → plan → execute → verify lifecycle [README.md:71-118]() |
| **Thin Orchestrator Pattern** | Lean coordinators spawn specialized agents with fresh 200k+ token contexts [ARCHITECTURE.md:72-75]() |
| **File-Based State** | All state persisted in `.planning/` directory with structured Markdown/JSON [ARCHITECTURE.md:84-90]() |
| **Atomic Git Commits** | One commit per task with standardized messages for traceable history [ARCHITECTURE.md:102]() |
| **Agent Specialization** | Dedicated agents for planning, execution, research, checking, verification [ARCHITECTURE.md:133-142]() |
| **Context Engineering** | Controlled context budgets and prompt thinning prevent degradation [CHANGELOG.md:137-138]() |
| **Nyquist Validation** | Test coverage mapping during research to ensure falsifiable requirements [USER-GUIDE.md:113-126]() |
| **Namespace Meta-Skills** | Hierarchical routing (v1.41+) reduces cold-start overhead from ~2,150 to ~120 tokens [CHANGELOG.md:26-32]() |
| **Headless SDK** | TypeScript SDK (`@gsd-build/sdk`) for autonomous project execution [package.json:7-8]() |

**Sources:** [README.md:50-78](), [CHANGELOG.md:1-130](), [ARCHITECTURE.md:1-150](), [USER-GUIDE.md:23-150]()

---

## System Architecture

### Distribution and Installation

The system is distributed as an npm package that users install via `npx get-shit-done-cc@latest` [package.json:5-7](). The `bin/install.js` script detects the user's AI runtime environment and transforms the source definitions (commands, agents, workflows, hooks) to match that runtime's expected format [README.md:131-137](). v1.41 introduces a `--minimal` install flag (alias `--core-only`) that writes only core skills to further reduce system-prompt overhead [CHANGELOG.md:43-48]().

**Installation Entry Point Diagram**

```mermaid
graph TB
    subgraph "npm_Distribution"
        [package.json]
        ["bin/install.js"]
    end
    
    subgraph "Source_Definitions"
        ["commands/gsd/*.md"]
        ["agents/*.md"]
        ["get-shit-done/workflows/*.md"]
        ["hooks/dist/*.js"]
    end
    
    subgraph "Runtime_Targets"
        ["~/.claude/skills/"]
        ["~/.config/opencode/"]
        ["~/.gemini/"]
        ["~/.codex/skills/"]
        ["~/.github/copilot-instructions.md"]
        ["~/.cursor/"]
        ["~/.windsurf/"]
        ["~/.trae/"]
    end
    
    [package.json] --> ["bin/install.js"]
    ["commands/gsd/*.md"] --> ["bin/install.js"]
    ["agents/*.md"] --> ["bin/install.js"]
    ["get-shit-done/workflows/*.md"] --> ["bin/install.js"]
    ["hooks/dist/*.js"] --> ["bin/install.js"]
    
    ["bin/install.js"] --> ["~/.claude/skills/"]
    ["bin/install.js"] --> ["~/.config/opencode/"]
    ["bin/install.js"] --> ["~/.gemini/"]
    ["bin/install.js"] --> ["~/.codex/skills/"]
    ["bin/install.js"] --> ["~/.github/copilot-instructions.md"]
    ["bin/install.js"] --> ["~/.cursor/"]
    ["bin/install.js"] --> ["~/.windsurf/"]
    ["bin/install.js"] --> ["~/.trae/"]
```

**Sources:** [package.json:1-52](), [CHANGELOG.md:11-15](), [README.md:131-142]()

---

### Command Interface Layer

Users interact with GSD through **slash commands** (e.g., `/gsd-new-project`, `/gsd-plan-phase`). v1.41 implements a two-stage hierarchical routing system using six **namespace meta-skills** (e.g., `gsd:workflow`, `gsd:project`) to keep the initial token cost low while keeping the full command surface invocable [CHANGELOG.md:26-32]().

**Command-to-Workflow Mapping**

```mermaid
graph TB
    subgraph "User_Interface"
        ["/gsd-plan-phase"]
    end
    
    subgraph "Command_Layer"
        ["commands/gsd/plan-phase.md"]
        ["commands/gsd/ns-workflow.md"]
    end
    
    subgraph "Workflow_Layer"
        ["get-shit-done/workflows/plan-phase.md"]
    end
    
    subgraph "Agent_Layer"
        ["gsd-planner"]
        ["gsd-plan-checker"]
        ["gsd-phase-researcher"]
    end
    
    subgraph "Utility_Layer"
        ["gsd-sdk_query"]
        ["gsd-tools.cjs"]
    end
    
    ["/gsd-plan-phase"] --> ["commands/gsd/plan-phase.md"]
    ["commands/gsd/ns-workflow.md"] -- "routes to" --> ["commands/gsd/plan-phase.md"]
    ["commands/gsd/plan-phase.md"] --> ["get-shit-done/workflows/plan-phase.md"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-planner"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-plan-checker"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-phase-researcher"]
    ["get-shit-done/workflows/plan-phase.md"] -- "init/refresh" --> ["gsd-sdk_query"]
    ["get-shit-done/workflows/plan-phase.md"] -- "legacy_ops" --> ["gsd-tools.cjs"]
```

**Sources:** [ARCHITECTURE.md:31-66](), [CHANGELOG.md:26-32](), [docs/COMMANDS.md:17-30]()

---

### Agent Orchestration Pattern

GSD uses a **thin orchestrator pattern** where lean coordinators spawn specialized agents with fresh contexts [ARCHITECTURE.md:76-82](). This eliminates context rot by ensuring no single agent fills its context window with accumulated implementation details.

**Specialized Agent Inventory**

| Agent Name | Primary Responsibility | Source |
|------------|------------------------|--------|
| `gsd-planner` | Creates executable phase plans with task breakdown and goal-backward verification | [docs/INVENTORY.md:25]() |
| `gsd-plan-checker` | Verifies plans achieve phase goals via 8 verification dimensions | [docs/INVENTORY.md:28]() |
| `gsd-executor` | Executes GSD plans with atomic commits and deviation handling | [docs/INVENTORY.md:27]() |
| `gsd-verifier` | Verifies phase goal achievement through goal-backward analysis | [docs/INVENTORY.md:31]() |
| `gsd-debugger` | Investigates bugs using scientific method with persistent state | [docs/INVENTORY.md:35]() |
| `gsd-code-reviewer` | Analyzes source files for bugs and quality; produces REVIEW.md | [docs/INVENTORY.md:42]() |

**Sources:** [ARCHITECTURE.md:49-53](), [docs/INVENTORY.md:13-55](), [CHANGELOG.md:45-53]()

---

### File-Based State Architecture

All GSD state is persisted in the `.planning/` directory using structured Markdown files with YAML frontmatter [ARCHITECTURE.md:84-90](). This creates a human-readable, version-controlled record of project state that survives AI context resets.

**Project Artifact Structure**

```mermaid
graph TB
    subgraph "Planning_Foundation"
        ["PROJECT.md"]
        ["REQUIREMENTS.md"]
        ["ROADMAP.md"]
        ["STATE.md"]
    end
    
    subgraph "Phase_Artifacts"
        ["N-CONTEXT.md"]
        ["N-RESEARCH.md"]
        ["N-M-PLAN.md"]
        ["N-M-SUMMARY.md"]
        ["N-VERIFICATION.md"]
    end
    
    ["PROJECT.md"] --> ["REQUIREMENTS.md"]
    ["REQUIREMENTS.md"] --> ["ROADMAP.md"]
    ["ROADMAP.md"] --> ["N-CONTEXT.md"]
    ["N-CONTEXT.md"] --> ["N-RESEARCH.md"]
    ["N-RESEARCH.md"] --> ["N-M-PLAN.md"]
    ["N-M-PLAN.md"] --> ["N-M-SUMMARY.md"]
    ["N-M-SUMMARY.md"] --> ["N-VERIFICATION.md"]
```

**Sources:** [ARCHITECTURE.md:62-66](), [docs/CONFIGURATION.md:9-10](), [USER-GUIDE.md:88-93]()

---

### Utility Stack

GSD provides a modern TypeScript SDK (`@gsd-build/sdk`) and a centralized CLI utility (`gsd-tools.cjs`) that workflows and agents use for deterministic operations [ARCHITECTURE.md:56-59](). These tools bridge the gap between Natural Language prompts and the local filesystem/environment.

**Utility Command Categories**

| Category | Tools | Source |
|----------|-------|--------|
| **State Management** | `gsd-tools state update`, `gsd-sdk query init` | [ARCHITECTURE.md:57, 80]() |
| **Verification** | `gsd-tools validate context`, `gsd-health --context` | [CHANGELOG.md:33-36]() |
| **Code Intelligence** | `gsd-tools map-codebase`, `gsd-tools graphify` | [CHANGELOG.md:71, 81]() |
| **Phase Operations** | `gsd-tools phase add`, `gsd-tools roadmap get-phase` | [CHANGELOG.md:13, 22]() |

**Sources:** [ARCHITECTURE.md:56-59](), [CHANGELOG.md:13-81](), [docs/CONFIGURATION.md:140-150]()

---

## How Components Fit Together

**End-to-End Workflow Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator as "Workflow Orchestrator"
    participant SDK as "@gsd-build/sdk"
    participant Agent as "Specialized Agent"
    participant Disk as ".planning/ State"
    
    User->>Orchestrator: /gsd-plan-phase 1
    Orchestrator->>SDK: query init.plan-phase
    SDK->>Disk: Read PROJECT.md, ROADMAP.md, CONTEXT.md
    Disk-->>SDK: YAML Frontmatter & Content
    SDK-->>Orchestrator: Injected Context Block
    
    Orchestrator->>Agent: Spawn gsd-phase-researcher
    Agent->>Disk: Write 1-RESEARCH.md
    
    Orchestrator->>Agent: Spawn gsd-planner
    Agent->>Disk: Read 1-RESEARCH.md
    Agent->>Disk: Write 1-1-PLAN.md
    
    Orchestrator->>Agent: Spawn gsd-plan-checker
    Agent-->>Orchestrator: PASS (Verification Dimensions)
    
    Orchestrator->>User: Display Plan & Request Approval
```

**Sources:** [USER-GUIDE.md:134-164](), [ARCHITECTURE.md:31-66](), [CHANGELOG.md:26-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3566-codex-hooks-canonical-feature-key.md](.changeset/3566-codex-hooks-canonical-feature-key.md)
- [.changeset/3608-antigravity-update-runtime.md](.changeset/3608-antigravity-update-runtime.md)
- [.changeset/codex-bare-node-fix.md](.changeset/codex-bare-node-fix.md)
- [.changeset/fair-hawks-play.md](.changeset/fair-hawks-play.md)
- [.changeset/fix-3130-update-npx-robust.md](.changeset/fix-3130-update-npx-robust.md)
- [.changeset/fix-3344-gemini-agent-tool.md](.changeset/fix-3344-gemini-agent-tool.md)
- [bin/install.js](bin/install.js)
- [get-shit-done/workflows/update.md](get-shit-done/workflows/update.md)
- [tests/bug-2248-local-install-statusline.test.cjs](tests/bug-2248-local-install-statusline.test.cjs)
- [tests/bug-2698-crlf-install.test.cjs](tests/bug-2698-crlf-install.test.cjs)
- [tests/bug-2784-update-cache-clear-path.test.cjs](tests/bug-2784-update-cache-clear-path.test.cjs)
- [tests/bug-2966-cherry-pick-context-missing.test.cjs](tests/bug-2966-cherry-pick-context-missing.test.cjs)
- [tests/bug-2969-verify-reapply-patches.test.cjs](tests/bug-2969-verify-reapply-patches.test.cjs)
- [tests/bug-3017-codex-hook-absolute-node.test.cjs](tests/bug-3017-codex-hook-absolute-node.test.cjs)
- [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs](tests/bug-3050-update-backup-eacces-nonfatal.test.cjs)
- [tests/bug-3130-update-npx-robust-invocation.test.cjs](tests/bug-3130-update-npx-robust-invocation.test.cjs)
- [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs](tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs)
- [tests/bug-3608-antigravity-update-runtime-classification.test.cjs](tests/bug-3608-antigravity-update-runtime-classification.test.cjs)
- [tests/codex-config.test.cjs](tests/codex-config.test.cjs)
- [tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs](tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs)
- [tests/opencode-permissions.test.cjs](tests/opencode-permissions.test.cjs)
- [tests/runtime-converters.test.cjs](tests/runtime-converters.test.cjs)

</details>



This document guides you through installing GSD and running your first project from initialization through execution. For detailed installation options, see [Installation](#2.1). For runtime-specific considerations, see [Multi-Runtime Support](#2.2). For configuration customization, see [Configuration](#2.3).

---

## Prerequisites

GSD requires one of the following AI runtimes:

| Runtime | Minimum Version | Installation Method |
|---------|----------------|---------------------|
| Claude Code | 2.1.88+ | Available from Anthropic |
| OpenCode | Latest | Open source, supports free models |
| Gemini CLI | Latest | Available from Google |
| Codex | Latest | Skills-first architecture |
| Copilot | Latest | GitHub Copilot CLI |
| Windsurf | Latest | Codeium Windsurf support |
| Antigravity | Latest | Specialized agent runtime |
| Kilo | Latest | Local-first agent runtime |
| Cline | Latest | Open-source VS Code extension |

**System Requirements:**
- **Node.js:** Required for installer and `gsd-tools` utility (>= v22.0.0) [[package.json:46-48]()]
- **Git:** Required for atomic commit tracking and state management.
- **OS:** macOS, Linux, or Windows (WSL recommended). Windows-native Node.js on WSL is explicitly blocked to avoid path resolution issues [[bin/install.js:156-168]()].

**Permissions Considerations:**
GSD is designed for frictionless automation. For runtimes like Claude Code, it is recommended to run with permissions that allow file writing and shell execution without constant prompts.

---

## Installation Overview

GSD installs via a single `npx` command that deploys to one or more AI runtimes:

```bash
npx get-shit-done-cc@latest
```

The installer prompts for:
1. **Runtime selection** — Interactive multi-select for Claude, OpenCode, Gemini, Kilo, Codex, Copilot, Antigravity, Cursor, Windsurf, Augment, Trae, Qwen, CodeBuddy, or Cline [[bin/install.js:113-136]()].
2. **Installation scope** — Global (all projects) or local (current project only) [[bin/install.js:177-178]()].
3. **Installation mode** — `full` (default) or `--minimal` (core-only skills to save context tokens) [[bin/install.js:148-150]()].

**Global vs Local Installation:**

| Scope | Location | Use Case |
|-------|----------|----------|
| Global | `~/.claude/`, `~/.config/opencode/`, etc. | Available in all projects |
| Local | `./.claude/`, `./.opencode/`, etc. | Current project only |

**Non-Interactive Installation:**
For CI/CD or scripts, use flags to skip prompts:

```bash
# Install for specific runtimes globally in minimal mode
npx get-shit-done-cc --claude --opencode --global --minimal
```

See [Installation](#2.1) for detailed runtime-specific considerations and [Multi-Runtime Support](#2.2) for how GSD adapts to each runtime.

**Sources:** [[bin/install.js:113-178]()]

---

## Installation Architecture

The following diagram shows how `bin/install.js` transforms and deploys GSD across different runtime environments:

**Installation Pipeline Flow**

```mermaid
graph TB
    NPX["npx get-shit-done-cc"]
    Installer["bin/install.js<br/>selectedRuntimes[]"]
    
    NPX --> Installer
    
    Installer --> Detect{"Runtime Detection<br/>hasOpencode, hasClaude,<br/>hasKilo, hasCodex,<br/>hasCopilot, hasCline"}
    
    Detect -->|"claude"| ClaudeFlow["copyCommandsAsClaudeCommands()<br/>copyAgentsAsClaude()<br/>installClaudeHooks()"]
    Detect -->|"kilo"| KiloFlow["getDirName('kilo')<br/>configureKiloPermissions()<br/>resolveKiloConfigPath()"]
    Detect -->|"codex"| CodexFlow["convertClaudeCommandToCodexSkill()<br/>getCodexSkillAdapterHeader()<br/>generateCodexAgentToml()"]
    Detect -->|"copilot"| CopilotFlow["convertClaudeCommandToCopilotSkill()<br/>convertClaudeAgentToCopilotAgent()"]
    
    ClaudeFlow --> ClaudeTarget["~/.claude/skills/gsd-*/<br/>SKILL.md<br/>agents/gsd-*.md"]
    KiloFlow --> KiloTarget["~/.config/kilo/kilo.jsonc<br/>.kilo/get-shit-done/"]
    CodexFlow --> CodexTarget["~/.codex/skills/gsd-*/<br/>agents/gsd-*.toml"]
    CopilotFlow --> CopilotTarget[".github/copilot-instructions.md<br/>agents/gsd-*.agent.md"]
    
    Source["npm package contents"]
    Source -.->|"reads via __dirname"| Installer
```

**Key Transformation Functions:**

| Runtime | Primary Functions | Description |
|---------|------------------|-------------|
| Codex | `convertClaudeAgentToCodexAgent()` | Rebuilds frontmatter with `codex_agent_role` [[tests/codex-config.test.cjs:169-170]()]. |
| Codex | `getCodexSkillAdapterHeader()` | Maps `AskUserQuestion` and `Task()` to Codex primitives [[tests/codex-config.test.cjs:123-125]()]. |
| Copilot | `claudeToCopilotTools` | Maps Claude tools (Read/Write/Bash) to Copilot (read/edit/execute) [[bin/install.js:115-128]()]. |
| OpenCode | `configureOpencodePermissions()` | Configures path-specific read and directory permissions [[tests/opencode-permissions.test.cjs:21-38]()]. |
| Antigravity | `RUNTIME_DIRS` | Specifically identifies Antigravity as a first-class runtime [[get-shit-done/workflows/update.md:40-40]()]. |

**Sources:** [[bin/install.js:115-128]()], [[tests/codex-config.test.cjs:123-170]()], [[tests/opencode-permissions.test.cjs:21-38]()], [[get-shit-done/workflows/update.md:40-40]()]

---

## Verifying Installation

Verify GSD is available by invoking the help command in your runtime:

- **Claude / Gemini / Copilot / Antigravity / Qwen:** `/gsd:help`
- **OpenCode / Kilo / Augment / Trae / CodeBuddy:** `/gsd:help`
- **Codex:** `$gsd:help`
- **Cline:** Check if `.clinerules` exists in your project root.

If the command displays the GSD command list, installation is verified. Note that v1.41+ uses a namespace-based routing system (e.g., `gsd:workflow`, `gsd:project`) to reduce token overhead.

**Troubleshooting:**

| Issue | Solution |
|-------|----------|
| Command not found | Restart runtime to reload registry/skills. |
| WSL Path Issues | Ensure Linux-native Node.js is used [[bin/install.js:156-168]()]. |
| Bare `node` in Codex | Update to latest GSD; the installer now resolves absolute Node paths for hooks [[tests/bug-3017-codex-hook-absolute-node.test.cjs:16-20]()]. |
| Mixed Line Endings | Installer uses `\r?\n`-aware regex to handle CRLF/LF mix in config files [[tests/bug-2698-crlf-install.test.cjs:20-22]()]. |

---

## Your First Project

GSD initializes projects by extracting requirements and generating a phased roadmap.

### Initializing a New Project

From your project directory:

```bash
/gsd:new-project
```

**The initialization workflow:**

```mermaid
graph TB
    Start["User invokes /gsd:new-project"]
    InitRunner["InitRunner (SDK)<br/>bootstraps project"]
    
    Start --> InitRunner
    InitRunner --> Questions["AskUserQuestion()<br/>Goals, Stack, Constraints"]
    
    Questions --> ConfigWrite["Write .planning/config.json<br/>(model_profile, git_settings)"]
    
    ConfigWrite --> Research{"Research required?"}
    
    Research -->|"true"| ProjectResearcher["gsd-project-researcher<br/>investigates domain"]
    Research -->|"false"| Roadmapper
    
    ProjectResearcher --> Roadmapper["gsd-roadmapper<br/>generates ROADMAP.md"]
    
    Roadmapper --> RoadmapDoc[".planning/ROADMAP.md<br/>Phases + Milestones"]
    
    RoadmapDoc --> StateUpdate["gsd-tools state update<br/>Initialize STATE.md"]
```

**Artifacts Created:**
- `.planning/config.json`: Project configuration.
- `.planning/ROADMAP.md`: Long-term roadmap.
- `.planning/STATE.md`: Real-time state tracking.

---

## Basic Workflow

GSD follows a **discuss → plan → execute → verify** cycle:

1. **Discuss:** `/gsd:discuss-phase N` — Surfaces gray areas and captures decisions.
2. **Plan:** `/gsd:plan-phase N` — Creates the `PLAN.md` artifact.
3. **Execute:** `/gsd:execute-phase N` — Runs plans in waves with atomic commits.
4. **Verify:** `/gsd:verify-work N` — Goal-backward verification.

For details, see [Development Lifecycle](#3.2).

---

## Updating GSD

GSD evolves rapidly. Update periodically to get the latest features and bug fixes:

```bash
/gsd:update
```

The update workflow identifies the installed version and scope (GLOBAL/LOCAL) before performing a clean installation [[get-shit-done/workflows/update.md:11-125]()].

**Patch Preservation:**
The update process is designed to be safe. On runtimes like Codex, the installer includes defensive validation to ensure `config.toml` is not corrupted during updates, preserving user-owned lines [[tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs:106-110]()]. Local Claude installs are protected from clobbering profile-level status lines [[tests/bug-2248-local-install-statusline.test.cjs:43-55]()].

For details, see [Updating GSD](#2.4).

---

## Next Steps

1. **Run your first project:** Try `/gsd:new-project`.
2. **Explore Spikes:** Use `/gsd:spike` for rapid feasibility validation.
3. **Configure your setup:** Check `.planning/config.json` for `model_profiles` [[bin/install.js:141-145]()].

For installation details, see [Installation](#2.1). For configuration details, see [Configuration](#2.3).

**Sources:** [[bin/install.js:141-145]()], [[get-shit-done/workflows/update.md:11-125]()], [[tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs:106-110]()], [[tests/bug-2248-local-install-statusline.test.cjs:43-55]()]

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3566-codex-hooks-canonical-feature-key.md](.changeset/3566-codex-hooks-canonical-feature-key.md)
- [.changeset/calm-tigers-frolic.md](.changeset/calm-tigers-frolic.md)
- [.changeset/codex-bare-node-fix.md](.changeset/codex-bare-node-fix.md)
- [.changeset/fair-hawks-play.md](.changeset/fair-hawks-play.md)
- [.changeset/fix-3344-gemini-agent-tool.md](.changeset/fix-3344-gemini-agent-tool.md)
- [.changeset/shell-projection-io-seam.md](.changeset/shell-projection-io-seam.md)
- [bin/install.js](bin/install.js)
- [docs/adr/0010-skill-surface-budget-module.md](docs/adr/0010-skill-surface-budget-module.md)
- [docs/adr/0011-review-default-reviewers-prd.md](docs/adr/0011-review-default-reviewers-prd.md)
- [docs/adr/0011-review-default-reviewers.md](docs/adr/0011-review-default-reviewers.md)
- [get-shit-done/bin/lib/install-profiles.cjs](get-shit-done/bin/lib/install-profiles.cjs)
- [tests/antigravity-install.test.cjs](tests/antigravity-install.test.cjs)
- [tests/bug-1736-local-install-commands.test.cjs](tests/bug-1736-local-install-commands.test.cjs)
- [tests/bug-1924-preserve-user-artifacts.test.cjs](tests/bug-1924-preserve-user-artifacts.test.cjs)
- [tests/bug-2808-skill-hyphen-name.test.cjs](tests/bug-2808-skill-hyphen-name.test.cjs)
- [tests/bug-2973-profile-user-skills-path.test.cjs](tests/bug-2973-profile-user-skills-path.test.cjs)
- [tests/bug-3017-codex-hook-absolute-node.test.cjs](tests/bug-3017-codex-hook-absolute-node.test.cjs)
- [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs](tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs)
- [tests/claude-skills-migration.test.cjs](tests/claude-skills-migration.test.cjs)
- [tests/codebuddy-install.test.cjs](tests/codebuddy-install.test.cjs)
- [tests/codex-config.test.cjs](tests/codex-config.test.cjs)
- [tests/hermes-install.test.cjs](tests/hermes-install.test.cjs)
- [tests/hermes-skills-migration.test.cjs](tests/hermes-skills-migration.test.cjs)
- [tests/install-minimal-backcompat.test.cjs](tests/install-minimal-backcompat.test.cjs)
- [tests/install-minimal.test.cjs](tests/install-minimal.test.cjs)
- [tests/install-profiles-resolve.test.cjs](tests/install-profiles-resolve.test.cjs)
- [tests/install-profiles-stage.test.cjs](tests/install-profiles-stage.test.cjs)
- [tests/opencode-permissions.test.cjs](tests/opencode-permissions.test.cjs)
- [tests/qwen-skills-migration.test.cjs](tests/qwen-skills-migration.test.cjs)
- [tests/runtime-converters.test.cjs](tests/runtime-converters.test.cjs)
- [tests/trae-install.test.cjs](tests/trae-install.test.cjs)

</details>



This page provides detailed instructions for installing GSD (Get Shit Done) across supported AI runtimes. It covers installation methods, runtime-specific transformations, directory structures, and verification procedures.

**Scope**: This page focuses on the mechanics of installing GSD files to your system. For information about configuring GSD after installation, see [Configuration](). For understanding how GSD adapts to different runtimes, see [Multi-Runtime Support]().

---

## Installation Entry Point

GSD is distributed as the npm package `get-shit-done-cc`. The `package.json` defines the primary bin entry point: `"get-shit-done-cc": "bin/install.js"` [package.json:6](). Additionally, the package provides a back-compat shim for the GSD SDK and tools at `bin/gsd-sdk.js` [package.json:7-8]().

**Package Entry Point Diagram**

```mermaid
graph TB
    subgraph "NPM_Distribution"
        NPM["npm registry<br/>get-shit-done-cc"]
    end

    subgraph "Bin_Shims"
        INSTALL_JS["bin/install.js<br/>Installer Logic"]
        SDK_SHIM["bin/gsd-sdk.js<br/>SDK & Tools CLI Shim"]
    end

    subgraph "Internal_SDK"
        SDK_CLI["sdk/dist/cli.js<br/>@gsd-build/sdk entry"]
    end
    
    NPM -->|"npx get-shit-done-cc"| INSTALL_JS
    NPM -->|"gsd-sdk / gsd-tools"| SDK_SHIM
    
    SDK_SHIM -->|"delegates to"| SDK_CLI
    
    INSTALL_JS --> ParseArgs["Parse process.argv<br/>(hasGlobal, hasLocal, hasMinimal, etc.)"]
    ParseArgs --> RuntimeArray["selectedRuntimes array<br/>(claude, kilo, opencode, etc.)"]
    
    RuntimeArray --> InstallLoop["for each runtime"]
    InstallLoop --> InstallFn["install(isGlobal, runtime)"]
```

The installer supports 15 runtimes: Claude Code, OpenCode, Gemini, Codex, Copilot, Antigravity, Cursor, Windsurf, Augment, Trae, Qwen, Hermes, CodeBuddy, Cline, and Kilo [bin/install.js:43-51]().

**Sources**: [package.json:1-9](), [bin/install.js:1-136]()

---

## Prerequisites

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Node.js** | ≥22.0.0 | Runs installer, hooks, and SDK. Node 24 recommended for dev [package.json:47]() |
| **npm** | Latest | Package installation and dependency management [package.json:56-70]() |
| **AI Runtime** | Latest | Supported: Claude, Kilo, OpenCode, Gemini, Codex, Copilot, Antigravity, Cursor, Windsurf, Augment, Trae, Qwen, Hermes, CodeBuddy, Cline |
| **Git** | Any | Required for commit automation and project state tracking |

**WSL Detection**: The installer performs a safety check for Windows-native Node.js running inside WSL. This environment causes path resolution failures. If detected via `process.env.WSL_DISTRO_NAME` or `/proc/version`, the installer exits with instructions to install a Linux-native Node.js [bin/install.js:139-169]().

**Sources**: [package.json:47](), [bin/install.js:139-169]()

---

## Installation Commands

### Interactive Installation

The interactive prompt allows selecting multiple runtimes. Use `npx` to ensure the latest version is used without permanent global installation of the installer itself.

```bash
npx get-shit-done-cc@latest
```

### Non-Interactive Installation

Use command-line flags for automation:

```bash
# Global install for Claude and Kilo
npx get-shit-done-cc --claude --kilo --global

# Local project-specific install
npx get-shit-done-cc --claude --local

# Minimal (core-only) installation - reduces token overhead
npx get-shit-done-cc --claude --minimal

# Full installation for all runtimes
npx get-shit-done-cc --all --global
```

**Skill Profiles**: GSD uses a tiered profile system to manage the "Skill Surface Budget" [get-shit-done/bin/lib/install-profiles.cjs:2-9]().
- **core**: 7 essential skills (`new-project`, `discuss-phase`, `plan-phase`, `execute-phase`, `phase`, `help`, `update`) [get-shit-done/bin/lib/install-profiles.cjs:59-67]().
- **standard**: Core skills plus phase management and workspace state [get-shit-done/bin/lib/install-profiles.cjs:68-85]().
- **full**: All available skills and agents [get-shit-done/bin/lib/install-profiles.cjs:86]().

**Sources**: [bin/install.js:80-108](), [get-shit-done/bin/lib/install-profiles.cjs:58-87]()

---

## Runtime-Specific Installation Paths

Directory resolution is handled by `getDirName()` [bin/install.js:173-186]().

**Runtime Path Resolution Diagram**

```mermaid
graph TD
    subgraph "Path_Logic"
        GDN["getDirName(runtime)"]
    end

    subgraph "Kilo_Paths"
        K_DIR[".kilo"]
    end

    subgraph "Claude_Paths"
        C_DIR[".claude"]
    end

    subgraph "Hermes_Paths"
        H_DIR[".hermes"]
    end

    GDN -->|"runtime: kilo"| K_DIR
    GDN -->|"runtime: claude"| C_DIR
    GDN -->|"runtime: hermes"| H_DIR
```

**Homebrew Node Resolution**: `resolveNodeRunner()` maps versioned Homebrew Cellar paths to stable symlinks (e.g., `/opt/homebrew/bin/node`) to ensure hooks remain functional across Node updates [tests/codex-config.test.cjs:54]().

**Sources**: [bin/install.js:173-186](), [tests/hermes-install.test.cjs:21-23]()

---

## Runtime-Specific Transformations

### Codex Transformation
- **Agent Conversion**: `convertClaudeAgentToCodexAgent()` strips Claude-specific frontmatter and adds `<codex_agent_role>` tags [tests/codex-config.test.cjs:43]().
- **Sandbox Mapping**: `CODEX_AGENT_SANDBOX` defines permissions. `gsd-executor` gets `workspace-write`, while `gsd-plan-checker` is `read-only` [bin/install.js:99-111]().
- **Feature Flags**: Codex requires the `hooks` feature flag. The installer writes the canonical `[features].hooks = true` and migrates legacy `codex_hooks` keys [bin/install.js:84-89]().

### Copilot Transformation
- **Tool Mapping**: `claudeToCopilotTools` maps Claude's `Read`/`Write` to Copilot's `read`/`edit` [bin/install.js:115-128]().
- **Instruction Markers**: Configuration is wrapped in `GSD_COPILOT_INSTRUCTIONS_MARKER` for safe updates [bin/install.js:92-93]().

### Kilo & OpenCode Permissions
- **Kilo Frontmatter**: `convertClaudeToKiloFrontmatter()` adds `permission` blocks (e.g., `read: allow`, `edit: allow`) to agent files [tests/runtime-converters.test.cjs:95-102]().
- **Mode Selection**: Both runtimes require `mode: subagent` for GSD subagents [tests/runtime-converters.test.cjs:83-87]().

### Hermes & Claude Skills Migration
- **Skill Format**: Commands are converted from flat `.md` files to the `SKILL.md` format inside nested directories (e.g., `skills/gsd-next/SKILL.md`) [tests/claude-skills-migration.test.cjs:8-9]().
- **Namespace Normalization**: For runtimes like `claude`, `qwen`, and `hermes`, command references in agent bodies are normalized from `/gsd:<cmd>` to `/gsd-<cmd>` [bin/install.js:43-52]().

**Sources**: [bin/install.js:43-128](), [tests/codex-config.test.cjs:43](), [tests/runtime-converters.test.cjs:83-102](), [tests/claude-skills-migration.test.cjs:8-121]()

---

## Hook Deployment

The installer deploys managed JS and Shell hooks (e.g., `git-cmd.js`, `gsd-graphify-rebuild.sh`) [bin/install.js:95-97]().

1. **Build Step**: Hooks are pre-compiled into `hooks/dist/` via `scripts/build-hooks.js` [tests/codex-config.test.cjs:30-31]().
2. **Path Projection**: `shell-command-projection.cjs` provides the logic for projecting project-local and portable hook paths [bin/install.js:8-21]().

**Sources**: [bin/install.js:8-21](), [bin/install.js:95-97](), [tests/codex-config.test.cjs:30-31]()

---

## Installation Verification

Verification is performed by checking for the presence of GSD commands in the target runtime.

| Runtime | Command to Run | Expected Output |
|---------|----------------|-----------------|
| Claude Code | `/gsd-help` | GSD Help Documentation |
| Codex | `$gsd-help` | GSD Command List |
| OpenCode | `/gsd-help` | GSD Command List |
| GSD Tools | `gsd-tools --help` | GSD Tools CLI usage instructions |

**Sources**: [tests/codex-config.test.cjs:123-137](), [tests/claude-skills-migration.test.cjs:117-119]()

---

## Uninstallation

To remove GSD, use the `--uninstall` (or `-u`) flag [tests/hermes-install.test.cjs:16]().

```bash
npx get-shit-done-cc --uninstall --all --global
```

**Cleanup Actions**:
- **File Removal**: Deletes all GSD agents and commands while preserving user artifacts like `USER-PROFILE.md` [tests/bug-1924-preserve-user-artifacts.test.cjs:76-147]().
- **Config Restoration**: `stripGsdFromCodexConfig()` removes GSD markers and blocks from `config.toml` [tests/codex-config.test.cjs:47]().

**Sources**: [tests/hermes-install.test.cjs:16](), [tests/codex-config.test.cjs:47](), [tests/bug-1924-preserve-user-artifacts.test.cjs:76-147]()

---

# Page: Multi-Runtime Support

# Multi-Runtime Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3566-codex-hooks-canonical-feature-key.md](.changeset/3566-codex-hooks-canonical-feature-key.md)
- [.changeset/codex-bare-node-fix.md](.changeset/codex-bare-node-fix.md)
- [.changeset/fair-hawks-play.md](.changeset/fair-hawks-play.md)
- [.changeset/fix-3344-gemini-agent-tool.md](.changeset/fix-3344-gemini-agent-tool.md)
- [.changeset/fix-3362-windows-powershell-gemini.md](.changeset/fix-3362-windows-powershell-gemini.md)
- [.changeset/gemini-skip-local-when-global.md](.changeset/gemini-skip-local-when-global.md)
- [bin/install.js](bin/install.js)
- [commands/gsd/autonomous.md](commands/gsd/autonomous.md)
- [docs/context-monitor.md](docs/context-monitor.md)
- [get-shit-done/references/autonomous-smart-discuss.md](get-shit-done/references/autonomous-smart-discuss.md)
- [get-shit-done/templates/copilot-instructions.md](get-shit-done/templates/copilot-instructions.md)
- [get-shit-done/workflows/autonomous.md](get-shit-done/workflows/autonomous.md)
- [get-shit-done/workflows/do.md](get-shit-done/workflows/do.md)
- [get-shit-done/workflows/help.md](get-shit-done/workflows/help.md)
- [hooks/gsd-context-monitor.js](hooks/gsd-context-monitor.js)
- [tests/autonomous-decomposition.test.cjs](tests/autonomous-decomposition.test.cjs)
- [tests/autonomous-interactive.test.cjs](tests/autonomous-interactive.test.cjs)
- [tests/autonomous-to-flag.test.cjs](tests/autonomous-to-flag.test.cjs)
- [tests/bug-2643-skill-frontmatter-name.test.cjs](tests/bug-2643-skill-frontmatter-name.test.cjs)
- [tests/bug-3017-codex-hook-absolute-node.test.cjs](tests/bug-3017-codex-hook-absolute-node.test.cjs)
- [tests/bug-3037-gemini-duplicate-commands.test.cjs](tests/bug-3037-gemini-duplicate-commands.test.cjs)
- [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs](tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs)
- [tests/codex-config.test.cjs](tests/codex-config.test.cjs)
- [tests/copilot-install.test.cjs](tests/copilot-install.test.cjs)
- [tests/gemini-namespacing.test.cjs](tests/gemini-namespacing.test.cjs)
- [tests/install-minimal-all-runtimes.test.cjs](tests/install-minimal-all-runtimes.test.cjs)
- [tests/kilo-install.test.cjs](tests/kilo-install.test.cjs)
- [tests/multi-runtime-select.test.cjs](tests/multi-runtime-select.test.cjs)
- [tests/opencode-permissions.test.cjs](tests/opencode-permissions.test.cjs)
- [tests/path-replacement.test.cjs](tests/path-replacement.test.cjs)
- [tests/runtime-converters.test.cjs](tests/runtime-converters.test.cjs)

</details>



## Purpose and Scope

This page explains how GSD adapts to 15 supported AI runtimes: Claude Code, Antigravity, Augment, Cline, CodeBuddy, Codex, GitHub Copilot, Cursor, Gemini CLI, Hermes Agent, Kilo, OpenCode, Qwen Code, Trae, and Windsurf. It covers the installation transformation pipeline, file structure differences, tool name mappings, and runtime-specific adaptations required for each platform. For general installation instructions, see [Installation](2.1). For configuration cascading and user defaults, see [Configuration](2.3).

---

## Supported Runtimes Overview

GSD supports a wide array of AI runtimes, each with distinct file structures, tool naming conventions, and configuration formats. The `bin/install.js` script handles the complexity of mapping GSD's core instructions into the native formats of these platforms.

| Runtime | Config Directory | Command Format | Agent Format | Config File |
|---------|-----------------|----------------|--------------|-------------|
| **Claude Code** | `~/.claude/` | Nested: `skills/gsd-*/SKILL.md` | Markdown + YAML | `settings.json` |
| **OpenCode** | `~/.config/opencode/` | Flat: `command/gsd-*.md` | Markdown + YAML | `opencode.json` |
| **Gemini CLI** | `~/.gemini/` | TOML: `commands/*.toml` | Markdown + YAML | `settings.json` |
| **Codex** | `~/.codex/` | Skills: `skills/gsd-*/SKILL.md` | Markdown + TOML | `config.toml` |
| **GitHub Copilot** | `~/.copilot/` | Folders: `skills/gsd-*/SKILL.md` | `.agent.md` | `copilot-instructions.md` |
| **Antigravity** | `~/.agent/` | Folders: `skills/gsd-*/SKILL.md` | Markdown + YAML | N/A |
| **Kilo** | `~/.config/kilo/` | Flat: `command/gsd-*.md` | Markdown + YAML | `kilo.jsonc` |
| **Cline** | `~/.cline/` | Rules: `.clinerules` | Markdown | N/A |
| **Hermes Agent** | `~/.hermes/` | Nested: `skills/gsd/gsd-*/SKILL.md` | Markdown + YAML | N/A |
| **Trae** | `~/.trae/` | Folders: `skills/gsd-*/SKILL.md` | Markdown | N/A |

**Sources:** [bin/install.js:171-185](), [tests/kilo-install.test.cjs:25-39](), [tests/copilot-install.test.cjs:45-57](), [tests/multi-runtime-select.test.cjs:126-147](), [tests/runtime-converters.test.cjs:56-67]()

---

## Runtime Selection

The installer determines target runtime(s) through command-line flags or interactive prompts. Users can select multiple runtimes simultaneously.

```bash
# Single runtime installs
npx get-shit-done-cc --claude --global
npx get-shit-done-cc --hermes --global

# Multi-runtime installs
npx get-shit-done-cc --all --global    # Installs to all 15 runtimes
```

The interactive prompt `promptRuntime` allows users to select multiple options using comma or space separators (e.g., `1, 7, 10`). The logic in `bin/install.js` splits the input, maps IDs to runtime names via `runtimeMap`, and deduplicates the results [tests/multi-runtime-select.test.cjs:31-81]().

**Sources:** [bin/install.js:176-188](), [tests/multi-runtime-select.test.cjs:31-81](), [tests/multi-runtime-select.test.cjs:126-147]()

---

## File Structure Differences

### Directory Layout by Runtime

**Directory Layout Comparison Diagram:**

```mermaid
graph TB
    subgraph "Claude_Code" ["Claude Code: ~/.claude/"]
        CC_Skills["skills/gsd-*/SKILL.md<br/>Hyphen-form names"]
        CC_Agents["agents/gsd-*.md"]
        CC_Hooks["hooks/gsd-*.js"]
    end
    
    subgraph "OpenCode_Kilo" ["OpenCode/Kilo: ~/.config/<runtime>/"]
        OC_Commands["command/gsd-*.md<br/>Flat structure"]
        OC_Config["opencode.json / kilo.jsonc"]
    end
    
    subgraph "Codex_System" ["Codex: ~/.codex/"]
        CX_Skills["skills/gsd-*/SKILL.md"]
        CX_Agents["agents/gsd-*.toml"]
        CX_Config["config.toml"]
    end
    
    subgraph "Copilot_System" ["Copilot: ~/.github/"]
        CP_Skills["skills/gsd-*/SKILL.md"]
        CP_Inst["copilot-instructions.md"]
    end
```

**Key Differences:**
- **Kilo/OpenCode**: Follow XDG Base Directory spec, defaulting to `~/.config/kilo/` or `~/.config/opencode/` [tests/kilo-install.test.cjs:81-83]().
- **Copilot**: Uses `.github` as the directory name for local installs, whereas global installs use `~/.copilot` [tests/copilot-install.test.cjs:55-58](), [tests/copilot-install.test.cjs:86-90]().
- **Namespace Normalization**: Runtimes like `claude`, `qwen`, and `hermes` require hyphen-namespace normalization (`/gsd:<cmd>` → `/gsd-<cmd>`) in agent bodies during installation to avoid colon-reference leaks [bin/install.js:43-52]().

**Sources:** [tests/kilo-install.test.cjs:81-83](), [tests/copilot-install.test.cjs:55-58](), [bin/install.js:43-52](), [tests/install-minimal-all-runtimes.test.cjs:47-62]()

---

## Tool Name Mappings

### Claude Code → GitHub Copilot

Copilot uses a specific tool mapping for agents. This mapping applies ONLY to agents, not to skills, as skills are treated as flat instruction sets [bin/install.js:114-115]().

| Claude Code Tool | Copilot Tool | Notes |
|-----------------|--------------|-------|
| `Read` | `read` | Lowercased |
| `Write` / `Edit` | `edit` | Unified to edit |
| `Bash` | `execute` | Direct shell execution |
| `Grep` / `Glob` | `search` | Unified to search |
| `Task` | `agent` | Subagent spawning |
| `WebSearch` / `WebFetch` | `web` | Unified to web |
| `AskUserQuestion` | `ask_user` | Snake case |

**Sources:** [bin/install.js:115-128](), [tests/copilot-install.test.cjs:33-41]()

### Kilo Permissions Mapping

Kilo requires explicit permission blocks in its frontmatter. The installer maps Claude tools to Kilo's `permission` object, setting unspecified tools to `deny` for security [tests/runtime-converters.test.cjs:95-102]().

| Claude Code Tool | Kilo Permission |
|-----------------|-----------------|
| `Read` | `read: allow` |
| `Write` / `Edit` | `edit: allow` |
| `Bash` | `bash: allow` |
| `Grep` | `grep: allow` |
| `Glob` | `glob: allow` |

**Sources:** [tests/runtime-converters.test.cjs:95-102](), [tests/kilo-install.test.cjs:172-181]()

---

## Runtime-Specific Transformations

### Codex: Skill Adapters and Sandboxing

Codex uses a unique `codex_skill_adapter` block to bridge Claude-style tool calls to Codex-native functions [tests/codex-config.test.cjs:123-165]().

- **AskUserQuestion Mapping**: Maps to `request_user_input` with parameters for header, question, and labels [tests/codex-config.test.cjs:139-148]().
- **Task Mapping**: Maps to `spawn_agent` with `agent_type` and `fork_context` [tests/codex-config.test.cjs:150-164]().
- **Sandbox Management**: Agents are assigned specific sandbox modes in `config.toml` via `CODEX_AGENT_SANDBOX`. For example, `gsd-planner` gets `workspace-write` while `gsd-plan-checker` is restricted to `read-only` [bin/install.js:99-111]().
- **Feature Flags**: The installer ensures the canonical `hooks` feature key is enabled in Codex's `config.toml`, migrating away from legacy `codex_hooks` [bin/install.js:84-89](), [.changeset/3566-codex-hooks-canonical-feature-key.md:6-6]().

**Sources:** [bin/install.js:99-111](), [tests/codex-config.test.cjs:123-165](), [bin/install.js:84-89](), [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs:73-104]()

### OpenCode & Kilo: Frontmatter and Pathing

These runtimes utilize flat directory structures and specific frontmatter requirements [tests/runtime-converters.test.cjs:56-67]().

- **Frontmatter**: Adds `mode: subagent` to agent files but strips `tools`, `skills`, and `color` fields which are unsupported [tests/runtime-converters.test.cjs:83-92]().
- **Path Replacement**: The installer replaces all occurrences of `~/.claude/` with the runtime-specific config directory (e.g., `~/.config/kilo/`) in both instructions and code to ensure paths resolve correctly [tests/runtime-converters.test.cjs:140-164]().

**Sources:** [tests/runtime-converters.test.cjs:83-92](), [tests/runtime-converters.test.cjs:140-164]()

---

## Transformation Pipeline Architecture

**Transformation Flow Diagram:**

```mermaid
graph LR
    subgraph "Source_Markdown" ["Source: commands/*.md"]
        SRC[".md with Claude Syntax"]
    end

    subgraph "Converters" ["bin/install.js Converters"]
        CV_CP["convertClaudeToCopilotContent"]
        CV_CX["convertClaudeAgentToCodexAgent"]
        CV_GM["convertClaudeToGeminiAgent"]
        CV_OC["convertClaudeToOpencodeFrontmatter"]
    end

    subgraph "Adapters" ["Runtime Adapters"]
        AD_CX["codex_skill_adapter"]
        AD_CP["copilot-instructions.md"]
        AD_BT["normalizeAgentBodyForRuntime"]
    end

    SRC --> CV_CP --> AD_CP --> CP_OUT[".github/"]
    SRC --> CV_CX --> AD_CX --> CX_OUT[".codex/"]
    SRC --> CV_OC --> OC_OUT[".config/opencode/"]
    SRC --> AD_BT --> CC_OUT[".claude/"]
```

**Key Transformation Functions:**
- `neutralizeAgentReferences`: Replaces "Claude Code" or "Claude" with generic "GSD Agent" to ensure instructions remain runtime-neutral [tests/runtime-converters.test.cjs:21-22]().
- `convertClaudeToGeminiAgent`: Handles tool mapping (e.g., `Read` -> `read_file`) and body escaping for Gemini CLI [tests/runtime-converters.test.cjs:20]().
- `normalizeAgentBodyForRuntime`: Conditionally applies hyphen-namespace transformation to agent bodies for runtimes like Qwen or Hermes [bin/install.js:60-63]().

**Sources:** [tests/runtime-converters.test.cjs:17-22](), [bin/install.js:115-128](), [bin/install.js:60-63]()

---

## Installation Adaptation Logic

### WSL and Windows Detection
The installer includes logic for generating Windows shims and projecting shell commands for various environments [bin/install.js:8-21](). It manages path actions to ensure the GSD SDK and tools are correctly exported in the user's shell [bin/install.js:18-20]().

### Permission Configuration
The installer handles complex permission setup for runtimes like Kilo and OpenCode.

- **Kilo**: The `configureKiloPermissions` function writes `allow` rules for the GSD install directory into `kilo.json` or `kilo.jsonc` [tests/kilo-install.test.cjs:172-196]().
- **Minimal Mode**: Under `--minimal`, the installer suppresses agents and filters skills to a strict allowlist (`MINIMAL_SKILL_ALLOWLIST`), ensuring a reduced surface area across all runtimes [tests/install-minimal-all-runtimes.test.cjs:17-28]().

**Sources:** [bin/install.js:8-21](), [tests/kilo-install.test.cjs:172-196](), [tests/install-minimal-all-runtimes.test.cjs:37-40]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/bin/lib/config-schema.cjs](get-shit-done/bin/lib/config-schema.cjs)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [scripts/gen-inventory-manifest.cjs](scripts/gen-inventory-manifest.cjs)
- [sdk/src/query/config-schema.ts](sdk/src/query/config-schema.ts)
- [tests/bug-2492-context-coverage-gate.test.cjs](tests/bug-2492-context-coverage-gate.test.cjs)
- [tests/bug-2530-valid-config-keys.test.cjs](tests/bug-2530-valid-config-keys.test.cjs)
- [tests/config-schema-docs-parity.test.cjs](tests/config-schema-docs-parity.test.cjs)
- [tests/config-schema-sdk-parity.test.cjs](tests/config-schema-sdk-parity.test.cjs)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)
- [tests/gsd-sdk-query-registry-integration.test.cjs](tests/gsd-sdk-query-registry-integration.test.cjs)
- [tests/inventory-manifest-sync.test.cjs](tests/inventory-manifest-sync.test.cjs)
- [tests/inventory-source-parity.test.cjs](tests/inventory-source-parity.test.cjs)

</details>



## Purpose and Scope

This document explains GSD's configuration system, including the three-tier configuration cascade, the structure of `.planning/config.json`, model profiles, workflow toggles, and git branching strategies. It details the technical implementation of configuration management via `gsd-tools.cjs` and the interactive workflows that modify it.

---

## Configuration Cascade

GSD uses a three-tier configuration system where each tier can override the previous. This allows for global defaults that can be specialized per project.

### Configuration Flow and Entities

The following diagram maps the conceptual configuration tiers to the specific code entities and files that implement them.

**Configuration Tier Mapping**
```mermaid
graph TD
    subgraph "Global_Scope"
        Hardcoded["hardcoded_object<br/>(lib/config.cjs)"]
        UserDefaultsFile["~/.gsd/defaults.json"]
    end

    subgraph "Project_Scope"
        ProjectConfigFile[".planning/config.json"]
    end

    subgraph "Logic_Entities"
        BuildFunc["buildNewProjectConfig()<br/>(lib/config.cjs)"]
        EnsureCmd["cmdConfigNewProject()<br/>(lib/config.cjs)"]
        SetCmd["cmdConfigSet()<br/>(lib/config.cjs)"]
        LoadFunc["loadConfig()<br/>(lib/core.cjs)"]
    end

    Hardcoded --> BuildFunc
    UserDefaultsFile -.->|"JSON.parse"| BuildFunc
    BuildFunc -->|"fs.writeFileSync"| ProjectConfigFile

    ProjectConfigFile --> LoadFunc
    ProjectConfigFile --> EnsureCmd
    
    SetCmd -->|"Update_Key"| ProjectConfigFile

    style Hardcoded stroke-dasharray: 5 5
```
**Sources:** [get-shit-done/bin/lib/config.cjs:110-123](), [get-shit-done/bin/lib/config.cjs:136-154](), [get-shit-done/bin/lib/core.cjs:251-314]()

### Tier 1: Hardcoded Defaults
The baseline configuration is defined within `buildNewProjectConfig` in `lib/config.cjs`. These values represent the "standard" GSD experience.

| Setting | Default Value | Rationale |
|---------|--------------|-----------|
| `model_profile` | `"balanced"` | Optimal cost/quality ratio for most projects [get-shit-done/bin/lib/config.cjs:157]() |
| `commit_docs` | `true` | Planning artifacts tracked in git by default [get-shit-done/bin/lib/config.cjs:158]() |
| `parallelization` | `true` | Independent plans execute simultaneously [get-shit-done/bin/lib/config.cjs:159]() |
| `git.branching_strategy` | `"none"` | Simple direct-to-main workflow [get-shit-done/bin/lib/config.cjs:165]() |
| `workflow.research` | `true` | Domain investigation improves plan quality [get-shit-done/bin/lib/config.cjs:172]() |
| `workflow.plan_check` | `true` | Plan verification catches gaps before execution [get-shit-done/bin/lib/config.cjs:173]() |
| `workflow.verifier` | `true` | Post-execution verification ensures goals met [get-shit-done/bin/lib/config.cjs:174]() |

**Sources:** [get-shit-done/bin/lib/config.cjs:156-200]()

### Tier 2: User Defaults
Optional user-level settings stored in `~/.gsd/defaults.json`. When present, these are merged over hardcoded defaults during project initialization [get-shit-done/bin/lib/config.cjs:137-141](). This file is checked for a deprecated `depth` key and automatically migrates it to `granularity` [get-shit-done/bin/lib/config.cjs:142-150]().

**Sources:** [get-shit-done/bin/lib/config.cjs:136-154](), [get-shit-done/workflows/settings.md:2-3]()

### Tier 3: Project Configuration
Project-specific settings in `.planning/config.json`. This is the active configuration read by all workflows via `loadConfig()`. It supports both flat and nested keys (e.g., `git.branching_strategy` vs top-level `branching_strategy`), though modern GSD prefers the nested structure [get-shit-done/bin/lib/config.cjs:118-121]().

**Sources:** [get-shit-done/bin/lib/core.cjs:251-314](), [get-shit-done/workflows/settings.md:33-58]()

---

## Project Configuration Structure

### Complete Schema
The `.planning/config.json` file uses the following schema. GSD enforces a set of `VALID_CONFIG_KEYS` sourced from a generated manifest to prevent configuration rot [get-shit-done/bin/lib/config-schema.cjs:16-29]().

```json
{
  "mode": "interactive|yolo",
  "granularity": "standard",
  "model_profile": "balanced",
  "runtime": "claude",
  "model_overrides": {},
  "models": {
    "planning": "opus",
    "execution": "sonnet"
  },
  "planning": {
    "commit_docs": true,
    "search_gitignored": false,
    "sub_repos": []
  },
  "workflow": {
    "research": true,
    "plan_check": true,
    "verifier": true,
    "nyquist_validation": true,
    "auto_advance": false,
    "ui_phase": true,
    "ai_integration_phase": true,
    "code_review": true,
    "code_review_depth": "standard",
    "use_worktrees": true,
    "security_enforcement": true
  },
  "git": {
    "branching_strategy": "none",
    "phase_branch_template": "gsd/phase-{phase}-{slug}",
    "milestone_branch_template": "gsd/{milestone}-{slug}"
  }
}
```
**Sources:** [docs/CONFIGURATION.md:13-128](), [get-shit-done/bin/lib/config-schema.cjs:1-31](), [get-shit-done/templates/config.json:1-62]()

### Key Workflow Toggles

| Field | Description | Implementation Detail |
|-------|-------------|-----------------------|
| `workflow.research` | Spawns `gsd-phase-researcher` before planning. | If `false`, `plan-phase` skips research step [get-shit-done/workflows/settings.md:39](). |
| `workflow.plan_check` | Spawns `gsd-plan-checker` to validate plans. | Verified in `plan-phase` workflow [get-shit-done/workflows/settings.md:40](). |
| `workflow.verifier` | Spawns `gsd-verifier` to verify phase goals. | Triggered after `execute-phase` [get-shit-done/workflows/settings.md:41](). |
| `workflow.nyquist_validation` | Enforces test-coverage research. | Validates architecture research during plan-phase [get-shit-done/workflows/settings.md:42](). |
| `workflow.ai_integration_phase` | Enables AI framework selection workflow. | Spawns `gsd-framework-selector` [get-shit-done/workflows/settings.md:46](). |
| `workflow.use_worktrees` | Uses git worktrees for parallel execution. | Prevents file conflicts during multi-agent runs [get-shit-done/workflows/settings.md:57](). |
| `workflow.code_review` | Enables code review commands. | Spawns `gsd-code-reviewer` after execution [get-shit-done/workflows/settings.md:48](). |
| `workflow.security_enforcement` | Enables security audits. | Checks threat mitigations in PLAN.md [docs/CONFIGURATION.md:56](). |

**Sources:** [get-shit-done/workflows/settings.md:34-58](), [docs/CONFIGURATION.md:27-62]()

---

## Model Profiles and Runtimes

Model profiles map specific AI models to specialized agents. Version 1.39 introduced **Runtime-Aware Profiles**, where semantic tiers (Opus/Sonnet/Haiku) resolve to runtime-native model IDs based on the `runtime` setting [docs/CONFIGURATION.md:140]().

**Model Profile Resolution Logic**
```mermaid
graph LR
    subgraph "Configuration"
        Profile["model_profile<br/>(balanced/quality/budget)"]
        Runtime["runtime<br/>(codex/claude/etc)"]
        Overrides["model_overrides<br/>(per-agent)"]
    end

    subgraph "Resolution_Logic"
        ResolveFunc["resolveModelInternal()"]
        MapFunc["getAgentToModelMapForProfile()"]
    end

    Profile --> ResolveFunc
    Runtime --> ResolveFunc
    Overrides --> ResolveFunc
    ResolveFunc --> MapFunc
    MapFunc -->|"Agent:_gsd-planner"| FinalModel["gpt-5.4-reasoning<br/>(on Codex)"]

```
**Sources:** [docs/CONFIGURATION.md:140-141](), [get-shit-done/bin/lib/model-profiles.cjs:1-14]()

### Agent Assignments by Profile (Standard Claude)

| Agent Type | Quality | Balanced | Budget | Adaptive |
|------------|---------|----------|--------|----------|
| `gsd-planner` | opus | opus | sonnet | opus |
| `gsd-executor` | opus | sonnet | sonnet | sonnet |
| `gsd-verifier` | sonnet | sonnet | haiku | sonnet |
| `gsd-phase-researcher`| opus | sonnet | haiku | sonnet |

**Special Profile: `inherit`**
When `model_profile` is set to `inherit`, GSD uses the current session's model for all sub-agents. This is required for non-Claude runtimes like Codex, Gemini, or local models where tiered model resolution is not explicitly configured [get-shit-done/workflows/settings.md:116]().

**Per-Phase-Type Models (`models` key):**
The `models` object allows setting tiers for specific phase activities (e.g., `planning`, `research`, `execution`, `verification`) to tune costs without targeting specific agents [docs/CONFIGURATION.md:142]().

---

## Technical Implementation: gsd-tools and Core

The configuration is managed by a combination of `gsd-tools.cjs` for CLI operations and `lib/core.cjs` for runtime loading.

### Key Functions

1.  **`loadConfig(cwd)`**: The primary reader. It walks up the directory tree to find `.planning/config.json`, applies defaults, and handles legacy key migration [get-shit-done/bin/lib/core.cjs:251-314]().
2.  **`buildNewProjectConfig(userChoices)`**: Merges hardcoded defaults, `~/.gsd/defaults.json`, and explicit user choices [get-shit-done/bin/lib/config.cjs:124-154](). It also performs auto-detection of API keys (Brave, Firecrawl, Exa).
3.  **`cmdConfigSet(cwd, keyPath, value, raw)`**: Updates a specific key in the active workstream or project config. It enforces `isValidConfigKey` validation and handles secret masking [get-shit-done/bin/lib/config.cjs:15-16]().
4.  **`validateShipPrBodySections(value)`**: A specialized validator for the `ship.pr_body_sections` configuration, ensuring source selectors and template tokens are valid [get-shit-done/bin/lib/config.cjs:52-108]().

### API Key Detection
GSD checks for API keys during configuration initialization:
- **Brave Search**: `BRAVE_API_KEY` env or `~/.gsd/brave_api_key` [get-shit-done/bin/lib/config.cjs:129-130]().
- **Firecrawl**: `FIRECRAWL_API_KEY` env or `~/.gsd/firecrawl_api_key` [get-shit-done/bin/lib/config.cjs:131-132]().
- **Exa**: `EXA_API_KEY` env or `~/.gsd/exa_api_key` [get-shit-done/bin/lib/config.cjs:133-134]().

---

## Interactive Configuration Workflows

### `/gsd:new-project`
Uses `buildNewProjectConfig` to initialize the project [get-shit-done/bin/lib/config.cjs:124](). It can take an `--auto` flag to extract requirements from a document, skipping interactive setup [get-shit-done/workflows/new-project.md:18-32]().

### `/gsd:settings`
Provides a multi-section interactive prompt to toggle workflow features and select model profiles. It resolves the correct `GSD_CONFIG_PATH` based on whether an active workstream is in use via `.planning/active-workstream` [get-shit-done/workflows/settings.md:11-31]().

**Settings Sections:**
- **Planning**: Research, Plan Checker, Pattern Mapper, Nyquist, UI Phase, AI Phase.
- **Execution**: Verifier, TDD Mode, Code Review, UI Review.
- **Docs & Output**: Commit Docs, Skip Discuss, Worktrees.
- **Model & Pipeline**: Model Profile, Auto-Advance, Branching.

**Sources:** [get-shit-done/workflows/settings.md:80-101](), [get-shit-done/bin/lib/config.cjs:19-33]()

---

# Page: Updating GSD

# Updating GSD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3541-installer-migration-prompt-user-resolution.md](.changeset/3541-installer-migration-prompt-user-resolution.md)
- [.changeset/3608-antigravity-update-runtime.md](.changeset/3608-antigravity-update-runtime.md)
- [.changeset/3610-codex-install-bundled-hooks-blocker.md](.changeset/3610-codex-install-bundled-hooks-blocker.md)
- [.changeset/3628-bundled-hook-whitelist.md](.changeset/3628-bundled-hook-whitelist.md)
- [.changeset/fix-3130-update-npx-robust.md](.changeset/fix-3130-update-npx-robust.md)
- [.changeset/phase-five-installer-migration-guardrails.md](.changeset/phase-five-installer-migration-guardrails.md)
- [.changeset/vivid-foxes-romp.md](.changeset/vivid-foxes-romp.md)
- [docs/adr/0008-installer-migration-module.md](docs/adr/0008-installer-migration-module.md)
- [docs/installer-migrations.md](docs/installer-migrations.md)
- [get-shit-done/bin/lib/installer-migration-authoring.cjs](get-shit-done/bin/lib/installer-migration-authoring.cjs)
- [get-shit-done/bin/lib/installer-migration-report.cjs](get-shit-done/bin/lib/installer-migration-report.cjs)
- [get-shit-done/bin/lib/installer-migrations.cjs](get-shit-done/bin/lib/installer-migrations.cjs)
- [get-shit-done/bin/lib/installer-migrations/000-first-time-baseline.cjs](get-shit-done/bin/lib/installer-migrations/000-first-time-baseline.cjs)
- [get-shit-done/bin/lib/installer-migrations/001-legacy-orphan-files.cjs](get-shit-done/bin/lib/installer-migrations/001-legacy-orphan-files.cjs)
- [get-shit-done/bin/lib/installer-migrations/002-codex-legacy-hooks-json.cjs](get-shit-done/bin/lib/installer-migrations/002-codex-legacy-hooks-json.cjs)
- [get-shit-done/workflows/update.md](get-shit-done/workflows/update.md)
- [tests/bug-2248-local-install-statusline.test.cjs](tests/bug-2248-local-install-statusline.test.cjs)
- [tests/bug-2698-crlf-install.test.cjs](tests/bug-2698-crlf-install.test.cjs)
- [tests/bug-2771-user-profile-manifest.test.cjs](tests/bug-2771-user-profile-manifest.test.cjs)
- [tests/bug-2784-update-cache-clear-path.test.cjs](tests/bug-2784-update-cache-clear-path.test.cjs)
- [tests/bug-2966-cherry-pick-context-missing.test.cjs](tests/bug-2966-cherry-pick-context-missing.test.cjs)
- [tests/bug-2969-verify-reapply-patches.test.cjs](tests/bug-2969-verify-reapply-patches.test.cjs)
- [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs](tests/bug-3050-update-backup-eacces-nonfatal.test.cjs)
- [tests/bug-3130-update-npx-robust-invocation.test.cjs](tests/bug-3130-update-npx-robust-invocation.test.cjs)
- [tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs](tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs)
- [tests/bug-3608-antigravity-update-runtime-classification.test.cjs](tests/bug-3608-antigravity-update-runtime-classification.test.cjs)
- [tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs](tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs)
- [tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs](tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs)
- [tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs](tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs)
- [tests/installer-migration-authoring.test.cjs](tests/installer-migration-authoring.test.cjs)
- [tests/installer-migration-install-integration.test.cjs](tests/installer-migration-install-integration.test.cjs)
- [tests/installer-migration-report.test.cjs](tests/installer-migration-report.test.cjs)
- [tests/installer-migrations.test.cjs](tests/installer-migrations.test.cjs)

</details>



## Purpose and Scope

GSD includes a built-in update mechanism designed to keep the AI-driven development environment synchronized with the latest features, agent prompts, and bug fixes. This page documents the `/gsd:update` workflow, which handles version detection, changelog extraction, installer migrations, and the preservation of local modifications via a patch-and-merge system.

---

## Update Detection and Lifecycle

The update process is managed by a dedicated workflow that bridges the gap between the local installation and the npm registry.

### Update Check Flow

```mermaid
graph TB
    subgraph "Phase 1: Detection [get_installed_version]"
        "Start"["/gsd:update"] --> "GetLocal"["get_installed_version"]
        "GetLocal" --> "CheckNPM"["check_latest_version<br/>(npm view get-shit-done-cc)"]
        "Compare"["compare_versions"]
    end

    subgraph "Phase 2: Preview [show_changes_and_confirm]"
        "Compare" -->|"Update Available"| "FetchLog"["Fetch CHANGELOG.md<br/>(GitHub Raw)"]
        "FetchLog" --> "Extract"["Extract relevant entries<br/>(Installed vs Latest)"]
        "Extract" --> "Confirm"["User Confirmation<br/>(Show Changes)"]
    end

    subgraph "Phase 3: Execution [execute_update]"
        "Confirm" -->|"Yes"| "SavePatches"["saveLocalPatches<br/>(gsd-local-patches/)"]
        "SavePatches" --> "MigrationPlan"["planInstallerMigrations"]
        "MigrationPlan" --> "RunInstall"["npx -y --package=get-shit-done-cc@latest<br/>-- get-shit-done-cc"]
        "RunInstall" --> "Cleanup"["Clear Shared Cache<br/>(rm ~/.cache/gsd/...)"]
    end

    "Confirm" -->|"No"| "Exit"["Exit"]
```

**Implementation Details:**
- **Runtime Targeting**: The workflow derives `PREFERRED_RUNTIME` from the `execution_context` path (e.g., `/.codex/` implies `codex`, `/.gemini/antigravity/` implies `antigravity`) to ensure the update targets the specific environment currently in use [get-shit-done/workflows/update.md:14-21]().
- **Version Integrity**: It validates the `VERSION` file using regex `^[0-9]+\.[0-9]+\.[0-9]+` to prevent corruption-induced failures [get-shit-done/workflows/update.md:110-114]().
- **Scope Awareness**: The system distinguishes between `LOCAL` and `GLOBAL` installs by comparing normalized paths from `execution_context` against known runtime directories like `.claude` or `.gemini` [get-shit-done/workflows/update.md:79-108]().
- **Robust Invocation**: To bypass stale local caches and prevent Bash-tool token-routing failures, all update invocations use the robust form: `npx -y --package=get-shit-done-cc@latest -- get-shit-done-cc` [get-shit-done/workflows/update.md:255-257]().

**Sources:** [get-shit-done/workflows/update.md:11-126](), [get-shit-done/workflows/update.md:255-265]()

---

## Installer Migrations

Introduced to make upgrade behavior explicit and repeatable, the migration layer handles structural changes between versions (e.g., moving directories, retiring files) while protecting user data.

### Migration Architecture

```mermaid
classDiagram
    class MigrationRecord {
        +String id
        +String introducedIn
        +Boolean destructive
        +Array runtimes
        +Function plan(ctx)
    }
    class MigrationPlan {
        +Array actions
        +Array blocked
    }
    class Action {
        <<interface>>
        +String type
        +String relPath
        +String reason
    }
    MigrationRecord --> MigrationPlan : produces
    MigrationPlan --> Action : contains
    Action <|-- remove-managed
    Action <|-- backup-and-remove
    Action <|-- rewrite-json
```

**Key Concepts:**
- **Managed vs. User-Owned**: The installer distinguishes between files GSD owns (tracked in `gsd-file-manifest.json`) and files the user owns (e.g., `USER-PROFILE.md`). User-owned files are never removed [docs/installer-migrations.md:52-62]().
- **First-Time Baseline**: On initial migration-aware install, the system performs a `000-first-time-baseline` scan to classify existing files and record their hashes [get-shit-done/bin/lib/installer-migrations/000-first-time-baseline.cjs:1-10]().
- **Non-Interactive Resolution**: When running without a TTY (common in `/gsd:update`), the system resolves `prompt-user` blocks by classification: stale SDK build artifacts are removed, while user-facing skill anchors (`SKILL.md`) are kept [get-shit-done/bin/lib/installer-migration-report.cjs:3-12]().
- **Checksum Safety**: If a previously applied migration's checksum changes, the installer refuses to run to prevent accidental regressions [get-shit-done/bin/lib/installer-migrations.cjs:175-186]().

**Sources:** [docs/installer-migrations.md:1-210](), [get-shit-done/bin/lib/installer-migration-report.cjs:131-155](), [get-shit-done/bin/lib/installer-migrations.cjs:158-186]()

---

## Patch Preservation and Reapplication

GSD protects user customizations in `commands/gsd/`, `workflows/`, and `agents/` using a "Patch Preservation" system.

### Local Modification Detection
During an update, `saveLocalPatches` identifies files that differ from the original package hashes stored in the manifest.
- **Error Resilience**: The backup loop handles `EACCES` or other filesystem errors non-fatally to ensure the update continues [get-shit-done/workflows/update.md:214-230]().
- **Persistence**: Modified files are backed up to a `gsd-local-patches` directory before the fresh installation occurs.

### Reapplication Logic
After updating, running `/gsd:update --reapply` triggers a merge:
1. **Three-Way Merge**: Uses the pristine baseline hash from `backup-meta.json` to isolate user changes from upstream version drift [get-shit-done/workflows/update.md:214-230]().
2. **Metadata Tracking**: `backup-meta.json` records versioning and manifest timestamps for every user-modified file.

**Sources:** [get-shit-done/workflows/update.md:214-230](), [docs/installer-migrations.md:173-191]()

---

## Runtime Directory Mapping

The update command uses a prioritized search order to find the GSD installation, ensuring it targets the runtime that invoked the command.

| Runtime | Config Directory Pattern | Detection Environment Variable |
| :--- | :--- | :--- |
| **Antigravity** | `.gemini/antigravity` | `ANTIGRAVITY_CONFIG_DIR` [get-shit-done/workflows/update.md:62-63]() |
| **Claude** | `.claude` | `CLAUDE_CONFIG_DIR` [get-shit-done/workflows/update.md:72-73]() |
| **OpenCode** | `.config/opencode` or `.opencode` | `OPENCODE_CONFIG_DIR` [get-shit-done/workflows/update.md:70-71]() |
| **Gemini** | `.gemini` | `GEMINI_CONFIG_DIR` [get-shit-done/workflows/update.md:64-65]() |
| **Codex** | `.codex` | `CODEX_HOME` [get-shit-done/workflows/update.md:60-61]() |
| **Kilo** | `.config/kilo` or `.kilo` | `KILO_CONFIG_DIR` [get-shit-done/workflows/update.md:66-69]() |

**Detection Logic:**
The system reorders the `RUNTIME_DIRS` array based on `PREFERRED_RUNTIME` to ensure the active runtime is prioritized during the scan [get-shit-done/workflows/update.md:157-176]().

**Sources:** [get-shit-done/workflows/update.md:40-77](), [get-shit-done/workflows/update.md:157-176]()

---

## Update Safety and Clean Installs

To ensure environment stability, GSD performs a **Clean Install** rather than an in-place mutation.

1. **Wipe Phase**: The workflow warns the user and wipes existing GSD core files.
2. **Installer Migration**: Before extraction, the `runInstallerMigrations` function applies necessary structural changes [get-shit-done/bin/lib/installer-migrations.cjs:310-330]().
3. **Fresh Extraction**: The latest files are extracted via `npx`.
4. **Skill Modes**: Users can especificar `--minimal` to install only core skills, reducing system-prompt overhead from ~2,150 tokens to ~700 tokens [get-shit-done/bin/install.js:154-156]().

**Sources:** [get-shit-done/bin/lib/installer-migrations.cjs:310-335](), [get-shit-done/workflows/update.md:255-265]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)

</details>



This document introduces the fundamental architectural concepts and design patterns that underpin the GSD system. It covers the file-based architecture, multi-runtime adaptation strategy, phase-based development workflow, agent orchestration patterns, and core artifact types. These concepts form the foundation for understanding how GSD manages AI-driven development projects across multiple runtimes while maintaining clean context windows and preventing context rot. [README.md:7-10]()

For detailed information about specific topics:
- **[Project Structure](#3.1)** — Document the `.planning/` directory structure, purpose of each file and subdirectory, and artifact organization
- **[Development Lifecycle](#3.2)** — Explain the complete project lifecycle from initialization through milestone completion, including the discuss→plan→execute→verify cycle
- **[Phases and Milestones](#3.3)** — Explain phases, milestones, phase numbering (including decimal phases), and milestone archiving
- **[State Management](#3.4)** — Explain `STATE.md` purpose, structure, frontmatter synchronization, and how state is updated throughout workflows
- **[Agents and Orchestration](#3.5)** — Explain the thin orchestrator pattern, agent specialization, context management, and the five core agents
- **[Context Engineering](#3.6)** — Explain how GSD manages AI context windows, context budgets, file-based context passing, and preventing context rot
- **[Requirements Traceability](#3.7)** — Explain how requirements flow from `REQUIREMENTS.md` through plans to verification, including must-haves and goal-backward methodology

---

## File-Based Architecture

GSD uses a **file-based state management system** where all project state, planning artifacts, and execution results are persisted as structured Markdown files with YAML frontmatter. This architecture eliminates the need for databases, enables version control integration, and allows both AI agents and humans to read and modify project state directly. [docs/ARCHITECTURE.md:85-92]()

The system maintains project state across three storage tiers:

1. **Global Installation** (e.g., `~/.claude/`) — Shared workflows, agent definitions, templates, and reference documentation. [docs/ARCHITECTURE.md:112-115]()
2. **Project Root** (`.planning/`) — All project-specific artifacts, state, and configuration. [docs/ARCHITECTURE.md:61-65]()
3. **Local Experiments** (`.planning/spikes/`, `.planning/sketches/`) — Rapid feasibility and UI prototypes created via `/gsd:spike` and `/gsd:sketch`. [docs/COMMANDS.md:28-28]()

Sources: [docs/ARCHITECTURE.md:61-92](), [docs/COMMANDS.md:28-28]()

---

## Multi-Runtime Adaptation Strategy

GSD implements a **write-once, deploy-everywhere** architecture that supports 15+ AI coding runtimes. The system applies runtime-specific transformations during installation to adapt universal formats to each runtime's conventions, such as converting commands into "Skills" for modern Claude Code, Qwen, and Codex versions. [README.md:7-8](), [README.md:137-137](), [docs/ARCHITECTURE.md:112-120]()

### Supported Runtimes and Namespacing

V1.40 introduced **Namespace Meta-Skills** to reduce the token cost of eager skill-listing. Instead of listing 86+ commands, the system presents 6 namespace routers, which then route to concrete sub-skills. [docs/COMMANDS.md:17-30](), [docs/USER-GUIDE.md:37-50]()

| Runtime | Primary Command Format | Example |
|---------|-----------------------|---------|
| **Claude Code / Windsurf / Trae** | Hyphen form | `/gsd-new-project` [docs/COMMANDS.md:9-9]() |
| **Gemini CLI** | Colon form (Namespaced) | `/gsd:new-project` [docs/COMMANDS.md:10-10]() |
| **Codex** | Dollar sign prefix | `$gsd-new-project` [docs/COMMANDS.md:11-11]() |

Sources: [README.md:7-137](), [docs/ARCHITECTURE.md:112-120](), [docs/COMMANDS.md:9-30](), [docs/USER-GUIDE.md:37-50]()

---

## The `.planning/` Directory

The `.planning/` directory is the central storage location for all GSD project artifacts. This directory structure is created during project initialization via `/gsd:new-project` and evolves throughout the project lifecycle. [docs/COMMANDS.md:36-46]()

### Core Project Artifacts

| Category | Purpose | Primary Files |
|----------|---------|--------------|
| **Foundation** | Project vision, requirements, roadmap, current state | `PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md` [docs/COMMANDS.md:45-45]() |
| **Phase Artifacts** | Discussion context, phase research, execution plans | `{phase}-CONTEXT.md`, `{phase}-RESEARCH.md`, `{phase}-{N}-PLAN.md` [docs/COMMANDS.md:103-158]() |
| **Verification** | Execution results, reviews, and UAT results | `{phase}-{N}-SUMMARY.md`, `VERIFICATION.md`, `REVIEW.md` [docs/COMMANDS.md:167-211]() |
| **Configuration** | Project-specific settings and model profiles | `config.json` [docs/CONFIGURATION.md:9-9]() |

Sources: [docs/COMMANDS.md:36-211](), [docs/ARCHITECTURE.md:61-65](), [docs/CONFIGURATION.md:9-9]()

---

## Phase-Based Development Workflow

GSD enforces a strict **four-stage workflow** for each phase: **Discuss → Plan → Execute → Verify**. This structure ensures that implementation decisions are captured before planning, plans are validated before execution, and work is verified before moving forward. [docs/USER-GUIDE.md:54-56]()

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Discuss: "/gsd:discuss-phase"
    Discuss --> Plan: "CONTEXT.md created"
    Plan --> Execute: "PLAN.md files ready"
    Execute --> Verify: "SUMMARY.md files complete"
    Verify --> PhaseComplete: "All goals verified"
    Verify --> Plan: "Gaps found (Fix plans generated)"
    PhaseComplete --> [*]
```

### Stage Responsibilities

| Stage | Command | Primary Output |
|-------|---------|---------------|
| **Discuss** | `/gsd:discuss-phase` | `{phase}-CONTEXT.md` [docs/COMMANDS.md:103-103]() |
| **Plan** | `/gsd:plan-phase` | `{phase}-RESEARCH.md`, `{phase}-{N}-PLAN.md` [docs/COMMANDS.md:158-158]() |
| **Execute** | `/gsd:execute-phase` | `{phase}-{N}-SUMMARY.md` [docs/USER-GUIDE.md:184-184]() |
| **Verify** | `/gsd:verify-work` | `VERIFICATION.md` [docs/USER-GUIDE.md:179-180]() |

Sources: [docs/USER-GUIDE.md:54-184](), [docs/COMMANDS.md:103-158]()

---

## Thin Orchestrator Pattern

GSD uses a **thin orchestrator architecture** where command workflows (like `get-shit-done/workflows/*.md`) maintain minimal context and spawn specialized subagents with fresh context windows for heavy operations. [docs/ARCHITECTURE.md:76-83](), [get-shit-done/workflows/execute-phase.md:2-7]()

### Agent Specialization

```mermaid
graph TB
    subgraph "Agent Types"
        Researcher["gsd-phase-researcher"]
        Planner["gsd-planner"]
        Checker["gsd-plan-checker"]
        Executor["gsd-executor"]
        Verifier["gsd-verifier"]
    end
    
    subgraph "Core Responsibilities"
        ResearchCap["Domain investigation<br/>Stack & Pitfalls"]
        PlanCap["Task breakdown<br/>Dependency waves"]
        CheckCap["9-dimension validation<br/>Validation criteria"]
        ExecCap["Atomic commits<br/>Task implementation"]
        VerifyCap["Goal-backward checks<br/>Gap analysis"]
    end
    
    Researcher --> ResearchCap
    Planner --> PlanCap
    Checker --> CheckCap
    Executor --> ExecCap
    Verifier --> VerifyCap
```

Sources: [docs/ARCHITECTURE.md:44-59](), [docs/ARCHITECTURE.md:76-83](), [docs/FEATURES.md:9-32](), [get-shit-done/workflows/execute-phase.md:33-49]()

---

## Context Engineering

GSD implements strict **context management patterns** to prevent "context rot" — the quality degradation that occurs as AI agents fill their context windows. [README.md:9-10]()

**Key Strategies:**
- **Fresh Contexts:** Subagents are spawned with clean context windows (up to 200K or 1M tokens) for each plan or phase. [docs/ARCHITECTURE.md:72-75](), [get-shit-done/workflows/execute-phase.md:111-115]()
- **File-Based Passing:** Orchestrators pass context through artifacts in `.planning/` rather than large prompt injections. [docs/ARCHITECTURE.md:26-30]()
- **Namespace Routing:** Reduces cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens. [docs/COMMANDS.md:19-19]()

Sources: [README.md:9-10](), [docs/ARCHITECTURE.md:72-83](), [docs/COMMANDS.md:19-19](), [get-shit-done/workflows/execute-phase.md:111-121]()

---

## GSD SDK and Tools

The system relies on a dual-layer toolset: `gsd-tools.cjs` for legacy CLI operations and the `@gsd-build/sdk` for programmatic access and event-driven orchestration. [docs/ARCHITECTURE.md:55-59](), [docs/FEATURES.md:77-77]()

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        SDK["sdk/src/query/"]
        ToolsCLI["bin/gsd-tools.cjs"]
        Workflow["get-shit-done/workflows/"]
        Config["docs/CONFIGURATION.md"]
    end

    subgraph "Natural Language Space"
        StateMgt["State Management"]
        ProjInit["Project Initialization"]
        Orchestration["Agent Orchestration"]
        RuntimeConfig["System Configuration"]
    end

    SDK --> StateMgt
    ToolsCLI --> ProjInit
    Workflow --> Orchestration
    Config --> RuntimeConfig
```

Sources: [docs/ARCHITECTURE.md:55-66](), [docs/FEATURES.md:77-77](), [get-shit-done/workflows/execute-phase.md:68-71](), [docs/CONFIGURATION.md:11-128]()

---

## Interactive Management

For power users, GSD provides an interactive management layer. This allows for managing multiple phases, monitoring blockers, and tracking metrics through the `STATE.md` and `config.json` artifacts. [docs/CONFIGURATION.md:9-14](), [docs/FEATURES.md:90-90]()

### Manager Dashboard
The dashboard provides a real-time view of phase statuses, blockers, and metrics stored in `STATE.md`. [docs/FEATURES.md:69-69]()

Sources: [docs/CONFIGURATION.md:9-14](), [docs/FEATURES.md:69-90]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/codebase/architecture.md](get-shit-done/templates/codebase/architecture.md)
- [get-shit-done/templates/codebase/concerns.md](get-shit-done/templates/codebase/concerns.md)
- [get-shit-done/templates/codebase/integrations.md](get-shit-done/templates/codebase/integrations.md)
- [get-shit-done/templates/codebase/stack.md](get-shit-done/templates/codebase/stack.md)
- [get-shit-done/templates/codebase/structure.md](get-shit-done/templates/codebase/structure.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



This page documents the `.planning/` directory structure created and maintained by GSD. It explains the purpose of each file type, their lifecycle, and how they organize project state. For information about how state flows through workflows, see [State Management](3.4). For the overall development lifecycle, see [Development Lifecycle](3.2).

## Overview

GSD creates a `.planning/` directory at the project root containing all planning artifacts, state, and history. This directory serves as the single source of truth for project context, enabling agents to coordinate without direct communication.

**Key Characteristics:**

- **Git-tracked by default**: All planning files are version-controlled, creating an audit trail. This is configurable via the `commit_docs` field in `.planning/config.json` [get-shit-done/bin/lib/init.cjs:155]().
- **Structured markdown**: Files use consistent YAML frontmatter and markdown sections, processed by `gsd-tools.cjs` frontmatter commands [get-shit-done/bin/gsd-tools.cjs:98-106]().
- **Three-tier lifecycle**: Files are categorized as living documents, milestone-scoped, or historical records.
- **Project Root Discovery**: GSD uses `findProjectRoot()` to locate the `.planning/` directory. It supports multi-repo structures by walking up from the current directory and checking for sub-repos or `.git` heuristics [get-shit-done/bin/lib/core.cjs:52-68]().

Sources: [get-shit-done/bin/lib/core.cjs:52-68](), [get-shit-done/bin/gsd-tools.cjs:98-106](), [get-shit-done/bin/lib/init.cjs:155]()

## Directory Structure Diagram

**Figure 1: .planning/ Directory Organization with Creation Commands**

```mermaid
graph TB
    root[".planning/"]
    
    root --> living["Living Documents"]
    root --> milestone["Milestone-Scoped"]
    root --> phases["phases/"]
    root --> research["research/"]
    root --> archives["Historical Records"]
    
    living --> PROJECT["PROJECT.md"]
    living --> STATE["STATE.md"]
    living --> config["config.json"]
    
    milestone --> ROADMAP["ROADMAP.md"]
    milestone --> REQUIREMENTS["REQUIREMENTS.md"]
    
    phases --> phase1["01-foundation/"]
    phases --> phase2["02-auth/"]
    phases --> phaseN["NN-name/"]
    
    phase1 --> context1["CONTEXT.md"]
    phase1 --> research1["RESEARCH.md"]
    phase1 --> plan1["01-01-PLAN.md"]
    phase1 --> summary1["01-01-SUMMARY.md"]
    phase1 --> verify1["VERIFICATION.md"]
    phase1 --> uat1["UAT.md"]
    
    research --> researchDir["STACK.md<br/>FEATURES.md<br/>ARCHITECTURE.md<br/>PITFALLS.md"]
    
    archives --> milestones["milestones/"]
    archives --> MILESTONES["MILESTONES.md"]
    
    milestones --> archive1["v1.0-ROADMAP.md"]
    milestones --> archive2["v1.0-REQUIREMENTS.md"]
    milestones --> archive3["v1.0-MILESTONE-AUDIT.md"]
    
    subgraph "Creation Commands"
        newProject["/gsd:new-project"]
        discussPhase["/gsd:discuss-phase"]
        planPhase["/gsd:plan-phase"]
        executePhase["/gsd:execute-phase"]
        verifyWork["/gsd:verify-work"]
        completeMilestone["/gsd:complete-milestone"]
    end
    
    newProject -.creates.-> PROJECT
    newProject -.creates.-> STATE
    newProject -.creates.-> config
    newProject -.creates.-> ROADMAP
    newProject -.creates.-> REQUIREMENTS
    newProject -.creates.-> researchDir
    
    discussPhase -.creates.-> context1
    planPhase -.creates.-> research1
    planPhase -.creates.-> plan1
    executePhase -.creates.-> summary1
    verifyWork -.creates.-> verify1
    verifyWork -.creates.-> uat1
    
    completeMilestone -.creates.-> archive1
    completeMilestone -.creates.-> archive2
    completeMilestone -.creates.-> MILESTONES
```

Sources: [get-shit-done/bin/gsd-tools.cjs:41-62](), [get-shit-done/bin/lib/init.cjs:150-200]()

## Core State Files (Living Documents)

Living documents evolve continuously throughout the project's lifetime. They represent the current project definition and are never archived.

### STATE.md

**Purpose**: Current project position, progress tracking, and session continuity. It acts as the project's short-term memory.

**Location**: `.planning/STATE.md` [get-shit-done/bin/lib/state.cjs:27-29]().

**Core Functions**:
GSD uses `gsd-tools.cjs` to manage state atomically via `readModifyWriteStateMd` to prevent lost updates [get-shit-done/bin/lib/state.cjs:159-171]().
- `state load`: Loads project config and existence status of core files [get-shit-done/bin/gsd-tools.cjs:16]().
- `state patch`: Batch updates `STATE.md` fields using regex to find bold or plain field patterns [get-shit-done/bin/lib/state.cjs:145-177]().
- `state update-progress`: Recalculates the progress bar based on roadmap data [get-shit-done/bin/gsd-tools.cjs:132]().
- `state record-session`: Updates session continuity by recording `stopped_at` and `resume_file` [get-shit-done/bin/gsd-tools.cjs:139-142]().

**Frontmatter Synchronization**:
`STATE.md` includes machine-readable YAML frontmatter that is automatically synchronized. Workflows access this via `state json` [get-shit-done/bin/gsd-tools.cjs:17]().

Sources: [get-shit-done/bin/gsd-tools.cjs:16-23](), [get-shit-done/bin/gsd-tools.cjs:127-142](), [get-shit-done/bin/lib/state.cjs:159-177]()

### config.json

**Purpose**: Workflow preferences and agent configuration.

**Location**: `.planning/config.json`

**Loaded By**: `loadConfig()` function in `core.cjs` [tests/core.test.cjs:42]().

**Default Values**:
Hardcoded defaults returned when `config.json` is missing:
- `model_profile`: `"balanced"` [tests/core.test.cjs:65]()
- `commit_docs`: `true` [tests/core.test.cjs:66]()
- `research`: `true` [tests/core.test.cjs:67]()
- `plan_checker`: `true` [tests/core.test.cjs:68]()
- `parallelization`: `true` [tests/core.test.cjs:70]()

**Model Overrides**:
The config supports `model_overrides` for per-agent model selection (e.g., forcing `gsd-executor` to use a specific model), which takes precedence over profiles [get-shit-done/bin/lib/init.cjs:155-157](), [tests/init.test.cjs:36-51]().

Sources: [get-shit-done/bin/lib/init.cjs:155-157](), [tests/core.test.cjs:42-73](), [tests/init.test.cjs:36-51]()

## Milestone-Scoped Files

Milestone-scoped files define work for a single milestone. They are archived at milestone completion via `milestone complete` [get-shit-done/bin/gsd-tools.cjs:59]().

### ROADMAP.md

**Purpose**: Phase breakdown and progress tracking for the current milestone.

**Key Operations**:
- `roadmap get-phase`: Extracts a specific phase section using regex to match `## Phase X:` headers within the current milestone slice [get-shit-done/bin/lib/roadmap.cjs:130-174]().
- `roadmap analyze`: Full roadmap parse with disk status synchronization, checking if phase directories exist and counting plans/summaries [get-shit-done/bin/lib/roadmap.cjs:182-186]().
- `roadmap update-plan-progress`: Updates the progress table by counting `PLAN` vs `SUMMARY` files on disk [get-shit-done/bin/gsd-tools.cjs:51]().

Sources: [get-shit-done/bin/gsd-tools.cjs:49-52](), [get-shit-done/bin/lib/roadmap.cjs:130-186]()

### REQUIREMENTS.md

**Purpose**: Scoped feature list with traceability IDs (e.g., `REQ-01`).

**Traceability**:
Requirements are marked complete using `requirements mark-complete <ids>` [get-shit-done/bin/gsd-tools.cjs:55]().

Sources: [get-shit-done/bin/gsd-tools.cjs:55]()

## Phase Artifacts

Phase artifacts accumulate in numbered directories. Sequential numbering (e.g., `03-api`) is maintained, including support for decimal phases (e.g., `03.1-hotfix`) [get-shit-done/bin/lib/phase.cjs:148-175]().

### Phase Directory Discovery
The system locates phases using `find-phase <phase>` which resolves the directory path by number using `phaseTokenMatches` [get-shit-done/bin/gsd-tools.cjs:25]().

### PLAN.md and SUMMARY.md
- **PLAN.md**: Created by `template fill plan` [get-shit-done/bin/gsd-tools.cjs:121](). Validated for structure and tasks via `verify plan-structure` [get-shit-done/bin/lib/verify.cjs:111-170](). GSD enforces a canonical naming convention: `{padded_phase}-{NN}-PLAN.md` or `PLAN.md` [get-shit-done/bin/lib/phase.cjs:18]().
- **SUMMARY.md**: Created by `template fill summary` [get-shit-done/bin/gsd-tools.cjs:118](). Verified via `verify-summary` which spot-checks mentioned files and commit hashes [get-shit-done/bin/lib/verify.cjs:15-109]().

### CONTEXT.md, RESEARCH.md, VERIFICATION.md, UAT.md
Templates for these files are generated using scaffolding commands:
- `scaffold context --phase <N>` [get-shit-done/bin/gsd-tools.cjs:92]()
- `scaffold uat --phase <N>` [get-shit-done/bin/gsd-tools.cjs:93]()
- `scaffold verification --phase <N>` [get-shit-done/bin/gsd-tools.cjs:94]()

Sources: [get-shit-done/bin/gsd-tools.cjs:25-28](), [get-shit-done/bin/gsd-tools.cjs:92-126](), [get-shit-done/bin/lib/phase.cjs:18](), [get-shit-done/bin/lib/verify.cjs:15-170]()

## Workflow Initialization (init Commands)

GSD uses "Compound Commands" to gather all necessary context for a workflow in a single JSON payload. This bridges the gap between the file system and the AI agent's context window.

**Figure 2: Data Flow from Files to Workflow Context via init**

```mermaid
graph LR
    subgraph "File System"
        config[".planning/config.json"]
        state[".planning/STATE.md"]
        roadmap[".planning/ROADMAP.md"]
        phaseDir[".planning/phases/NN-name/"]
    end

    subgraph "gsd-tools.cjs (init.cjs)"
        cmdInit["cmdInitExecutePhase()"]
        loadConfig["loadConfig()"]
        findPhase["findPhaseInternal()"]
        resolveModel["resolveModelInternal()"]
    end

    subgraph "AI Agent Context"
        context["Workflow JSON Payload"]
    end

    config --> loadConfig
    state --> cmdInit
    roadmap --> cmdInit
    phaseDir --> findPhase
    
    loadConfig --> cmdInit
    findPhase --> cmdInit
    resolveModel --> cmdInit
    
    cmdInit --> context
```

**Key init payloads**:
- `init execute-phase <phase>`: Returns model selection (`executor_model`, `verifier_model`), branch names, plan inventory, and file paths [get-shit-done/bin/lib/init.cjs:150-200]().
- `init plan-phase <phase>`: Returns researcher/planner/checker models and paths to `CONTEXT.md`, `RESEARCH.md`, and `REQUIREMENTS.md` [tests/init.test.cjs:70-89]().
- `init progress`: Aggregates state, roadmap, project info, and config for progress rendering [tests/init.test.cjs:112-121]().

Sources: [get-shit-done/bin/lib/init.cjs:150-200](), [tests/init.test.cjs:70-121]()

## File Operations Summary

| Operation Category | Command Example | Target Files | Purpose |
|--------------------|-----------------|--------------|---------|
| **State Management** | `state update` | `STATE.md` | Track progress and session continuity |
| **Phase Operations** | `phase add` | `ROADMAP.md`, `phases/` | Append new work phases |
| **Frontmatter CRUD** | `frontmatter set` | Any `.md` | Update machine-readable metadata |
| **Scaffolding** | `scaffold context` | `CONTEXT.md` | Create templates for agents |
| **Verification** | `verify plan-structure`| `PLAN.md` | Ensure plans meet GSD schema |
| **Milestone** | `milestone complete` | `MILESTONES.md` | Archive and transition milestones |

Sources: [get-shit-done/bin/gsd-tools.cjs:15-141]()

---

# Page: Development Lifecycle

# Development Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)

</details>



## Purpose and Scope

This document explains the complete development lifecycle in GSD, from project initialization through iterative phase execution to milestone completion. It details the sequential stages, state transitions, file artifacts created at each stage, and the workflow orchestration that moves work through the system.

GSD follows a structured **discuss → plan → execute → verify** cycle for every phase, ensuring that implementation aligns with user vision and requirements through a "goal-backward" methodology [get-shit-done/workflows/discuss-phase.md:36-44]().

---

## Lifecycle Overview

The GSD development lifecycle is driven by a series of commands that delegate to specialized workflow files. These workflows orchestrate subagents (e.g., `gsd-planner`, `gsd-executor`) to perform technical tasks while the main orchestrator maintains project state [get-shit-done/workflows/execute-phase.md:5-7]().

### Complete Lifecycle State Diagram

```mermaid
stateDiagram-v2
    [*] --> NewProject: "/gsd:new-project"
    
    state NewProject {
        [*] --> Questioning: "Discovery Protocol"
        Questioning --> Research: "gsd-project-researcher"
        Research --> Requirements: "REQUIREMENTS.md"
        Requirements --> Roadmap: "ROADMAP.md"
        Roadmap --> [*]: "STATE.md Initialized"
    }
    
    NewProject --> PhaseLoop: "current_phase: 1"
    
    state PhaseLoop {
        [*] --> DiscussPhase: "/gsd:discuss-phase"
        DiscussPhase --> PlanPhase: "CONTEXT.md written"
        
        state PlanPhase {
            [*] --> PhaseResearch: "gsd-phase-researcher"
            PhaseResearch --> Planning: "gsd-planner"
            Planning --> PlanCheck: "gsd-plan-checker"
            PlanCheck --> Planning: "Revision Loop (max 3)"
            PlanCheck --> [*]: "PLAN.md verified"
        }
        
        PlanPhase --> ExecutePhase: "/gsd:execute-phase"
        
        state ExecutePhase {
            [*] --> WaveGrouping: "Dependency Analysis"
            WaveGrouping --> ParallelExec: "N x gsd-executor"
            ParallelExec --> AutoVerify: "gsd-verifier"
            AutoVerify --> [*]: "SUMMARY.md + VERIFICATION.md"
        }
        
        ExecutePhase --> VerifyWork: "/gsd:verify-work"
        
        state VerifyWork {
            [*] --> HumanUAT: "UAT.md Review"
            HumanUAT --> AllPassed: "Status: passed"
            HumanUAT --> Diagnose: "gsd-debugger"
            Diagnose --> FixPlans: "/gsd:plan-phase --gaps"
            FixPlans --> ParallelExec
        }
        
        VerifyWork --> Transition: "Phase Complete"
    }
    
    PhaseLoop --> PhaseLoop: "next_phase exists"
    PhaseLoop --> CompleteMilestone: "/gsd:complete-milestone"
    
    state CompleteMilestone {
        [*] --> Audit: "gsd-sdk query audit-open"
        Audit --> Archive: "gsd-sdk query milestone.complete"
        Archive --> GitTag: "git tag -a vX.Y"
        GitTag --> [*]
    }
```

**Sources:** [get-shit-done/workflows/execute-phase.md:5-7](), [get-shit-done/workflows/plan-phase.md:2-3](), [get-shit-done/workflows/new-project.md:1-3]()

---

## Stage 1: Project Initialization

Initialization transforms a high-level idea into a structured plan. It uses the `workflows/new-project.md` orchestrator (triggered by `/gsd:new-project`) to gather data and generate the initial planning directory [commands/gsd/new-project.md:22-34]().

### Initialization Data Flow

The flow bridges natural language intent to the core system entities:

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Idea/Vision"]
        QandA["Questioning Session"]
    end

    subgraph "Code Entity Space"
        NP_WF["workflows/new-project.md"]
        SDK_INIT["gsd-sdk query init.new-project"]
        ROADMAPPER["gsd-roadmapper (Agent)"]
    end

    subgraph "Artifact Space"
        REQ_MD[".planning/REQUIREMENTS.md"]
        ROAD_MD[".planning/ROADMAP.md"]
        STATE_MD[".planning/STATE.md"]
        PROJ_MD[".planning/PROJECT.md"]
    end

    UserIntent --> NP_WF
    NP_WF --> QandA
    QandA --> SDK_INIT
    SDK_INIT --"init state"--> STATE_MD
    NP_WF --> ROADMAPPER
    ROADMAPPER --"generates"--> ROAD_MD
    NP_WF --"extracts REQ-IDs"--> REQ_MD
    NP_WF --"defines project"--> PROJ_MD
```

**Sources:** [get-shit-done/workflows/new-project.md:53-68](), [commands/gsd/new-project.md:22-34]()

---

## Stage 2: The Iterative Phase Cycle

Once initialized, the project moves through a cycle of phases. Each phase is a vertical slice of functionality defined in `ROADMAP.md`.

### 1. Discuss Phase (`/gsd:discuss-phase`)
This stage extracts implementation decisions. It identifies "gray areas" and captures decisions in `CONTEXT.md` before planning begins [get-shit-done/workflows/discuss-phase.md:76-93]().
- **Express Path:** Users can provide a PRD via `--prd <file>` to skip discussion and generate `CONTEXT.md` automatically [get-shit-done/workflows/plan-phase.md:107-161]().
- **Output:** `{phase}-CONTEXT.md` containing locked decisions that guide downstream agents [get-shit-done/workflows/discuss-phase.md:36-44]().

### 2. Plan Phase (`/gsd:plan-phase`)
The `gsd-planner` creates atomic `PLAN.md` files. These plans are verified by a `gsd-plan-checker` agent [get-shit-done/workflows/plan-phase.md:1-3]().
- **Initialization:** `gsd-sdk query init.plan-phase` prepares the environment, resolving models and locating existing artifacts [get-shit-done/workflows/plan-phase.md:31-48]().
- **Closed-Phase Gate:** The workflow prevents replanning a phase already marked as `Complete` unless the `--force` flag is used [get-shit-done/workflows/plan-phase.md:56-97]().

### 3. Execute Phase (`/gsd:execute-phase`)
Execution involves running the plans using wave-based parallelization [get-shit-done/workflows/execute-phase.md:1-7]().
- **Wave Grouping:** The orchestrator analyzes dependencies to group plans into waves [get-shit-done/workflows/execute-phase.md:6-7]().
- **Routing:** Small plans (tasks <= `inline_plan_threshold`) execute inline; larger plans spawn `gsd-executor` subagents [get-shit-done/workflows/execute-plan.md:80-91]().
- **Submodule Safety:** If a plan touches a git submodule, worktree isolation is disabled to prevent commit corruption [get-shit-done/workflows/execute-phase.md:95-109]().

### 4. Verify Work (`/gsd:verify-work`)
Verification is performed using a goal-backward methodology. Anything broken gets a diagnosed fix plan ready for re-execution via the `--gaps` flag in planning [commands/gsd/plan-phase.md:47-48]().

---

## Stage 3: Phase Transition

When a phase's plans are all executed, the system moves to the next phase.

### Transition Logic
1. **Verify Completion:** Checks that every `PLAN.md` has a corresponding `SUMMARY.md` [get-shit-done/workflows/execute-plan.md:129-137]().
2. **Atomic Close-out:** The system ensures a strict order: production commits → SUMMARY commit → STATE/ROADMAP update [get-shit-done/workflows/execute-plan.md:12-20]().
3. **State Update:** Marks the phase as complete in `ROADMAP.md` based on the verification status [get-shit-done/workflows/plan-phase.md:56-58]().

**Sources:** [get-shit-done/workflows/execute-plan.md:12-20](), [get-shit-done/workflows/execute-plan.md:129-137]()

---

## Stage 4: Milestone Completion

Marking a version as complete triggers a milestone archive process.

### Milestone Workflow
- **Open Artifact Audit:** Runs `gsd-sdk query audit-open` to detect unaddressed tasks [get-shit-done/workflows/execute-phase.md:74-76]().
- **Archival:** Milestone completion involves archiving the roadmap and preparing for the next milestone cycle.

---

## State Management and Resumption

GSD is designed to be resilient to session interruptions and context rot.

### Progress and Resumption
- **Situational Awareness:** `/gsd:progress` provides a report on the current project state and available phases [commands/gsd/discuss-phase.md:123-125]().
- **Quick Mode:** Small ad-hoc tasks are executed with atomic commits and tracked in `.planning/quick/` [get-shit-done/workflows/quick.md:1-3]().
- **Agent Tracking:** The system maintains `agent-history.json` and `current-agent-id.txt` to detect and resume interrupted subagent tasks [get-shit-done/workflows/execute-plan.md:103-117]().

**Sources:** [get-shit-done/workflows/quick.md:1-3](), [get-shit-done/workflows/execute-plan.md:103-117](), [commands/gsd/discuss-phase.md:123-125]()

---

# Page: Phases and Milestones

# Phases and Milestones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3409-phase-remove-force-position.md](.changeset/3409-phase-remove-force-position.md)
- [.changeset/3488-decimal-phase-depends-on.md](.changeset/3488-decimal-phase-depends-on.md)
- [.changeset/3517-phase-complete-state-staleness.md](.changeset/3517-phase-complete-state-staleness.md)
- [.changeset/fix-3088-milestone-state-fallback-sections.md](.changeset/fix-3088-milestone-state-fallback-sections.md)
- [.changeset/nimble-deer-chatter.md](.changeset/nimble-deer-chatter.md)
- [.changeset/noble-otters-hop.md](.changeset/noble-otters-hop.md)
- [.changeset/silly-jaguars-sing.md](.changeset/silly-jaguars-sing.md)
- [.changeset/tidy-herons-dance.md](.changeset/tidy-herons-dance.md)
- [get-shit-done/bin/lib/milestone.cjs](get-shit-done/bin/lib/milestone.cjs)
- [get-shit-done/bin/lib/phase-command-router.cjs](get-shit-done/bin/lib/phase-command-router.cjs)
- [get-shit-done/bin/lib/phases-command-router.cjs](get-shit-done/bin/lib/phases-command-router.cjs)
- [get-shit-done/references/decimal-phase-calculation.md](get-shit-done/references/decimal-phase-calculation.md)
- [get-shit-done/references/git-planning-commit.md](get-shit-done/references/git-planning-commit.md)
- [get-shit-done/references/phase-argument-parsing.md](get-shit-done/references/phase-argument-parsing.md)
- [get-shit-done/workflows/audit-milestone.md](get-shit-done/workflows/audit-milestone.md)
- [get-shit-done/workflows/plan-milestone-gaps.md](get-shit-done/workflows/plan-milestone-gaps.md)
- [get-shit-done/workflows/validate-phase.md](get-shit-done/workflows/validate-phase.md)
- [sdk/src/query/phase-lifecycle.test.ts](sdk/src/query/phase-lifecycle.test.ts)
- [sdk/src/query/phase-lifecycle.ts](sdk/src/query/phase-lifecycle.ts)
- [sdk/src/query/phase.test.ts](sdk/src/query/phase.test.ts)
- [sdk/src/query/phase.ts](sdk/src/query/phase.ts)
- [tests/bug-2676-parallel-milestone-phase-complete.test.cjs](tests/bug-2676-parallel-milestone-phase-complete.test.cjs)
- [tests/bug-2684-milestone-complete-version.test.cjs](tests/bug-2684-milestone-complete-version.test.cjs)
- [tests/bug-3430-planner-phase-contract.test.cjs](tests/bug-3430-planner-phase-contract.test.cjs)
- [tests/bug-3517-phase-complete-state-md-staleness.test.cjs](tests/bug-3517-phase-complete-state-md-staleness.test.cjs)
- [tests/feat-3251-command-aliases-manifest-coverage.test.cjs](tests/feat-3251-command-aliases-manifest-coverage.test.cjs)
- [tests/milestone.test.cjs](tests/milestone.test.cjs)
- [tests/pick-flag.test.cjs](tests/pick-flag.test.cjs)

</details>



## Purpose and Scope

This document defines the core organizational units in GSD: **phases** and **milestones**. Phases are logical work units that group related functionality, while milestones are shipped versions that group multiple phases. This page covers phase numbering conventions (including decimal phase insertions), the relationship between phases and milestones, implementation details in the GSD SDK and `gsd-tools.cjs`, and milestone archiving workflows.

For the broader development workflow that uses these structures, see [Development Lifecycle](). For how phases are tracked in `STATE.md`, see [3.4 State Management]().

---

## Phases: Definition and Purpose

A **phase** is a coherent unit of work that delivers a specific goal. Phases group 1-N plans, where each plan contains executable tasks that advance toward the phase goal.

**Key characteristics:**
- Each phase has a **goal** (what it delivers) and **success criteria** (observable truths) defined in `ROADMAP.md` [sdk/src/query/phase-lifecycle-policy.ts:50-53]().
- Phases map to **requirements** via `phase_req_ids` extracted from the roadmap section [get-shit-done/bin/lib/init.cjs:136-140]().
- Phases execute sequentially, with dependencies tracked in `ROADMAP.md` [sdk/src/query/phase-lifecycle.test.ts:24-25]().
- Phases group **plans** which must follow the canonical naming convention `{padded_phase}-{NN}-PLAN.md` or `PLAN.md` [sdk/src/query/phase.ts:69-69]().

Sources: [sdk/src/query/phase.ts:69-97](), [sdk/src/query/phase-lifecycle-policy.ts:50-59](), [get-shit-done/bin/lib/init.cjs:136-140]()

---

## Milestone Definition and Versioning

A **milestone** is a shippable version that groups multiple phases. Milestones represent release boundaries where the project reaches a coherent state.

**Versioning conventions:**
- **v1.0**: Initial MVP.
- **v1.1, v1.2**: Minor updates, new features, fixes.
- **v2.0**: Major rewrites or breaking changes.

Milestone information is extracted from `ROADMAP.md` or `STATE.md` using `getMilestoneInfo` [get-shit-done/bin/lib/init.cjs:104](). When a milestone is completed, the system handles the transition by archiving the current roadmap section and resetting project state [get-shit-done/bin/lib/milestone.cjs:158-162]().

Sources: [get-shit-done/bin/lib/init.cjs:104-106](), [get-shit-done/bin/lib/milestone.cjs:90-103](), [get-shit-done/bin/lib/core.cjs:1180-1195]()

---

## Phase Numbering System

GSD uses a **two-tier numbering system** to accommodate both planned work and urgent insertions.

### Diagram: Phase Numbering and Code Entities

This diagram associates the conceptual numbering system with the functions in the SDK and CLI that manage them.

```mermaid
graph TD
    subgraph "Logic: sdk/src/query/helpers.ts"
        CMP["comparePhaseNum()"]
        NORM["normalizePhaseName()"]
    end

    subgraph "Logic: sdk/src/query/phase-lifecycle-policy.ts"
        NEXT["computeNextDecimalPhase()"]
        SLUG["generatePhaseSlug()"]
    end

    subgraph "Planned Phases (Integer)"
        P1["Phase 1<br/>(Directory: 01-...)"]
        P2["Phase 2<br/>(Directory: 02-...)"]
    end
    
    subgraph "Inserted Phases (Decimal)"
        P2_1["Phase 2.1<br/>(INSERTED)"]
    end
    
    P1 --> P2
    P2 --> P2_1
    
    CMP --> P1
    CMP --> P2_1
    NEXT -- "Calculates next available" --> P2_1
    NORM -- "Standardizes '2' to '02'" --> P2
    SLUG -- "Converts name to folder suffix" --> P2
    
    Note["Execution order: 1 -> 2 -> 2.1"]
```

Sources: [sdk/src/query/helpers.ts:26-30](), [sdk/src/query/phase-lifecycle-policy.ts:50-59]()

### Decimal Phases (Urgent Insertions)

Decimal phases (e.g., `2.1`, `2.2`) handle urgent work inserted between existing phases without renumbering the roadmap.

**Implementation Details:**
- **Calculation**: `computeNextDecimalPhase` scans the `phases/` directory and `ROADMAP.md` for existing decimal suffixes and returns the next increment [sdk/src/query/phase-lifecycle-policy.ts:51-53]().
- **Sorting**: `comparePhaseNum` handles complex hybrids like integers, decimals, and letter suffixes to maintain correct execution order [sdk/src/query/helpers.ts:27-27]().
- **Roadmap Insertion**: The `phase insert` command adds these phases to the roadmap, ensuring they appear after the base phase but before the next integer phase using `replaceInCurrentMilestone` [sdk/src/query/phase-lifecycle.ts:67-70]().

Sources: [sdk/src/query/phase-lifecycle-policy.ts:50-59](), [sdk/src/query/helpers.ts:26-30](), [sdk/src/query/phase-lifecycle.ts:67-70]()

---

## Hierarchy: Milestone → Phase → Plan → Task

### Diagram: Data Flow and Hierarchy

This diagram maps the structural hierarchy to the specific file patterns and the SDK query logic.

```mermaid
graph TD
    M["Milestone (v1.0)<br/>MILESTONES.md"]
    P["Phase (02-api)<br/>.planning/phases/02-api/"]
    PL["Plan (02-01-PLAN.md)<br/>task tags"]
    S["Summary (02-01-SUMMARY.md)<br/>frontmatter data"]

    M -- "Groups via ROADMAP" --> P
    P -- "Contains" --> PL
    PL -- "Generates" --> S
    
    subgraph "SDK Query Space: sdk/src/query/"
        I_PH["findPhase()<br/>Resolves phase_dir & stats"]
        I_PPI["phasePlanIndex()<br/>Groups plans into waves"]
        I_RM["extractCurrentMilestone()<br/>Extracts active roadmap section"]
    end

    I_PH --> P
    I_PPI --> PL
    I_RM --> M
```

Sources: [sdk/src/query/phase.ts:37-58](), [sdk/src/query/roadmap.ts:35-35](), [sdk/src/query/phase-lifecycle.ts:153-153]()

**Relationship summary:**

| Level | Cardinality | Defines | Implementation/Initialization |
|-------|-------------|---------|-----------------------------|
| **Milestone** | Groups 1-N phases | Shippable version | `getMilestoneInfo` [get-shit-done/bin/lib/init.cjs:104]() |
| **Phase** | Groups 1-N plans | Coherent functionality | `findPhase` [sdk/src/query/phase.ts:122]() |
| **Plan** | Groups 1-N tasks | Executable work unit | `phasePlanIndex` [sdk/src/query/phase.ts:215]() |
| **Task** | Atomic action | Single step | `<task>` XML elements [get-shit-done/workflows/validate-phase.md:33-35]() |

---

## Phase File Structure

### Phase Directory Contents

Each phase directory (`.planning/phases/XX-name/`) contains:

| File Pattern | Purpose | Implementation Note |
|--------------|---------|---------------------|
| `{phase}-CONTEXT.md` | Context & decisions | Found via `getPhaseFileStats` [sdk/src/query/phase.ts:118]() |
| `{phase}-RESEARCH.md` | Domain research | Found via `getPhaseFileStats` [sdk/src/query/phase.ts:117]() |
| `{phase}-{plan}-PLAN.md` | Executable tasks | Canonical filter `isCanonicalPlanFile` [sdk/src/query/phase.ts:69]() |
| `{phase}-{plan}-SUMMARY.md`| Execution results | Filtered by extension `-SUMMARY.md` [sdk/src/query/phase.ts:116]() |
| `{phase}-VERIFICATION.md`| Verification results | Checked for milestone audit [get-shit-done/workflows/audit-milestone.md:45-52]() |

**Non-Canonical Warning**: The SDK includes a diagnostic check for "plan-shaped" files that do not match the canonical naming convention, preventing silent execution failures [sdk/src/query/phase.ts:86-97]().

Sources: [sdk/src/query/phase.ts:104-123](), [get-shit-done/workflows/audit-milestone.md:45-52]()

---

## Milestone Archiving

When a milestone is completed via `/gsd:complete-milestone`, the following archival operations occur in `milestone.cjs`:

1.  **Accomplishment Gathering**: The system extracts `one-liner` fields from all phase `SUMMARY.md` files belonging to the milestone [get-shit-done/bin/lib/milestone.cjs:136-144]().
2.  **MILESTONES.md**: A new entry is prepended to `MILESTONES.md` in reverse-chronological order [get-shit-done/bin/lib/milestone.cjs:179-188]().
3.  **Phase Archiving**: If the `--archive-phases` flag is used, phase directories are moved to `.planning/milestones/{version}-phases/` [get-shit-done/bin/lib/milestone.cjs:195-202]().
4.  **Roadmap/Requirements Archiving**: Current planning documents are copied to the archive with a "SHIPPED" status header [get-shit-done/bin/lib/milestone.cjs:158-171]().
5.  **State Reset**: `STATE.md` is updated to reflect the new milestone version and reset progress counters [get-shit-done/bin/lib/milestone.cjs:205-212]().

Sources: [get-shit-done/bin/lib/milestone.cjs:92-215](), [tests/milestone.test.cjs:26-74](), [tests/bug-3517-phase-complete-state-md-staleness.test.cjs:210-215]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3493-extract-milestone-generic-heading.md](.changeset/3493-extract-milestone-generic-heading.md)
- [.changeset/3600-milestone-phase-filter-project-code.md](.changeset/3600-milestone-phase-filter-project-code.md)
- [.changeset/sharp-badgers-squeak.md](.changeset/sharp-badgers-squeak.md)
- [.changeset/steady-bears-purr.md](.changeset/steady-bears-purr.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/check-decision-coverage.test.ts](sdk/src/query/check-decision-coverage.test.ts)
- [sdk/src/query/check-decision-coverage.ts](sdk/src/query/check-decision-coverage.ts)
- [sdk/src/query/config-gates.ts](sdk/src/query/config-gates.ts)
- [sdk/src/query/index.ts](sdk/src/query/index.ts)
- [sdk/src/query/roadmap.test.ts](sdk/src/query/roadmap.test.ts)
- [sdk/src/query/roadmap.ts](sdk/src/query/roadmap.ts)
- [sdk/src/query/state-mutation.test.ts](sdk/src/query/state-mutation.test.ts)
- [sdk/src/query/state-mutation.ts](sdk/src/query/state-mutation.ts)
- [sdk/src/query/state.test.ts](sdk/src/query/state.test.ts)
- [sdk/src/query/state.ts](sdk/src/query/state.ts)
- [sdk/src/query/verify.ts](sdk/src/query/verify.ts)
- [sdk/src/query/workstream.test.ts](sdk/src/query/workstream.test.ts)
- [sdk/src/query/workstream.ts](sdk/src/query/workstream.ts)
- [tests/bug-3275-fmstr-non-string-scalars.test.cjs](tests/bug-3275-fmstr-non-string-scalars.test.cjs)
- [tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs](tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/roadmap-phase-fallback.test.cjs](tests/roadmap-phase-fallback.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



**Purpose:** This page documents the state management system in GSD, focusing on `STATE.md` as the canonical source of current project position, progress tracking, decisions logging, and session continuity. It explains how state flows through workflows and how it is updated via deterministic CLI tools.

For information about the broader `.planning/` directory structure, see [Project Structure](3.1). For details on phase and milestone lifecycle management, see [Phases and Milestones](3.3).

---

## Overview: The Three-Tier State Architecture

GSD implements a three-tier file strategy to manage project state efficiently:

| Tier | Files | Lifecycle | Purpose |
|------|-------|-----------|---------|
| **Living Documents** | `STATE.md`, `PROJECT.md`, `config.json` | Continuous evolution, never archived | Current state and project definition |
| **Milestone-Scoped** | `ROADMAP.md`, `REQUIREMENTS.md` | Reset per milestone (archived then deleted) | Work definition for one milestone |
| **Phase Artifacts** | `PLAN.md`, `SUMMARY.md`, `VERIFICATION.md` | Immutable, accumulate in phase directories | Execution audit trail |

**Key principle:** `STATE.md` represents the *current position* in the project. While other artifacts like `PLAN.md` are static once completed, `STATE.md` is updated at every workflow boundary to ensure the AI always knows "where it is."

**Sources:** [get-shit-done/bin/lib/state.cjs:1-13](), [get-shit-done/bin/lib/state.cjs:44-87]()

---

## STATE.md Structure

`STATE.md` is the canonical source of truth for current project position. It contains primary sections that together provide a complete snapshot of project status:

```markdown
---
gsd_state_version: 1.0
status: executing
milestone: v1.0
active_phase: "3.4"
next_action: "execute-phase"
progress:
  completed_phases: 5
  total_phases: 10
  percent: 50
---
# Project State: [Project Name]

## Current Position
**Phase:** [X] — [Phase Name]
**Plan:** [X-Y]
**Status:** [Ready to plan/Executing/Complete]

## Progress
[████████░░] 80% (8/10 plans complete)

## Accumulated Context
### Recent Decisions
- [Phase X] [Decision] — [Rationale]

### Blockers/Concerns
- ⚠️ [Phase X] [Blocker description]

## Session
**Last Date:** [timestamp]
**Stopped At:** [Description of where work stopped]
**Resume File:** [Path to PLAN.md or checkpoint]
```

### Field-Level Access via gsd-tools

The `gsd-tools.cjs` utility provides structured access to `STATE.md` fields through regex-based extraction and mutation.

**Command Reference:**

| Command | Implementation | Returns | Use Case |
|---------|----------------|---------|----------|
| `state load` | `cmdStateLoad()` [get-shit-done/bin/lib/state.cjs:44-87]() | Config + raw state + existence flags | Workflow initialization |
| `state get [section]` | `cmdStateGet()` [get-shit-done/bin/lib/state.cjs:83-126]() | Full content or specific field | Extracting individual fields |
| `state-snapshot` | `cmdStateSnapshot()` [get-shit-done/bin/lib/state.cjs:536-633]() | Parsed state with structured data | Session resume, status display |
| `state patch` | `cmdStatePatch()` [get-shit-done/bin/lib/state.cjs:145-177]() | Update result | Bulk update of multiple fields |

**Example: `cmdStateSnapshot()` usage:**
This command parses the Markdown body into a structured JSON object. It extracts tables (Decisions), lists (Blockers), and key-value pairs (Session) [get-shit-done/bin/lib/state.cjs:536-633]().

**Sources:** [get-shit-done/bin/lib/state.cjs:44-130](), [get-shit-done/bin/lib/state.cjs:536-633](), [tests/state.test.cjs:34-154]()

---

## State Update Mechanisms

State updates are delegated to deterministic `gsd-tools.cjs` commands to ensure consistency and reduce token usage. All state commands are implemented in `lib/state.cjs`.

### Diagram: State Update Flow (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Workflow Layer"
        execute["gsd:execute-phase"]
        transition["gsd:next"]
    end
    
    subgraph "gsd-tools.cjs CLI Router"
        router["main() switch"]
    end
    
    subgraph "lib/state.cjs Functions"
        advance["cmdStateAdvancePlan()"]
        progress["cmdStateUpdateProgress()"]
        decision["cmdStateAddDecision()"]
        blocker["cmdStateAddBlocker()"]
        patch["cmdStatePatch()"]
    end
    
    subgraph "Helper Functions"
        extract["stateExtractField()"]
        readMW["readModifyWriteStateMd()"]
    end
    
    subgraph "File System"
        STATE[".planning/STATE.md"]
    end
    
    execute -->|"node gsd-tools.cjs state patch"| router
    transition -->|"node gsd-tools.cjs state advance-plan"| router
    
    router --> advance
    router --> progress
    router --> decision
    router --> blocker
    router --> patch
    
    advance --> readMW
    progress --> readMW
    decision --> readMW
    blocker --> readMW
    patch --> readMW
    
    readMW -->|"fs.writeFileSync"| STATE
```

**Sources:** [get-shit-done/bin/lib/state.cjs:203-242](), [get-shit-done/bin/lib/state.cjs:145-177](), [get-shit-done/bin/lib/state.cjs:316-534]()

### Core Helper: `readModifyWriteStateMd` and Frontmatter Sync

GSD maintains dual-representation in `STATE.md`: a human-readable Markdown body and a machine-readable YAML frontmatter.

- **`readModifyWriteStateMd(statePath, transform, cwd)`**: This function is called by mutation commands to prevent lost updates [get-shit-done/bin/lib/state.cjs:244-271](). It reads the file, applies changes, and synchronizes frontmatter.
- **`extractFrontmatter(content)`**: Parses YAML blocks, handling nested objects and arrays [get-shit-done/bin/lib/frontmatter.cjs:11-88]().
- **`reconstructFrontmatter(obj)`**: Serializes JSON back to YAML format [get-shit-done/bin/lib/frontmatter.cjs:90-152]().

**Sources:** [get-shit-done/bin/lib/state.cjs:244-271](), [get-shit-done/bin/lib/frontmatter.cjs:11-152]()

---

## Progress Tracking

### Progress Calculation

Progress is calculated based on completed plans across all phases. The `cmdStateUpdateProgress()` function performs deterministic disk-based counting [get-shit-done/bin/lib/state.cjs:354-396]().

**Logic:**
1. Scan `.planning/phases/` for all directories [get-shit-done/bin/lib/state.cjs:368-370]().
2. Count `*-PLAN.md` files (Total Work) using canonical filters [get-shit-done/bin/lib/state.cjs:375-376]().
3. Count `*-SUMMARY.md` files (Completed Work) [get-shit-done/bin/lib/state.cjs:377-378]().
4. Calculate percentage: `(summaries / plans) * 100` [get-shit-done/bin/lib/state.cjs:383-385]().
5. Generate a visual Unicode bar: `[████░░░░░░]` [get-shit-done/bin/lib/state.cjs:386-388]().

**Sources:** [get-shit-done/bin/lib/state.cjs:354-396](), [get-shit-done/bin/lib/phase.cjs:14-30]()

---

## Decisions and Blockers

### Decisions Log
STATE.md maintains a **Decisions** section. The `cmdStateAddDecision` function appends new entries to a Markdown table or list [get-shit-done/bin/lib/state.cjs:398-434]().

**Shell Safety:**
To prevent shell injection or corruption of special characters (like `$`), GSD supports reading decision text from temporary files via `readTextArgOrFile` [get-shit-done/bin/lib/state.cjs:128-143]().

### Blockers and Concerns
Blockers are tracked with phase context.
- **`cmdStateAddBlocker`**: Appends a new ⚠️ item to the blockers list [get-shit-done/bin/lib/state.cjs:436-467]().
- **`cmdStateResolveBlocker`**: Removes a blocker by performing a text-match on the line [get-shit-done/bin/lib/state.cjs:469-499]().

**Sources:** [get-shit-done/bin/lib/state.cjs:398-499](), [tests/state.test.cjs:91-113]()

---

## Session Continuity

Session Continuity enables resuming work exactly where it stopped. This is managed by `cmdStateRecordSession` [get-shit-done/bin/lib/state.cjs:501-534]().

### Session State Fields

| Field | Purpose |
|-------|---------|
| `Last Date` | ISO 8601 timestamp of last activity [get-shit-done/bin/lib/state.cjs:524](). |
| `Stopped At` | Human-readable description (e.g., "Phase 3, Plan 2, Task 1") [get-shit-done/bin/lib/state.cjs:525](). |
| `Resume File` | Path to the plan or checkpoint where work can resume [get-shit-done/bin/lib/state.cjs:526](). |

### Automatic Recording on Context Exhaustion
The system tracks session state to allow workflows to pause and resume. When a workflow is interrupted or requires a context refresh, it records the `stopped_at` location and `resume_file` to `STATE.md` to ensure the next session can pick up immediately [get-shit-done/bin/lib/state.cjs:501-534]().

**Sources:** [get-shit-done/bin/lib/state.cjs:501-534](), [tests/state.test.cjs:115-137]()

---

## State Initialization Contexts

Workflows utilize `init` commands to aggregate state and configuration data before starting major phases.

### Diagram: State Initialization (Code Entity Mapping)

```mermaid
graph LR
    subgraph "Workflow Start"
        exec["execute-phase workflow"]
        plan["plan-phase workflow"]
    end
    
    subgraph "gsd-tools.cjs init"
        init_exec["cmdInitExecutePhase()"]
        init_plan["cmdInitPlanPhase()"]
    end
    
    subgraph "Data Aggregation"
        lib_state["lib/state.cjs"]
        lib_phase["lib/phase.cjs"]
        lib_roadmap["lib/roadmap.cjs"]
    end
    
    exec --> init_exec
    plan --> init_plan
    
    init_exec --> lib_state
    init_exec --> lib_phase
    init_plan --> lib_state
    init_plan --> lib_roadmap
```

**Sources:** [get-shit-done/bin/lib/state.cjs:44-87](), [get-shit-done/bin/lib/init.cjs:150-188]()

---

# Page: Agents and Orchestration

# Agents and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



**Purpose:** This document explains GSD's agent-based execution architecture, including the thin orchestrator pattern, specialized agent roles, context management strategies, and inter-agent communication. For the broader development lifecycle that these agents implement, see [Development Lifecycle](3.2). For state tracking across agent operations, see [State Management](3.4).

---

## Overview

GSD implements a **thin orchestrator pattern** where lightweight coordinators spawn specialized subagents with fresh context windows. Orchestrators maintain 10-15% context usage by passing file paths and metadata rather than content, while subagents receive full context budgets for deep work [get-shit-done/workflows/execute-phase.md:1-7]().

The system defines five core agent types, each with specific responsibilities, tool access, and spawning patterns. Agents communicate through structured file artifacts (`PLAN.md`, `SUMMARY.md`, `VERIFICATION.md`) and return formatted results to orchestrators for routing decisions [agents/gsd-planner.md:17-23](), [agents/gsd-executor.md:14-19]().

**Key architectural principles:**

| Principle | Implementation |
|-----------|----------------|
| **Orchestrator stays lean** | Load metadata only via `gsd-sdk query init`. Delegate execution to subagents [get-shit-done/workflows/execute-phase.md:66-75](). |
| **Fresh context per task** | Each subagent spawned with a new window to preserve peak quality (0-30% usage) [agents/gsd-planner.md:140-149](). |
| **Specialization by tools** | Agents receive minimal tool set. Executors get `Edit`, researchers get `WebSearch` [agents/gsd-executor.md:4-4](), [agents/gsd-phase-researcher.md:4-4](). |
| **Goal-backward verification** | Verifiers check outcomes, not task completion. Plans checked before execution, code checked after [agents/gsd-verifier.md:57-69](), [agents/gsd-plan-checker.md:81-101](). |
| **Adaptive Context Enrichment** | Prompt richness scales based on `CONTEXT_WINDOW` size (e.g., 1M-class models receive prior wave summaries) [get-shit-done/workflows/execute-phase.md:103-113](). |

Sources: [get-shit-done/workflows/execute-phase.md:1-113](), [agents/gsd-planner.md:17-149](), [agents/gsd-executor.md:4-19](), [agents/gsd-verifier.md:57-69](), [agents/gsd-plan-checker.md:81-101]()

---

## Thin Orchestrator Pattern

### Architecture

```mermaid
graph TB
    subgraph "Orchestrator Context (gsd-sdk)"
        OrcInit["gsd-sdk query init.*<br/>(Metadata only)"]
        OrcRoute["Workflow Routing<br/>(execute-phase.md)"]
        OrcWave["Wave Management<br/>(Dependency Analysis)"]
    end
    
    subgraph "SpawnLayer (Task Tool)"
        SpawnRes["subagent_type='gsd-phase-researcher'"]
        SpawnPlan["subagent_type='gsd-planner'"]
        SpawnCheck["subagent_type='gsd-plan-checker'"]
        SpawnExec["subagent_type='gsd-executor'"]
        SpawnVerify["subagent_type='gsd-verifier'"]
    end
    
    subgraph "Agents (Fresh Context Each)"
        ResAgent["gsd-phase-researcher<br/>Writes: RESEARCH.md"]
        PlanAgent["gsd-planner<br/>Writes: PLAN.md files"]
        CheckAgent["gsd-plan-checker<br/>Returns: ISSUES or PASSED"]
        ExecAgent["gsd-executor<br/>Writes: SUMMARY.md"]
        VerifyAgent["gsd-verifier<br/>Writes: VERIFICATION.md"]
    end
    
    OrcInit --> SpawnRes
    OrcInit --> SpawnPlan
    OrcInit --> SpawnCheck
    OrcInit --> SpawnExec
    OrcInit --> SpawnVerify
    
    SpawnRes -.-> ResAgent
    SpawnPlan -.-> PlanAgent
    SpawnCheck -.-> CheckAgent
    SpawnExec -.-> ExecAgent
    SpawnVerify -.-> VerifyAgent
    
    ResAgent -.->|"RESEARCH COMPLETE"| OrcRoute
    PlanAgent -.->|"PLANNING COMPLETE"| OrcRoute
    CheckAgent -.->|"PASSED"| OrcRoute
    ExecAgent -.->|"EXECUTION COMPLETE"| OrcRoute
    VerifyAgent -.->|"status: passed"| OrcRoute
    
    OrcRoute --> OrcWave
```

**Thin Orchestrator Pattern**

### Context Budget Allocation

The orchestrator minimizes its context usage through several strategies:

**1. Metadata-only initialization:**
Orchestrators load execution context via the SDK. For example, `gsd-sdk query init.execute-phase` returns JSON containing `executor_model`, `plans`, and `incomplete_plans` without reading every individual file into the orchestrator's prompt [get-shit-done/workflows/execute-phase.md:66-75]().

**2. Adaptive Prompt Enrichment:**
When `CONTEXT_WINDOW >= 500000`, subagent prompts include richer history (e.g., prior wave summaries and `CONTEXT.md`). When `< 200000`, prompts are thinned by moving verbose examples to external reference files like `executor-examples.md` [get-shit-done/workflows/execute-phase.md:103-118]().

**3. Sequential Fallback:**
In runtimes where the `Agent` tool is unavailable (e.g., Copilot), the orchestrator falls back to sequential inline execution to maintain reliability without parallel signaling [get-shit-done/workflows/execute-phase.md:9-18]().

Sources: [get-shit-done/workflows/execute-phase.md:9-118](), [agents/gsd-executor.md:68-73]()

---

## Core Agents

### Agent Data Flow

```mermaid
graph LR
    subgraph "Input Artifacts"
        Context["CONTEXT.md<br/>(User decisions)"]
        Roadmap["ROADMAP.md<br/>(Phase goals)"]
        State["STATE.md<br/>(Project state)"]
    end
    
    subgraph "Research Phase"
        Researcher["gsd-phase-researcher"]
        ResOut["RESEARCH.md"]
        Researcher --> ResOut
    end
    
    subgraph "Planning Phase"
        Planner["gsd-planner"]
        PlanOut["PLAN.md files"]
        Planner --> PlanOut
        
        Checker["gsd-plan-checker"]
        CheckOut["Issues/Passed"]
        Checker --> CheckOut
    end
    
    subgraph "Execution Phase"
        Executor["gsd-executor"]
        ExecOut["SUMMARY.md"]
        Executor --> ExecOut
    end
    
    subgraph "Verification Phase"
        Verifier["gsd-verifier"]
        VerifyOut["VERIFICATION.md"]
        Verifier --> VerifyOut
    end
    
    Context --> Researcher
    Roadmap --> Researcher
    
    ResOut --> Planner
    Context --> Planner
    
    PlanOut --> Checker
    Roadmap --> Checker
    
    PlanOut --> Executor
    State --> Executor
    
    ExecOut --> Verifier
    Roadmap --> Verifier
```

**Agent Data Flow**

### gsd-phase-researcher
**Spawned by:** `/gsd:plan-phase` (integrated) or `/gsd:plan-phase --research-phase <N>` (standalone) [agents/gsd-phase-researcher.md:17](), [commands/gsd/plan-phase.md:21-26]().
**Responsibilities:** Answers "What do I need to know to PLAN this phase well?". It identifies standard stacks, patterns, and pitfalls, tagging claims with provenance: `[VERIFIED]`, `[CITED]`, or `[ASSUMED]` [agents/gsd-phase-researcher.md:15-34]().
**Tools:** Uses `WebSearch`, `WebFetch`, and MCP tools like `mcp__context7__*` for documentation lookups. If MCP is unavailable, it uses a `ctx7` CLI fallback via Bash [agents/gsd-phase-researcher.md:36-56]().
**Output:** Produces `RESEARCH.md` with sections like `## User Constraints` (copied verbatim from `CONTEXT.md`) and `## Standard Stack` [agents/gsd-phase-researcher.md:84-98]().

### gsd-planner
**Spawned by:** `/gsd:plan-phase` orchestrator [agents/gsd-planner.md:17-21]().
**Responsibilities:** Decomposes phases into parallel-optimized plans (2-3 tasks each), builds dependency graphs, and derives `must_haves` using goal-backward methodology [agents/gsd-planner.md:27-35]().
**Decision Fidelity:** Must honor locked decisions from `CONTEXT.md` exactly. It is prohibited from silently simplifying user decisions (e.g., using "v1" or "placeholder") [agents/gsd-planner.md:52-85]().
**Output:** Produces `PLAN.md` files which serve as implementation prompts [agents/gsd-planner.md:132-139]().

### gsd-plan-checker
**Spawned by:** `/gsd:plan-phase` orchestrator [agents/gsd-plan-checker.md:11]().
**Responsibilities:** Verifies plans against 9 dimensions, including Requirement Coverage (Dimension 1) and Task Completeness (Dimension 2). It performs a goal-backward audit of plans *before* execution burns context [agents/gsd-plan-checker.md:87-140]().
**Constraint:** Must ensure plans honor locked decisions and exclude deferred ideas from `CONTEXT.md` [agents/gsd-plan-checker.md:66-79]().

### gsd-executor
**Spawned by:** `/gsd:execute-phase` orchestrator [agents/gsd-executor.md:17]().
**Responsibilities:** Executes tasks atomically, creates per-task commits, handles deviations automatically, and generates `SUMMARY.md` [agents/gsd-executor.md:14-20]().
**Deviation Rules:**
- **Rules 1-3:** Auto-fix bugs, missing critical functionality, and blocking issues without user permission [agents/gsd-executor.md:137-172]().
- **Rule 4:** STOP and ask for architectural changes [agents/gsd-executor.md:174-180]().
**Pattern Routing:** Uses `workflow.inline_plan_threshold` to decide between Pattern A (autonomous subagent), Pattern B (segmented subagents), or Pattern C (inline main context) [get-shit-done/workflows/execute-plan.md:65-90]().

### gsd-verifier
**Spawned by:** Post-execution workflow or `/gsd:verify-work` [agents/gsd-verifier.md:15-17]().
**Responsibilities:** Goal-backward verification starting from what the phase *should* deliver, checking truths, artifacts, and wiring [agents/gsd-verifier.md:57-69]().
**Mindset:** Adopts an adversarial stance; does NOT trust `SUMMARY.md` claims and verifies actual code on disk [agents/gsd-verifier.md:21-27]().

Sources: [agents/gsd-phase-researcher.md:1-98](), [agents/gsd-planner.md:1-139](), [agents/gsd-plan-checker.md:1-140](), [agents/gsd-executor.md:1-180](), [agents/gsd-verifier.md:1-69](), [get-shit-done/workflows/execute-plan.md:65-90](), [commands/gsd/plan-phase.md:21-26]()

---

## Tool Access Matrix

| Agent | Tools | Role |
|-------|-------|------|
| **gsd-planner** | Read, Write, Bash, Glob, Grep, WebFetch, MCP | Planning [agents/gsd-planner.md:4]() |
| **gsd-executor** | Read, Write, Edit, Bash, Grep, Glob, MCP | Implementation [agents/gsd-executor.md:4]() |
| **gsd-phase-researcher** | Read, Write, Bash, Grep, Glob, WebSearch, WebFetch, MCP | Investigation [agents/gsd-phase-researcher.md:4]() |
| **gsd-verifier** | Read, Write, Bash, Grep, Glob | Verification [agents/gsd-verifier.md:4]() |
| **gsd-plan-checker** | Read, Bash, Glob, Grep | Plan Audit [agents/gsd-plan-checker.md:4]() |

Sources: [agents/gsd-planner.md:4-4](), [agents/gsd-executor.md:4-4](), [agents/gsd-phase-researcher.md:4-4](), [agents/gsd-verifier.md:4-4](), [agents/gsd-plan-checker.md:4-4]()

---

## Checkpoint Protocol

Executors follow a checkpoint protocol when plans contain `<step type="checkpoint:*">` elements [agents/gsd-executor.md:99-109]().

1. **Pattern A (Fully Autonomous):** No checkpoints; execute all tasks, create summary, and commit [agents/gsd-executor.md:104-105]().
2. **Pattern B (Has Checkpoints):** Execute until checkpoint, STOP, and return a structured message. A fresh agent is spawned for the next segment to preserve context quality [agents/gsd-executor.md:106-107]().
3. **Pattern C (Continuation):** Resumes from a specified task by checking `<completed_tasks>` in the prompt and verifying commits exist [agents/gsd-executor.md:108-110]().

Sources: [agents/gsd-executor.md:99-110]()

---

## SDK and Orchestration

The `@gsd-build/sdk` provides the programmatic interface for these agents. Orchestrators use the SDK to query state and dispatch work via `gsd-sdk query` commands [get-shit-done/workflows/execute-phase.md:66-75]().

**Worktree Isolation:**
The orchestrator manages parallel execution using git worktrees. Isolation is enabled by default (`workflow.use_worktrees: true`) but is automatically disabled per-plan if the plan touches a submodule path (computed from `.gitmodules`), preventing commit corruption [get-shit-done/workflows/execute-phase.md:81-101]().

Sources: [get-shit-done/workflows/execute-phase.md:66-101](), [agents/gsd-executor.md:75-79]()

---

# Page: Context Engineering

# Context Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/fix-3153-statusline-percent-next-phases.md](.changeset/fix-3153-statusline-percent-next-phases.md)
- [.changeset/fix-3362-windows-powershell-gemini.md](.changeset/fix-3362-windows-powershell-gemini.md)
- [.changeset/gemini-skip-local-when-global.md](.changeset/gemini-skip-local-when-global.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/STATE-MD-LIFECYCLE.md](docs/STATE-MD-LIFECYCLE.md)
- [docs/context-monitor.md](docs/context-monitor.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [hooks/gsd-check-update.js](hooks/gsd-check-update.js)
- [hooks/gsd-context-monitor.js](hooks/gsd-context-monitor.js)
- [hooks/gsd-statusline.js](hooks/gsd-statusline.js)
- [tests/bug-2451-context-monitor-over-report.test.cjs](tests/bug-2451-context-monitor-over-report.test.cjs)
- [tests/bug-3037-gemini-duplicate-commands.test.cjs](tests/bug-3037-gemini-duplicate-commands.test.cjs)
- [tests/check-update-config-dir.test.cjs](tests/check-update-config-dir.test.cjs)
- [tests/enh-2833-phase-lifecycle-statusline.test.cjs](tests/enh-2833-phase-lifecycle-statusline.test.cjs)
- [tests/gemini-namespacing.test.cjs](tests/gemini-namespacing.test.cjs)
- [tests/gsd-statusline.test.cjs](tests/gsd-statusline.test.cjs)
- [tests/install-minimal-all-runtimes.test.cjs](tests/install-minimal-all-runtimes.test.cjs)
- [tests/managed-hooks.test.cjs](tests/managed-hooks.test.cjs)
- [tests/orphaned-hooks.test.cjs](tests/orphaned-hooks.test.cjs)
- [tests/semver-compare.test.cjs](tests/semver-compare.test.cjs)

</details>



## Purpose and Scope

This page explains how GSD manages AI context windows to prevent quality degradation during complex multi-phase development. Context engineering is the architectural strategy that enables GSD to maintain consistent quality across phases, plans, and tasks by controlling what information is loaded into each agent's context window and when.

For information about the agents that implement this context strategy, see [Agents and Orchestration](3.5). For information about the project lifecycle that these patterns support, see [Development Lifecycle](3.2).

---

## The Context Rot Problem

Large language models exhibit measurable quality degradation as their context windows fill—a phenomenon GSD defines as **Context Rot** [README.md:9](). GSD's design acknowledges this as a fundamental constraint, not a bug to work around.

### Quality Degradation Curve

| Context Usage | Quality | AI Behavior |
|---------------|---------|-------------------|
| 0-35% | **PEAK** | Thorough, comprehensive, high attention to detail. |
| 35-65% | **GOOD** | Confident work, but "Efficiency mode" begins; shortcuts appear. |
| 65-75% | **DEGRADING** | **WARNING THRESHOLD**: Model should wrap up current tasks [hooks/gsd-context-monitor.js:15-26](). |
| 75-100% | **POOR** | **CRITICAL THRESHOLD**: Context exhaustion. High risk of hallucinations [hooks/gsd-context-monitor.js:16-27](). |

**Core Insight**: When an AI says "I'll be more concise now" mid-task, you've already lost quality. GSD fixes this by being the context engineering layer that makes AI runtimes reliable [README.md:9]().

Sources: [hooks/gsd-context-monitor.js:15-27](), [README.md:9]()

---

## GSD's Context Management Strategy

GSD uses four complementary strategies to prevent context rot:

1. **Thin Orchestrator Pattern** — Coordinators that never fill their contexts.
2. **File-Based Context Passing** — Structured information transfer via paths.
3. **Fresh Subagent Spawning** — Dedicated contexts for heavy operations.
4. **Context Budgets** — Size limits and reading rules enforced across all agents.

### The Thin Orchestrator Pattern

**Diagram: Orchestrator Context Management**

```mermaid
graph TB
    subgraph "Orchestrator_Context"
        ["init_command"] -- "Returns JSON paths" --> ["Routing_logic"]
        ["Routing_logic"] -- "Spawn decisions" --> ["Collect_results"]
    end
    
    subgraph "What_is_NOT_Loaded"
        ["No_Agent_Definitions"]
        ["No_Large_Inlined_Files"]
        ["No_Log_Files"]
    end
    
    subgraph "Subagent_Contexts"
        ["gsd-planner"]
        ["gsd-executor"]
        ["gsd-verifier"]
    end
    
    ["Routing_logic"] --> ["gsd-planner"]
    ["Routing_logic"] --> ["gsd-executor"]
    ["Routing_logic"] --> ["gsd-verifier"]
    
    ["No_Agent_Definitions"] -.->| "Rule 1: Never read" | ["Routing_logic"]
    ["No_Large_Inlined_Files"] -.->| "Rule 2: Read from disk" | ["gsd-executor"]
    ["No_Log_Files"] -.->| "Rule 8: Never read" | ["Routing_logic"]
```

**Key Principles**:
- **Orchestrators coordinate, never execute**: Heavy work happens in subagents [README.md:109]().
- **Load paths, not contents**: File references consume minimal tokens compared to content.
- **Rule-based reading**: Orchestrators must never read agent definition files because the subagent logic auto-loads them into the sub-session.
- **Shared Reference Extraction**: Common blocks are extracted to external files to reduce per-dispatch context load.

Sources: [README.md:109](), [README.md:61]()

---

### File-Based Context Passing

GSD passes context between agents using structured file references, primarily via the `CONTEXT.md` artifact and the `.planning/` directory.

**Diagram: Context Flow Architecture**

```mermaid
graph LR
    ["gsd-doc-classifier"] -- "Categorizes" --> ["REQUIREMENTS.md"]
    ["REQUIREMENTS.md"] -- "Drives" --> ["CONTEXT.md"]
    ["CONTEXT.md"] -- "Locked Decisions" --> ["gsd-planner"]
    ["gsd-planner"] -- "Generates" --> ["PLAN.md"]
    ["PLAN.md"] -- "Instructions" --> ["gsd-executor"]
```

**Implementation of Context Passing**:
- **`CONTEXT.md`**: Captures implementation decisions (layouts, API shapes, data structures) so downstream agents don't have to re-ask the user [README.md:89]().
- **Fresh Context for Executors**: Each executor gets a fresh 200k-token context window to ensure no accumulated garbage from previous tasks [README.md:107]().
- **Locked Decisions**: Agents must not re-litigate decisions already locked in `CONTEXT.md`.

Sources: [README.md:89](), [README.md:107]()

---

### Active Context Monitoring

GSD implements a real-time monitoring system to alert both the user and the agent when context usage enters the "degradation zone."

**Diagram: Context Monitoring System**

```mermaid
graph TD
    ["gsd-statusline.js"] -- "Writes metrics to" --> ["claude-ctx-session.json"]
    ["claude-ctx-session.json"] -- "Read by" --> ["gsd-context-monitor.js"]
    ["gsd-context-monitor.js"] -- "Injects warning to" --> ["Agent_Conversation"]
    
    subgraph "Thresholds"
        ["Warning_35_percent_remaining"]
        ["Critical_25_percent_remaining"]
    end

    ["Critical_25_percent_remaining"] -- "Triggers" --> ["gsd-tools.cjs_state_record-session"]
```

**Monitoring Hooks**:
- **`gsd-statusline.js`**: Calculates context metrics and displays them in the UI statusline [hooks/gsd-statusline.js:4]().
- **`gsd-context-monitor.js`**: A hook that reads metrics after each tool execution [hooks/gsd-context-monitor.js:3-10](). It injects a warning as `additionalContext` when thresholds are hit [hooks/gsd-context-monitor.js:11-12]().
- **Auto-Record on Critical**: If context drops below 25% (**CRITICAL**), the monitor spawns a `gsd-tools.cjs state record-session` subprocess to save the "crash moment" state for later resumption via `/gsd:resume-work` [hooks/gsd-context-monitor.js:132-156]().

Sources: [hooks/gsd-statusline.js:4](), [hooks/gsd-context-monitor.js:3-12](), [hooks/gsd-context-monitor.js:132-156]()

---

### Namespace Meta-Skills and Overhead Reduction

To combat "cold-start" context rot where the system prompt itself consumes significant window space, GSD introduced a hierarchical routing system and installation profiles.

| Mode | Token Overhead | Description |
|------|----------------|-------------|
| **Standard** | ~2,150 tokens | Full access to all GSD commands and agents. |
| **Namespace Routers** | ~120 tokens | Uses six namespace routers to hide sub-skill overhead. |
| **Minimal Mode** | ~700 tokens | Installed via `--minimal`, only installs 6 core loop skills and zero subagents. Reduces overhead by ≥94% [README.zh-CN.md:80](). |

Sources: [README.zh-CN.md:80](), [README.ko-KR.md:82](), [tests/install-minimal-all-runtimes.test.cjs:38-39]()

---

# Page: Requirements Traceability

# Requirements Traceability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)

</details>



Requirements traceability in GSD is the system's mechanism for ensuring every requirement defined at project initialization is explicitly planned, implemented, and verified. This page explains how requirement IDs flow through the system's artifacts and how goal-backward methodology creates verifiable acceptance criteria.

For information about the overall development lifecycle, see [3.2 Development Lifecycle](). For details on verification workflows, see [5.5 Verification Workflow]().

---

## Purpose and Scope

Requirements traceability answers three questions at any point in a project:

1.  **Coverage**: Which requirements have plans addressing them?
2.  **Implementation**: Which requirements have been implemented?
3.  **Verification**: Which requirements have been verified as delivered?

GSD enforces traceability through structured frontmatter fields, automated validation, and goal-backward verification. Every requirement receives a unique ID (e.g., `AUTH-01`, `DASH-03`) that appears in `REQUIREMENTS.md`, `ROADMAP.md`, `PLAN.md` frontmatter, and `VERIFICATION.md` reports.

---

## Requirements Document Structure

The `REQUIREMENTS.md` file is created during `/gsd:new-project` and contains all scoped requirements with versioning and traceability metadata.

**Location**: `.planning/REQUIREMENTS.md`

**Structure**:
The file is organized into `v1 Requirements` (initial release), `v2 Requirements` (deferred), and `Out of Scope`. A `Traceability` section maps requirements to specific roadmap phases.

**Key Fields**:
*   **ID**: Unique identifier (e.g., `AUTH-01`).
*   **Description**: User-centric, testable, and atomic.
*   **Phase**: The roadmap phase covering the requirement.
*   **Status**: Tracks completion (Pending, In Progress, Complete, Blocked).

Sources: [commands/gsd/new-project.md:29-31](), [get-shit-done/workflows/verify-phase.md:40-41](), [agents/gsd-plan-checker.md:111-122]()

---

## Requirements Flow Through System Artifacts

The following diagram shows how requirement IDs flow from initial scoping through verification:

### Traceability Data Flow
```mermaid
graph TB
    subgraph "Project_Initialization"
        [NewProject]("/gsd:new-project")
        [Requirements]("REQUIREMENTS.md<br/>Must-haves with IDs")
        [Roadmap]("ROADMAP.md<br/>Phase mapping")
    end
    
    subgraph "Planning_Stage"
        [Discuss]("/gsd:discuss-phase")
        [Context]("CONTEXT.md<br/>Locked Decisions D-XX")
        [Researcher]("gsd-phase-researcher")
        [Planner]("gsd-planner")
        [PlanFrontmatter]("PLAN.md frontmatter<br/>requirements: [IDs]")
    end
    
    subgraph "Verification_Stage"
        [PlanChecker]("gsd-plan-checker<br/>Dimension 1: Coverage")
        [Executor]("gsd-executor<br/>updates STATE.md")
        [Verifier]("gsd-verifier<br/>VERIFICATION.md report")
    end
    
    [NewProject] --> [Requirements]
    [Requirements] --> [Roadmap]
    [Roadmap] --> [Discuss]
    [Discuss] --> [Context]
    [Context] --> [Researcher]
    [Researcher] --> [Planner]
    [Planner] --> [PlanFrontmatter]
    [PlanFrontmatter] --> [PlanChecker]
    [PlanChecker] --> [Executor]
    [Executor] --> [Verifier]
    [Verifier] --> [Requirements]
```

**Flow Description**:
1.  **Initialization**: `ROADMAP.md` assigns requirement IDs to phases. The `gsd-sdk` query handlers extract these during phase initialization [get-shit-done/workflows/verify-phase.md:32-41]().
2.  **Discussion**: `/gsd:discuss-phase` identifies "Gray Areas" and captures user choices as locked decisions (D-01, D-02) in `CONTEXT.md` [agents/gsd-phase-researcher.md:83-92]().
3.  **Research**: `gsd-phase-researcher` includes `## User Constraints` as the first section, carrying forward locked decisions from `CONTEXT.md` verbatim [agents/gsd-phase-researcher.md:99-109]().
4.  **Planning**: `gsd-planner` reads requirement IDs and derives `must-haves` using goal-backward methodology [agents/gsd-planner.md:31-31](). It must reference decision IDs (D-XX) in task actions for traceability [agents/gsd-planner.md:58-58]().
5.  **Plan Validation**: `gsd-plan-checker` (Dimension 1) fails the verification if any requirement ID from the roadmap is absent from the plans' `requirements` fields [agents/gsd-plan-checker.md:122-122]().
6.  **Execution**: `gsd-executor` implements tasks while honoring user decisions from `CONTEXT.md` and `CLAUDE.md` directives [agents/gsd-executor.md:67-68]().
7.  **Verification**: `gsd-verifier` establishes must-haves from roadmap success criteria or plan frontmatter to verify the phase goal [agents/gsd-verifier.md:110-163]().

Sources: [agents/gsd-phase-researcher.md:83-109](), [agents/gsd-planner.md:31-58](), [agents/gsd-plan-checker.md:111-122](), [agents/gsd-executor.md:67-68](), [agents/gsd-verifier.md:110-163](), [get-shit-done/workflows/verify-phase.md:32-41]()

---

## Goal-Backward Methodology

GSD uses **goal-backward methodology** to derive verifiable acceptance criteria from requirements. This prevents "hollow artifacts" where tasks are marked complete but the actual requirement remains unmet [agents/gsd-verifier.md:58-69]().

### Conceptual Traceability Model
```mermaid
graph BT
    [Requirement]("Requirement<br/>(REQUIREMENTS.md)")
    [Goal]("Phase Goal<br/>(ROADMAP.md)")
    [Truths]("Observable Truths<br/>(must_haves.truths)")
    [Artifacts]("Required Artifacts<br/>(must_haves.artifacts)")
    [KeyLinks]("Key Links<br/>(must_haves.key_links)")
    [Tasks]("Tasks<br/>(PLAN.md implementation)")
    
    [Requirement] --> [Goal]
    [Goal] --> [Truths]
    [Truths] --> [Artifacts]
    [Truths] --> [KeyLinks]
    [Artifacts] --> [Tasks]
    [KeyLinks] --> [Tasks]
```

**Goal-Backward Levels**:
1.  **Truths**: What must be TRUE for the goal to be achieved? (Observable behaviors) [agents/gsd-verifier.md:64-64]().
2.  **Artifacts**: What must EXIST for those truths to hold? (Concrete file paths) [agents/gsd-verifier.md:65-65]().
3.  **Key Links**: What must be WIRED for those artifacts to function? (Critical connections where stubs hide) [agents/gsd-verifier.md:66-66]().

Sources: [agents/gsd-verifier.md:58-69](), [get-shit-done/workflows/verify-phase.md:8-19]()

### Must-Haves Structure

Every plan includes a `must_haves` section in its frontmatter that traces back to requirements. This section is consumed by the verifier to validate implementation [agents/gsd-verifier.md:128-142]().

```yaml
must_haves:
  truths:
    - "User can see existing messages"
    - "User can send a message"
  artifacts:
    - path: "src/components/Chat.tsx"
      provides: "Message list rendering"
  key_links:
    - from: "Chat.tsx"
      to: "api/chat"
      via: "fetch in useEffect"
```

Sources: [agents/gsd-verifier.md:128-142](), [get-shit-done/workflows/verify-phase.md:54-68]()

---

## Traceability at Each Stage

### Planning Stage
**Agent**: `gsd-planner`
The planner is responsible for decomposing phases into parallel-optimized plans [agents/gsd-planner.md:29-29](). It must ensure every "Locked Decision" from `CONTEXT.md` is implemented exactly as specified, referencing the decision ID (e.g., `D-01`) in task actions for traceability [agents/gsd-planner.md:58-58](). It is strictly prohibited from simplifying user decisions into "v1" or "minimal" versions [agents/gsd-planner.md:75-85]().

### Plan Validation Stage
**Agent**: `gsd-plan-checker`
The checker verifies **Requirement Coverage** by extracting IDs from `ROADMAP.md` and ensuring they appear in the plan's `requirements` frontmatter [agents/gsd-plan-checker.md:111-122](). It also checks **Dimension 2: Task Completeness** to ensure every task has `<verify>` and `<done>` elements [agents/gsd-plan-checker.md:139-160]().

### Execution Stage
**Agent**: `gsd-executor`
The executor applies **Deviation Rules** to handle work discovered during implementation [agents/gsd-executor.md:145-146](). If a bug is found (Rule 1) or critical functionality is missing (Rule 2), the executor must track these as deviations in the `SUMMARY.md` [agents/gsd-executor.md:154-170]().

### Verification Stage
**Agent**: `gsd-verifier`
The verifier performs a three-level check:
1.  **Observable Truths**: Confirms codebase enables the behaviors [agents/gsd-verifier.md:165-180]().
2.  **Artifacts**: Verifies file existence and substantive content (not just stubs) [get-shit-done/workflows/verify-phase.md:105-135]().
3.  **Wiring**: Checks imports and usage manually to confirm the artifact is "Wired" [get-shit-done/workflows/verify-phase.md:148-175]().

Sources: [agents/gsd-planner.md:29-85](), [agents/gsd-plan-checker.md:111-160](), [agents/gsd-executor.md:145-170](), [agents/gsd-verifier.md:165-180](), [get-shit-done/workflows/verify-phase.md:105-175]()

---

## Summary of Enforcement Mechanisms

| Stage | Enforcement | Agent | Severity |
| :--- | :--- | :--- | :--- |
| **Planning** | Decision Fidelity (D-XX mapping) | `gsd-planner` | Blocker [agents/gsd-planner.md:58-58]() |
| **Validation** | Roadmap-to-Plan coverage check | `gsd-plan-checker` | Blocker [agents/gsd-plan-checker.md:122-122]() |
| **Execution** | CLAUDE.md Directive enforcement | `gsd-executor` | Hard Constraint [agents/gsd-executor.md:67-67]() |
| **Verification** | Goal-Backward (Truth/Artifact/Wiring) | `gsd-verifier` | Blocker/Warning [agents/gsd-verifier.md:35-38]() |

Sources: [agents/gsd-planner.md:58-58](), [agents/gsd-plan-checker.md:122-122](), [agents/gsd-executor.md:67-67](), [agents/gsd-verifier.md:35-38]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sturdy-moles-bark.md](.changeset/sturdy-moles-bark.md)
- [commands/gsd/help.md](commands/gsd/help.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/workflows/help/modes/brief.md](get-shit-done/workflows/help/modes/brief.md)
- [get-shit-done/workflows/help/modes/default.md](get-shit-done/workflows/help/modes/default.md)
- [get-shit-done/workflows/help/modes/full.md](get-shit-done/workflows/help/modes/full.md)
- [get-shit-done/workflows/help/modes/topic.md](get-shit-done/workflows/help/modes/topic.md)
- [tests/bug-2836-audit-open-summary-uat-drift.test.cjs](tests/bug-2836-audit-open-summary-uat-drift.test.cjs)
- [tests/bug-2950-stale-command-refs.test.cjs](tests/bug-2950-stale-command-refs.test.cjs)
- [tests/bug-2954-help-md-slash-command-stubs.test.cjs](tests/bug-2954-help-md-slash-command-stubs.test.cjs)

</details>



This page provides a comprehensive reference for all GSD slash commands (`/gsd:*`). Commands are the primary interface for interacting with GSD workflows. Each command is a thin meta-prompting wrapper that delegates execution to specialized workflows and agents.

For detailed documentation of specific command categories, see:
- [Project Initialization Commands](#4.1) — Document `/gsd:new-project`, `/gsd:new-milestone`, `/gsd:map-codebase`, `/gsd:ingest-docs`
- [Phase Management Commands](#4.2) — Document `/gsd:add-phase`, `/gsd:insert-phase`, `/gsd:remove-phase`, `/gsd:list-phase-assumptions`, `/gsd:edit-phase`, `/gsd:mvp-phase`
- [Discussion and Planning Commands](#4.3) — Document `/gsd:discuss-phase`, `/gsd:plan-phase`, `/gsd:research-phase`, `/gsd:ui-phase`, `/gsd:spec-phase`
- [Execution Commands](#4.4) — Document `/gsd:execute-phase`, `/gsd:execute-plan`, `/gsd:quick`, `/gsd:autonomous`, `/gsd:fast`, `/gsd:ship`, `/gsd:ultraplan-phase`
- [Verification Commands](#4.5) — Document `/gsd:verify-work`, `/gsd:audit-milestone`, `/gsd:ui-review`, `/gsd:code-review`, `/gsd:code-review-fix`, `/gsd:secure-phase`, `/gsd:audit-uat`
- [Milestone Commands](#4.6) — Document `/gsd:complete-milestone`, `/gsd:plan-milestone-gaps`, `/gsd:milestone-summary`
- [Utility Commands](#4.7) — Document `/gsd:progress`, `/gsd:help`, `/gsd:settings`, `/gsd:health`, `/gsd:stats`, `/gsd:debug`, `/gsd:pause-work`, `/gsd:resume-work`, `/gsd:next`, `/gsd:note`, `/gsd:review`, `/gsd:workstreams`, `/gsd:thread`, `/gsd:plant-seed`, `/gsd:forensics`, `/gsd:session-report`, `/gsd:spike`, `/gsd:sketch`, `/gsd:spike-wrap-up`, `/gsd:sketch-wrap-up`, `/gsd:explore`, `/gsd:scan`, `/gsd:add-tests`, `/gsd:docs-update`

---

## Command Architecture

GSD implements a **thin orchestrator pattern** where commands contain minimal logic and delegate to workflows. This architecture reduces token usage and eliminates **context rot**—the quality degradation that happens as an AI fills its context window—by spawning specialized agents with fresh 200k-token context windows for specific tasks. [docs/ARCHITECTURE.md:72-74]()

### Namespace Meta-Skills (v1.40+)
To reduce cold-start overhead, v1.40 introduces six namespace **meta-skills** that replace the flat skill listing. This reduces system-prompt overhead from ~2,150 tokens to ~120 tokens. [docs/COMMANDS.md:17-31]()

| Namespace | Router Command | Focus Area |
|-----------|----------------|------------|
| Phase Pipeline | `/gsd-workflow` | Discuss, Plan, Execute, Verify, Progress [docs/COMMANDS.md:23-23]() |
| Project Lifecycle | `/gsd-project` | Milestones, Audits, Summary [docs/COMMANDS.md:24-24]() |
| Quality Gates | `/gsd-quality` | Code Review, Debug, Security, Eval, UI [docs/COMMANDS.md:25-25]() |
| Intelligence | `/gsd-context` | Map, Graphify, Docs, Learnings [docs/COMMANDS.md:26-26]() |
| Management | `/gsd-manage` | Config, Workspace, Update, Ship [docs/COMMANDS.md:27-27]() |
| Ideation | `/gsd-ideate` | Explore, Sketch, Spike, Spec [docs/COMMANDS.md:28-28]() |

**Sources:** [docs/ARCHITECTURE.md:22-30](), [docs/ARCHITECTURE.md:123-128](), [docs/COMMANDS.md:17-31](), [docs/USER-GUIDE.md:37-50]()

---

## Command-to-Workflow Delegation Flow

The diagram below illustrates how a user command bridges the gap between the natural language interface and the underlying code entities and state files.

**Command Entity Mapping**

```mermaid
graph TB
    User["User Interface"]
    CommandFile["'commands/gsd/plan-phase.md'<br/>(Command Definition)"]
    WorkflowFile["'get-shit-done/workflows/plan-phase.md'<br/>(Orchestration Logic)"]
    
    subgraph "Code Entity Space"
        GSDTools["'gsd-tools.cjs'<br/>(CLI Utility)"]
        Planner["'gsd-planner'<br/>(Specialized Agent)"]
        Researcher["'gsd-phase-researcher'<br/>(Research Agent)"]
        SDKQuery["'gsd-sdk query'<br/>(SDK Interface)"]
    end
    
    subgraph "Project Artifacts (State)"
        Roadmap["'ROADMAP.md'"]
        State["'STATE.md'"]
        Requirements["'REQUIREMENTS.md'"]
        Config["'config.json'"]
    end
    
    User -->|"/gsd-plan-phase 1"| CommandFile
    CommandFile -->| "delegates to" | WorkflowFile
    WorkflowFile -->| "spawns" | Researcher
    WorkflowFile -->| "spawns" | Planner
    WorkflowFile -->| "calls" | SDKQuery
    SDKQuery -->| "executes" | GSDTools
    
    GSDTools -->| "updates" | Roadmap
    GSDTools -->| "updates" | State
    GSDTools -->| "reads" | Config
    Planner -->| "references" | Requirements
```

**Sources:** [docs/ARCHITECTURE.md:31-66](), [docs/ARCHITECTURE.md:133-141](), [docs/CONFIGURATION.md:7-9](), [docs/AGENTS.md:154-165]()

---

## Command Invocation Patterns

### Runtime Prefixing
Commands are invoked using runtime-specific prefixes. The installer handles these formats automatically across the 15+ supported runtimes. [docs/COMMANDS.md:7-13]()

| Runtime | Prefix | Verification Command |
|---------|--------|----------------------|
| Claude Code / Copilot / OpenCode | `/gsd-` | `/gsd-help` [docs/COMMANDS.md:9-9]() |
| Gemini CLI | `/gsd:` | `/gsd:help` [docs/COMMANDS.md:10-10]() |
| Codex | `$gsd-` | `$gsd-help` [docs/COMMANDS.md:11-11]() |

**Sources:** [docs/COMMANDS.md:7-13](), [docs/USER-GUIDE.md:28-36](), [docs/RELEASE-v1.42.3.md:38-46]()

### Automation and Quality Flags
GSD supports various flags to modify command behavior, allowing for faster execution or fully autonomous runs.

| Flag | Purpose |
|------|---------|
| `--auto` | Runs workflow without manual approval at checkpoints. [docs/COMMANDS.md:42-42]() |
| `--research` | Force re-research even if `RESEARCH.md` exists. [docs/COMMANDS.md:145-145]() |
| `--skip-verify` | Skips the plan-checker validation loop. [docs/COMMANDS.md:150-150]() |
| `--batch` | Groups questions for batch intake in discussion mode. [docs/COMMANDS.md:97-97]() |
| `--fast` | Executes trivial inline tasks without subagent overhead. [docs/FEATURES.md:57-57]() |

**Sources:** [docs/COMMANDS.md:40-166](), [docs/FEATURES.md:57-57]()

---

## Core Workflow Cycle

The GSD lifecycle is driven by a sequence of commands that transition the project through different states of maturity, using a **goal-backward** methodology.

**Lifecycle Command Flow**

```mermaid
stateDiagram-v2
    [*] --> Init: "/gsd-new-project"
    Init --> Spec: "/gsd-spec-phase"
    Spec --> Discuss: "/gsd-discuss-phase"
    Discuss --> Plan: "/gsd-plan-phase"
    Plan --> Execute: "/gsd-execute-phase"
    Execute --> Verify: "/gsd-verify-work"
    Verify --> Discuss: "Next Phase"
    Verify --> Milestone: "/gsd-complete-milestone"
    
    subgraph "State Artifacts"
        Init --> REQUIREMENTS["'REQUIREMENTS.md'"]
        Spec --> SPEC["'SPEC.md'"]
        Plan --> PLAN["'{N}-PLAN.md'"]
        Execute --> SUMMARY["'{N}-SUMMARY.md'"]
        Verify --> UAT["'UAT.md'"]
    end
```

**Sources:** [docs/USER-GUIDE.md:54-180](), [docs/FEATURES.md:9-17](), [docs/ARCHITECTURE.md:28-28]()

---

## Category Detail Pages

### [Project Initialization Commands](#4.1)
*   `/gsd-new-project`: Initializes project structure, requirements, and roadmap. [docs/COMMANDS.md:36-52]()
*   `/gsd-map-codebase`: Scans and indexes current codebase state for brownfield projects. [docs/FEATURES.md:40-40]()
*   `/gsd-ingest-docs`: Bootstraps `.planning/` from existing PRDs/ADRs with conflict detection. [docs/COMMANDS.md:152-153]()

### [Phase Management Commands](#4.2)
*   `/gsd-phase --edit`: Modifies existing phase fields in `ROADMAP.md` in-place. [docs/COMMANDS.md:213-213]()
*   `/gsd-add-phase`: Appends a new phase to the roadmap. [docs/FEATURES.md:19-19]()
*   `/gsd-list-phase-assumptions`: Surfaces structured assumptions via `gsd-assumptions-analyzer`. [docs/COMMANDS.md:100-100]()

### [Discussion and Planning Commands](#4.3)
*   `/gsd-spec-phase`: Performs Socratic spec refinement with ambiguity scoring. [docs/FEATURES.md:116-116]()
*   `/gsd-discuss-phase`: Captures implementation preferences into `CONTEXT.md`. [docs/COMMANDS.md:85-113]()
*   `/gsd-plan-phase`: Researches and generates atomic implementation plans. [docs/COMMANDS.md:134-166]()
*   `/gsd-ui-phase`: Generates UI design contracts for frontend phases. [docs/COMMANDS.md:117-132]()

### [Execution Commands](#4.4)
*   `/gsd-execute-phase`: Executes plans in parallel waves with atomic commits. [docs/COMMANDS.md:184-192]()
*   `/gsd-fast`: Executes trivial inline tasks without subagent overhead. [docs/FEATURES.md:57-57]()
*   `/gsd-ultraplan-phase`: (BETA) Offloads plan generation to Claude Code's cloud infrastructure. [docs/RELEASE-v1.42.3.md:84-88]()

### [Verification Commands](#4.5)
*   `/gsd-verify-work`: Performs goal-backward verification and identifies gaps. [docs/USER-GUIDE.md:181-209]()
*   `/gsd-code-review`: Spawns `gsd-code-reviewer` for analysis at configurable depth. [docs/FEATURES.md:115-115]()
*   `/gsd-secure-phase`: Verifies threat mitigations from the `PLAN.md` threat register. [docs/FEATURES.md:62-62]()

### [Milestone Commands](#4.6)
*   `/gsd-complete-milestone`: Archives current roadmap and tags release. [docs/USER-GUIDE.md:239-240]()
*   `/gsd-milestone-summary`: Generates high-level progress reporting. [docs/FEATURES.md:67-67]()

### [Utility Commands](#4.7)
*   `/gsd-spike` / `/gsd-sketch`: Rapid feasibility validation and UI prototyping. [docs/FEATURES.md:111-111]()
*   `/gsd-progress`: Visualizes project status and current position. [docs/FEATURES.md:24-24]()
*   `/gsd-help`: Displays the comprehensive command reference. [commands/gsd/help.md:1-25]()
*   `/gsd-explore`: Provides Socratic ideation for project features. [docs/FEATURES.md:116-116]()

**Sources:** [docs/COMMANDS.md:1-215](), [docs/FEATURES.md:9-141](), [docs/USER-GUIDE.md:1-209]()

---

# Page: Project Initialization Commands

# Project Initialization Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/fix-3072-findings-probe-assertions.md](.changeset/fix-3072-findings-probe-assertions.md)
- [.changeset/fix-3321-verifier-probes.md](.changeset/fix-3321-verifier-probes.md)
- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/ingest-docs.md](commands/gsd/ingest-docs.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [get-shit-done/workflows/ingest-docs.md](get-shit-done/workflows/ingest-docs.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [tests/bug-2801-ingest-docs-handler.test.cjs](tests/bug-2801-ingest-docs-handler.test.cjs)
- [tests/bug-2851-workflow-bare-gsd-tools.test.cjs](tests/bug-2851-workflow-bare-gsd-tools.test.cjs)
- [tests/bug-3072-optional-sketch-findings-guard.test.cjs](tests/bug-3072-optional-sketch-findings-guard.test.cjs)
- [tests/bug-3321-verifier-runs-probes.test.cjs](tests/bug-3321-verifier-runs-probes.test.cjs)

</details>



## Purpose and Scope

This page documents the commands responsible for project and milestone lifecycle initialization: `/gsd:new-project`, `/gsd:new-milestone`, `/gsd:map-codebase`, and `/gsd:ingest-docs`. These commands establish the foundational `.planning/` directory structure, gather initial context through structured questioning or automated document extraction, and analyze existing codebases (brownfield) to inform AI-driven development.

---

## Command Overview

GSD initialization commands manage the transition from "Natural Language Space" (ideas/requirements) to "Code Entity Space" (structured project artifacts).

| Command | Purpose | Implementation File | Primary Artifacts |
|---------|---------|---------------------|-------------------|
| `/gsd:map-codebase` | Parallel analysis of existing code | [get-shit-done/workflows/map-codebase.md:1-7]() | `.planning/codebase/` (7 documents) |
| `/gsd:new-project` | Initialize new project workflow | [commands/gsd/new-project.md:2-3]() | `PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md`, `config.json` |
| `/gsd:new-milestone` | Start new milestone cycle | [commands/gsd/new-milestone.md:2-3]() | Updated `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md` |
| `/gsd:ingest-docs` | Bootstrap `.planning/` from existing docs | [get-shit-done/workflows/ingest-docs.md:3-5]() | Classified and synthesized project docs |

**Sources:** [get-shit-done/workflows/map-codebase.md:1-7](), [commands/gsd/new-project.md:2-3](), [commands/gsd/new-milestone.md:2-3](), [get-shit-done/workflows/ingest-docs.md:3-5]()

---

## `/gsd:map-codebase`

### Overview
`/gsd:map-codebase` analyzes an existing codebase using parallel `gsd-codebase-mapper` agents. It is designed to minimize context usage by having agents write findings directly to disk rather than returning large text blocks to the orchestrator [get-shit-done/workflows/map-codebase.md:14-20]().

### Process and Agents
The command detects runtime capabilities to decide between parallel or sequential execution [get-shit-done/workflows/map-codebase.md:129-137](). If the `Agent` tool is available, it spawns four parallel mapper agents [get-shit-done/workflows/map-codebase.md:139-145]():

1.  **Agent 1 (Tech Focus):** Writes `STACK.md` and `INTEGRATIONS.md` [get-shit-done/workflows/map-codebase.md:146-170]().
2.  **Agent 2 (Architecture Focus):** Writes `ARCHITECTURE.md` and `STRUCTURE.md` [get-shit-done/workflows/map-codebase.md:172-196]().
3.  **Agent 3 (Quality Focus):** Writes `CONVENTIONS.md` and `TESTING.md` [get-shit-done/workflows/map-codebase.md:198-222]().
4.  **Agent 4 (Concerns Focus):** Writes `CONCERNS.md` [get-shit-done/workflows/map-codebase.md:224-242]().

### Incremental Remapping
The command supports a `--paths <p1,p2>` flag for **incremental-remap mode** [get-shit-done/workflows/map-codebase.md:30-34](). This restricts agent exploration to specific repo-relative prefixes, which is used during post-execution codebase drift checks [get-shit-done/workflows/map-codebase.md:105-110]().

### Codebase Mapping Data Flow

**Diagram: Codebase Mapping Pipeline**

```mermaid
graph TB
    subgraph "Orchestrator Context"
        Cmd["/gsd:map-codebase"]
        Work["workflows/map-codebase.md"]
        Tools["gsd-sdk query init.map-codebase"]
    end

    subgraph "Parallel Agents (gsd-codebase-mapper)"
        A1["Agent 1: Tech Focus"]
        A2["Agent 2: Architecture Focus"]
        A3["Agent 3: Quality Focus"]
        A4["Agent 4: Concerns Focus"]
    end

    subgraph "Output Artifacts (.planning/codebase/)"
        STACK["STACK.md"]
        INT["INTEGRATIONS.md"]
        ARCH["ARCHITECTURE.md"]
        STR["STRUCTURE.md"]
        CONV["CONVENTIONS.md"]
        TEST["TESTING.md"]
        CONC["CONCERNS.md"]
    end

    Cmd --> Work
    Work --> Tools
    Work -->|"Agent(subagent_type='gsd-codebase-mapper')"| A1
    Work -->|"Agent(subagent_type='gsd-codebase-mapper')"| A2
    Work -->|"Agent(subagent_type='gsd-codebase-mapper')"| A3
    Work -->|"Agent(subagent_type='gsd-codebase-mapper')"| A4

    A1 --> STACK
    A1 --> INT
    A2 --> ARCH
    A2 --> STR
    A3 --> CONV
    A3 --> TEST
    A4 --> CONC

    STACK -.->|"AgentOutput (confirmation)"| Work
    CONC -.->|"AgentOutput (confirmation)"| Work
```

**Sources:** [get-shit-done/workflows/map-codebase.md:101-242](), [agents/gsd-codebase-mapper.md:14-27]()

---

## `/gsd:new-project`

### Overview
`/gsd:new-project` executes the unified project initialization workflow [commands/gsd/new-project.md:23-31](). It transforms an idea into a structured project plan through questioning, research, and roadmapping [commands/gsd/new-project.md:44-47](). It supports an `--auto` mode which runs research → requirements → roadmap without further interaction if an idea document is provided [commands/gsd/new-project.md:18-20]().

### Process Implementation
1.  **Questioning**: Acts as a thinking partner to sharpen fuzzy ideas into a clear `PROJECT.md` [get-shit-done/references/questioning.md:7-12]().
2.  **Research**: Spawns `gsd-project-researcher` to investigate the domain ecosystem [agents/gsd-project-researcher.md:15-17]() and `gsd-research-synthesizer` to create a `SUMMARY.md` [agents/gsd-research-synthesizer.md:15-21]().
3.  **Roadmapping**: Spawns `gsd-roadmapper` to transform requirements into a phase structure with goal-backward success criteria [agents/gsd-roadmapper.md:21-22]().

**Diagram: new-project Workflow Logic**

```mermaid
graph TD
    Start["/gsd:new-project"]
    
    Mode{"Auto Mode?"}
    Extract["Extract Context from @doc"]
    Question["Interactive Questioning (questioning.md)"]
    
    Config["Write config.json"]
    
    Research{"Research Enabled?"}
    ProjectRes["gsd-project-researcher<br/>(.planning/research/)"]
    Synthesizer["gsd-research-synthesizer<br/>(SUMMARY.md)"]
    
    Req["Generate REQUIREMENTS.md"]
    Road["gsd-roadmapper<br/>(Generate ROADMAP.md)"]
    State["Initialize STATE.md"]

    Start --> Mode
    Mode -->|"Yes"| Extract
    Mode -->|"No"| Question
    Extract --> Config
    Question --> Config
    Config --> Research
    Research -->|"Yes"| ProjectRes
    ProjectRes --> Synthesizer
    Synthesizer --> Req
    Research -->|"No"| Req
    Req --> Road
    Road --> State
```

**Sources:** [commands/gsd/new-project.md:18-34](), [get-shit-done/references/questioning.md:1-27](), [agents/gsd-project-researcher.md:15-33](), [agents/gsd-roadmapper.md:15-44]()

---

## `/gsd:new-milestone`

### Overview
This command starts a new milestone cycle, serving as the brownfield equivalent of `new-project` [commands/gsd/new-milestone.md:14-16](). It updates `PROJECT.md` with new goals and resets `STATE.md` for the new cycle [commands/gsd/new-milestone.md:18-24]().

### Milestone Logic
*   **Questioning**: Uses the same collaborative questioning guide to gather "what's next" [commands/gsd/new-milestone.md:30]().
*   **Artifact Update**: Updates `REQUIREMENTS.md` and `ROADMAP.md` while continuing existing phase numbering [commands/gsd/new-milestone.md:21-22]().
*   **Roadmapping**: The `gsd-roadmapper` derives new phases, ensuring 100% requirement coverage for the milestone [agents/gsd-roadmapper.md:37-44]().

**Sources:** [commands/gsd/new-milestone.md:13-34](), [agents/gsd-roadmapper.md:14-22]()

---

## `/gsd:ingest-docs`

### Overview
The `/gsd:ingest-docs` command scans a repository for mixed planning documents (ADR, PRD, SPEC, DOC) and synthesizes them into a consolidated context to bootstrap or merge into `.planning/` [get-shit-done/workflows/ingest-docs.md:1-3]().

### Implementation Details
1.  **Discovery**: Builds a document list from manifest files, directory conventions, or content heuristics [get-shit-done/workflows/ingest-docs.md:89-120](). It enforces a v1 cap of 50 documents [get-shit-done/workflows/ingest-docs.md:126-134]().
2.  **Classification**: Spawns `gsd-doc-classifier` in parallel to identify document types and metadata [get-shit-done/workflows/ingest-docs.md:160-172]().
3.  **Synthesis**: Spawns `gsd-doc-synthesizer` to merge findings into project artifacts [get-shit-done/workflows/ingest-docs.md:181-190]().

**Sources:** [get-shit-done/workflows/ingest-docs.md:1-190]()

---

## Initialization Logic Summary

**Diagram: From Idea to Roadmapped Project**

```mermaid
sequenceDiagram
    participant U as User
    participant O as Orchestrator (new-project.md)
    participant T as gsd-tools/sdk
    participant R as gsd-project-researcher
    participant RM as gsd-roadmapper
    participant FS as FileSystem (.planning/)

    U->>O: /gsd:new-project --auto @idea.md
    O->>T: gsd-sdk query init.new-project
    T-->>O: Init JSON (context)
    O-->>FS: Write config.json
    O->>R: Agent(subagent_type="gsd-project-researcher")
    R-->>FS: Write research/*.md
    O->>RM: Agent(subagent_type="gsd-roadmapper")
    RM-->>FS: Write ROADMAP.md & REQUIREMENTS.md
    RM->>T: gsd-sdk query state.milestone-switch
    T-->>FS: Initialize STATE.md
    O->>U: Initialization Complete.
```

**Sources:** [commands/gsd/new-project.md:18-34](), [agents/gsd-project-researcher.md:15-33](), [agents/gsd-roadmapper.md:15-44]()

---

# Page: Phase Management Commands

# Phase Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3409-phase-remove-force-position.md](.changeset/3409-phase-remove-force-position.md)
- [.changeset/3488-decimal-phase-depends-on.md](.changeset/3488-decimal-phase-depends-on.md)
- [.changeset/3517-phase-complete-state-staleness.md](.changeset/3517-phase-complete-state-staleness.md)
- [.changeset/fix-3088-milestone-state-fallback-sections.md](.changeset/fix-3088-milestone-state-fallback-sections.md)
- [.changeset/nimble-deer-chatter.md](.changeset/nimble-deer-chatter.md)
- [.changeset/noble-otters-hop.md](.changeset/noble-otters-hop.md)
- [.changeset/silly-jaguars-sing.md](.changeset/silly-jaguars-sing.md)
- [.changeset/tidy-herons-dance.md](.changeset/tidy-herons-dance.md)
- [get-shit-done/bin/lib/milestone.cjs](get-shit-done/bin/lib/milestone.cjs)
- [get-shit-done/bin/lib/phase-command-router.cjs](get-shit-done/bin/lib/phase-command-router.cjs)
- [get-shit-done/bin/lib/phases-command-router.cjs](get-shit-done/bin/lib/phases-command-router.cjs)
- [get-shit-done/workflows/add-phase.md](get-shit-done/workflows/add-phase.md)
- [get-shit-done/workflows/add-todo.md](get-shit-done/workflows/add-todo.md)
- [get-shit-done/workflows/check-todos.md](get-shit-done/workflows/check-todos.md)
- [get-shit-done/workflows/insert-phase.md](get-shit-done/workflows/insert-phase.md)
- [get-shit-done/workflows/remove-phase.md](get-shit-done/workflows/remove-phase.md)
- [sdk/src/query/phase-lifecycle.test.ts](sdk/src/query/phase-lifecycle.test.ts)
- [sdk/src/query/phase-lifecycle.ts](sdk/src/query/phase-lifecycle.ts)
- [sdk/src/query/phase.test.ts](sdk/src/query/phase.test.ts)
- [sdk/src/query/phase.ts](sdk/src/query/phase.ts)
- [tests/bug-2502-insert-phase-state-update.test.cjs](tests/bug-2502-insert-phase-state-update.test.cjs)
- [tests/bug-2676-parallel-milestone-phase-complete.test.cjs](tests/bug-2676-parallel-milestone-phase-complete.test.cjs)
- [tests/bug-2684-milestone-complete-version.test.cjs](tests/bug-2684-milestone-complete-version.test.cjs)
- [tests/bug-3430-planner-phase-contract.test.cjs](tests/bug-3430-planner-phase-contract.test.cjs)
- [tests/bug-3517-phase-complete-state-md-staleness.test.cjs](tests/bug-3517-phase-complete-state-md-staleness.test.cjs)
- [tests/feat-3251-command-aliases-manifest-coverage.test.cjs](tests/feat-3251-command-aliases-manifest-coverage.test.cjs)
- [tests/milestone.test.cjs](tests/milestone.test.cjs)

</details>



## Purpose and Scope

This page documents the commands that manage phases within a milestone roadmap. These commands allow for dynamic modification of the project structure by adding, inserting, or removing phases. They ensure that the `.planning/ROADMAP.md` and `.planning/STATE.md` files remain synchronized with the physical directory structure of the project.

For commands that execute phases, see [Execution Commands](). For commands that create milestones and roadmaps, see [Project Initialization Commands]().

## Command Overview

| Command | Purpose | Arguments | State Impact |
|---------|---------|-----------|--------------|
| `/gsd:add-phase` | Append a new integer phase to the end of the current milestone | `<description>` | Updates `ROADMAP.md`, creates phase directory, updates `STATE.md`. |
| `/gsd:insert-phase` | Insert urgent work as a decimal phase (e.g., 7.1) between existing phases | `<after> <description>` | Updates `ROADMAP.md` with decimal phase, creates directory, updates `STATE.md`. |
| `/gsd:remove-phase` | Delete an unstarted future phase and renumber subsequent phases | `<phase-number>` | Deletes directory, renumbers subsequent phases in roadmap and filesystem. |
| `/gsd:list-phase-assumptions` | Preview implementation approach and scope boundaries | `[N]` (optional) | Read-only; parses `RESEARCH.md` and `CONTEXT.md`. |
| `/gsd:edit-phase` | Modify the goal or success criteria of an existing phase | `<N> <updates>` | Updates phase section in `ROADMAP.md`. |
| `/gsd:mvp-phase` | Toggle a phase into vertical-MVP slice mode | `<N>` | Updates `**Mode:**` field in `ROADMAP.md`. |

Sources: [get-shit-done/bin/lib/phase-command-router.cjs:78-180](), [sdk/src/query/phase-lifecycle.ts:72-141](), [get-shit-done/bin/lib/milestone.cjs:112-115]()

---

## Command Execution Architecture

Phase management commands utilize a delegation pattern where the CJS router handsoff to the GSD SDK for deterministic file operations.

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User invokes<br/>/gsd:add-phase 'Auth'"]
    end

    subgraph "Orchestration Space"
        Router["bin/lib/phase-command-router.cjs<br/>(routePhaseCommand)"]
        Workflow["workflows/add-phase.md<br/>(Logic & Validation)"]
    end

    subgraph "Code Entity Space"
        SDK["sdk/src/query/phase-lifecycle.ts<br/>(phaseAdd)"]
        Policy["sdk/src/query/phase-lifecycle-policy.ts<br/>(computePhaseDirectory)"]
        Roadmap[".planning/ROADMAP.md"]
        State[".planning/STATE.md"]
        PhasesDir[".planning/phases/"]
    end

    User --> Router
    Router --> Workflow
    Workflow -- "gsd-sdk query phase.add" --> SDK
    SDK --> Policy
    Policy -- "buildPhaseRoadmapEntry" --> Roadmap
    SDK -- "mkdir {NN}-{slug}" --> PhasesDir
    SDK -- "readModifyWriteStateMd" --> State
```

**Key Components:**
*   **Command Router**: `phase-command-router.cjs` dispatches subcommands to the SDK bridge via `sdkHandler` [get-shit-done/bin/lib/phase-command-router.cjs:30-58]().
*   **Lifecycle Handlers**: `sdk/src/query/phase-lifecycle.ts` contains the core logic for `phaseAdd`, `phaseInsert`, and `phaseRemove` [sdk/src/query/phase-lifecycle.ts:1-10]().
*   **Policy Engine**: `phase-lifecycle-policy.ts` handles naming conventions, slug generation, and sequential ID calculation [sdk/src/query/phase-lifecycle.ts:46-59]().
*   **Roadmap Mutation**: `phase-roadmap-mutation.ts` provides atomic writes to `ROADMAP.md`, ensuring changes only occur within the "Current Milestone" section [sdk/src/query/phase-lifecycle.ts:66-70]().

Sources: [get-shit-done/bin/lib/phase-command-router.cjs:26-58](), [sdk/src/query/phase-lifecycle.ts:1-68]()

---

## Add Phase

### Purpose
Appends a new integer phase to the end of the current milestone.

### Operation Flow
1.  **Slug Generation**: Generates a URL-friendly slug from the description using `generatePhaseSlug` [sdk/src/query/phase-lifecycle.ts:138-138]().
2.  **ID Calculation**: `computeNextSequentialPhaseId` scans the current milestone in `ROADMAP.md` and existing directories to find the next available integer [sdk/src/query/phase-lifecycle.ts:157-157]().
3.  **Directory Creation**: Creates a new directory (e.g., `05-user-auth`) and initializes it with a `.gitkeep` [sdk/src/query/phase-lifecycle.ts:158-164]().
4.  **Roadmap Append**: Uses `buildPhaseRoadmapEntry` to format the new markdown section and appends it to `ROADMAP.md` [sdk/src/query/phase-lifecycle.ts:173-173]().

Sources: [sdk/src/query/phase-lifecycle.ts:72-180](), [sdk/src/query/phase-lifecycle-policy.ts:50-57]()

---

## Insert Phase

### Purpose
Inserts urgent work as a decimal phase (e.g., 5.1) between existing integer phases [sdk/src/query/phase-lifecycle.ts:4-6]().

### Decimal Logic
*   **Contextual Scanning**: `collectDecimalSuffixesFromRoadmap` scans the `ROADMAP.md` specifically for phases matching the base number (e.g., if inserting after Phase 5, it looks for 5.1, 5.2) [sdk/src/query/phase-lifecycle.ts:51-53]().
*   **Next Suffix**: `computeNextDecimalPhase` identifies the highest existing decimal and increments the minor version [sdk/src/query/phase-lifecycle.ts:53-53]().
*   **Roadmap Placement**: The new phase is inserted immediately after the "target" phase in `ROADMAP.md` rather than at the end of the milestone [sdk/src/query/phase-lifecycle.ts:66-68]().

Sources: [sdk/src/query/phase-lifecycle.ts:1-18](), [sdk/src/query/phase-lifecycle-policy.ts:51-53]()

---

## Remove Phase

### Purpose
Removes an unstarted phase, deletes its directory, and renumbers subsequent phases to maintain a linear sequence [get-shit-done/bin/lib/phase-command-router.cjs:149-153]().

### Operation Flow
1.  **Safety Check**: Validates that the phase is not currently "Executing" in `STATE.md`.
2.  **Force Flag**: Requires `--force` if the directory contains any files other than `.gitkeep` [get-shit-done/bin/lib/phase-command-router.cjs:158-160]().
3.  **Renumbering**: Renames subsequent directories on disk and updates all phase references in `ROADMAP.md` and `STATE.md` [get-shit-done/bin/lib/phase-command-router.cjs:149-174]().

Sources: [get-shit-done/bin/lib/phase-command-router.cjs:149-174](), [sdk/src/query/phase-lifecycle.ts:21-33]()

---

## Phase Metadata and State Staleness

### MVP Mode (`/gsd:mvp-phase`)
Toggles a phase into "vertical-MVP slice" mode.
*   **Detection**: The router dispatches to `cmdPhaseMvpMode` [get-shit-done/bin/lib/phase-command-router.cjs:71-71]().
*   **Logic**: It updates the `**Mode:**` field in the roadmap. If `--cli-flag` is used, it overrides the roadmap setting for the current session [tests/feat-3251-command-aliases-manifest-coverage.test.cjs:171-184]().

### State Synchronization (#3517)
The `phase.complete` command ensures `STATE.md` remains fresh by updating multiple fields atomically:
*   **Derivation**: `completed_phases` is derived by counting `Complete` rows in the `ROADMAP.md` table, preventing double-counting if the command is run twice [tests/bug-3517-phase-complete-state-md-staleness.test.cjs:8-14]().
*   **Atomic Updates**: Updates `stopped_at`, `last_updated`, `total_plans`, and the `Progress:` bar in a single write guarded by a state lock [tests/bug-3517-phase-complete-state-md-staleness.test.cjs:16-24]().

Sources: [get-shit-done/bin/lib/phase-command-router.cjs:71-71](), [tests/bug-3517-phase-complete-state-md-staleness.test.cjs:1-24](), [.changeset/3517-phase-complete-state-staleness.md:1-5]()

---

## Implementation Details

### Directory Naming and Sorting
GSD uses `comparePhaseNum` to handle complex version strings during roadmap analysis and directory listing [sdk/src/query/phase.ts:27-29]().

*   **Sorting Logic**: Handles integers, decimals, and alphanumeric tokens (e.g., `01`, `01.1`, `02A`) [sdk/src/query/phase.ts:141-147]().
*   **Canonical Plans**: Plans must follow the `{padded_phase}-{NN}-PLAN.md` contract. `describeNonCanonicalPlans` emits warnings for files like `PLAN-backup.md` that look like plans but are skipped by the executor [sdk/src/query/phase.ts:86-97]().

### Phase Information Schema
The `findPhase` handler returns a structured `PhaseInfo` object used by workflows to determine the next action [sdk/src/query/phase.ts:37-58]().

| Field | Description |
|-------|-------------|
| `found` | Boolean indicating if the phase exists in current or archived milestones [sdk/src/query/phase.ts:182-182](). |
| `directory` | POSIX-style path to the phase directory [sdk/src/query/phase.ts:183-183](). |
| `incomplete_plans` | List of plan files that do not have a corresponding `SUMMARY.md` [sdk/src/query/phase.ts:175-179](). |
| `archived` | Milestone version (e.g., `v1.0`) if the phase was found in the archive [sdk/src/query/phase.ts:209-209](). |

Sources: [sdk/src/query/phase.ts:1-183](), [sdk/src/query/phase.test.ts:120-211]()

---

# Page: Discussion and Planning Commands

# Discussion and Planning Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/artifact-types.md](get-shit-done/references/artifact-types.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase-assumptions.md](get-shit-done/workflows/discuss-phase-assumptions.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/pause-work.md](get-shit-done/workflows/pause-work.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/ship.md](get-shit-done/workflows/ship.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/ui-phase.md](get-shit-done/workflows/ui-phase.md)
- [get-shit-done/workflows/ui-review.md](get-shit-done/workflows/ui-review.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/agent-skills.test.cjs](tests/agent-skills.test.cjs)
- [tests/anti-pattern-enforcement.test.cjs](tests/anti-pattern-enforcement.test.cjs)
- [tests/augment-conversion.test.cjs](tests/augment-conversion.test.cjs)
- [tests/code-review-command.test.cjs](tests/code-review-command.test.cjs)
- [tests/methodology-artifact.test.cjs](tests/methodology-artifact.test.cjs)
- [tests/pause-work-improvements.test.cjs](tests/pause-work-improvements.test.cjs)

</details>



This page documents the commands that gather user requirements and create executable plans for project phases. These commands form the front half of the development lifecycle: clarifying deliverables (`/gsd:spec-phase`), understanding implementation preferences (`/gsd:discuss-phase`), researching technical approaches (`/gsd:research-phase`), defining visual contracts (`/gsd:ui-phase`), and creating detailed execution plans (`/gsd:plan-phase`).

---

## Command Overview

| Command | Purpose | Primary Output | Subagents Spawned |
|---------|---------|----------------|-------------------|
| `/gsd:spec-phase` | Clarify WHAT a phase delivers via Socratic refinement | `N-SPEC.md` | None (orchestrator-only) |
| `/gsd:discuss-phase` | Gather implementation decisions through adaptive questioning | `N-CONTEXT.md` | None (orchestrator-only) |
| `/gsd:research-phase` | Standalone technical research for a phase | `N-RESEARCH.md` | `gsd-phase-researcher` |
| `/gsd:ui-phase` | Generate a UI design contract for frontend phases | `N-UI-SPEC.md` | `gsd-ui-researcher`, `gsd-ui-checker` |
| `/gsd:plan-phase` | Create detailed execution plans with verification loop | `N-0X-PLAN.md` | `gsd-planner`, `gsd-plan-checker` |

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:1-3](), [commands/gsd/discuss-phase.md:17-29](), [commands/gsd/plan-phase.md:1-22]()

---

## Command Flow and Relationships

**Workflow Integration Diagram**

```mermaid
graph TB
    subgraph "Phase Definition"
        SpecPhase["/gsd:spec-phase<br/><phase>"]
        SpecMD["N-SPEC.md<br/>(Falsifiable Requirements)"]
        SpecPhase --> SpecMD
    end

    subgraph "Phase Setup"
        DiscussPhase["/gsd:discuss-phase<br/><phase>"]
        ContextMD["N-CONTEXT.md<br/>(Implementation decisions)"]
        SpecMD -.->|grounds| DiscussPhase
        DiscussPhase --> ContextMD
    end
    
    subgraph "Visual & Technical Research"
        UIPhase["/gsd:ui-phase<br/>(Visual Contract)"]
        ResearchPhase["/gsd:research-phase<br/>(Technical Research)"]
        UISpecMD["N-UI-SPEC.md"]
        ResearchMD["N-RESEARCH.md"]
        
        UIPhase --> UISpecMD
        ResearchPhase --> ResearchMD
    end
    
    subgraph "Planning"
        PlanPhase["/gsd:plan-phase<br/><phase> [flags]"]
        Planner["gsd-planner<br/>(creates plan)"]
        Checker["gsd-plan-checker<br/>(verifies plan)"]
        
        PlanPhase --> Planner
        Planner --> PlanMD["N-0X-PLAN.md<br/>(Executable tasks)"]
        Planner --> Checker
        Checker -->|issues found| Planner
        Checker -->|approved| Done["Planning Complete"]
    end
    
    ContextMD -.->|informs| UIPhase
    ContextMD -.->|informs| ResearchPhase
    ContextMD -.->|informs| PlanPhase
    UISpecMD -.->|locks design| PlanPhase
    ResearchMD -.->|locks stack| PlanPhase
```

**Sources:** [get-shit-done/workflows/discuss-phase.md:36-44](), [get-shit-done/workflows/plan-phase.md:1-3](), [commands/gsd/plan-phase.md:16-22]()

---

## `/gsd:spec-phase`

### Purpose
Performs Socratic specification refinement with ambiguity scoring. It clarifies **WHAT** a phase delivers before the implementation discussion begins. It produces a `SPEC.md` containing falsifiable requirements and acceptance criteria.

**Key Features:**
- **Ambiguity Scoring:** Rates the current phase description to identify high-risk unknowns.
- **Socratic Refinement:** Asks targeted questions to reach a "Ready for Discussion" state.
- **Falsifiable Requirements:** Ensures every requirement can be proven true or false during verification.

---

## `/gsd:discuss-phase`

### Purpose
Extracts implementation decisions that downstream agents need. It identifies "gray areas"—decisions the user cares about that could go multiple ways—and deep-dives into them to lock in choices [get-shit-done/workflows/discuss-phase.md:1-5](). 

**Key principle:** Discussion clarifies **HOW** to implement within the fixed phase boundary defined in `ROADMAP.md`, not **WHETHER** to add more features. Scope expansion is redirected to "Deferred Ideas" to prevent scope creep [get-shit-done/workflows/discuss-phase.md:56-74]().

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/discuss-phase.md:41-67]()

### Arguments and Flags
```bash
/gsd:discuss-phase <phase> [--all] [--auto] [--chain] [--batch] [--analyze] [--text] [--power] [--assumptions]
```

| Flag | Description |
|------|-------------|
| `--auto` | Skips interactive questions; Claude picks recommended defaults based on `modes/auto.md` [get-shit-done/workflows/discuss-phase.md:22](). |
| `--chain` | Fully interactive discussion followed by automatic chaining to planning [get-shit-done/workflows/discuss-phase.md:23](). |
| `--text` | Disables TUI menus; uses plain-text numbered lists (required for `/rc` remote sessions) [get-shit-done/workflows/discuss-phase.md:24](). |
| `--power` | Bulk question generation via `modes/power.md` for high-velocity decision making [get-shit-done/workflows/discuss-phase.md:20](). |
| `--assumptions` | Executes the `list-phase-assumptions.md` workflow to surface codebase-first insights [commands/gsd/discuss-phase.md:52-54](). |

**Sources:** [commands/gsd/discuss-phase.md:1-4](), [get-shit-done/workflows/discuss-phase.md:13-34]()

### Workflow Implementation
The orchestrator routes between modes based on `workflow.discuss_mode` configuration: `discuss` (standard interview) or `assumptions` (codebase-first analysis) [commands/gsd/discuss-phase.md:47-56]().

**Discussion Logic (Code Entity Space)**

```mermaid
graph TB
    Start["/gsd:discuss-phase"] --> Init["gsd-sdk query init.phase-op"]
    Init --> ModeCheck{"Check DISCUSS_MODE"}
    
    subgraph "Discuss Mode (Standard)"
        D_Step1["gray_area_identification<br/>Analyze phase goal vs ROADMAP.md"]
        D_Step2["present_gray_areas<br/>AskUserQuestion(multiSelect)"]
        D_Step3["discuss_areas<br/>Adaptive questioning loop"]
    end
    
    subgraph "Assumptions Mode (Code-First)"
        A_Step1["scout_codebase<br/>grep/ls for existing patterns"]
        A_Step2["gsd-assumptions-analyzer<br/>Formulate opinions with evidence"]
        A_Step3["correct_assumptions<br/>User only corrects what is wrong"]
    end
    
    ModeCheck -->|"discuss"| D_Step1
    ModeCheck -->|"assumptions"| A_Step1
    
    D_Step3 --> Write["write_context<br/>Generate N-CONTEXT.md"]
    A_Step3 --> Write
    Write --> Commit["gsd-sdk query commit"]
```

**Sources:** [commands/gsd/discuss-phase.md:47-56](), [get-shit-done/workflows/discuss-phase.md:76-93](), [get-shit-done/workflows/discuss-phase.md:108-117]()

---

## `/gsd:research-phase`

### Purpose
Investigates technical approaches, libraries, and architecture patterns for a specific phase. This standalone command is used for exploratory research or investigating feasibility before committing to a plan. In v1.41+, this functionality is integrated into `/gsd:plan-phase --research-phase <N>` [get-shit-done/workflows/plan-phase.md:103]().

### Agent: `gsd-phase-researcher`
The orchestrator spawns this agent to read `REQUIREMENTS.md`, `CONTEXT.md`, and `STATE.md` to ground its investigation [agents/gsd-phase-researcher.md:82-92]().

**Research Modes:**
- **Force-refresh (`--research`):** Unconditionally re-spawns the researcher [get-shit-done/workflows/plan-phase.md:107]().
- **View-only (`--view`):** Prints existing `RESEARCH.md` without spawning an agent [get-shit-done/workflows/plan-phase.md:108]().

**Sources:** [agents/gsd-phase-researcher.md:1-36](), [get-shit-done/workflows/plan-phase.md:103-110]()

---

## `/gsd:ui-phase`

### Purpose
Generates a `UI-SPEC.md` (UI Design Contract) for frontend-heavy phases. This command orchestrates `gsd-ui-researcher` to define the contract and `gsd-ui-checker` to validate it against quality standards.

---

## `/gsd:plan-phase`

### Purpose
The core command for generating executable `PLAN.md` files. It integrates research, planning, and verification into a single workflow [get-shit-done/workflows/plan-phase.md:2]().

### Workflow Gates
1.  **Validation:** Normalizes phase input via `gsd-sdk query init.plan-phase` [get-shit-done/workflows/plan-phase.md:34]().
2.  **Research:** Automatically runs research unless `--skip-research` is provided [get-shit-done/workflows/plan-phase.md:101]().
3.  **Planning:** Spawns `gsd-planner` to write the `PLAN.md` based on all upstream artifacts [agents/gsd-planner.md:1-35]().
4.  **Verification:** Spawns `gsd-plan-checker` to iterate on the plan until it passes all verification dimensions [agents/gsd-plan-checker.md:1-27]().

### Specialized Modes
- **MVP Mode (`--mvp`):** Organizes tasks as vertical feature slices (UI→API→DB). In Phase 1, it triggers **Walking Skeleton mode**, producing a `SKELETON.md` alongside the plan [commands/gsd/plan-phase.md:54]().
- **TDD Mode (`--tdd`):** Instructs the planner to apply `type: tdd` to eligible tasks using heuristics from `references/tdd.md` [get-shit-done/workflows/plan-phase.md:44]().
- **PRD Mode (`--prd <file>`):** Skips `/gsd:discuss-phase` by parsing an external requirements file directly into `CONTEXT.md` [get-shit-done/workflows/discuss-phase.md:106](), [commands/gsd/plan-phase.md:49]().

**Sources:** [get-shit-done/workflows/plan-phase.md:1-102](), [agents/gsd-planner.md:1-106](), [agents/gsd-plan-checker.md:1-101]()

---

## Data Flow: From Spec to Plan

**Requirements Traceability (Code Entity Space)**

| File Entity | Producer | Consumer | Role in Lifecycle |
| :--- | :--- | :--- | :--- |
| `REQUIREMENTS.md` | `/gsd:new-project` | All Planning Agents | The "Source of Truth" for what is being built. |
| `N-SPEC.md` | `/gsd:spec-phase` | `/gsd:discuss-phase` | Defines WHAT is delivered with falsifiable criteria. |
| `N-CONTEXT.md` | `/gsd:discuss-phase` | `gsd-planner` | Captures user implementation decisions [get-shit-done/workflows/discuss-phase.md:37-44](). |
| `N-RESEARCH.md` | `/gsd:research-phase` | `gsd-planner` | Defines technical constraints and stack choices [agents/gsd-phase-researcher.md:94-109](). |
| `N-UI-SPEC.md` | `/gsd:ui-phase` | `gsd-planner` | Locks visual and interaction contracts. |
| `N-0X-PLAN.md` | `/gsd:plan-phase` | `gsd-executor` | Executable task list with verification criteria [agents/gsd-executor.md:92-98](). |

**Sources:** [get-shit-done/workflows/discuss-phase.md:36-44](), [get-shit-done/workflows/plan-phase.md:1-22](), [agents/gsd-phase-researcher.md:94-109](), [agents/gsd-executor.md:92-98]()

---

# Page: Execution Commands

# Execution Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/eager-lynx-munch.md](.changeset/eager-lynx-munch.md)
- [agents/gsd-debug-session-manager.md](agents/gsd-debug-session-manager.md)
- [commands/gsd/autonomous.md](commands/gsd/autonomous.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/quick.md](commands/gsd/quick.md)
- [commands/gsd/thread.md](commands/gsd/thread.md)
- [docs/BETA.md](docs/BETA.md)
- [docs/superpowers/specs/2026-04-17-ultraplan-phase-design.md](docs/superpowers/specs/2026-04-17-ultraplan-phase-design.md)
- [get-shit-done/references/autonomous-smart-discuss.md](get-shit-done/references/autonomous-smart-discuss.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/copilot-instructions.md](get-shit-done/templates/copilot-instructions.md)
- [get-shit-done/workflows/autonomous.md](get-shit-done/workflows/autonomous.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/do.md](get-shit-done/workflows/do.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/graduation.md](get-shit-done/workflows/graduation.md)
- [get-shit-done/workflows/help.md](get-shit-done/workflows/help.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/ultraplan-phase.md](get-shit-done/workflows/ultraplan-phase.md)
- [tests/autonomous-decomposition.test.cjs](tests/autonomous-decomposition.test.cjs)
- [tests/autonomous-interactive.test.cjs](tests/autonomous-interactive.test.cjs)
- [tests/autonomous-to-flag.test.cjs](tests/autonomous-to-flag.test.cjs)
- [tests/bug-2643-skill-frontmatter-name.test.cjs](tests/bug-2643-skill-frontmatter-name.test.cjs)
- [tests/copilot-install.test.cjs](tests/copilot-install.test.cjs)
- [tests/debug-session-management.test.cjs](tests/debug-session-management.test.cjs)
- [tests/enh-2430-learnings-consumption.test.cjs](tests/enh-2430-learnings-consumption.test.cjs)
- [tests/kilo-install.test.cjs](tests/kilo-install.test.cjs)
- [tests/multi-runtime-select.test.cjs](tests/multi-runtime-select.test.cjs)
- [tests/path-replacement.test.cjs](tests/path-replacement.test.cjs)
- [tests/quick-research.test.cjs](tests/quick-research.test.cjs)
- [tests/quick-session-management.test.cjs](tests/quick-session-management.test.cjs)
- [tests/thread-session-management.test.cjs](tests/thread-session-management.test.cjs)
- [tests/ultraplan-phase.test.cjs](tests/ultraplan-phase.test.cjs)

</details>



This page documents the commands used to execute GSD plans and phases. Execution commands take `PLAN.md` files created by planning commands and spawn specialized executor agents to implement code changes.

## Overview

GSD provides a tiered execution model ranging from single-line fixes to fully autonomous milestone completion. The system follows a **thin orchestrator pattern**: the command handler discovers work, analyzes dependencies, and spawns subagents with fresh context windows to perform the actual file modifications.

| Command | Purpose | Parallelization | State Tracking |
|---------|---------|-----------------|----------------|
| `/gsd:execute-phase` | Execute all plans in a phase | Wave-based (Parallel) | Full (ROADMAP/STATE) |
| `/gsd:execute-plan` | Execute a single specific plan | Sequential (Subagent) | Phase-level SUMMARY |
| `/gsd:autonomous` | Drive all remaining milestone phases | Wave-based (Parallel) | Full (ROADMAP/STATE) |
| `/gsd:ultraplan-phase` | Offload plan generation to cloud (BETA) | N/A (Planning) | Phase-level Artifacts |
| `/gsd:quick` | Execute ad-hoc tasks with GSD guarantees | Sequential (Subagent) | Quick Tasks Table |
| `/gsd:ship` | Shortcut for execution + PR creation | Wave-based (Parallel) | Full (ROADMAP/STATE) |
| `/gsd:fast` | High-speed execution (YOLO mode) | Sequential | Minimal Gates |

Sources: [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/quick.md:1-13](), [get-shit-done/workflows/autonomous.md:1-5](), [commands/gsd/autonomous.md:1-16](), [get-shit-done/workflows/ship.md:1-3]()

---

## Phase Execution

### `/gsd:execute-phase`
Executes all `PLAN.md` files in a specific phase using wave-based parallel execution. It uses `gsd-sdk query init.execute-phase` to load context and `gsd-sdk query roadmap.analyze` to determine execution waves [get-shit-done/workflows/execute-phase.md:66-75]().

**Key Features:**
- **Wave Filtering:** The `--wave N` flag allows executing only a specific wave of plans [get-shit-done/workflows/execute-phase.md:58]().
- **Adaptive Context:** If `CONTEXT_WINDOW >= 500000`, executors receive prior wave `SUMMARY.md` files and phase `CONTEXT.md`/`RESEARCH.md` for better continuity [get-shit-done/workflows/execute-phase.md:109-112]().
- **Submodule Safety:** Computes submodule paths once and intersects them per-plan with `files_modified` frontmatter. Plans touching submodules drop worktree isolation to ensure commit integrity [get-shit-done/workflows/execute-phase.md:87-101]().
- **Runtime Compatibility:** On runtimes like Copilot where subagent completion signals are unreliable, it defaults to sequential inline execution [get-shit-done/workflows/execute-phase.md:12-16]().

### `/gsd:execute-plan`
The underlying workflow for executing a single `PLAN.md`. It routes execution into three patterns based on task count and checkpoint presence [get-shit-done/workflows/execute-plan.md:70-83]():
- **Pattern A (Autonomous):** Single subagent handles the full plan, `SUMMARY.md`, and commits.
- **Pattern B (Segmented):** Subagents execute tasks between `human-verify` checkpoints; the main context handles `decision` checkpoints.
- **Pattern C (Main):** Executes entirely in the main context for plans with complex interactive needs or very small task counts (defined by `workflow.inline_plan_threshold`, default: 2) [get-shit-done/workflows/execute-plan.md:66-72]().

### `/gsd:fast`
Executes trivial inline tasks without the overhead of spawning subagents. It is triggered automatically when the task count in a plan is below the `workflow.inline_plan_threshold` (default: 2), bypassing the standard subagent spawning logic to preserve prompt cache and reduce latency [get-shit-done/workflows/execute-plan.md:70-73]().

### `/gsd:ultraplan-phase` (BETA)
This command offloads plan generation to Claude Code's cloud infrastructure for browser-based review. It is designed for complex phases where massive context handling and visual validation of plans are required before execution begins. It generates a cloud-hosted URL for the user to review the proposed architecture [get-shit-done/workflows/ultraplan-phase.md:1-15]().

Sources: [get-shit-done/workflows/execute-phase.md:54-134](), [get-shit-done/workflows/execute-plan.md:1-110](), [get-shit-done/workflows/execute-plan.md:66-72](), [get-shit-done/workflows/ultraplan-phase.md:1-15]()

---

## Autonomous Workflow

### `/gsd:autonomous`
Drives all remaining milestone phases end-to-end. For each incomplete phase, it chains: `discuss` → `plan` → `execute` using `Skill()` flat invocations [get-shit-done/workflows/autonomous.md:3]().

**Logic Flow:**
1. **Discovery:** Analyzes `ROADMAP.md` via `gsd-sdk query roadmap.analyze` to find incomplete phases [get-shit-done/workflows/autonomous.md:85-90]().
2. **Filtering:** Supports `--from N`, `--to N`, and `--only N` to limit the autonomous range [get-shit-done/workflows/autonomous.md:19-45]().
3. **Smart Discuss:** Checks for existing `CONTEXT.md` and respects `workflow.skip_discuss` settings [get-shit-done/workflows/autonomous.md:167-196]().
4. **Interactive Flag:** When `--interactive` is used, discussion runs inline with questions while plan and execute are dispatched as background agents [get-shit-done/workflows/autonomous.md:46-47]().

Sources: [get-shit-done/workflows/autonomous.md:13-165](), [commands/gsd/autonomous.md:1-46]()

---

## Ad-hoc Task Execution

### `/gsd:quick`
Executes small, ad-hoc tasks that live in `.planning/quick/` rather than the roadmap. It maintains GSD guarantees like atomic commits and `STATE.md` tracking [get-shit-done/workflows/quick.md:2]().

**Composable Flags:**
- `--discuss`: Surfaces gray areas and captures decisions in `CONTEXT.md` before planning [get-shit-done/workflows/quick.md:8-9]().
- `--research`: Spawns a `gsd-phase-researcher` to investigate implementation approaches [get-shit-done/workflows/quick.md:10-11]().
- `--validate`: Enables `gsd-plan-checker` (max 2 iterations) and post-execution verification [get-shit-done/workflows/quick.md:6-7]().
- `--full`: Enables all of the above [get-shit-done/workflows/quick.md:4]().

### `/gsd:ship`
A high-level command that pushes the current branch, generates a rich PR body from planning artifacts (SUMMARY.md, VERIFICATION.md, ROADMAP.md), and optionally runs an external code review command configured via `workflow.code_review_command` [get-shit-done/workflows/ship.md:89-168]().

Sources: [get-shit-done/workflows/quick.md:1-147](), [get-shit-done/workflows/ship.md:1-170]()

---

## Implementation Details

### Mapping Requirements to Execution
The following diagram maps the flow from the Natural Language requirements space to the Code Entity execution space.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Req["REQUIREMENTS.md<br/>'REQ-01: Auth System'"]
        Goal["ROADMAP.md<br/>'Phase 5: User Auth'"]
    end

    subgraph "CodeEntitySpace"
        SDK["gsd-sdk query<br/>roadmap.analyze"]
        Plan["05-01-PLAN.md<br/>(Wave 1)"]
        Exec["gsd-executor<br/>(Subagent)"]
        State["STATE.md<br/>(Project Memory)"]
        History[".planning/agent-history.json"]
    end

    Req --> Goal
    Goal --> SDK
    SDK -->|Discovers| Plan
    Plan -->|Instruction for| Exec
    Exec -->|Updates| State
    Exec -->|Records in| History
    Exec -.->|Spawns via| TaskAPI["Agent(subagent_type='gsd-executor')"]
```

Sources: [get-shit-done/workflows/execute-phase.md:6-23](), [get-shit-done/workflows/autonomous.md:82-86](), [get-shit-done/workflows/execute-plan.md:93-107]()

### The Execution Pipeline
This sequence shows how the orchestrator coordinates subagents during a phase execution.

```mermaid
sequenceDiagram
    participant U as "User"
    participant O as "Orchestrator (execute-phase.md)"
    participant S as "gsd-sdk"
    participant A as "gsd-executor (Subagent)"

    U->>O: "/gsd:execute-phase 5"
    O->>S: "query init.execute-phase 5"
    S-->>O: "JSON (plans, models, etc)"
    O->>S: "query roadmap.analyze"
    S-->>O: "Wave Groupings"
    
    Note over O,A: "Wave 1 Parallel Spawning"
    O->>A: "Agent(subagent_type='gsd-executor', isolation='worktree')"
    A->>A: "Read PLAN.md & @context"
    A->>A: "Execute Tasks + Atomic Commits"
    A-->>O: "Completion Signal + SUMMARY.md"
    
    O->>U: "Phase 5 Complete"
```

Sources: [get-shit-done/workflows/execute-phase.md:66-133](), [get-shit-done/workflows/execute-plan.md:84-91](), [get-shit-done/workflows/autonomous.md:15-55]()

### Safety Protocols and Guards

1. **Self-Check Protocol:** After executing all segments in Pattern B, the executor verifies `key-files.created` exist, checks git logs for commits, and re-runs all `<acceptance_criteria>` before finalizing the `SUMMARY.md` [get-shit-done/workflows/execute-plan.md:119-124]().
2. **Agent Tracking:** Spawns are recorded in `.planning/agent-history.json`. If interrupted, the system detects the `current-agent-id.txt` and offers to resume [get-shit-done/workflows/execute-plan.md:93-107]().
3. **Isolation Reset:** When using `isolation="worktree"`, the executor performs a `<worktree_branch_check>` to ensure the branch is correctly based on the feature branch HEAD, performing a `git reset --hard` if necessary [get-shit-done/workflows/execute-plan.md:84]().
4. **Submodule Guard:** In Quick mode, the executor uses a fail-loud guard: if any staged path falls inside a submodule path, it aborts the commit to prevent corruption [get-shit-done/workflows/quick.md:157-171]().

Sources: [get-shit-done/workflows/execute-plan.md:84-124](), [get-shit-done/workflows/execute-phase.md:20-23](), [get-shit-done/workflows/quick.md:157-171]()

---

# Page: Verification Commands

# Verification Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/calm-birds-greet.md](.changeset/calm-birds-greet.md)
- [.changeset/silly-foxes-wander.md](.changeset/silly-foxes-wander.md)
- [agents/gsd-code-fixer.md](agents/gsd-code-fixer.md)
- [agents/gsd-code-reviewer.md](agents/gsd-code-reviewer.md)
- [agents/gsd-doc-verifier.md](agents/gsd-doc-verifier.md)
- [agents/gsd-eval-auditor.md](agents/gsd-eval-auditor.md)
- [agents/gsd-nyquist-auditor.md](agents/gsd-nyquist-auditor.md)
- [agents/gsd-security-auditor.md](agents/gsd-security-auditor.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/bin/lib/security.cjs](get-shit-done/bin/lib/security.cjs)
- [get-shit-done/bin/lib/uat.cjs](get-shit-done/bin/lib/uat.cjs)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/workflows/code-review-fix.md](get-shit-done/workflows/code-review-fix.md)
- [get-shit-done/workflows/code-review.md](get-shit-done/workflows/code-review.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [tests/bug-2686-review-fix-worktree.test.cjs](tests/bug-2686-review-fix-worktree.test.cjs)
- [tests/bug-2839-review-fix-transactional-cleanup.test.cjs](tests/bug-2839-review-fix-transactional-cleanup.test.cjs)
- [tests/bug-2990-code-fixer-worktree-branch.test.cjs](tests/bug-2990-code-fixer-worktree-branch.test.cjs)
- [tests/code-review-summary-parser.test.cjs](tests/code-review-summary-parser.test.cjs)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)
- [tests/reachability-check.test.cjs](tests/reachability-check.test.cjs)
- [tests/security.test.cjs](tests/security.test.cjs)
- [tests/uat.test.cjs](tests/uat.test.cjs)

</details>



Verification commands in GSD provide a structured, multi-layered approach to ensuring that built features match the original intent and requirements. These commands bridge the gap between "code execution" and "user satisfaction" by automating technical audits, facilitating conversational User Acceptance Testing (UAT), and performing deep code analysis via specialized agents.

The verification suite consists of several primary entry points:
- `/gsd:verify-work`: Conversational UAT and gap detection.
- `/gsd:audit-milestone`: Cross-phase integration and requirements coverage auditing.
- `/gsd:ui-review`: Visual and UX consistency auditing.
- `/gsd:code-review`: Deep static analysis of phase changes with configurable depth.
- `/gsd:code-review-fix`: Automated application of code review findings.
- `/gsd:secure-phase`: Verification of threat mitigations from the `PLAN.md` threat register.
- `/gsd:audit-uat`: Retroactive audit of UAT coverage and quality.

**Sources:** [get-shit-done/workflows/verify-work.md:1-5](), [commands/gsd/verify-work.md:14-20](), [agents/gsd-code-fixer.md:1-5]()

---

## Verification Architecture

Verification follows a "Goal-Backward" methodology. Instead of checking if tasks were completed, it checks if the "Truths" and "Artifacts" defined in the planning phase exist and behave as expected.

### Data Flow and Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["REQUIREMENTS.md<br/>(REQ-IDs)"]
        Truths["PLAN.md<br/>(must_haves.truths)"]
        Threats["PLAN.md<br/>(threat_register)"]
    end

    subgraph "Code Entity Space"
        UAT_File[".planning/phases/XX-name/N-UAT.md"]
        Review_File[".planning/phases/XX-name/REVIEW.md"]
        Validation_File[".planning/phases/XX-name/VALIDATION.md"]
        Gaps["UAT Gaps<br/>(YAML)"]
    end

    subgraph "Orchestration Logic"
        Verify_WF["verify-work.md"]
        Review_WF["code-review.md"]
        Secure_WF["secure-phase.md"]
        Diagnose_WF["diagnose-issues.md"]
        Nyquist["gsd-nyquist-auditor"]
    end

    REQ --> Nyquist
    Truths --> Verify_WF
    Threats --> Secure_WF
    Verify_WF --> UAT_File
    Review_WF --> Review_File
    Nyquist --> Validation_File
    UAT_File --> Gaps
    Gaps --> Diagnose_WF
```

**Diagram: Verification Data Flow**

**Sources:** [get-shit-done/workflows/verify-work.md:1-5](), [get-shit-done/workflows/diagnose-issues.md:1-4](), [get-shit-done/workflows/diagnose-issues.md:31-54]()

---

## /gsd:verify-work (Conversational UAT)

This command initiates a conversational testing session. It extracts "testable deliverables" from `SUMMARY.md` files and presents them to the user one by one.

### Implementation Detail
1. **Initialization**: Uses `gsd-sdk query init.verify-work` to load phase context including `planner_model`, `phase_dir`, and `uat_path` [get-shit-done/workflows/verify-work.md:33-43]().
2. **MVP Mode Detection**: Detects if the phase is in MVP mode via `gsd-sdk query phase.mvp-mode`. If true, it enforces a user-flow-first testing script derived from a User Story goal [get-shit-done/workflows/verify-work.md:46-50](), [get-shit-done/workflows/verify-work.md:149-156]().
3. **Automated UI Verification**: If Playwright-MCP is available (`mcp__playwright__*` tools), the workflow uses `mcp__playwright__screenshot` to compare visual output against `UI-SPEC.md` requirements automatically [get-shit-done/workflows/verify-work.md:100-124]().
4. **Test Extraction**: Parses `Accomplishments` and `User-facing changes` from phase summaries, focusing on USER-OBSERVABLE outcomes [get-shit-done/workflows/verify-work.md:172-178]().
5. **State Persistence**: Progress is tracked in a `{phase_num}-UAT.md` file using a structured YAML format for gaps [get-shit-done/workflows/verify-work.md:200-210](), [get-shit-done/templates/UAT.md:65-77]().

### UAT State Machine

| User Input | Result | Action |
| :--- | :--- | :--- |
| "yes" / "y" / "next" / [empty] | **Pass** | Move to next test [get-shit-done/workflows/verify-work.md:17-17]() |
| "skip" | **Skipped** | Log reason and move to next [get-shit-done/templates/UAT.md:45-46]() |
| [Issue description] | **Fail** | Log as Gap, infer severity (blocker/major/minor/cosmetic) [get-shit-done/workflows/verify-work.md:18-21](), [get-shit-done/templates/UAT.md:185-198]() |

**Sources:** [get-shit-done/workflows/verify-work.md:13-21](), [get-shit-done/templates/UAT.md:145-183]()

---

## /gsd:code-review

The `/gsd:code-review` command spawns the `gsd-code-reviewer` agent to analyze changes made during a phase. It produces a `REVIEW.md` artifact in the phase directory.

### Review Depths
- **Quick**: Focused on syntax, obvious bugs, and basic convention adherence.
- **Standard**: (Default) Deep dive into logic, security, and requirement satisfaction.
- **Deep**: Exhaustive analysis including performance, architectural alignment, and edge-case simulation.

### /gsd:code-review-fix
This command spawns the `gsd-code-fixer` agent to resolve findings from `REVIEW.md`. It applies intelligent fixes and commits each atomically [agents/gsd-code-fixer.md:10-16](). It employs a 3-tier verification strategy:
- **Tier 1 (Mandatory)**: Re-read modified sections to confirm integrity [agents/gsd-code-fixer.md:99-104]().
- **Tier 2 (Preferred)**: Run syntax/parse checks (e.g., `node -c`, `tsc --noEmit`) [agents/gsd-code-fixer.md:105-114]().
- **Tier 3 (Fallback)**: Acceptance based on Tier 1 if no tool is available [agents/gsd-code-fixer.md:127-132]().

**Sources:** [agents/gsd-code-fixer.md:10-16](), [agents/gsd-code-fixer.md:93-141]()

---

## Gap Diagnosis Workflow

When `/gsd:verify-work` detects a failure, it triggers the `diagnose-issues.md` workflow. This workflow uses parallel `gsd-debugger` agents to find root causes before planning fixes.

```mermaid
graph LR
    UAT["UAT.md Gaps<br/>(Symptoms)"]
    Orch["Diagnose Orchestrator<br/>(diagnose-issues.md)"]
    Agent1["gsd-debugger<br/>(Gap 1)"]
    Agent2["gsd-debugger<br/>(Gap 2)"]
    Update["Update UAT.md<br/>(root_cause field)"]

    SDK["gsd-sdk query<br/>agent-skills"]

    UAT --> Orch
    Orch --> Agent1
    Orch --> Agent2
    SDK -.-> Agent1
    Agent1 --> Update
    Agent2 --> Update
```

**Diagram: Parallel Diagnosis Flow**

### Key Functions
- **Symptom Gathering**: Orchestrator extracts `truth`, `expected`, and `actual` (user feedback) from the UAT file [get-shit-done/workflows/diagnose-issues.md:31-54]().
- **Agent Spawning**: Each `gsd-debugger` is spawned with a `find_root_cause_only` goal, using the `debug-subagent-prompt.md` template [get-shit-done/workflows/diagnose-issues.md:86-105](), [get-shit-done/templates/debug-subagent-prompt.md:7-31]().
- **Root Cause Mapping**: Findings are written back to the `UAT.md` `Gaps` section, including `root_cause`, `artifacts` involved, and a `debug_session` path [get-shit-done/workflows/diagnose-issues.md:157-182]().

**Sources:** [get-shit-done/workflows/diagnose-issues.md:1-7](), [get-shit-done/templates/debug-subagent-prompt.md:54-66]()

---

## /gsd:audit-uat

The `/gsd:audit-uat` command performs a cross-phase scan of all `*-UAT.md` and `*-VERIFICATION.md` files to identify outstanding issues or coverage gaps.

### Implementation Detail
- **Scanner**: The `cmdAuditUat` function in `bin/lib/uat.cjs` iterates through all phase directories, filtering by milestone if applicable [get-shit-done/bin/lib/uat.cjs:15-35]().
- **Parsing**: It extracts items with `pending`, `skipped`, or `blocked` results from UAT files [get-shit-done/bin/lib/uat.cjs:38-52](), and `human_needed` items from verification files [get-shit-done/bin/lib/uat.cjs:55-72]().
- **Detection**: It can detect "false completion" where a file status is `complete` but still contains `pending` items [get-shit-done/bin/lib/uat.cjs:186-203]().

**Sources:** [get-shit-done/bin/lib/uat.cjs:15-93](), [get-shit-done/bin/lib/uat.cjs:182-205]()

---

## Systematic Debugging (/gsd:debug)

The `/gsd:debug` command provides a standalone interface for the scientific debugging method, utilizing `gsd-debug-session-manager` and `gsd-debugger`.

### Session Management
- **Persistence**: Sessions are stored in `.planning/debug/{slug}.md` [get-shit-done/workflows/debug.md:171-187]().
- **Lifecycle**: Includes subcommands for `list`, `status`, and `continue` to manage long-running investigations across context resets [commands/gsd/debug.md:18-22](), [get-shit-done/workflows/debug.md:33-110]().
- **Isolation**: Supports `worktree` isolation to prevent data loss on protected branches [get-shit-done/workflows/diagnose-issues.md:98-105]().

**Sources:** [commands/gsd/debug.md:1-22](), [get-shit-done/workflows/debug.md:1-12]()

---

## Summary Table of Verification Agents

| Agent Type | Responsibility | Command Context |
| :--- | :--- | :--- |
| `gsd-debugger` | Autonomous root cause investigation | `/gsd:verify-work` (on failure), `/gsd:debug` |
| `gsd-debug-session-manager` | Manages debug checkpoint/continuation loops | `/gsd:debug` |
| `gsd-code-reviewer` | Static analysis of phase diffs vs specs | `/gsd:code-review` |
| `gsd-code-fixer` | Applies intelligent fixes to code review findings | `/gsd:code-review-fix` |
| `gsd-security-auditor` | Verifies threat mitigations in threat register | `/gsd:secure-phase` |

**Sources:** [get-shit-done/workflows/diagnose-issues.md:9-12](), [get-shit-done/workflows/debug.md:8-12](), [agents/gsd-code-fixer.md:1-5]()

---

# Page: Milestone Commands

# Milestone Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3409-phase-remove-force-position.md](.changeset/3409-phase-remove-force-position.md)
- [.changeset/3517-phase-complete-state-staleness.md](.changeset/3517-phase-complete-state-staleness.md)
- [.changeset/fix-3088-milestone-state-fallback-sections.md](.changeset/fix-3088-milestone-state-fallback-sections.md)
- [.changeset/nimble-deer-chatter.md](.changeset/nimble-deer-chatter.md)
- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/milestone-summary.md](commands/gsd/milestone-summary.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [get-shit-done/bin/lib/milestone.cjs](get-shit-done/bin/lib/milestone.cjs)
- [get-shit-done/bin/lib/phase-command-router.cjs](get-shit-done/bin/lib/phase-command-router.cjs)
- [get-shit-done/bin/lib/phases-command-router.cjs](get-shit-done/bin/lib/phases-command-router.cjs)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [get-shit-done/workflows/milestone-summary.md](get-shit-done/workflows/milestone-summary.md)
- [sdk/src/query/phase-lifecycle.test.ts](sdk/src/query/phase-lifecycle.test.ts)
- [sdk/src/query/phase-lifecycle.ts](sdk/src/query/phase-lifecycle.ts)
- [tests/bug-2676-parallel-milestone-phase-complete.test.cjs](tests/bug-2676-parallel-milestone-phase-complete.test.cjs)
- [tests/bug-2684-milestone-complete-version.test.cjs](tests/bug-2684-milestone-complete-version.test.cjs)
- [tests/bug-3517-phase-complete-state-md-staleness.test.cjs](tests/bug-3517-phase-complete-state-md-staleness.test.cjs)
- [tests/discuss-mode.test.cjs](tests/discuss-mode.test.cjs)
- [tests/feat-3251-command-aliases-manifest-coverage.test.cjs](tests/feat-3251-command-aliases-manifest-coverage.test.cjs)
- [tests/milestone-summary.test.cjs](tests/milestone-summary.test.cjs)
- [tests/milestone.test.cjs](tests/milestone.test.cjs)
- [tests/workspace.test.cjs](tests/workspace.test.cjs)

</details>



## Purpose and Scope

This document provides a technical reference for GSD commands that manage the milestone lifecycle: completing milestones, auditing success, planning gap closure, and generating summaries. These commands orchestrate multi-phase state transitions, requirements traceability, and archival operations.

For individual phase management within a milestone, see [Phase Management Commands](4.2). For project initialization, see [Project Initialization Commands](4.1).

---

## Commands Overview

GSD provides commands that manage the transition between major project versions:

| Command | Purpose | Key Operations |
|---------|---------|----------------|
| `/gsd:complete-milestone` | Archive completed milestone, tag release | Archive phases → check requirements → tag git → evolve `PROJECT.md` |
| `/gsd:plan-milestone-gaps` | Create phases to close audit gaps | Group audit gaps → generate fix phases → update traceability |
| `/gsd:milestone-summary` | Generate project overview for onboarding | Read all artifacts → extract decisions → write report |
| `/gsd:audit-milestone` | Audit completion against original intent | Aggregate tech debt → integration check → spawn verifier |

**Sources:** [get-shit-done/bin/lib/milestone.cjs:92-105](), [commands/gsd/audit-milestone.md:14-18](), [commands/gsd/milestone-summary.md:14-19]()

---

## Milestone Lifecycle State Machine

Title: Milestone State Transitions
```mermaid
stateDiagram-v2
    [*] --> NewMilestone: "/gsd:new-milestone"
    
    NewMilestone --> ActivePhases: "ROADMAP.md created"
    
    state ActivePhases {
        [*] --> PhaseN: "discuss/plan/execute/verify"
        PhaseN --> PhaseN_Plus_1: "Internal transition workflow"
    }
    
    ActivePhases --> AuditMilestone: "/gsd:audit-milestone"
    
    state AuditMilestone {
        [*] --> CrossReference
        CrossReference --> IntegrationCheck
        IntegrationCheck --> GapsFound: "Missing requirements"
        IntegrationCheck --> Passed: "All satisfied"
    }
    
    GapsFound --> PlanGaps: "/gsd:plan-milestone-gaps"
    PlanGaps --> ActivePhases: "Execute fix phases"
    
    Passed --> CompleteMilestone: "/gsd:complete-milestone"
    
    state CompleteMilestone {
        [*] --> StatsGathering: "Gather Stats (Git/Phases)"
        StatsGathering --> Archival: "Archive to .planning/milestones/"
        Archival --> Evolution: "Update MILESTONES.md"
        Evolution --> GitOps: "git tag vX.Y"
    }
    
    CompleteMilestone --> NewMilestone: "Start next cycle"
    
    note right of CompleteMilestone
        Uses cmdMilestoneComplete in milestone.cjs
        Updates MILESTONES.md
    end note
```

**Description:** This state machine illustrates the transition from active development to milestone closure. The internal transition workflow handles phase-to-phase progression, while milestone commands handle high-level archival and auditing logic.

**Sources:** [get-shit-done/bin/lib/milestone.cjs:92-181](), [commands/gsd/audit-milestone.md:34-37](), [commands/gsd/new-milestone.md:13-26]()

---

## Complete Milestone

### Command Signature
`/gsd:complete-milestone <version>`

**Logic:** `get-shit-done/bin/lib/milestone.cjs`

### Purpose
Marks a version (v1.0, v2.0) as complete. It creates a historical record in `MILESTONES.md`, archives the roadmap and requirements, and optionally moves phase artifacts to an archive directory. [get-shit-done/bin/lib/milestone.cjs:92-105]()

### Implementation Logic

Title: Implementation Flow for cmdMilestoneComplete
```mermaid
flowchart TD
    Start["/gsd:complete-milestone"] --> Filter["getMilestonePhaseFilter(cwd, version)"]
    Filter --> GatherStats["Scan .planning/phases/ for<br/>SUMMARY.md and PLAN.md"]
    GatherStats --> Extract["extractOneLinerFromBody()"]
    
    Extract --> ArchiveRoadmap["Write .planning/milestones/vX-ROADMAP.md"]
    ArchiveRoadmap --> ArchiveReqs["Write .planning/milestones/vX-REQUIREMENTS.md"]
    
    ArchiveReqs --> ArchivePhases{--archive-phases?}
    ArchivePhases -- Yes --> MoveDirs["Move phases to milestones/vX-phases/"]
    ArchivePhases -- No --> UpdateMilestonesMd["Prepend to MILESTONES.md"]
    
    MoveDirs --> UpdateMilestonesMd
    UpdateMilestonesMd --> UpdateState["stateReplaceField(milestone, next)"]
```

**Description:** The implementation in `milestone.cjs` uses a scoped filter to ensure only phases belonging to the target milestone are processed for statistics. It performs atomic writes and directory moves to ensure state consistency. [get-shit-done/bin/lib/milestone.cjs:107-154]()

**Sources:** [get-shit-done/bin/lib/milestone.cjs:92-181](), [tests/milestone.test.cjs:26-74]()

### Archival Behavior
When a milestone completes, GSD performs the following operations:
1. **ROADMAP.md:** The current roadmap is copied to `.planning/milestones/${version}-ROADMAP.md`. [get-shit-done/bin/lib/milestone.cjs:161-164]()
2. **REQUIREMENTS.md:** Requirements are archived with a "SHIPPED" header to `.planning/milestones/${version}-REQUIREMENTS.md`. [get-shit-done/bin/lib/milestone.cjs:166-171]()
3. **Phase Directories:** If the `--archive-phases` flag is used, phase directories are moved to `.planning/milestones/${version}-phases/`. [get-shit-done/bin/lib/milestone.cjs:183-205](), [tests/milestone.test.cjs:142-176]()
4. **MILESTONES.md:** A new entry is prepended in reverse-chronological order containing phase/plan/task counts and extracted accomplishments. [get-shit-done/bin/lib/milestone.cjs:179-181](), [tests/milestone.test.cjs:76-100]()

**Sources:** [get-shit-done/bin/lib/milestone.cjs:154-205](), [tests/milestone.test.cjs:142-176]()

---

## Milestone Summary

### Command Signature
`/gsd:milestone-summary [version]`

**Workflow:** `get-shit-done/workflows/milestone-summary.md`

### Purpose
Generates a structured, human-friendly project summary from completed milestone artifacts. This is specifically designed for team onboarding, allowing a new contributor to understand the project by reading one document. [commands/gsd/milestone-summary.md:14-19]()

### Data Flow and Artifact Discovery

Title: Milestone Summary Data Flow
```mermaid
flowchart LR
    subgraph "Artifact_Space"
        R["ROADMAP.md"]
        REQ["REQUIREMENTS.md"]
        P["PROJECT.md"]
        PH[".planning/phases/*"]
    end

    subgraph "Code_Entity_Space"
        V["Step_1:_Resolve_Version"] --> Loc["Step_2:_Locate_Artifacts"]
        Loc --> Stats["Step_4:_Gather_Git_Statistics"]
        Stats --> Gen["Step_5:_Generate_Summary_Document"]
    end

    subgraph "Output_Space"
        MS["MILESTONE_SUMMARY-vX.Y.md"]
    end

    R & REQ & P & PH --> Loc
    Gen --> MS
```

**Description:** The command resolves the version from arguments or `STATE.md`, then scans both the active `.planning/` root and the `.planning/milestones/` archive directory for relevant files. It aggregates data into seven sections: Overview, Architecture, Phases Delivered, Requirements Coverage, Key Decisions, Tech Debt, and Getting Started. [tests/milestone-summary.test.cjs:87-109]()

**Sources:** [tests/milestone-summary.test.cjs:47-143](), [commands/gsd/milestone-summary.md:24-32]()

---

## Plan Milestone Gaps

### Command Signature
`/gsd:plan-milestone-gaps`

### Purpose
Automates the creation of phases to close gaps identified during a `/gsd:audit-milestone` run. It reads the `MILESTONE-AUDIT.md` file, groups gaps into logical phases, and updates the roadmap. [commands/gsd/audit-milestone.md:14-18]()

### Execution Steps
1. **Load Audit:** Reads the most recent `.planning/v*-MILESTONE-AUDIT.md`. [commands/gsd/audit-milestone.md:24-32]()
2. **Integration Check:** Spawns an integration checker to analyze cross-phase wiring and tech debt. [commands/gsd/audit-milestone.md:17-18]()
3. **Requirement Coverage:** Verifies requirements coverage against the original intent before routing to gap planning. [commands/gsd/audit-milestone.md:34-37]()

**Sources:** [commands/gsd/audit-milestone.md:1-38]()

---

## Technical Implementation Reference

### Git and Branching
Milestone commands interact with Git to ensure atomic snapshots of shipped work.
- **Git Statistics:** The `milestone-summary` workflow calculates commit counts and timelines. [tests/milestone-summary.test.cjs:112-118]()
- **Atomic Writes:** Requirements updates use `platformWriteSync` to prevent file corruption during multi-requirement updates. [get-shit-done/bin/lib/milestone.cjs:79-81]()

### Key Files and Functions
| Code Entity | File Path | Role |
|------|------|------|
| `cmdMilestoneComplete` | [get-shit-done/bin/lib/milestone.cjs:92]() | Core JS implementation of archival and stats gathering. |
| `cmdRequirementsMarkComplete` | [get-shit-done/bin/lib/milestone.cjs:14]() | Updates `REQUIREMENTS.md` checkboxes and traceability tables. |
| `getMilestonePhaseFilter` | [get-shit-done/bin/lib/milestone.cjs:112]() | Utility to scope operations only to phases in the current milestone. |
| `replaceInCurrentMilestone` | [sdk/src/query/phase-lifecycle.ts:67]() | Ensures roadmap modifications only affect the active milestone section. |
| `readModifyWriteRoadmapMd` | [sdk/src/query/phase-lifecycle.ts:66]() | Atomic read-modify-write for ROADMAP.md with locking. |

**Sources:** [get-shit-done/bin/lib/milestone.cjs:1-181](), [sdk/src/query/phase-lifecycle.ts:60-70]()

---

# Page: Utility Commands

# Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sturdy-moles-bark.md](.changeset/sturdy-moles-bark.md)
- [.changeset/sturdy-rams-forage.md](.changeset/sturdy-rams-forage.md)
- [agents/gsd-user-profiler.md](agents/gsd-user-profiler.md)
- [commands/gsd/ai-integration-phase.md](commands/gsd/ai-integration-phase.md)
- [commands/gsd/cleanup.md](commands/gsd/cleanup.md)
- [commands/gsd/eval-review.md](commands/gsd/eval-review.md)
- [commands/gsd/explore.md](commands/gsd/explore.md)
- [commands/gsd/forensics.md](commands/gsd/forensics.md)
- [commands/gsd/help.md](commands/gsd/help.md)
- [commands/gsd/inbox.md](commands/gsd/inbox.md)
- [commands/gsd/plan-review-convergence.md](commands/gsd/plan-review-convergence.md)
- [commands/gsd/review-backlog.md](commands/gsd/review-backlog.md)
- [commands/gsd/spec-phase.md](commands/gsd/spec-phase.md)
- [commands/gsd/ultraplan-phase.md](commands/gsd/ultraplan-phase.md)
- [commands/gsd/workstreams.md](commands/gsd/workstreams.md)
- [get-shit-done/bin/lib/workstream.cjs](get-shit-done/bin/lib/workstream.cjs)
- [get-shit-done/references/workstream-flag.md](get-shit-done/references/workstream-flag.md)
- [get-shit-done/workflows/cleanup.md](get-shit-done/workflows/cleanup.md)
- [get-shit-done/workflows/explore.md](get-shit-done/workflows/explore.md)
- [get-shit-done/workflows/forensics.md](get-shit-done/workflows/forensics.md)
- [get-shit-done/workflows/help/modes/brief.md](get-shit-done/workflows/help/modes/brief.md)
- [get-shit-done/workflows/help/modes/default.md](get-shit-done/workflows/help/modes/default.md)
- [get-shit-done/workflows/help/modes/full.md](get-shit-done/workflows/help/modes/full.md)
- [get-shit-done/workflows/help/modes/topic.md](get-shit-done/workflows/help/modes/topic.md)
- [get-shit-done/workflows/next.md](get-shit-done/workflows/next.md)
- [tests/bug-2836-audit-open-summary-uat-drift.test.cjs](tests/bug-2836-audit-open-summary-uat-drift.test.cjs)
- [tests/bug-2950-stale-command-refs.test.cjs](tests/bug-2950-stale-command-refs.test.cjs)
- [tests/bug-2954-help-md-slash-command-stubs.test.cjs](tests/bug-2954-help-md-slash-command-stubs.test.cjs)
- [tests/bug-3212-execute-phase-stall-safe-resume.test.cjs](tests/bug-3212-execute-phase-stall-safe-resume.test.cjs)
- [tests/explore-command.test.cjs](tests/explore-command.test.cjs)
- [tests/forensics.test.cjs](tests/forensics.test.cjs)
- [tests/gsd-tools-path-refs.test.cjs](tests/gsd-tools-path-refs.test.cjs)
- [tests/next-safety-gates.test.cjs](tests/next-safety-gates.test.cjs)
- [tests/workstream.test.cjs](tests/workstream.test.cjs)

</details>



This page documents GSD's utility commands that support the core development workflow. These commands provide project navigation, configuration management, system maintenance, exploratory prototyping, and debugging capabilities.

For core workflow commands (initialization, planning, execution, verification), see sections [4.1]() through [4.6](). For advanced features like Quick Mode and auto-advance, see [8.4]() and [8.7]().

---

## Overview

Utility commands fall into several functional categories:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Navigation** | `/gsd:progress`, `/gsd:help`, `/gsd:next` | Determine current position and available actions. |
| **Exploration** | `/gsd:spike`, `/gsd:sketch`, `/gsd:explore`, `/gsd:scan` | Rapid feasibility validation, UI prototyping, and Socratic ideation. |
| **Configuration** | `/gsd:settings`, `/gsd:workstreams`, `/gsd:update` | Adjust model profiles, workflow toggles, and manage parallel workstreams. |
| **Maintenance** | `/gsd:health`, `/gsd:forensics`, `/gsd:session-report`, `/gsd:docs-update` | Validate integrity, investigate failures, and sync documentation. |
| **Review & Knowledge** | `/gsd:review`, `/gsd:note`, `/gsd:plant-seed`, `/gsd:add-tests` | Knowledge management and retroactive test/doc coverage. |
| **Execution Control** | `/gsd:pause-work`, `/gsd:resume-work` | Manage session continuity and handoffs via structured state. |
| **Debugging** | `/gsd:debug`, `/gsd:stats` | Systematic investigation and metric tracking. |

Sources: [get-shit-done/workflows/next.md:1-4](), [get-shit-done/workflows/forensics.md:3-9](), [commands/gsd/workstreams.md:1-8](), [commands/gsd/help.md:1-9]()

---

## Command Routing Architecture

Utility commands follow the **Thin Orchestrator** pattern, delegating logic to the `gsd-tools.cjs` CLI (via the SDK) or specialized workflow files. v1.41+ introduces a two-stage hierarchical routing system (Namespace Meta-Skills) to reduce cold-start overhead.

Title: Utility Command Routing Logic
```mermaid
graph TB
    subgraph "User Interface"
        User["/gsd:progress<br/>/gsd:workstreams<br/>/gsd:forensics<br/>/gsd:next"]
    end
    
    subgraph "Command Definitions (commands/gsd/)"
        ProgressCmd["progress.md"]
        WorkstreamsCmd["workstreams.md"]
        ForensicsCmd["forensics.md"]
        NextCmd["(progress.md --next)"]
    end
    
    subgraph "Workflow Engine (get-shit-done/workflows/)"
        ProgressWF["progress.md"]
        WorkstreamsLib["bin/lib/workstream.cjs"]
        ForensicsWF["forensics.md"]
        NextWF["next.md"]
    end
    
    subgraph "Logic & State Layer"
        SDK["@gsd-build/sdk<br/>(gsd-sdk query)"]
        GSDTools["bin/gsd-tools.cjs"]
        WorkstreamAudit["bin/lib/workstream-inventory.cjs"]
    end
    
    User --> ProgressCmd & WorkstreamsCmd & ForensicsCmd
    ProgressCmd --> ProgressWF
    WorkstreamsCmd --> WorkstreamsLib
    ForensicsCmd --> ForensicsWF
    ProgressCmd -- "--next" --> NextWF
    
    ProgressWF --> SDK
    NextWF --> SDK
    WorkstreamsLib --> WorkstreamAudit
    SDK --> GSDTools
```

Sources: [commands/gsd/help.md:18-28](), [get-shit-done/workflows/next.md:12-18](), [commands/gsd/workstreams.md:30-66](), [get-shit-done/bin/lib/workstream.cjs:11-23]()

---

## Navigation & Progress

### `/gsd:progress`
Provides situational awareness by summarizing recent work and identifying the current project position. It is the primary entry point for determining "what's next."

### `/gsd:next`
Detects current project state and automatically advances to the next logical GSD workflow step [get-shit-done/workflows/next.md:1-4](). It enforces **Safety Gates** to prevent advancing if there are unresolved checkpoints, error states, or unchecked verification failures [get-shit-done/workflows/next.md:37-84]().

**Safety Gates Implementation**:
- **Gate 1**: Checks for `.planning/.continue-here.md` (unresolved checkpoints) [get-shit-done/workflows/next.md:44-59]().
- **Gate 2**: Checks `STATE.md` for `status: error` or `status: failed` [get-shit-done/workflows/next.md:61-71]().
- **Gate 3**: Checks for `FAIL` items in `VERIFICATION.md` [get-shit-done/workflows/next.md:73-83]().

**Prior-phase Completeness Scan**:
Before advancing, `/gsd:next` scans all preceding phases for "hollow artifacts":
1. **Plans without summaries**: `PLAN.md` exists but no matching `SUMMARY.md` [get-shit-done/workflows/next.md:89-89]().
2. **Unchecked failures**: `VERIFICATION.md` has `FAIL` items without overrides [get-shit-done/workflows/next.md:90-90]().
3. **Stalled discussion**: `CONTEXT.md` exists but no plans were generated [get-shit-done/workflows/next.md:91-91]().

Users can choose to [S]top, [F]orce, or [C]ontinue by deferring items to the `## Backlog` in `ROADMAP.md` using the `999.x` numbering scheme [get-shit-done/workflows/next.md:115-127]().

Sources: [get-shit-done/workflows/next.md:1-195](), [tests/next-safety-gates.test.cjs:26-155]()

---

## Parallel Workstreams

### `/gsd:workstreams`
Enables parallel milestone work by scoping `ROADMAP.md`, `STATE.md`, and `phases/` into `.planning/workstreams/{name}/` directories [get-shit-done/bin/lib/workstream.cjs:4-9]().

**Resolution Priority**:
GSD resolves the active workstream using the following hierarchy [get-shit-done/references/workstream-flag.md:10-14]():
1. `--ws <name>` flag (Explicit)
2. `GSD_WORKSTREAM` environment variable
3. Session-scoped pointer (keyed by `GSD_SESSION_KEY`, `TTY`, etc.)
4. `.planning/active-workstream` (Legacy shared fallback)

**Session Isolation**:
To prevent concurrent sessions from overwriting each other's state, GSD uses session-scoped pointers stored in temp storage [get-shit-done/references/workstream-flag.md:18-25]().

Title: Workstream Directory Structure
```mermaid
graph TD
    Root[".planning/"] --> Shared["Shared (PROJECT.md, config.json)"]
    Root --> WS["workstreams/"]
    WS --> WSA["feature-a/"]
    WS --> WSB["feature-b/"]
    
    subgraph "Workstream Scope"
        WSA --> StateA["STATE.md"]
        WSA --> RoadmapA["ROADMAP.md"]
        WSA --> PhasesA["phases/"]
    end
```

Sources: [get-shit-done/bin/lib/workstream.cjs:1-73](), [get-shit-done/references/workstream-flag.md:1-112](), [tests/workstream.test.cjs:74-166]()

---

## Maintenance & Forensics

### `/gsd:forensics`
A post-mortem investigation tool for failed or stuck workflows. It performs a read-only analysis of git history, `.planning/` artifacts, and file system state [get-shit-done/workflows/forensics.md:3-9]().

**Anomaly Detection Patterns**:
- **Stuck Loop**: Detects if the same file appears in 3+ consecutive commits [get-shit-done/workflows/forensics.md:96-108]().
- **Missing Artifacts**: Identifies phases missing `PLAN.md`, `SUMMARY.md`, or `VERIFICATION.md` [get-shit-done/workflows/forensics.md:109-117]().
- **Partial-plan Drift**: Detects production commits without a matching `SUMMARY.md` [get-shit-done/workflows/forensics.md:118-128]().
- **Abandoned Work**: Flags long time gaps between the last commit and `STATE.md` mid-execution status [get-shit-done/workflows/forensics.md:130-141]().

The command produces a structured report in `.planning/forensics/report-{timestamp}.md` with confidence levels (HIGH/MEDIUM/LOW) for each finding [get-shit-done/workflows/forensics.md:167-227]().

### `/gsd:help`
Provides a multi-tier help system [commands/gsd/help.md:8-16]():
- `--brief`: One-line refresher.
- Default: One-page tour.
- `--full`: Complete reference (canonical command list).
- `<topic>`: Scoped lookup for a specific command or concept.

Sources: [get-shit-done/workflows/forensics.md:1-240](), [commands/gsd/forensics.md:1-58](), [commands/gsd/help.md:1-29](), [tests/forensics.test.cjs:70-184]()

---

## Exploratory Commands

### `/gsd:spike` & `/gsd:sketch`
Enable rapid feasibility validation and UI prototyping without requiring `/gsd:new-project`.
- **Spike**: Validates technical assumptions via risk-ordered decomposition.
- **Sketch**: Generates HTML mockups and CSS variants for UI exploration.
- **Wrap-up**: Commands like `/gsd:spike-wrap-up` package findings into the local `.planning/` context for use in future `discuss-phase` steps.

### `/gsd:explore`
Provides Socratic ideation to help refine ambiguous requirements or architectural directions before formal planning begins.

### `/gsd:scan`
Performs lightweight codebase assessment to identify technical debt or graduation readiness (moving a spike into a formal project).

Sources: [get-shit-done/workflows/next.md:137-158](), [commands/gsd/help.md:9-16]()

---

# Page: Workflows Deep Dive

# Workflows Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)

</details>



## Purpose and Scope

This document explains the workflow orchestration system in GSD, covering how workflows coordinate multi-agent execution, manage state, handle checkpoints, and chain together. For detailed step-by-step breakdowns of individual workflows, see the sub-pages:

- New project initialization: [New Project Setup Workflow](#5.1)
- Phase discussion and context gathering: [Discuss Phase Workflow](#5.2)
- Phase planning with research and verification: [Plan Phase Workflow](#5.3)
- Wave-based plan execution: [Execute Phase Workflow](#5.4)
- Goal-backward verification: [Verification Workflow](#5.5)
- Milestone archival and PROJECT.md evolution: [Milestone Completion Workflow](#5.6)
- Session resumption: [Progress and Resume Workflows](#5.7)
- AI design contract and evaluation: [AI Integration Phase Workflow](#5.8)

For agent-specific implementation details, see [Agent Reference](#6).

---

## Workflow Architecture Overview

### Workflow Lifecycle and Relationships

**Diagram: Core Workflow Relationships**

```mermaid
graph TB
    subgraph "Project Initialization"
        NewProject["new-project.md<br/>(gsd:new-project)"]
        NewMilestone["new-milestone.md<br/>(gsd:new-milestone)"]
    end
    
    subgraph "Phase Development Cycle"
        Discuss["discuss-phase.md<br/>(gsd:discuss-phase)"]
        AIPhase["ai-integration-phase.md<br/>(gsd:ai-integration-phase)"]
        Plan["plan-phase.md<br/>(gsd:plan-phase)"]
        Execute["execute-phase.md<br/>(gsd:execute-phase)"]
        Verify["verify-phase.md<br/>(gsd:verify-work)"]
        Transition["transition.md<br/>(internal)"]
    end
    
    subgraph "Milestone Completion"
        Audit["audit-milestone.md<br/>(gsd:audit-milestone)"]
        Complete["complete-milestone.md<br/>(gsd:complete-milestone)"]
    end
    
    subgraph "Resumption"
        Resume["progress.md<br/>(gsd:progress)"]
    end
    
    NewProject -->|"creates ROADMAP"| Discuss
    NewMilestone -->|"adds phases"| Discuss
    
    Discuss -->|"creates CONTEXT.md"| AIPhase
    AIPhase -->|"creates AI-SPEC.md"| Plan
    Discuss -.->|"standard flow"| Plan
    
    Plan -->|"creates PLAN.md files"| Execute
    Execute -->|"creates SUMMARY.md files"| Verify
    Verify -->|"if passed"| Transition
    Verify -->|"if gaps_found"| Plan
    
    Transition -->|"if more phases"| Discuss
    Transition -->|"if last phase"| Complete
    
    Complete -->|"archives milestone"| NewMilestone
    
    Resume -->|"routes to"| Discuss
    Resume -->|"routes to"| Plan
    Resume -->|"routes to"| Execute
```

**Key Characteristics:**

- **Linear flow with feedback loops**: `discuss` → `plan` → `execute` → `verify` forms the core cycle. [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:2-3]()
- **Verification gates**: `verify-phase.md` and `progress.md` identify gaps and outstanding verification debt. [get-shit-done/workflows/progress.md:153-164](), [get-shit-done/workflows/transition.md:77-88]()
- **Transition boundaries**: Handled by internal routing logic in `progress.md` or the `transition.md` internal workflow. [get-shit-done/workflows/progress.md:138-203](), [get-shit-done/workflows/transition.md:161-178]()
- **Resumption entry points**: `progress.md` (via `/gsd:progress`) and `resume-project.md` route to any stage based on `STATE.md`. [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/resume-project.md:9-11]()

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:1-3](), [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/transition.md:29-35]()

---

## Common Workflow Patterns

### Initialization Pattern

All workflows follow a standardized initialization sequence using `gsd-sdk query init` commands to load context without bloat. [get-shit-done/workflows/execute-phase.md:66-72](), [get-shit-done/workflows/plan-phase.md:30-34](), [get-shit-done/workflows/discuss-phase.md:111-115]()

**Diagram: Initialization Flow**

```mermaid
graph LR
    Workflow["Workflow Starts"]
    Init["Call gsd-sdk query init"]
    Parse["Parse JSON Response"]
    LoadFiles["Read Required Files"]
    Proceed["Execute Workflow Logic"]
    
    Workflow --> Init
    Init -->|"returns @file: or JSON"| Parse
    Parse --> LoadFiles
    LoadFiles --> Proceed
    
    Init -->|"includes"| Context["phase_dir<br/>phase_number<br/>has_plans<br/>state_path<br/>config values"]
```

**Implementation Pattern:**

```bash
# Standard initialization block (appears in all workflows)
INIT=$(gsd-sdk query init.execute-phase "${PHASE_ARG}")
if [[ "$INIT" == @file:* ]]; then INIT=$(cat "${INIT#@file:}"); fi
```

The init command returns a JSON object containing metadata, paths, and model configurations. [get-shit-done/workflows/execute-phase.md:74-78](), [get-shit-done/workflows/plan-phase.md:48-53](), [get-shit-done/workflows/discuss-phase.md:117-120]()

**Sources:** [get-shit-done/workflows/execute-phase.md:65-92](), [get-shit-done/workflows/plan-phase.md:29-55](), [get-shit-done/workflows/discuss-phase.md:108-120]()

---

### Orchestrator Pattern

Workflows use a **thin orchestrator** that coordinates agent execution without loading massive file contents into the main context. [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/plan-phase.md:31-32]()

**Diagram: Thin Orchestrator Architecture**

```mermaid
graph TB
    subgraph "Orchestrator Context (Lean)"
        Workflow["plan-phase.md or<br/>execute-phase.md"]
        Paths["File paths only<br/>(no content)"]
        Init["Init JSON<br/>(metadata)"]
    end
    
    subgraph "Agent Spawning"
        Workflow -->|"spawns via Task()"| Agent1["gsd-planner<br/>(fresh context)"]
        Workflow -->|"spawns via Task()"| Agent2["gsd-executor<br/>(fresh context)"]
    end
    
    subgraph "Agent Context Loading"
        Agent1 -->|"reads explicitly"| Files1["ROADMAP.md<br/>CONTEXT.md"]
        Agent2 -->|"reads explicitly"| Files2["PLAN.md<br/>STATE.md"]
    end
    
    subgraph "Output Artifacts"
        Agent1 -->|"writes"| Output1["PLAN.md files"]
        Agent2 -->|"writes"| Output2["SUMMARY.md<br/>code changes"]
    end
```

**Key Principles:**

1. **Orchestrator never loads file contents**: Uses `@file` references or passes paths to minimize static overhead. [get-shit-done/workflows/plan-phase.md:31-32](), [get-shit-done/workflows/execute-plan.md:29-35]()
2. **Agents load their own context**: Each agent reads files using the Read tool as instructed by the orchestrator. [get-shit-done/workflows/execute-plan.md:122-132]()
3. **Adaptive Context Enrichment**: If `CONTEXT_WINDOW >= 500000`, subagents receive richer historical context (e.g., prior phase `CONTEXT.md` and `SUMMARY.md`). [get-shit-done/workflows/execute-phase.md:111-120](), [get-shit-done/workflows/plan-phase.md:46-47]()
4. **No context bleed**: Orchestrator and agents maintain separate contexts to preserve quality and stay within token budgets. [get-shit-done/workflows/execute-phase.md:1-7]()

**Sources:** [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/plan-phase.md:31-46](), [get-shit-done/workflows/execute-plan.md:29-35]()

---

### Agent Spawning Protocol

Workflows delegate work to specialized agents using the `Agent()` or `Task()` tool. [get-shit-done/workflows/execute-phase.md:11-12](), [get-shit-done/workflows/plan-phase.md:15-21]()

**Diagram: Agent Spawning and Return Protocol**

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant T as Task API
    participant A as Agent (gsd-executor)
    participant F as File System
    
    O->>T: Task(subagent_type="gsd-executor", prompt="...")
    T->>A: Spawn with fresh context
    A->>F: Read PLAN.md
    A->>F: Execute Tasks
    A->>F: Write SUMMARY.md
    A->>T: Return status
    T->>O: Agent completed
    O->>O: Verify via filesystem/git
```

**Runtime Compatibility:**
- **Claude Code**: Uses `Agent(subagent_type="gsd-executor", ...)` which blocks until complete. [get-shit-done/workflows/execute-phase.md:11-11]()
- **Copilot**: Defaults to sequential inline execution because subagent completion signals are unreliable. [get-shit-done/workflows/execute-phase.md:12-16](), [get-shit-done/workflows/execute-plan.md:82-83]()

**Sources:** [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/execute-plan.md:80-92]()

---

### State and Routing

The `/gsd:progress` command (implemented in `progress.md`) serves as the central router for the development lifecycle. [get-shit-done/workflows/progress.md:1-2]()

**Diagram: Routing Logic**

```mermaid
graph TD
    Start["/gsd:progress"] --> CheckState{"PLAN.md vs SUMMARY.md?"}
    CheckState -->|"summaries < plans"| RouteA["Route A: Execute Plan"]
    CheckState -->|"plans = 0"| RouteB["Route B: Plan Phase"]
    CheckState -->|"UAT gaps > 0"| RouteE["Route E: Fix Gaps"]
    CheckState -->|"summaries = plans"| RouteD["Route D: Complete Phase"]
```

**State Synchronization Points:**
- **Discussion**: Creates `CONTEXT.md` to lock decisions. [get-shit-done/workflows/discuss-phase.md:37-42](), [get-shit-done/templates/context.md:5-5]()
- **Planning**: Generates `PLAN.md` files for execution. [get-shit-done/workflows/plan-phase.md:2-3]()
- **Execution**: Produces `SUMMARY.md` and updates `STATE.md`. [get-shit-done/workflows/execute-plan.md:2-3]()

**Sources:** [get-shit-done/workflows/progress.md:138-203](), [get-shit-done/workflows/discuss-phase.md:37-44](), [get-shit-done/workflows/execute-plan.md:2-3]()

---

### Namespace Meta-Skills

Introduced in v1.40, namespace meta-skills act as hierarchical routers to reduce the cold-start token overhead of listing all available tools. [docs/ARCHITECTURE.md:123-128](), [docs/COMMANDS.md:17-31]()

| Namespace | Command | Purpose |
|-----------|---------|---------|
| Phase Pipeline | `/gsd-workflow` | Routes to discuss, plan, execute, verify, etc. [docs/COMMANDS.md:23-23]() |
| Quality Gates | `/gsd-quality` | Routes to code-review, debug, audit, security, ui. [docs/COMMANDS.md:25-25]() |
| Management | `/gsd-manage` | Routes to config, update, ship, workstreams. [docs/COMMANDS.md:27-27]() |

**Sources:** [docs/ARCHITECTURE.md:123-131](), [docs/COMMANDS.md:17-31]()

---

## Workflow Orchestration & Chaining

### Auto-Advance Chain Mechanics

Workflows can be chained using the `--auto` flag or the `workflow.discuss_mode: "auto"` configuration. [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/execute-phase.md:127-133]()

**Chain Management:**
- **Manual invocation**: Clears the `_auto_chain_active` flag to prevent unwanted jumps from previous interrupted runs. [get-shit-done/workflows/execute-phase.md:130-132]()
- **Auto mode**: Automatically selects gray areas and advances to the next phase without manual confirmation. [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/transition.md:103-114]()

**Sources:** [get-shit-done/workflows/execute-phase.md:127-133](), [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/transition.md:103-114]()

---

### Interactive vs. Autonomous Modes

GSD supports different execution patterns based on user preference and environment.

| Mode | Trigger | Behavior |
|------|---------|----------|
| **Autonomous** | Default / `--auto` | Orchestrator spawns subagents; minimal user interaction. [get-shit-done/workflows/execute-plan.md:90-90]() |
| **Interactive** | Default in Copilot | Executes plans **inline** (no subagents) with user checkpoints. [get-shit-done/workflows/execute-phase.md:12-16](), [get-shit-done/workflows/execute-plan.md:82-82]() |
| **Text Mode** | `--text` | Replaces TUI menus with numbered lists for remote sessions. [get-shit-done/workflows/discuss-phase.md:101-102](), [get-shit-done/workflows/plan-phase.md:44-44]() |

**Sources:** [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/discuss-phase.md:95-102](), [get-shit-done/workflows/execute-plan.md:80-92]()

---

### Quick Mode Workflow

The `/gsd:quick` command allows for ad-hoc task execution while maintaining GSD quality guarantees like atomic commits and state tracking. [get-shit-done/workflows/quick.md:1-2]()

**Quick Mode Variations:**
- **Full Mode (`--full`)**: Enables discussion, research, plan-checking, and verification. [get-shit-done/workflows/quick.md:4-4]()
- **Validate Mode (`--validate`)**: Enables plan-checking and post-execution verification only. [get-shit-done/workflows/quick.md:6-6]()
- **PRD Express Path**: Using `/gsd:plan-phase --prd <path>` allows skipping the discussion phase by extracting requirements directly from a document. [get-shit-done/workflows/plan-phase.md:107-130]()

**Sources:** [get-shit-done/workflows/quick.md:1-13](), [get-shit-done/workflows/plan-phase.md:107-130]()

---

## Checkpoint System

Checkpoints are stops in execution where the user must intervene or verify work. [get-shit-done/workflows/execute-plan.md:86-93]()

**Diagram: Checkpoint Routing**

```mermaid
graph LR
    Exec["Executor"] --> Check{"Checkpoint?"}
    Check -->|"None"| PatternA["Pattern A: Autonomous"]
    Check -->|"Verify-only"| PatternB["Pattern B: Segmented"]
    Check -->|"Decision"| PatternC["Pattern C: Main Context"]
```

**Checkpoint Types:**
- **human-verify**: User checks the work; executor stops and returns details. [get-shit-done/workflows/execute-plan.md:91-91]()
- **decision**: Requires a choice in the main orchestrator context. [get-shit-done/workflows/execute-plan.md:92-92]()
- **human-action**: Manual step required before continuing. [get-shit-done/workflows/execute-plan.md:92-92]()

**Sources:** [get-shit-done/workflows/execute-plan.md:86-101](), [get-shit-done/workflows/execute-plan.md:122-132]()

---

## Individual Workflow References

For detailed step-by-step documentation of each workflow:

- **[New Project Setup Workflow](#5.1)**: Questioning flow, requirements extraction, roadmap generation.
- **[Discuss Phase Workflow](#5.2)**: Gray area detection, interactive questioning, `CONTEXT.md` generation. [get-shit-done/workflows/discuss-phase.md:1-5]()
- **[Plan Phase Workflow](#5.3)**: Research spawning, planner agent, plan-checker verification loop, and PRD Express Path. [get-shit-done/workflows/plan-phase.md:1-3]()
- **[Execute Phase Workflow](#5.4)**: Wave-based parallel execution, dependency analysis, and runtime-specific compatibility. [get-shit-done/workflows/execute-phase.md:1-7]()
- **[Verification Workflow](#5.5)**: Goal-backward methodology, UAT, and gap detection. [get-shit-done/workflows/progress.md:153-164]()
- **[Milestone Completion Workflow](#5.6)**: Archiving process, release tagging, and milestone transitions. [get-shit-done/workflows/complete-milestone.md:1-5]()
- **[Progress and Resume Workflows](#5.7)**: Routing logic, pause-work handoffs, and resume-work restoration. [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/resume-project.md:9-11]()
- **[AI Integration Phase Workflow](#5.8)**: Design contract generation (`AI-SPEC.md`) via framework selection, domain research, and evaluation planning.

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:1-3](), [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/complete-milestone.md:1-5]()

---

# Page: New Project Setup Workflow

# New Project Setup Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)

</details>



## Purpose and Scope

This page details the internal mechanics of the `/gsd:new-project` command workflow, covering the sequential flow: questioning → research (optional) → requirements → roadmap generation. This workflow is the "unified initialization" path that establishes the foundational project artifacts, configuration, and state required for all subsequent development. It is designed to take a project from a raw idea to a structured, ready-for-execution roadmap in a single pass.

For information about the overall development lifecycle after project initialization, see [3.2. Development Lifecycle](). For configuration file formats, see [7.8. Configuration Files]().

---

## Workflow Overview

The new-project workflow initializes a GSD-managed project through a multi-step process. It handles both greenfield (new) and brownfield (existing code) projects, adapting its questioning and mapping strategy accordingly.

**Workflow Execution Diagram**

```mermaid
graph TD
    Start(["/gsd:new-project invoked"]) --> Setup["Step 1: Setup Checks<br/>gsd-sdk query init.new-project"]
    Setup --> CheckMode{Mode?}
    
    CheckMode -->|"Manual"| Brownfield{"Step 2: Existing code?"}
    CheckMode -->|"--auto"| AutoConfig["Step 2a: Auto Config<br/>Collect granularity/git/models"]
    
    Brownfield -->|"Yes"| MapOffer["Offer /gsd:map-codebase"]
    MapOffer -->|"Accepted"| RunMap["/gsd:map-codebase"]
    MapOffer -->|"Skipped"| Q1["Phase 1: Questioning"]
    
    AutoConfig --> ValidateIdea{"Idea doc<br/>referenced?"}
    ValidateIdea -->|"No"| Error[["Error: --auto requires<br/>@ referenced idea doc"]]
    ValidateIdea -->|"Yes"| Q1
    
    Q1 --> ConfigGen["Build config.json"]
    ConfigGen --> ProjectGen["Generate PROJECT.md"]
    ProjectGen --> StateInit["Initialize STATE.md"]
    
    StateInit --> ResearchCheck{Research<br/>enabled?}
    
    ResearchCheck -->|"Yes"| R1["Phase 2: Domain Research"]
    ResearchCheck -->|"No"| Req1["Phase 3: Requirements"]
    
    R1 --> SpawnResearchers["Spawn gsd-project-researcher<br/>& gsd-research-synthesizer"]
    SpawnResearchers --> ResearchDocs["Write .planning/research/*.md"]
    ResearchDocs --> Req1
    
    Req1 --> ReqAnalysis["Analyze scope boundaries"]
    Req1 --> ReqStructure["Generate REQUIREMENTS.md"]
    ReqStructure --> ReqCommit["Git commit: requirements"]
    
    ReqCommit --> Roadmap1["Phase 4: Roadmap Generation"]
    Roadmap1 --> SpawnRoadmapper["Spawn gsd-roadmapper"]
    SpawnRoadmapper --> RoadmapStructure["Generate ROADMAP.md"]
    RoadmapStructure --> RoadmapCommit["Git commit: roadmap"]
    
    RoadmapCommit --> Complete[["Project initialized<br/>Next: /gsd:plan-phase 1"]]
```

**Sources:** [commands/gsd/new-project.md:21-33](), [get-shit-done/workflows/new-project.md:53-81](), [get-shit-done/workflows/new-project.md:140-182]()

---

## Phase 1: Questioning and Configuration

The workflow begins by gathering project context. This phase establishes the project's vision, constraints, and technical preferences.

### Questioning and Brownfield Detection
The workflow executes `gsd-sdk query init.new-project` to detect if the directory contains existing code (package files, git history, etc.) [get-shit-done/workflows/new-project.md:57-67](). If existing code is found without a codebase map, the system triggers the "Brownfield Offer" [get-shit-done/workflows/new-project.md:114-139]().

### Configuration Logic
The workflow prompts the user for core settings including granularity, parallel execution, and git tracking [get-shit-done/workflows/new-project.md:148-179](). These choices determine how the `config.json` is populated via the `buildNewProjectConfig` function [get-shit-done/bin/lib/config.cjs:124-171]().

| Setting Group | Key Questions | Description |
|:--- |:--- |:--- |
| **Granularity** | Coarse, Standard, Fine | Determines how finely scope is sliced into phases [get-shit-done/workflows/new-project.md:151-159]() |
| **Execution** | Parallel, Sequential | Toggles whether independent plans run simultaneously [get-shit-done/workflows/new-project.md:161-168]() |
| **Git Tracking** | Yes, No | Determines if `.planning/` is tracked in version control [get-shit-done/workflows/new-project.md:170-177]() |
| **Research** | Yes, No | Toggles domain research before roadmap generation [get-shit-done/workflows/new-project.md:186-193]() |

**Sources:** [get-shit-done/workflows/new-project.md:140-193](), [commands/gsd/new-project.md:24-30](), [get-shit-done/bin/lib/config.cjs:111-124]()

---

## Phase 2: Domain Research

If research is enabled, the orchestrator spawns parallel research agents to answer "What does this domain ecosystem look like?" [get-shit-done/workflows/new-project.md:11]().

### Research Agent Roles
1. **`gsd-project-researcher`**: Investigates project-level technical decisions and domain ecosystem [get-shit-done/workflows/new-project.md:11](). It uses tools like `Brave Search`, `Exa`, and `Firecrawl` to verify ecosystem findings [agents/gsd-project-researcher.md:126-165]().
2. **`gsd-research-synthesizer`**: Synthesizes findings from parallel research agents to provide a unified technical recommendation for the roadmap [get-shit-done/workflows/new-project.md:12]().

**Sources:** [get-shit-done/workflows/new-project.md:9-14](), [agents/gsd-project-researcher.md:1-12]()

---

## Phase 3: Requirements and Phase 4: Roadmap

The final phases translate vision and research into executable structures.

### REQUIREMENTS.md
The orchestrator generates `.planning/REQUIREMENTS.md`. This file contains scoped requirements with unique IDs (REQ-IDs), ensuring 100% coverage of the user's vision [get-shit-done/workflows/new-milestone.md:3]().

### ROADMAP.md and gsd-roadmapper
The `gsd-roadmapper` agent is spawned to create the phased execution plan [get-shit-done/workflows/new-project.md:13]().
- **Phased Execution**: It decomposes the requirements into logical phases based on dependencies [agents/gsd-roadmapper.md:171-199]().
- **Goal-Backward Criteria**: It derives 2-5 observable success criteria per phase to ensure verifiable outcomes [agents/gsd-roadmapper.md:104-125]().
- **State Initialization**: It initializes `STATE.md` via `gsd-sdk query state.milestone-switch` to track project memory [get-shit-done/workflows/new-milestone.md:174-184]().

**Sources:** [get-shit-done/workflows/new-project.md:13-14](), [get-shit-done/workflows/new-milestone.md:3-5](), [agents/gsd-roadmapper.md:14-44]()

---

## Workflow Modes: Manual vs. Auto

### Manual Mode
The default interactive flow where GSD uses `AskUserQuestion` (or `vscode_askquestions` in Copilot) to confirm every major artifact (Project vision, Config, Requirements, Roadmap) [commands/gsd/new-project.md:12-14]().

### Auto Mode (`--auto`)
Triggered by the `--auto` flag, this mode is designed for rapid initialization [get-shit-done/workflows/new-project.md:18-32]().
- **Requirement**: Must provide an idea document (e.g., `/gsd:new-project --auto @prd.md`) [get-shit-done/workflows/new-project.md:33-49]().
- **Logic**: Skips brownfield mapping offer, skips deep questioning, and auto-approves requirements and roadmap with smart defaults [get-shit-done/workflows/new-project.md:22-31]().

---

## Code Entity Mapping

The following diagram bridges the workflow logic to specific code entities and files.

```mermaid
graph LR
    subgraph "CLI Entry"
        CMD["/gsd:new-project"]
    end

    subgraph "Orchestration (Natural Language)"
        WF["workflows/new-project.md"]
    end

    subgraph "Logic & State (Code Space)"
        SDK["gsd-sdk query init.new-project"]
        STATE_CMD["gsd-sdk query state.milestone-switch"]
        CONFIG_BUILDER["buildNewProjectConfig in config.cjs"]
    end

    subgraph "Specialized Agents"
        RESEARCHER["gsd-project-researcher"]
        SYNTH["gsd-research-synthesizer"]
        ROADMAPPER["gsd-roadmapper"]
        MAPPER["gsd-codebase-mapper"]
    end

    subgraph "Artifacts"
        PROJ_FILE[".planning/PROJECT.md"]
        STATE_FILE[".planning/STATE.md"]
        ROAD_FILE[".planning/ROADMAP.md"]
        CONFIG_FILE[".planning/config.json"]
    end

    CMD --> WF
    WF --> SDK
    WF --> STATE_CMD
    WF --> CONFIG_BUILDER
    WF --> RESEARCHER
    WF --> SYNTH
    WF --> ROADMAPPER
    WF --> MAPPER
    
    WF --> PROJ_FILE
    ROADMAPPER --> ROAD_FILE
    STATE_CMD --> STATE_FILE
    CONFIG_BUILDER --> CONFIG_FILE
```

**Sources:** [get-shit-done/workflows/new-project.md:57-65](), [get-shit-done/workflows/new-milestone.md:174-184](), [get-shit-done/workflows/new-project.md:9-14](), [get-shit-done/bin/lib/config.cjs:124-171]()

---

# Page: Discuss Phase Workflow

# Discuss Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/autonomous.md](commands/gsd/autonomous.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/autonomous-smart-discuss.md](get-shit-done/references/autonomous-smart-discuss.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/copilot-instructions.md](get-shit-done/templates/copilot-instructions.md)
- [get-shit-done/workflows/autonomous.md](get-shit-done/workflows/autonomous.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/do.md](get-shit-done/workflows/do.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/help.md](get-shit-done/workflows/help.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [tests/autonomous-decomposition.test.cjs](tests/autonomous-decomposition.test.cjs)
- [tests/autonomous-interactive.test.cjs](tests/autonomous-interactive.test.cjs)
- [tests/autonomous-to-flag.test.cjs](tests/autonomous-to-flag.test.cjs)
- [tests/bug-2643-skill-frontmatter-name.test.cjs](tests/bug-2643-skill-frontmatter-name.test.cjs)
- [tests/copilot-install.test.cjs](tests/copilot-install.test.cjs)
- [tests/kilo-install.test.cjs](tests/kilo-install.test.cjs)
- [tests/multi-runtime-select.test.cjs](tests/multi-runtime-select.test.cjs)
- [tests/path-replacement.test.cjs](tests/path-replacement.test.cjs)

</details>



This page documents the **discuss-phase workflow**, which executes when users run `/gsd:discuss-phase <phase>`. This workflow gathers implementation decisions from users through adaptive questioning and produces a `CONTEXT.md` file that guides downstream research and planning agents. It implements GSD's philosophy of treating users as visionaries who make product decisions, not technical implementers.

For information about what happens after context gathering (research and planning), see [Plan Phase Workflow](5.3). For the overall phase lifecycle, see [Development Lifecycle](3.2).

---

## Workflow Entry Points and Code Structure

**Workflow Execution Diagram**

```mermaid
graph TB
    UserCmd["/gsd:discuss-phase <phase>"]
    CmdDef["commands/gsd/discuss-phase.md"]
    WorkflowImpl["get-shit-done/workflows/discuss-phase.md"]
    AssumptionsImpl["get-shit-done/workflows/discuss-phase-assumptions.md"]
    PowerImpl["get-shit-done/workflows/discuss-phase-power.md"]
    GSDSDK["gsd-sdk query"]
    Template["get-shit-done/templates/context.md"]
    
    UserCmd --> CmdDef
    CmdDef -->|"Config: workflow.discuss_mode"| ModeRoute{Mode?}
    ModeRoute -->|"discuss"| WorkflowImpl
    ModeRoute -->|"assumptions"| AssumptionsImpl
    
    UserCmd -->|"Flag: --power"| PowerImpl
    
    WorkflowImpl -->|"init phase-op"| GSDSDK
    AssumptionsImpl -->|"init phase-op"| GSDSDK
    
    subgraph "Workflow Steps (Standard)"
        InitStep["initialize step"]
        CheckStep["check_existing step"]
        AnalyzeStep["analyze_phase step"]
        PresentStep["present_gray_areas step"]
        DiscussStep["discuss_areas step"]
        WriteStep["write_context step"]
    end
    
    subgraph "Workflow Steps (Power Mode)"
        P_Analyze["analyze step"]
        P_JSON["generate_json step"]
        P_HTML["generate_html step"]
        P_Wait["wait_loop step"]
    end
    
    WorkflowImpl --> InitStep
    PowerImpl --> P_Analyze
    
    subgraph "State Files"
        Roadmap[".planning/ROADMAP.md"]
        StateFile[".planning/STATE.md"]
        ContextOut[".planning/phases/XX-name/XX-CONTEXT.md"]
        CheckpointFile[".planning/phases/XX-name/DISCUSS-CHECKPOINT.json"]
    end
    
    GSDSDK -->|"Reads"| Roadmap
    GSDSDK -->|"Reads"| StateFile
    WriteStep -->|"Writes"| ContextOut
    DiscussStep -->|"Saves"| CheckpointFile
```

Sources: [get-shit-done/workflows/discuss-phase.md:1-135](), [commands/gsd/discuss-phase.md:1-66](), [get-shit-done/workflows/discuss-phase-power.md:1-15]()

---

## Philosophy and Mode Routing

The workflow implements a strict separation between **user decisions** (product/vision) and **agent decisions** (technical implementation). It supports multiple interaction modes controlled by flags and configuration [commands/gsd/discuss-phase.md:49-60]().

### 1. Discuss Mode (Standard)
The user is the founder/visionary, and Claude is the builder. The user knows the "how they imagine it working" and "essential vs nice-to-have," while Claude handles "technical risks" and "implementation approach" through research and planning [get-shit-done/workflows/discuss-phase.md:46-54]().

### 2. Assumptions Mode
Claude acts as a thinking partner who reads the codebase first and forms opinions second. It surfaces assumptions with evidence and asks the user only to correct what is wrong, minimizing interactions [commands/gsd/discuss-phase.md:56-59]().

### 3. Power Mode (`--power`)
Power user mode generates ALL questions upfront into a `{padded_phase}-QUESTIONS.json` state file and an HTML companion UI [get-shit-done/workflows/discuss-phase-power.md:1-5](). This allows users to answer at their own pace asynchronously. When ready, the user provides a `refresh` or `finalize` command to process the answers [get-shit-done/workflows/discuss-phase-power.md:170-188]().

### Downstream Awareness
Regardless of mode, the output is a `CONTEXT.md` file that feeds:
1.  **`gsd-phase-researcher`**: Reads `CONTEXT.md` to know WHAT to research [get-shit-done/workflows/discuss-phase.md:39]().
2.  **`gsd-planner`**: Reads `CONTEXT.md` to know WHAT decisions are locked [get-shit-done/workflows/discuss-phase.md:40]().

---

## Initialization and Phase Validation

### Init Process Flow
The `initialize` step calls `gsd-sdk query init.phase-op` to resolve the phase state [get-shit-done/workflows/discuss-phase.md:112-115]().

| Field | Purpose |
| :--- | :--- |
| `phase_found` | Boolean - validates phase exists in `ROADMAP.md` |
| `phase_dir` | Path to phase directory |
| `padded_phase` | Padded phase number (e.g., "01") |
| `has_context` | Boolean - `CONTEXT.md` already exists |
| `response_language` | Language code for user-facing output [get-shit-done/workflows/discuss-phase.md:119](). |

If `phase_found` is false, the workflow exits with an error message [get-shit-done/workflows/discuss-phase.md:121-126](). 

### Flag-Based Automation
*   **`--auto`**: Skips interactive questions; Claude picks recommended defaults and auto-advances to planning [get-shit-done/workflows/discuss-phase.md:22]().
*   **`--all`**: Auto-selects all identified gray areas for discussion [get-shit-done/workflows/discuss-phase.md:21]().
*   **`--chain`**: Interactive discussion followed by automatic planning and execution via `_auto_chain_active` [get-shit-done/workflows/discuss-phase.md:23]().
*   **`--text`**: Forces plain-text numbered lists instead of TUI menus, required for non-Claude runtimes or remote sessions [get-shit-done/workflows/discuss-phase.md:24]().

### Answer Validation and Checkpoints
*   **Answer Validation**: GSD validates every `AskUserQuestion` response. If empty, it retries or falls back to a plain-text numbered list [get-shit-done/workflows/discuss-phase.md:95-102]().
*   **Incremental Checkpoints**: To prevent answer loss, the workflow writes `DISCUSS-CHECKPOINT.json` after each area completes. This file tracks `areas_completed`, `areas_remaining`, and current `decisions`.

---

## Gray Area Identification Methodology

Gray areas are **implementation decisions the user cares about**—things that could go multiple ways and would change the result [get-shit-done/workflows/discuss-phase.md:76-77]().

**Gray Area Analysis Flow**

```mermaid
graph TB
    ReadPhase["Read phase goal from ROADMAP.md"]
    IdentifyDomain["Identify Domain Specifics"]
    GenerateGray["Generate phase-specific gray areas"]
    
    ReadPhase --> IdentifyDomain
    
    subgraph "Domain Classification Examples"
        Auth["User Auth"]
        Photo["Photo Library"]
        CLI["CLI Tool"]
        Docs["API Docs"]
    end
    
    IdentifyDomain --> Auth
    IdentifyDomain --> Photo
    IdentifyDomain --> CLI
    IdentifyDomain --> Docs
    
    Auth -->|"Session handling,<br/>Error responses"| GenerateGray
    Photo -->|"Grouping criteria,<br/>Duplicate handling"| GenerateGray
    CLI -->|"Output format,<br/>Flag design"| GenerateGray
    Docs -->|"Structure,<br/>Code depth"| GenerateGray
    
    GenerateGray --> SpecificAreas["Specific gray areas<br/>(NOT generic categories)"]
```

Sources: [get-shit-done/workflows/discuss-phase.md:76-93]()

---

## Scope Guardrail Mechanism

### Fixed Phase Boundary
The workflow enforces that **phase scope is fixed** by `ROADMAP.md`. Discussion clarifies **HOW** to implement what is scoped, never **WHETHER** to add new capabilities [get-shit-done/workflows/discuss-phase.md:56-57]().

### Scope Creep Response Protocol
When a user suggests a new capability, the workflow responds with a standard deflection [get-shit-done/workflows/discuss-phase.md:65-71]():
> "[Feature X] would be a new capability — that's its own phase. Want me to note it for the roadmap backlog?"

These ideas are captured in the `## Deferred Ideas` section of `CONTEXT.md` [get-shit-done/workflows/discuss-phase.md:73]().

---

## CONTEXT.md Generation

### Document Structure
The workflow generates `CONTEXT.md` using a template that ensures downstream agents have clear boundaries and locked decisions [get-shit-done/templates/context.md:1-13]().

| Section | Content |
| :--- | :--- |
| `<domain>` | The Phase Boundary statement from `ROADMAP.md` [get-shit-done/templates/context.md:23-28](). |
| `<decisions>` | Specific implementation decisions (D-01, D-02) and "Claude's Discretion" areas [get-shit-done/templates/context.md:30-46](). |
| `<canonical_refs>` | Paths to specs, ADRs, or design docs grouped by topic [get-shit-done/templates/context.md:57-73](). |
| `<code_context>` | Insights on reusable assets, patterns, and integration points [get-shit-done/templates/context.md:75-87](). |
| `<deferred>` | Ideas out of scope for this phase [get-shit-done/templates/context.md:89-96](). |

Sources: [get-shit-done/templates/context.md:15-103]()

---

## Specialized Extensions

### Express Path (PRD/ADR Ingestion)
If a user already has a PRD or acceptance criteria document, they can use `/gsd:plan-phase {phase} --prd path/to/prd.md` to skip the discussion entirely [get-shit-done/workflows/discuss-phase.md:106-107](). Additionally, the `--ingest` flag allows importing ADRs directly into `CONTEXT.md` [commands/gsd/plan-phase.md:50-51]().

### Power Mode Files
In `--power` mode, GSD generates two key files in the phase directory:
1.  **`{padded_phase}-QUESTIONS.json`**: The machine-readable state file [get-shit-done/workflows/discuss-phase-power.md:31-35]().
2.  **`{padded_phase}-QUESTIONS.html`**: A self-contained UI with JavaScript for answering questions and saving state [get-shit-done/workflows/discuss-phase-power.md:97-102]().

### Resume Project Integration
The `/gsd:resume-work` workflow (implemented via `workflows/resume-project.md`) checks for the existence of `CONTEXT.md`. If missing, it offers "Discuss phase vision" as the primary next action [get-shit-done/workflows/resume-project.md:182-184]().

Sources: [get-shit-done/workflows/discuss-phase-power.md:31-102](), [get-shit-done/workflows/resume-project.md:182-205](), [commands/gsd/plan-phase.md:49-51]()

---

# Page: Plan Phase Workflow

# Plan Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/bin/lib/decisions.cjs](get-shit-done/bin/lib/decisions.cjs)
- [get-shit-done/bin/lib/gap-checker.cjs](get-shit-done/bin/lib/gap-checker.cjs)
- [get-shit-done/references/planner-gap-closure.md](get-shit-done/references/planner-gap-closure.md)
- [get-shit-done/references/planner-reviews.md](get-shit-done/references/planner-reviews.md)
- [get-shit-done/references/planner-revision.md](get-shit-done/references/planner-revision.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/enh-2427-sycophancy-hardening.test.cjs](tests/enh-2427-sycophancy-hardening.test.cjs)
- [tests/planner-decomposition.test.cjs](tests/planner-decomposition.test.cjs)
- [tests/post-planning-gaps-2493.test.cjs](tests/post-planning-gaps-2493.test.cjs)
- [tests/verifier-deferred-items.test.cjs](tests/verifier-deferred-items.test.cjs)

</details>



## Purpose and Scope

The Plan Phase Workflow orchestrates the creation of executable `PLAN.md` files for a roadmap phase. This workflow implements a four-stage pipeline: **Context Generation (Optional) → Research → Plan → Verify**, with an iterative revision loop that runs up to 3 times to ensure plan quality before execution. The workflow is triggered by `/gsd:plan-phase` and delegates work to specialized agents while maintaining a lean orchestrator context (~10-15%).

**Sources:** [get-shit-done/workflows/plan-phase.md:1-3](), [commands/gsd/plan-phase.md:16-22]()

---

## Workflow Architecture

### Thin Orchestrator Pattern

The plan-phase workflow is implemented as a **thin orchestrator** that delegates computationally expensive work to fresh subagents. The orchestrator maintains context efficiency by loading file paths and metadata via `gsd-sdk query init` and spawning subagents with fresh context windows.

| Agent | Responsibility | Tooling |
| :--- | :--- | :--- |
| `gsd-phase-researcher` | Investigates technical stacks, pitfalls, and architecture. | `WebSearch`, `WebFetch`, `mcp__context7__*` |
| `gsd-pattern-mapper` | Analyzes codebase for existing patterns, produces `PATTERNS.md`. | `Read`, `Glob`, `Grep` |
| `gsd-planner` | Decomposes phase into tasks, waves, and must-haves. | `Read`, `Write`, `Bash`, `mcp__context7__*` |
| `gsd-plan-checker` | Validates plans against 9 quality dimensions. | `Read`, `Bash`, `Grep` |

**Sources:** [get-shit-done/workflows/plan-phase.md:15-21](), [commands/gsd/plan-phase.md:5-13](), [agents/gsd-planner.md:4-4](), [agents/gsd-phase-researcher.md:4-4]()

### Architecture Overview

The following diagram illustrates the flow from the initial command to the generation of executable artifacts, highlighting the separation between the orchestrator and specialized agents.

```mermaid
graph TB
    Command["/gsd:plan-phase 2.1"]
    Orchestrator["plan-phase.md workflow"]
    Init["gsd-sdk query init.plan-phase"]
    
    subgraph "Phase Agents"
        Researcher["gsd-phase-researcher"]
        Planner["gsd-planner"]
        Checker["gsd-plan-checker"]
    end
    
    subgraph "Artifacts"
        ContextMD[".planning/phases/02.1-auth/02.1-CONTEXT.md"]
        ResearchMD[".planning/phases/02.1-auth/02.1-RESEARCH.md"]
        PlanMDs[".planning/phases/02.1-auth/02.1-01-PLAN.md"]
    end
    
    Command --> Orchestrator
    Orchestrator --> Init
    Init -.returns JSON.-> Orchestrator
    
    Orchestrator -->|"Step 3.5: PRD Express"| ContextMD
    Orchestrator -->|"Step 5: Spawn"| Researcher
    Researcher -->|writes| ResearchMD
    
    Orchestrator -->|"Step 8: Spawn"| Planner
    Planner -->|writes| PlanMDs
    
    Orchestrator -->|"Step 9: Spawn"| Checker
    Checker -.returns issues.-> Orchestrator
    
    Orchestrator -->|"Revision Loop"| Planner
```

**Sources:** [get-shit-done/workflows/plan-phase.md:29-35](), [get-shit-done/workflows/plan-phase.md:107-179](), [get-shit-done/workflows/plan-phase.md:185-207](), [get-shit-done/workflows/plan-phase.md:209-242]()

---

## Initialization and Closed-Phase Gate

### Context Assembly

The workflow begins by calling `gsd-sdk query init.plan-phase` to resolve model profiles and verify the existence of required files like `STATE.md` and `ROADMAP.md`. If the context window is large (>= 500k), the orchestrator includes prior phase `CONTEXT.md` and `SUMMARY.md` files to ensure cross-phase consistency.

**Sources:** [get-shit-done/workflows/plan-phase.md:31-47](), [get-shit-done/workflows/plan-phase.md:45-46]()

### Closed-Phase Gate (#3569)

Before planning proceeds, the workflow checks if the phase is already `Complete` (has all summaries AND a `VERIFICATION.md` with `status: passed`). Replanning a closed phase silently rewrites plan docs that no longer match the shipped code, so the workflow enforces a hard stop unless explicitly overridden.

**Gate Logic:**
- If `phase_status == "Complete"` and `--force` flag is absent: Error with guidance to use `--force` if intentional.
- If `--force` is present: Emit a warning banner and proceed.
- If `--reviews` flag is present on a closed phase: Always error (reviews belong in new phases or issues, not replanning).
- `Executed` and `Needs Review` states are not gated — replanning is legitimate when verification did not pass.

**Sources:** [get-shit-done/workflows/plan-phase.md:56-95]()

---

## PRD Express Path and Ingest-Docs

### PRD Express Path (Step 3.5)

If the `--prd <filepath>` flag is provided, GSD bypasses the standard `/gsd:discuss-phase` workflow. The orchestrator:
1. Reads the provided PRD file using `cat`.
2. Automatically generates `CONTEXT.md` in the phase directory.
3. Maps requirements to **Locked Decisions** (D-XX) and extracts canonical references from `ROADMAP.md`.
4. Writes the new context file to the phase directory.

**Sources:** [get-shit-done/workflows/plan-phase.md:107-179](), [commands/gsd/plan-phase.md:42-42]()

### Ingest-Docs Mode

The `--ingest <path-or-glob>` flag allows bootstrapping or merging `.planning/` from existing ADRs, PRDs, SPECs, and DOCs with parallel classification, conflict detection, and precedence rules. This is an alternative to PRD Express for projects with existing documentation.

**Sources:** [commands/gsd/plan-phase.md:50-51]()

---

## Research Integration

### Research Logic

Research is integrated into the planning flow but can be toggled via flags:
- **Default:** Runs if `RESEARCH.md` is missing and `research_enabled` is true in init JSON.
- `--research`: Forces re-research even if the file exists.
- `--skip-research` or `--gaps`: Skips the research step.
- `--research-phase <N>`: Activates **Research-only mode**, spawning the researcher and exiting before planning.

**Sources:** [get-shit-done/workflows/plan-phase.md:47-47](), [get-shit-done/workflows/plan-phase.md:57-61](), [get-shit-done/workflows/plan-phase.md:185-207]()

### Research-Only Mode (#3042 + #3044)

When `--research-phase <N>` is provided, the workflow:
1. Parses `<N>` as the phase number (overrides positional argument).
2. Sets `RESEARCH_ONLY=true`.
3. Skips planner spawn, plan-checker, verification, gaps, bounce, and post-planning-gaps blocks.
4. Supports modifiers when `RESEARCH.md` already exists:
   - **`--research`** — force-refresh: re-spawn researcher unconditionally, overwrite existing `RESEARCH.md`.
   - **`--view`** — view-only: print existing `RESEARCH.md` to stdout, do NOT spawn researcher.

This replaces the deleted `/gsd:research-phase` command and enables cross-phase research, doc review before committing to a planning approach, and correction-without-replanning loops.

**Sources:** [get-shit-done/workflows/plan-phase.md:99-104]()

### Researcher Agent Spawn

The `gsd-phase-researcher` is spawned with a specific prompt focusing on technical domain investigation. It uses tools like `mcp__context7__*` for library documentation or `WebSearch` for ecosystem discovery. Every claim must be tagged with provenance:
- `[VERIFIED: npm registry]` — confirmed via tool AND discovered from authoritative source
- `[CITED: docs.example.com]` — referenced from official documentation
- `[ASSUMED]` — based on training knowledge, not verified in this session

**Package Name Provenance Rule:** A package name discovered via WebSearch or training data must be tagged `[ASSUMED]` regardless of whether `npm view` confirms it exists. Registry existence alone does not confer `[VERIFIED]` status — a slopsquatted package also passes `npm view`. Only packages confirmed via official documentation or Context7 AND passing slopcheck verification may be tagged `[VERIFIED: npm registry]`.

**Sources:** [agents/gsd-phase-researcher.md:28-35](), [agents/gsd-phase-researcher.md:36-67]()

---

## Plan Generation

### Planner Invocation

The `gsd-planner` is spawned to create `PLAN.md` files. It consumes `CONTEXT.md` (user decisions), `RESEARCH.md` (technical approach), and `REQUIREMENTS.md`.

**Key Planner Responsibilities:**
1. **Decision Fidelity:** Must honor "Locked Decisions" (D-01, etc.) and exclude "Deferred Ideas" from `CONTEXT.md`. Every locked decision must have a task implementing it, with task actions referencing the decision ID (e.g., "per D-03").
2. **Scope Reduction Prohibition:** Never simplify user decisions. If a decision says "display cost calculated from billing table in impulses," the plan MUST deliver that, not a "v1" with "static label /min." If the plan set cannot cover all source items within context budget, return `## PHASE SPLIT RECOMMENDED` instead of silently omitting features.
3. **Multi-Source Coverage Audit:** Audit ALL four source types before finalizing: **GOAL** (ROADMAP phase goal), **REQ** (phase_req_ids from REQUIREMENTS.md), **RESEARCH** (RESEARCH.md features/constraints), **CONTEXT** (D-XX decisions from CONTEXT.md). Every item must be COVERED by a plan. If ANY item is MISSING, return `## ⚠ Source Audit: Unplanned Items Found` with options.
4. **Must-Haves Derivation:** Uses goal-backward methodology to define success criteria (Truths, Artifacts, Key Links).
5. **Wave Assignment:** Groups tasks into parallelizable waves based on dependency analysis.
6. **MVP & Walking Skeleton:** If `--mvp` is active on Phase 1 of a new project, the planner generates a `SKELETON.md` alongside the plan.

**Sources:** [agents/gsd-planner.md:28-36](), [agents/gsd-planner.md:51-73](), [agents/gsd-planner.md:75-106](), [agents/gsd-planner.md:108-121](), [get-shit-done/workflows/plan-phase.md:91-105](), [get-shit-done/workflows/plan-phase.md:209-242]()

### Planner Authority Limits

The planner has no authority to judge a feature as too difficult, omit features because they seem challenging, or use "complex/difficult/non-trivial" to justify scope reduction. Only three legitimate reasons exist to split or flag:
1. **Context cost:** implementation would consume >50% of a single agent's context window
2. **Missing information:** required data not present in any source artifact
3. **Dependency conflict:** feature cannot be built until another phase ships

If a feature has none of these three constraints, it gets planned. Period.

**Sources:** [agents/gsd-planner.md:108-121]()

---

## Verification Loop

### Plan Checker Loop

To prevent "hallucinated" or incomplete plans from reaching execution, the `gsd-plan-checker` reviews the generated `PLAN.md` files. This implements the **Revision Gate** pattern with a maximum of 3 iterations.

```mermaid
stateDiagram-v2
    [*] --> SpawnChecker
    SpawnChecker --> EvaluateIssues
    
    EvaluateIssues --> VerificationPassed: No issues
    EvaluateIssues --> RevisionLoop: Issues found (iter < 3)
    EvaluateIssues --> MaxReached: Issues found (iter >= 3)
    
    RevisionLoop --> SpawnPlanner: Fix specific issues
    SpawnPlanner --> SpawnChecker
    
    VerificationPassed --> PresentResults
    MaxReached --> UserDecision: Force proceed or Abort
    
    UserDecision --> PresentResults
    UserDecision --> [*]
    PresentResults --> [*]
```

**Sources:** [get-shit-done/workflows/plan-phase.md:244-323](), [agents/gsd-plan-checker.md:49-49]()

### Quality Dimensions

The checker validates plans across 9 dimensions:

| Dimension | Purpose | Severity |
| :--- | :--- | :--- |
| **Requirement Coverage** | Every roadmap requirement ID appears in a plan's `requirements` frontmatter | BLOCKER if missing |
| **Task Completeness** | Every task has `<files>`, `<action>`, `<verify>`, `<done>` | BLOCKER if incomplete |
| **Dependency Correctness** | No circular dependencies; wave assignments valid | BLOCKER if broken |
| **Context Compliance** | Plans honor locked decisions; exclude deferred ideas | BLOCKER if contradicted |
| **Artifact Wiring** | Artifacts are connected, not created in isolation | WARNING if incomplete |
| **Scope Fit** | Implementation fits within context budget (~50% usage) | BLOCKER if exceeds |
| **Verification Criteria** | Success criteria are measurable and testable | WARNING if vague |
| **Deviation Readiness** | Plans account for common deviation rules (bugs, critical features) | WARNING if unprepared |
| **Cross-Phase Awareness** | Plans account for dependencies on prior phases | BLOCKER if missed |

**Sources:** [agents/gsd-plan-checker.md:111-138](), [agents/gsd-plan-checker.md:139-163](), [agents/gsd-plan-checker.md:66-79](), [agents/gsd-plan-checker.md:103-300]()

### Revision Loop Mechanics

When the checker identifies issues:
1. **Iteration Counter:** Track current iteration (1-3).
2. **Issue Classification:** Separate BLOCKERs from WARNINGs.
3. **Planner Revision:** Spawn `gsd-planner` with specific feedback (e.g., "Add task for AUTH-02 logout endpoint").
4. **Re-check:** Spawn `gsd-plan-checker` again on revised plans.
5. **Max Iterations:** After 3 iterations, if issues remain, escalate to user with options: force proceed or abort.

**Sources:** [get-shit-done/workflows/plan-phase.md:244-323]()

---

## Gap Closure Mode

When invoked with `--gaps`, the workflow shifts focus:
1. **Skips Research:** Assumes the technical approach is already defined.
2. **Reads VERIFICATION.md:** Loads the specific failures and gaps identified by `gsd-verifier`.
3. **Targeted Planning:** The `gsd-planner` is spawned in gap closure mode to create plans specifically designed to fix failed "Truths" or missing "Artifacts."

The planner receives the `gaps:` section from `VERIFICATION.md` and creates focused plans that address only the failed items, not the entire phase scope.

**Sources:** [get-shit-done/workflows/plan-phase.md:57-57](), [commands/gsd/plan-phase.md:40-40](), [agents/gsd-planner.md:18-21]()

---

## Data Flow and Tooling

### Tool Interaction Map

The workflow utilizes `gsd-sdk` to bridge the gap between the AI's natural language reasoning and the project's filesystem state.

| Operation | Command | Purpose |
| :--- | :--- | :--- |
| **Initialize Phase** | `gsd-sdk query init.plan-phase <phase>` | Load phase metadata, model profiles, file paths |
| **Get Config** | `gsd-sdk query config-get <key>` | Retrieve workflow settings (TDD mode, MVP mode, context window) |
| **Get Phase Goal** | `gsd-sdk query roadmap.get-phase <phase>` | Extract phase goal and success criteria |
| **Get Agent Skills** | `gsd-sdk query agent-skills <agent-name>` | Load agent tool availability |
| **Search Web** | `gsd-sdk query websearch "<query>"` | Researcher: ecosystem discovery |
| **Library Docs** | `mcp__context7__get-library-docs` or `ctx7 docs` | Researcher: official documentation lookup |

**Sources:** [get-shit-done/workflows/plan-phase.md:34-36](), [get-shit-done/workflows/plan-phase.md:40-40](), [agents/gsd-phase-researcher.md:155-155](), [agents/gsd-phase-researcher.md:36-67]()

### Natural Language to Code Entity Mapping

This mapping shows how high-level project concepts are translated into concrete filesystem artifacts through the planning process.

```mermaid
graph LR
    subgraph "Natural Language Space (User/AI)"
        Goal["Phase Goal: 'Add Auth'"]
        Decision["Decision: 'Use JWT'"]
        Gap["Gap: 'Login fails'"]
        Req["Requirement: 'AUTH-02'"]
    end
    
    subgraph "Code Entity Space (Filesystem)"
        RM[".planning/ROADMAP.md"]
        CX[".planning/phases/XX-name/CONTEXT.md"]
        VF[".planning/phases/XX-name/VERIFICATION.md"]
        PL[".planning/phases/XX-name/XX-01-PLAN.md"]
        RQ[".planning/REQUIREMENTS.md"]
    end
    
    Goal --"gsd-sdk query roadmap.get-phase"--> RM
    Decision --"PRD Express / Discuss"--> CX
    Gap --"gsd-verifier"--> VF
    Req --"phase_req_ids"--> RQ
    CX & VF & RQ --"gsd-planner"--> PL
```

**Sources:** [get-shit-done/workflows/plan-phase.md:102-105](), [get-shit-done/workflows/plan-phase.md:132-141](), [agents/gsd-verifier.md:15-17](), [agents/gsd-planner.md:18-21]()

---

## Context Window Optimization

### Large Context Window Behavior (>= 500k)

When the project's configured `context_window` is 500,000 tokens or larger (1M-class models), the planner prompt is enriched with additional context:

1. **Prior Phase Context:** The 3 most recent prior phase `CONTEXT.md` and `SUMMARY.md` files are included.
2. **Explicit Dependencies:** Any phases explicitly listed in the current phase's `Depends on:` field in `ROADMAP.md` always load regardless of recency.
3. **Bounded Recency:** Keeps the planner's context budget focused on recent work while enabling cross-phase awareness.

This enables the planner to understand how prior phases' decisions and implementations affect the current phase's planning.

**Sources:** [get-shit-done/workflows/plan-phase.md:45-46]()

### TDD Mode Integration

When `workflow.tdd_mode` is `true` in config, the planner is instructed to apply `type: tdd` to eligible tasks using heuristics from `references/tdd.md`. The planner's `<required_reading>` is extended to include TDD gate enforcement rules.

**Sources:** [get-shit-done/workflows/plan-phase.md:40-44]()

---

## Success Criteria

A successful plan phase results in:
- A validated phase directory in `.planning/phases/`.
- A `CONTEXT.md` documenting implementation decisions (via discussion, PRD, or ingest-docs).
- A `RESEARCH.md` (if required) providing technical ground truth with provenance tags.
- One or more `PLAN.md` files that have passed the `gsd-plan-checker` verification loop.
- All locked decisions from `CONTEXT.md` implemented in at least one task.
- All phase requirements from `REQUIREMENTS.md` covered by plan tasks.
- No deferred ideas from `CONTEXT.md` appearing in plans.

**Sources:** [get-shit-done/workflows/plan-phase.md:65-68](), [get-shit-done/workflows/plan-phase.md:362-376](), [agents/gsd-planner.md:23-23]()

---

## Workflow Flags and Modifiers

### Standard Flags

| Flag | Purpose | Interaction |
| :--- | :--- | :--- |
| `--research` | Force re-research even if `RESEARCH.md` exists | Overrides default skip-if-exists behavior |
| `--skip-research` | Skip research, go straight to planning | Assumes technical approach is known |
| `--gaps` | Gap closure mode (reads `VERIFICATION.md`) | Skips research, targets failed items |
| `--skip-verify` | Skip verification loop | Proceeds directly to results (not recommended) |
| `--prd <file>` | Use PRD instead of discuss-phase | Bypasses discussion entirely |
| `--ingest <path-or-glob>` | Ingest ADRs/docs instead of discuss-phase | Parallel classification and conflict detection |
| `--ingest-format <auto\|nygard\|madr\|narrative>` | Override ADR parser format | Default: `auto` |
| `--reviews` | Replan with cross-AI review feedback | Incorporates `REVIEWS.md` from `/gsd:review` |
| `--text` | Plain-text numbered lists instead of TUI | Required for remote sessions |
| `--mvp` | Vertical MVP mode (feature slices) | Emits `SKELETON.md` on Phase 1 |
| `--force` | Override closed-phase gate | Allows replanning of `Complete` phases |

**Sources:** [commands/gsd/plan-phase.md:44-54](), [get-shit-done/workflows/plan-phase.md:99-104]()

---

## Error Handling and Gates

### Closed-Phase Gate Errors

```
Phase ${phase_number} (${phase_name}) is already CLOSED (VERIFICATION status: passed).
Replanning a closed phase will overwrite plan docs that no longer match the
shipped code. If you intentionally want to replan over closed work, re-run
with: /gsd:plan-phase ${phase_number} --force
```

### Reviews on Closed Phase Error

```
Phase ${phase_number} (${phase_name}) is already CLOSED (VERIFICATION status: passed).
/gsd:plan-phase --reviews cannot replan a closed phase. If the review surfaced
real concerns, open a follow-up phase or file an issue against the closed
phase's commits. There is no --force override for --reviews on a closed phase.
```

**Sources:** [get-shit-done/workflows/plan-phase.md:56-95]()

---

## Integration with Execute Phase

Once planning completes successfully, the generated `PLAN.md` files are ready for execution via `/gsd:execute-phase`. The executor reads the same `PLAN.md` format and follows the task structure, wave assignments, and verification criteria defined during planning.

**Sources:** [get-shit-done/workflows/execute-phase.md:1-3](), [get-shit-done/workflows/execute-plan.md:1-3]()

---

# Page: Execute Phase Workflow

# Execute Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



**Purpose**: This document describes the workflow for executing all plans within a roadmap phase using wave-based parallel execution. The orchestrator delegates plan execution to fresh `gsd-executor` subagents, handles checkpoints, verifies goal achievement, and manages state transitions. [get-shit-done/workflows/execute-phase.md:1-3]()

**Scope**: Covers the `execute-phase` workflow from initialization through completion. For individual plan execution details, see the `gsd-executor` reference. [get-shit-done/workflows/execute-plan.md:1-3]() For verification methodology, see the Verification Workflow page. [get-shit-done/workflows/verify-phase.md:1-10]()

---

## Overview

The execute-phase workflow coordinates execution of all plans in a phase while maintaining lean orchestrator context. It groups plans into dependency-based waves, spawns fresh executor agents with adaptive context budgets, handles user checkpoints, and verifies goal achievement. [get-shit-done/workflows/execute-phase.md:5-7]()

**Key Principles**:
- **Orchestrator coordinates, not executes**: Delegates heavy work to subagents to keep the main context window lean. [get-shit-done/workflows/execute-phase.md:6-7]()
- **Fresh contexts preserve quality**: Each executor gets a new token budget (default 200k). [get-shit-done/workflows/execute-phase.md:114]()
- **Wave-based parallelization**: Respects dependencies while maximizing throughput via worktrees. [get-shit-done/workflows/execute-phase.md:84-109]()
- **Goal-backward verification**: Confirms actual achievement vs. task completion. [get-shit-done/workflows/execute-phase.md:38]()

**Workflow Entry Point**: `/gsd:execute-phase <phase>` command. [get-shit-done/bin/gsd-tools.cjs:150]()

**Execution Workflow Diagram**
```mermaid
graph TB
    Start["/gsd:execute-phase PHASE"] --> Init["cmdInitExecutePhase<br/>'get-shit-done/bin/lib/init.cjs'"]
    Init --> SyncChain["Clear ephemeral _auto_chain_active<br/>if --auto is absent"]
    SyncChain --> Branch["Check branching_strategy<br/>git checkout branch if needed"]
    Branch --> Validate["Validate phase_found<br/>Check plan_count > 0"]
    Validate --> Discover["scanPhasePlans<br/>'get-shit-done/bin/lib/plan-scan.cjs'"]
    
    Discover --> WaveLoop{"More<br/>waves?"}
    
    WaveLoop -->|Yes| Describe["Display wave plans<br/>and objectives"]
    Describe --> SpawnCheck{"parallelization<br/>enabled?"}
    SpawnCheck -->|Yes| SpawnParallel["Agent(subagent_type='gsd-executor')<br/>with isolation='worktree'"]
    SpawnCheck -->|No| SpawnSeq["Sequential inline execution<br/>'Pattern C' fallback"]
    
    SpawnParallel --> WaitWave["Wait for subagents<br/>or detect completion"]
    SpawnSeq --> WaitWave
    
    WaitWave --> SpotCheck["Check SUMMARY.md files<br/>Verify git commits<br/>'filesystem check'"]
    SpotCheck --> WaveLoop
    
    WaveLoop -->|No| Verify["Agent(subagent_type='gsd-verifier')"]
    Verify --> VerifyStatus{"Verification<br/>Outcome"}
    
    VerifyStatus -->|"passed"| UpdateRoadmap["cmdRoadmapComplete<br/>Update STATE.md + ROADMAP.md"]
    VerifyStatus -->|"gaps_found"| SuggestGaps["Suggest /gsd:plan-phase --gaps"]
    
    UpdateRoadmap --> AutoCheck{"--auto flag OR<br/>workflow.auto_advance?"}
    AutoCheck -->|Yes| Transition["Execute transition.md<br/>Chain to next phase"]
    AutoCheck -->|No| End["Display completion banner"]
```
Sources: [get-shit-done/workflows/execute-phase.md:65-134](), [get-shit-done/workflows/execute-plan.md:27-101](), [get-shit-done/bin/lib/init.cjs:150-189]()

---

## Initialization and Context Loading

The workflow begins with a single `init.execute-phase` call that loads required configuration and phase metadata in one atomic operation. [get-shit-done/workflows/execute-phase.md:65-72]()

### Init Command Implementation

The orchestrator gathers:
- **Executor Config**: `executor_model`, `parallelization`, `branching_strategy`. [get-shit-done/workflows/execute-phase.md:74-75]()
- **Phase Metadata**: `phase_dir`, `plans`, `incomplete_plans`, `phase_req_ids`. [get-shit-done/workflows/execute-phase.md:74-75]()
- **Workflow State**: `USE_WORKTREES` setting and `CONTEXT_WINDOW` size for adaptive enrichment. [get-shit-done/workflows/execute-phase.md:83-114]()

**Worktree Isolation and Submodules**: If `USE_WORKTREES` is `false`, isolation is skipped. [get-shit-done/workflows/execute-phase.md:109-110]() If `.gitmodules` exists, the system parses `SUBMODULE_PATHS`. [get-shit-done/workflows/execute-phase.md:98-105]() Isolation is disabled on a **per-plan** basis if a plan's `files_modified` frontmatter intersects with a submodule path. [get-shit-done/workflows/execute-phase.md:107-108]()

**Adaptive Context Enrichment**:
- **High Context (>= 500K)**: Executors receive prior wave `SUMMARY.md` files and phase `CONTEXT.md`/`RESEARCH.md`. [get-shit-done/workflows/execute-phase.md:117-119]()
- **Low Context (< 200K)**: Prompts are thinned; verbose examples are moved to external reference files to reduce static overhead. [get-shit-done/workflows/execute-phase.md:111-114]()

**Sources**: [get-shit-done/workflows/execute-phase.md:65-119](), [get-shit-done/workflows/execute-plan.md:29-40]()

---

## Interactive and Runtime-Specific Modes

The workflow adapts to different AI runtimes and user preferences. [get-shit-done/workflows/execute-phase.md:9-24]()

**Copilot Compatibility**: Since Copilot subagent completion signals are unreliable, the system defaults to sequential inline execution. [get-shit-done/workflows/execute-phase.md:12-16]()

**Task Count Threshold**: If a plan has very few tasks (governed by `workflow.inline_plan_threshold`, default: 2), it executes inline (Pattern C) to avoid the token overhead of spawning a subagent. [get-shit-done/workflows/execute-plan.md:82-83]()

**Sources**: [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/execute-plan.md:72-83]()

---

## Wave Grouping and Execution Patterns

Plans are grouped into execution waves using dependency analysis. [get-shit-done/workflows/execute-phase.md:6]()

### Pattern Selection

The execution routing for a plan depends on its checkpoint distribution and task count. [get-shit-done/workflows/execute-plan.md:80-92]()

| Checkpoints | Pattern | Description |
|-------------|---------|-------------|
| **None** | **Pattern A (Autonomous)** | Single subagent: full plan + SUMMARY + commit. [get-shit-done/workflows/execute-plan.md:90]() |
| **Verify-only** | **Pattern B (Segmented)** | Segments between checkpoints. Subagents run segments; main context handles checkpoints. [get-shit-done/workflows/execute-plan.md:91]() |
| **Decision/Action** | **Pattern C (Main)** | Execute entirely in main context to handle complex user interactions. [get-shit-done/workflows/execute-plan.md:92]() |

**Pattern Routing Logic**
```mermaid
graph TB
    Plan["PLAN.md File"] --> TaskCount["TASK_COUNT vs<br/>inline_plan_threshold"]
    TaskCount -->|Below Threshold| PatternC["Pattern C: Inline Execution<br/>(Preserves Prompt Cache)"]
    TaskCount -->|Above Threshold| Parse["grep 'type=\"checkpoint'"]
    
    Parse --> Check{Any checkpoints?}
    
    Check -->|No| PatternA["Pattern A: Autonomous<br/>Spawn gsd-executor"]
    
    Check -->|Yes| TypeCheck{Type of<br/>checkpoint?}
    
    TypeCheck -->|"human-verify only"| PatternB["Pattern B: Segmented<br/>Subagents for tasks<br/>Main for checkpoints"]
    
    TypeCheck -->|"decision / action"| PatternC["Pattern C: Main Context<br/>Execute tasks inline"]
```
Sources: [get-shit-done/workflows/execute-plan.md:72-101](), [get-shit-done/bin/lib/phase.cjs:18-30]()

---

## Pattern A: Autonomous Execution

**Use Case**: Plans with no checkpoints — fully automated execution. [get-shit-done/workflows/execute-plan.md:90]()

The orchestrator spawns a `gsd-executor` subagent. [get-shit-done/workflows/execute-plan.md:94]() If `workflow.use_worktrees` is enabled, the agent runs with `isolation="worktree"`. To solve a known Claude Code bug where worktrees branch from the wrong HEAD, the executor is instructed to run a `<worktree_branch_check>` to verify and reset its branch if necessary. [get-shit-done/workflows/execute-plan.md:94]()

**Tracking Protocol**: 
1. Write `agent_id` to `.planning/current-agent-id.txt`. [get-shit-done/workflows/execute-plan.md:108]()
2. Append entry to `agent-history.json` with status "spawned". [get-shit-done/workflows/execute-plan.md:117]()
3. On completion, update status to "completed" and delete the `current-agent-id.txt`. [get-shit-done/workflows/execute-plan.md:117]()

**Sources**: [get-shit-done/workflows/execute-plan.md:94-117](), [get-shit-done/workflows/execute-phase.md:11-12]()

---

## Pattern B: Segmented Execution

**Use Case**: Plans with `human-verify` checkpoints that allow for autonomous segments. [get-shit-done/workflows/execute-plan.md:91]()

The orchestrator parses the plan into segments based on checkpoint locations. [get-shit-done/workflows/execute-plan.md:125]() 
- **Autonomous segments**: Spawn a `gsd-executor` for assigned tasks only. The agent does not create a SUMMARY or commit. [get-shit-done/workflows/execute-plan.md:127]()
- **Checkpoints**: Executed in the main context. [get-shit-done/workflows/execute-plan.md:128]()
- **Aggregation**: After all segments finish, the orchestrator aggregates files, deviations, and decisions to create the final `SUMMARY.md` and perform the commit as one atomic block. [get-shit-done/workflows/execute-plan.md:129-135]()

**Sources**: [get-shit-done/workflows/execute-plan.md:122-141]()

---

## Spot-Check Verification

After a subagent reports completion, the orchestrator performs spot-checks via the filesystem and git state to verify the work was actually performed. [get-shit-done/workflows/execute-phase.md:20-23]()

**Spot-Check Criteria**: [get-shit-done/workflows/execute-plan.md:134-139]()
1. **File existence**: Confirm `key-files.created` from the plan exist on disk with `[ -f ]`. [get-shit-done/workflows/execute-plan.md:135]()
2. **Git history**: Verify at least one commit exists with the pattern `{phase}-{plan}` in the message. [get-shit-done/workflows/execute-plan.md:136]()
3. **Acceptance Criteria**: Re-run all `<acceptance_criteria>` from every task. [get-shit-done/workflows/execute-plan.md:137]()
4. **Plan Verification**: Re-run the plan-level `<verification>` commands and log results in SUMMARY. [get-shit-done/workflows/execute-plan.md:138]()

**Sources**: [get-shit-done/workflows/execute-phase.md:20-23](), [get-shit-done/workflows/execute-plan.md:134-138]()

---

## Phase Goal Verification

After all plans in the phase are executed, the orchestrator spawns a `gsd-verifier` agent to perform a goal-backward audit. [get-shit-done/workflows/execute-phase.md:38]()

**Verification Process**:
- **Truths**: Observable, testable behaviors.
- **Artifacts**: Check existence and substantive content (not stubs).
- **Wiring**: Verify artifacts are imported and used.

**Verification Outcomes**:
- **Passed**: The phase is marked complete in `STATE.md` and `ROADMAP.md`. [get-shit-done/workflows/execute-phase.md:131-133]()
- **Gaps Found**: The system suggests running `/gsd:plan-phase --gaps` to address the missing requirements. [get-shit-done/workflows/execute-phase.md:58]()

**Sources**: [get-shit-done/workflows/execute-phase.md:33-49](), [get-shit-done/workflows/execute-plan.md:134-139]()

---

## Auto-Advance and Transition

If the `--auto` flag is present or `workflow.auto_advance` is enabled, the workflow automatically transitions to the next phase. [get-shit-done/workflows/execute-phase.md:127-133]()

**Transition Logic**:
- **Status Check**: If verification passes, the phase is marked complete in STATE.md and ROADMAP.md. [get-shit-done/workflows/execute-phase.md:131-133]()
- **Chaining**: The next phase (Discuss or Plan) is triggered automatically via `workflow._auto_chain_active`. [get-shit-done/workflows/execute-phase.md:127-133]()

**Sources**: [get-shit-done/workflows/execute-phase.md:127-133](), [get-shit-done/bin/lib/commands.cjs:14-15]()

---

# Page: Verification Workflow

# Verification Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/graceful-geese-tumble.md](.changeset/graceful-geese-tumble.md)
- [.changeset/lucky-lynx-wave.md](.changeset/lucky-lynx-wave.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [sdk/src/query/validate.test.ts](sdk/src/query/validate.test.ts)
- [sdk/src/query/validate.ts](sdk/src/query/validate.ts)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)
- [tests/verify-health.test.cjs](tests/verify-health.test.cjs)

</details>



This document explains the verification workflow that runs after phase execution to confirm goal achievement. Verification uses goal-backward analysis to check whether the codebase delivers what the phase promised, not merely whether tasks completed. It also covers conversational User Acceptance Testing (UAT), automated UI verification, gap detection, and the systematic diagnosis of issues.

---

## Purpose and Scope

The verification workflow validates phase completion by examining the actual codebase against the phase goal. Unlike task-based completion checks, verification asks "Does the code enable the promised behavior?" rather than "Did we write the code?"

**Core principles:**
- **Task completion ≠ Goal achievement:** A task "create chat component" can be marked complete when the file is a placeholder, but the goal "working chat interface" was not achieved. [get-shit-done/workflows/verify-work.md:13-21]() [get-shit-done/workflows/verify-phase.md:7-10]() [agents/gsd-verifier.md:58-69]()
- **Goal-Backward Methodology:** Work backward from the desired outcome (Truths) to verify supporting Artifacts and their Wiring (Key Links). [get-shit-done/workflows/verify-phase.md:12-18]() [agents/gsd-verifier.md:62-69]()
- **Persistent State:** Verification results are tracked in persistent artifacts (`VERIFICATION.md`, `UAT.md`) that survive context resets and feed into subsequent planning phases via the `/gsd:plan-phase --gaps` command. [get-shit-done/workflows/verify-work.md:1-5]() [agents/gsd-verifier.md:1-4]() [agents/gsd-planner.md:19-19]()

Sources: [get-shit-done/workflows/verify-work.md:1-21](), [get-shit-done/workflows/verify-phase.md:1-18](), [agents/gsd-verifier.md:1-69]()

---

## Workflow Orchestration

The verification workflow is triggered by the `/gsd:verify-work` command. It manages three primary paths: automated code verification, automated UI verification (if tools available), and conversational UAT.

### System Architecture and Data Flow

```mermaid
graph TD
    User["User Command: /gsd:verify-work"] --> Orchestrator["get-shit-done/workflows/verify-work.md"]
    Orchestrator --> Init["gsd-sdk query init.verify-work"]
    Init --> StateCheck{"Active UAT Session?"}
    
    StateCheck -- "Yes" --> Resume["Resume from {phase}-UAT.md"]
    StateCheck -- "No" --> New["Create {phase}-UAT.md"]
    
    New --> PlaywrightCheck{"Playwright/Puppeteer MCP available?"}
    PlaywrightCheck -- "Yes" --> AutoUI["Automated UI Verification"]
    PlaywrightCheck -- "No" --> SummaryScan["Scan SUMMARY.md for deliverables"]
    
    AutoUI --> SummaryScan
    SummaryScan --> TestExtract["Extract Observable Tests"]
    
    TestExtract --> UATLoop["UAT Loop: present_test"]
    UATLoop --> UserFeedback["User: pass/fail/skip"]
    UserFeedback --> ProcessResponse["Process Response & Update UAT.md"]
    
    ProcessResponse -- "Gaps Found" --> Diagnose["get-shit-done/workflows/diagnose-issues.md"]
    Diagnose --> DebugAgents["Spawn agents/gsd-debugger.md"]
    DebugAgents --> PlanGaps["/gsd:plan-phase --gaps"]
```
Sources: [get-shit-done/workflows/verify-work.md:27-133](), [get-shit-done/workflows/diagnose-issues.md:1-7](), [agents/gsd-debugger.md:17-22]()

### Conversational UAT (User Acceptance Testing)

GSD uses a "Show expected, ask if reality matches" philosophy for UAT. The system presents what *should* happen based on `SUMMARY.md` accomplishments, and the user confirms the reality. [get-shit-done/workflows/verify-work.md:13-21]()

**Key Features:**
1. **Automated UI Verification:** If `mcp__playwright__*` or `mcp__puppeteer__*` tools are present, GSD attempts to navigate to component URLs, take screenshots, and compare them against `UI-SPEC.md` requirements. Checkpoints that clearly match are auto-verified. [get-shit-done/workflows/verify-work.md:100-134]()
2. **MVP-Mode UAT:** When `MVP_MODE` is active, the workflow enforces a User-Story goal format and reorders tests to prioritize user-flow walk-throughs (actions like fill, click, observe) over technical checks. [get-shit-done/workflows/verify-work.md:148-171]()
3. **Deliverable Extraction:** The orchestrator parses `SUMMARY.md` files for "Accomplishments" and "User-facing changes". [get-shit-done/workflows/verify-work.md:172-185]()
4. **Smoke Test Injection:** If critical files (e.g., `server.ts`, `app.js`, `database/*`, `migrations/*`) were modified, a "Cold Start Smoke Test" is prepended to catch environment/startup regressions. [get-shit-done/workflows/verify-work.md:187-199]()
5. **Response Processing:**
    - **Pass:** `yes`, `y`, `next`, or empty response. [get-shit-done/workflows/verify-work.md:17-18]()
    - **Fail:** Any descriptive text explaining a discrepancy is logged as an issue, with severity inferred from natural language. [get-shit-done/workflows/verify-work.md:18-21]()

Sources: [get-shit-done/workflows/verify-work.md:13-199](), [get-shit-done/workflows/verify-work.md:148-171]()

---

## Goal-Backward Code Verification

While UAT focuses on user experience, the `gsd-verifier` agent performs a deep technical audit of the codebase. [agents/gsd-verifier.md:1-4]()

### The Three-Level Verification Model

The verifier decomposes the phase goal into three levels of evidence: [agents/gsd-verifier.md:57-69]() [get-shit-done/workflows/verify-phase.md:12-18]()

| Level | Name | Description | Verification Method |
| :--- | :--- | :--- | :--- |
| **Level 1** | **Truths** | Observable behaviors (e.g., "User can login"). | Logic check against supporting artifacts. |
| **Level 2** | **Artifacts** | Concrete files (e.g., `Login.tsx`). | `gsd-sdk query verify.artifacts` (exists + substantive). |
| **Level 3** | **Key Links** | Wiring between artifacts (e.g., `Login.tsx` calls `/api/login`). | `gsd-sdk query verify.key-links` (grep for imports/usage). |

### Verifier Implementation

The `gsd-verifier` agent utilizes `gsd-sdk` queries to automate file scanning and pattern matching. It supports a **Re-verification Mode** if a previous `VERIFICATION.md` exists with gaps, allowing it to skip regression checks on previously passed items. [agents/gsd-verifier.md:79-97]()

```mermaid
graph TD
    Verifier["agents/gsd-verifier.md"] --> LoadContext["Load ROADMAP.md & PLAN.md"]
    LoadContext --> EstablishMustHaves["Establish Must-Haves (Truths/Artifacts/Links)"]
    EstablishMustHaves --> VerifyArtifacts["gsd-sdk query verify.artifacts"]
    EstablishMustHaves --> VerifyLinks["gsd-sdk query verify.key-links"]
    VerifyArtifacts --> VerifyTruths["Determine Truth Status (✓/✗/?)"]
    VerifyLinks --> VerifyTruths
    VerifyTruths --> AdversarialStance["Apply Adversarial Stance: Assume Fail until Proven"]
    AdversarialStance --> Report["Generate VERIFICATION.md"]
```
Sources: [agents/gsd-verifier.md:25-39](), [agents/gsd-verifier.md:99-164](), [get-shit-done/workflows/verify-phase.md:28-146]()

---

## Gap Detection and Diagnosis

When UAT or automated verification fails, the workflow transitions from detection to diagnosis. GSD follows the principle: **Diagnose before planning fixes.** [get-shit-done/workflows/diagnose-issues.md:20-27]()

### Parallel Diagnosis Workflow

The `diagnose-issues.md` workflow orchestrates parallel `gsd-debugger` agents to investigate root causes for every gap found during UAT. [get-shit-done/workflows/diagnose-issues.md:1-7]()

```mermaid
graph LR
    UAT["UAT.md (status: failed)"] --> Parser["get-shit-done/workflows/diagnose-issues.md"]
    Parser --> Dispatcher["Spawn agents/gsd-debugger.md"]
    
    subgraph "Parallel Investigation"
        Agent1["gsd-debugger (Gap 1)"]
        Agent2["gsd-debugger (Gap 2)"]
    end
    
    Agent1 --> Root1["Root Cause 1"]
    Agent2 --> Root2["Root Cause 2"]
    
    Root1 --> Update["Update UAT.md with diagnoses"]
    Root2 --> Update
    Update --> Plan["/gsd:plan-phase --gaps"]
```
Sources: [get-shit-done/workflows/diagnose-issues.md:31-111](), [agents/gsd-debugger.md:14-33]()

### The gsd-debugger Agent

The `gsd-debugger` is a specialized subagent that uses the scientific method (falsifiable hypothesis testing) to find root causes. [agents/gsd-debugger.md:49-65]() It operates in two modes:
- **`find_root_cause_only`**: Used during UAT verification to update the gap list without applying fixes. [get-shit-done/workflows/diagnose-issues.md:118]()
- **`find_and_fix`**: Standard mode for standalone debugging. [agents/gsd-debugger.md:22]()

**Diagnosis Artifacts:**
For every gap, a `DEBUG-{slug}.md` file is created in `.planning/debug/` containing the specific root cause and evidence summary. [get-shit-done/workflows/diagnose-issues.md:123-141]()

Sources: [get-shit-done/workflows/diagnose-issues.md:86-146](), [agents/gsd-debugger.md:14-33]()

---

## Implementation Details

### Key SDK Queries and Tools

- **`verify.artifacts`**: Checks if files listed in `PLAN.md` frontmatter exist and contain substantive content (not stubs). [get-shit-done/workflows/verify-phase.md:105-115]()
- **`verify.key-links`**: Validates wiring between artifacts (e.g., checking if a component actually imports and uses a service). This is implemented in the SDK via `verifyKeyLinks`. [get-shit-done/workflows/verify-phase.md:148-158]() [sdk/src/query/validate.ts:161-190]()
- **`init.verify-work`**: Bootstraps the verification environment with phase metadata and available agents. [get-shit-done/workflows/verify-work.md:29-40]()

### Data Structures

**UAT Gap Entry (YAML):**
Gaps are stored in the `UAT.md` file using a structured YAML format that the `gsd-planner` consumes during gap closure planning. [get-shit-done/workflows/diagnose-issues.md:160-174]()

```yaml
- truth: "Comment appears immediately after submission"
  status: failed
  reason: "User reported: works but doesn't show until I refresh the page"
  severity: major
  test: 2
  root_cause: "useEffect in CommentList.tsx missing commentCount dependency"
  artifacts:
    - path: "src/components/CommentList.tsx"
      issue: "useEffect missing dependency"
  missing:
    - "Add commentCount to useEffect dependency array"
  debug_session: .planning/debug/comment-not-refreshing.md
```
Sources: [get-shit-done/workflows/diagnose-issues.md:157-182]()

### Verification Status Mapping

Artifacts are evaluated against three criteria: existence, substance (not a stub), and wiring. [get-shit-done/workflows/verify-phase.md:129-135]()

| Exists | Substantive | Wired | Status |
| :--- | :--- | :--- | :--- |
| ✓ | ✓ | ✓ | **✓ VERIFIED** |
| ✓ | ✓ | ✗ | **⚠️ ORPHANED** |
| ✓ | ✗ | - | **✗ STUB** |
| ✗ | - | - | **✗ MISSING** |

Sources: [get-shit-done/workflows/verify-phase.md:129-135]()

---

# Page: Milestone Completion Workflow

# Milestone Completion Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3409-phase-remove-force-position.md](.changeset/3409-phase-remove-force-position.md)
- [.changeset/3493-extract-milestone-generic-heading.md](.changeset/3493-extract-milestone-generic-heading.md)
- [.changeset/3517-phase-complete-state-staleness.md](.changeset/3517-phase-complete-state-staleness.md)
- [.changeset/fix-3088-milestone-state-fallback-sections.md](.changeset/fix-3088-milestone-state-fallback-sections.md)
- [.changeset/nimble-deer-chatter.md](.changeset/nimble-deer-chatter.md)
- [.changeset/steady-bears-purr.md](.changeset/steady-bears-purr.md)
- [commands/gsd/audit-milestone.md](commands/gsd/audit-milestone.md)
- [commands/gsd/complete-milestone.md](commands/gsd/complete-milestone.md)
- [commands/gsd/new-milestone.md](commands/gsd/new-milestone.md)
- [commands/gsd/new-project.md](commands/gsd/new-project.md)
- [commands/gsd/progress.md](commands/gsd/progress.md)
- [get-shit-done/bin/lib/milestone.cjs](get-shit-done/bin/lib/milestone.cjs)
- [get-shit-done/bin/lib/phase-command-router.cjs](get-shit-done/bin/lib/phase-command-router.cjs)
- [get-shit-done/bin/lib/phases-command-router.cjs](get-shit-done/bin/lib/phases-command-router.cjs)
- [get-shit-done/references/questioning.md](get-shit-done/references/questioning.md)
- [get-shit-done/templates/discovery.md](get-shit-done/templates/discovery.md)
- [get-shit-done/workflows/discovery-phase.md](get-shit-done/workflows/discovery-phase.md)
- [sdk/src/query/index.ts](sdk/src/query/index.ts)
- [sdk/src/query/phase-lifecycle.test.ts](sdk/src/query/phase-lifecycle.test.ts)
- [sdk/src/query/phase-lifecycle.ts](sdk/src/query/phase-lifecycle.ts)
- [sdk/src/query/roadmap.test.ts](sdk/src/query/roadmap.test.ts)
- [sdk/src/query/roadmap.ts](sdk/src/query/roadmap.ts)
- [sdk/src/query/state-mutation.test.ts](sdk/src/query/state-mutation.test.ts)
- [sdk/src/query/state-mutation.ts](sdk/src/query/state-mutation.ts)
- [sdk/src/query/verify.ts](sdk/src/query/verify.ts)
- [tests/bug-2676-parallel-milestone-phase-complete.test.cjs](tests/bug-2676-parallel-milestone-phase-complete.test.cjs)
- [tests/bug-2684-milestone-complete-version.test.cjs](tests/bug-2684-milestone-complete-version.test.cjs)
- [tests/bug-3517-phase-complete-state-md-staleness.test.cjs](tests/bug-3517-phase-complete-state-md-staleness.test.cjs)
- [tests/feat-3251-command-aliases-manifest-coverage.test.cjs](tests/feat-3251-command-aliases-manifest-coverage.test.cjs)
- [tests/milestone.test.cjs](tests/milestone.test.cjs)
- [tests/roadmap-phase-fallback.test.cjs](tests/roadmap-phase-fallback.test.cjs)

</details>



## Purpose and Scope

This document describes the **milestone completion workflow** that marks a shipped version (v1.0, v1.1, v2.0) as complete. The workflow creates a historical record in `MILESTONES.md`, performs a comprehensive `PROJECT.md` evolution review, archives milestone documentation to `.planning/milestones/`, reorganizes `ROADMAP.md` with milestone groupings, and tags the release in git.

**Sources:** [get-shit-done/bin/lib/milestone.cjs:1-13](), [commands/gsd/complete-milestone.md:1-5]()

---

## Workflow Overview Diagram

```mermaid
graph TB
    Start(["/gsd:complete-milestone"]) --> AuditOpen["step: pre_close_artifact_audit<br/>'gsd-tools audit-open'"]
    
    AuditOpen --> AuditCheck{Open items?}
    AuditCheck -->|Yes| ResolveOptions["Present options:<br/>[R] Resolve<br/>[A] Acknowledge (Defer)<br/>[C] Cancel"]
    ResolveOptions -->|Acknowledge| DeferItems["Write to STATE.md<br/>'## Deferred Items'"]
    DeferItems --> VerifyReadiness
    
    AuditCheck -->|No| VerifyReadiness["step: verify_readiness<br/>'roadmap analyze'<br/>REQUIREMENTS.md check"]
    
    VerifyReadiness --> ReadyCheck{All phases<br/>complete?<br/>Requirements<br/>checked?}
    
    ReadyCheck -->|Incomplete| Options["Present options:<br/>1. Proceed anyway<br/>2. Run audit<br/>3. Abort"]
    Options -->|Proceed| GatherStats
    Options -->|Audit| Audit["/gsd:audit-milestone"]
    Options -->|Abort| End([Stop])
    
    ReadyCheck -->|Complete| ModeCheck{config.mode}
    ModeCheck -->|yolo| GatherStats["step: gather_stats<br/>git log analysis<br/>LOC counting"]
    ModeCheck -->|interactive| Confirm["User confirmation:<br/>Ready to ship?"]
    Confirm -->|yes| GatherStats
    Confirm -->|wait| End
    
    GatherStats --> ExtractAccomp["step: extract_accomplishments<br/>'gsd-tools milestone.complete' CLI<br/>one_liner from SUMMARY.md"]
    
    ExtractAccomp --> ProjectEvolution["step: evolve_project_full_review<br/>Update all PROJECT.md sections:<br/>- What This Is<br/>- Core Value<br/>- Requirements (Active → Validated)<br/>- Key Decisions<br/>- Context"]
    
    ProjectEvolution --> ArchiveMilestone["step: archive_milestone<br/>'cmdMilestoneComplete' in milestone.cjs<br/>Creates MILESTONES.md entry<br/>Archives ROADMAP/REQUIREMENTS"]
    
    ArchiveMilestone --> ReorganizeRoadmap["reorganize_roadmap<br/>Group phases in collapsible sections<br/>Update STATE.md milestone"]
    
    UpdateState["update_state<br/>Clear decisions/blockers<br/>Update project reference"]
    
    ReorganizeRoadmap --> UpdateState
    
    UpdateState --> BranchCheck{branching_strategy}
    
    BranchCheck -->|none| GitTag
    BranchCheck -->|phase/milestone| HandleBranches["handle_branches<br/>Offer merge options:<br/>- Squash merge<br/>- Merge with history<br/>- Delete<br/>- Keep"]
    
    HandleBranches --> GitTag["git_tag<br/>git tag -a v[X.Y]<br/>Push to remote"]
    
    GitTag --> CommitMilestone["git_commit_milestone<br/>'gsd-tools commit' CLI with archive files"]
    
    CommitMilestone --> OfferNext["offer_next<br/>Present /gsd:new-milestone"]
    
    OfferNext --> Complete([Milestone Complete])
```

**Diagram: Complete Milestone Workflow State Machine**

**Sources:** [get-shit-done/bin/lib/milestone.cjs:92-185](), [sdk/src/query/phase-lifecycle.ts:72-185]()

---

## Readiness and Artifact Audit

### Open Artifact Audit
Before closing, the workflow runs a comprehensive audit of open items (debug sessions, quick tasks, etc.). Acknowledged items are written to `STATE.md` under a `## Deferred Items` section and noted in the `MILESTONES.md` entry.

### Phase Completion Check
The workflow uses `roadmapAnalyze` to verify all phases are complete. It correlates `ROADMAP.md` entries with the physical existence of directories in `.planning/phases/`.
- Verifies `disk_status` for all phases in the milestone [sdk/src/query/roadmap.ts:3-17]().
- Ensures all plans have corresponding `SUMMARY.md` files [get-shit-done/bin/lib/milestone.cjs:133-134]().

### Requirements Traceability Check
The workflow parses `REQUIREMENTS.md` to verify requirement completion:
- It uses `cmdRequirementsMarkComplete` to ensure specific IDs are updated [get-shit-done/bin/lib/milestone.cjs:14-30]().
- It identifies checkbox patterns (`- [x] **REQ-ID**`) and table statuses (`| REQ-ID | ... | Complete |`) [get-shit-done/bin/lib/milestone.cjs:49-62]().

**Sources:** [get-shit-done/bin/lib/milestone.cjs:14-90](), [sdk/src/query/roadmap.ts:3-17]()

---

## Statistics and Accomplishments

### Stats Gathering
The `cmdMilestoneComplete` function iterates through phase directories belonging to the milestone [get-shit-done/bin/lib/milestone.cjs:127-130]().
- **Phases**: Count of directories matched by `getMilestonePhaseFilter` [get-shit-done/bin/lib/milestone.cjs:112-130]().
- **Plans**: Count of `*-PLAN.md` or `PLAN.md` files [get-shit-done/bin/lib/milestone.cjs:132-134]().
- **Tasks**: Extracted from `SUMMARY.md` by matching `**Tasks:** N` or counting `<task>` tags [get-shit-done/bin/lib/milestone.cjs:147-153]().

### Accomplishment Extraction
One-liners are extracted from every `SUMMARY.md` in the milestone.
- The tool prioritizes the `one-liner` frontmatter field via `extractFrontmatter` [get-shit-done/bin/lib/milestone.cjs:140-141]().
- It falls back to `extractOneLinerFromBody` for legacy or non-frontmatter summaries [get-shit-done/bin/lib/milestone.cjs:141-141]().

**Sources:** [get-shit-done/bin/lib/milestone.cjs:117-158](), [sdk/src/query/phase-lifecycle-policy.ts:56-56]()

---

## Implementation: cmdMilestoneComplete

The core logic for archiving and record-keeping is implemented in `get-shit-done/bin/lib/milestone.cjs`.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        cmdMC["cmdMilestoneComplete()"]
        isDim["getMilestonePhaseFilter()"]
        fmExt["extractFrontmatter()"]
        pathP["planningPaths()"]
        atW["platformWriteSync()"]
    end

    subgraph "Natural_Language_Space"
        ArchiveRoadmap["Archive ROADMAP.md"]
        ArchiveReqs["Archive REQUIREMENTS.md"]
        ExtractOneLiners["Extract One-Liners"]
        UpdateMilestones["Update MILESTONES.md"]
        SafetyCommit["Safety Commit Archive"]
    end

    cmdMC --> isDim
    cmdMC --> fmExt
    cmdMC --> pathP
    cmdMC --> atW
    
    cmdMC -.-> ArchiveRoadmap
    cmdMC -.-> ArchiveReqs
    cmdMC -.-> ExtractOneLiners
    cmdMC -.-> UpdateMilestones
    cmdMC -.-> SafetyCommit
```

**Diagram: Mapping Milestone Completion Logic to Code Entities**

### Key Code Entities

| Function | File | Responsibility |
|----------|------|----------------|
| `cmdMilestoneComplete` | [get-shit-done/bin/lib/milestone.cjs:92-185]() | Orchestrates file archiving and `MILESTONES.md` generation. |
| `getMilestonePhaseFilter` | [get-shit-done/bin/lib/milestone.cjs:112-112]() | Returns a filter function to identify phases belonging to a specific version. |
| `extractFrontmatter` | [get-shit-done/bin/lib/milestone.cjs:140-140]() | Parses summary files for `one-liner` and metadata. |
| `planningPaths` | [get-shit-done/bin/lib/milestone.cjs:97-99]() | Resolves paths for `ROADMAP.md`, `REQUIREMENTS.md`, and `STATE.md`. |
| `getMilestoneInfo` | [sdk/src/query/roadmap.ts:104-157]() | Resolves the current milestone version and name from ROADMAP/STATE. |

**Sources:** [get-shit-done/bin/lib/milestone.cjs:92-185](), [sdk/src/query/roadmap.ts:104-157]()

---

## Archival and Reorganization

### File Archival
1. **ROADMAP**: Copied to `.planning/milestones/[version]-ROADMAP.md` [get-shit-done/bin/lib/milestone.cjs:161-164]().
2. **REQUIREMENTS**: Copied to `.planning/milestones/[version]-REQUIREMENTS.md` with an "Archived: SHIPPED" header [get-shit-done/bin/lib/milestone.cjs:167-171]().
3. **AUDIT**: Any existing `*-MILESTONE-AUDIT.md` is moved to the archive directory [get-shit-done/bin/lib/milestone.cjs:174-177]().
4. **PHASES**: If `--archive-phases` is provided, phase directories are moved to `.planning/milestones/[version]-phases/` [tests/milestone.test.cjs:142-176]().

### MILESTONES.md Entry
The tool creates or prepends to `MILESTONES.md` in reverse-chronological order [tests/milestone.test.cjs:76-100]().
The entry includes:
- Version and Name [get-shit-done/bin/lib/milestone.cjs:180-181]().
- Stats (Phases, Plans, Tasks) [get-shit-done/bin/lib/milestone.cjs:181-181]().
- Bulleted list of accomplishments from summaries [get-shit-done/bin/lib/milestone.cjs:180-180]().

**Sources:** [get-shit-done/bin/lib/milestone.cjs:160-185](), [tests/milestone.test.cjs:142-176]()

---

## Git Integration and Tagging

### Release Tagging
The workflow creates an annotated git tag (e.g., `v1.0`) and pushes it to the remote. This ensures that the codebase state is permanently associated with the milestone completion documentation.

### Cleanup and Next Milestone
After archival and tagging:
- `STATE.md` is updated to reflect the new milestone version and name using `stateReplaceFieldWithFallback` [get-shit-done/bin/lib/milestone.cjs:183-183]().
- The `status` in `STATE.md` is typically set to `planning` or `ready` for the next cycle [sdk/src/query/state-mutation.test.ts:14-31]().
- The workflow repairs missing narrative sections in `STATE.md` (e.g., `## Current Position`) to ensure the state remains deterministic [sdk/src/query/state-mutation.test.ts:27-31]().
- The system offers to start the next cycle via `/gsd:new-milestone` [commands/gsd/new-milestone.md:1-26]().

**Sources:** [get-shit-done/bin/lib/milestone.cjs:183-183](), [sdk/src/query/state-mutation.test.ts:14-62](), [commands/gsd/new-milestone.md:1-26]()

---

# Page: Progress and Resume Workflows

# Progress and Resume Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/manager.md](commands/gsd/manager.md)
- [commands/gsd/pause-work.md](commands/gsd/pause-work.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/settings.md](commands/gsd/settings.md)
- [get-shit-done/references/artifact-types.md](get-shit-done/references/artifact-types.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase-assumptions.md](get-shit-done/workflows/discuss-phase-assumptions.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/manager.md](get-shit-done/workflows/manager.md)
- [get-shit-done/workflows/pause-work.md](get-shit-done/workflows/pause-work.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/ship.md](get-shit-done/workflows/ship.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/ui-phase.md](get-shit-done/workflows/ui-phase.md)
- [get-shit-done/workflows/ui-review.md](get-shit-done/workflows/ui-review.md)
- [tests/agent-skills.test.cjs](tests/agent-skills.test.cjs)
- [tests/anti-pattern-enforcement.test.cjs](tests/anti-pattern-enforcement.test.cjs)
- [tests/augment-conversion.test.cjs](tests/augment-conversion.test.cjs)
- [tests/bug-2268-parallel-discuss.test.cjs](tests/bug-2268-parallel-discuss.test.cjs)
- [tests/code-review-command.test.cjs](tests/code-review-command.test.cjs)
- [tests/init-manager.test.cjs](tests/init-manager.test.cjs)
- [tests/methodology-artifact.test.cjs](tests/methodology-artifact.test.cjs)
- [tests/pause-work-improvements.test.cjs](tests/pause-work-improvements.test.cjs)

</details>



## Purpose and Scope

This page documents the `/gsd:progress` routing logic, the `resume-project` workflow, and the `/gsd:pause-work` / `/gsd:resume-work` continuity system. These components provide intelligent navigation and session restoration for GSD projects. The progress command analyzes project state to route users to the next logical action, while the resume workflow restores full context when returning to a project or recovering from interrupted work.

**Sources:** [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/resume-project.md:9-11](), [get-shit-done/workflows/pause-work.md:1-3]()

---

## The Progress Command

The `/gsd:progress` command provides situational awareness and intelligent routing. It minimizes orchestrator context usage by using structured extraction from the SDK instead of reading full project files.

### Routing Logic Overview

The progress command implements a routing decision tree based on verified counts of plans, summaries, and verification artifacts.

| Route | Condition | Action |
|-------|-----------|--------|
| **Route A** | `summaries < plans` | Execute pending plan via `/gsd:execute-phase` |
| **Route B** | `plans == 0` | Create plans via `/gsd:plan-phase` (or `/gsd:discuss-phase` if no context) |
| **Route E** | `uat_with_gaps > 0` | Plan gap fixes via `/gsd:plan-phase {phase} --gaps` |
| **Route E.2**| `uat_partial > 0` | Complete testing via `/gsd:verify-work {phase}` |
| **Route F** | Phase complete | Transition to next phase or audit milestone |

**Sources:** [get-shit-done/workflows/progress.md:168-203]()

### Progress Routing and Data Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd["/gsd:progress"]
        NextAction["'What's Next?'"]
    end

    subgraph "Code_Entity_Space"
        ProgressWF["workflows/progress.md"]
        GSDSDK["gsd-sdk query"]
        StateSnap["state-snapshot"]
        RoadmapAnalyze["roadmap.analyze"]
        SummaryExtract["summary-extract"]
        
        ProgressWF -- "calls" --> GSDSDK
        GSDSDK -- "executes" --> StateSnap
        GSDSDK -- "executes" --> RoadmapAnalyze
        GSDSDK -- "executes" --> SummaryExtract
    end

    subgraph "Filesystem_Source_of_Truth"
        STATE[".planning/STATE.md"]
        ROADMAP[".planning/ROADMAP.md"]
        PHASES[".planning/phases/*"]
        SUMMARIES["*-SUMMARY.md"]
    end

    UserCmd --> ProgressWF
    ProgressWF --> NextAction
    
    StateSnap -.-> STATE
    RoadmapAnalyze -.-> ROADMAP
    SummaryExtract -.-> SUMMARIES
    ProgressWF -- "glob check" --> PHASES
```

**Diagram: Progress Workflow to Code Entity Association**

The workflow relies on the SDK to extract structured data from the filesystem, allowing the AI to make routing decisions without consuming its context window with large Markdown files [get-shit-done/workflows/progress.md:44-52]().

**Sources:** [get-shit-done/workflows/progress.md:44-80]()

### Verification Debt Tracking
Progress includes a cross-phase health check. If outstanding verification debt (pending, skipped, or blocked UAT items) is found across any phase in the current milestone, a warning is presented [get-shit-done/workflows/progress.md:196-203]().

---

## The Pause and Resume System

GSD uses a dual-artifact system to preserve state: `HANDOFF.json` for machine-readable state and `.continue-here.md` for human-readable context.

### Pause Work Flow
The `/gsd:pause-work` command detects the active context (Phase, Spike, Sketch, or Deliberation) and gathers the current position, work remaining, and key decisions [get-shit-done/workflows/pause-work.md:11-37]().

A critical feature of the pause workflow is the **Blocking Constraint** [get-shit-done/workflows/pause-work.md:51-54](). If a methodological failure or anti-pattern is discovered during a session, it is recorded in the handoff. Resuming agents MUST acknowledge these constraints before proceeding [get-shit-done/workflows/pause-work.md:121-128]().

**Sources:** [get-shit-done/workflows/pause-work.md:1-145]()

### Resume Work Flow
The `resume-project` workflow is triggered when a user returns to an existing project or uses terms like "continue" or "resume" [get-shit-done/workflows/resume-project.md:1-7]().

1. **Initialization**: Calls `gsd-sdk query init.resume` to check for core planning files [get-shit-done/workflows/resume-project.md:22-25]().
2. **Interruption Detection**: Checks for four levels of incomplete work:
    - **Interrupted Agents**: Checks `has_interrupted_agent` and `interrupted_agent_id` from the init JSON [get-shit-done/workflows/resume-project.md:84-87]().
    - **Structured Handoffs**: Checks for `.planning/HANDOFF.json` [get-shit-done/workflows/resume-project.md:66-67]().
    - **Checkpoints**: Looks for `.continue-here*.md` files across phases, spikes, and sketches [get-shit-done/workflows/resume-project.md:69-75]().
    - **Incomplete Plans**: Identifies `PLAN.md` files without a corresponding `SUMMARY.md` [get-shit-done/workflows/resume-project.md:77-82]().
3. **Action Determination**: Prioritizes resuming interrupted agents (using the `Task` tool `resume` parameter) or structured handoffs over starting new tasks [get-shit-done/workflows/resume-project.md:161-197]().

### Resume and Pause Handoffs

```mermaid
graph TD
    subgraph "Handoff_Mechanisms"
        PauseCmd["/gsd:pause-work"]
        HandoffJSON[".planning/HANDOFF.json"]
        ContinueFile[".continue-here.md"]
        AgentHistory["agent-history.json"]
    end

    subgraph "Resume_Logic_workflows_resume-project.md"
        StepInit["step: initialize"]
        StepCheck["step: check_incomplete_work"]
        StepNext["step: determine_next_action"]
    end

    PauseCmd -- "creates" --> HandoffJSON
    PauseCmd -- "creates" --> ContinueFile
    StepInit -- "detects" --> AgentHistory
    StepCheck -- "parses" --> HandoffJSON
    StepCheck -- "reads" --> ContinueFile
    
    HandoffJSON --> StepNext
    ContinueFile --> StepNext
    AgentHistory --> StepNext
```

**Diagram: Resume Handoff Data Flow**

**Sources:** [get-shit-done/workflows/resume-project.md:62-117](), [get-shit-done/workflows/pause-work.md:65-106]()

---

## Internal Transitions

The `transition.md` workflow is an internal process invoked after phase verification or during auto-advance [get-shit-done/workflows/transition.md:5-7]().

### Transition Process
1. **Verify Completion**: Ensures all plans in the current phase have matching `SUMMARY.md` files [get-shit-done/workflows/transition.md:53-68]().
2. **Debt Check**: Scans for outstanding items in `*-UAT.md` or `*-VERIFICATION.md`. If debt exists, it notifies the user but does not block the transition [get-shit-done/workflows/transition.md:77-99]().
3. **State Advance**: Delegates to `gsd-sdk query phase.complete`, which updates `ROADMAP.md` checkboxes and advances `STATE.md` to the next phase [get-shit-done/workflows/transition.md:161-178]().
4. **Project Evolution**: Updates `PROJECT.md` by moving requirements from "Active" to "Validated" or "Out of Scope" based on phase summaries [get-shit-done/workflows/transition.md:187-226]().
5. **Graduation Scan**: Performs a final scan to identify if the project has reached a "graduation" state where core objectives are met [get-shit-done/workflows/transition.md:274-276]().

**Sources:** [get-shit-done/workflows/transition.md:1-276]()

---

## Summary of Key Workflow Files

| File | Role | Key Function/Step |
|------|------|-------------------|
| `workflows/progress.md` | Routing Orchestrator | `step: route` (Routes A-F) [get-shit-done/workflows/progress.md:168-203]() |
| `workflows/resume-project.md` | Context Restorer | `step: check_incomplete_work` [get-shit-done/workflows/resume-project.md:62-117]() |
| `workflows/pause-work.md` | State Preserver | `step: write_structured` [get-shit-done/workflows/pause-work.md:65-106]() |
| `workflows/transition.md` | Phase Advancer | `step: update_roadmap_and_state` [get-shit-done/workflows/transition.md:161-178]() |

**Sources:** [get-shit-done/workflows/progress.md:9-141](), [get-shit-done/workflows/resume-project.md:17-154](), [get-shit-done/workflows/transition.md:37-178](), [get-shit-done/workflows/pause-work.md:9-106]()

---

# Page: AI Integration Phase Workflow

# AI Integration Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sturdy-rams-forage.md](.changeset/sturdy-rams-forage.md)
- [agents/gsd-advisor-researcher.md](agents/gsd-advisor-researcher.md)
- [agents/gsd-ai-researcher.md](agents/gsd-ai-researcher.md)
- [agents/gsd-domain-researcher.md](agents/gsd-domain-researcher.md)
- [agents/gsd-eval-planner.md](agents/gsd-eval-planner.md)
- [agents/gsd-ui-auditor.md](agents/gsd-ui-auditor.md)
- [agents/gsd-ui-checker.md](agents/gsd-ui-checker.md)
- [agents/gsd-ui-researcher.md](agents/gsd-ui-researcher.md)
- [commands/gsd/ai-integration-phase.md](commands/gsd/ai-integration-phase.md)
- [commands/gsd/eval-review.md](commands/gsd/eval-review.md)
- [commands/gsd/forensics.md](commands/gsd/forensics.md)
- [commands/gsd/inbox.md](commands/gsd/inbox.md)
- [commands/gsd/plan-review-convergence.md](commands/gsd/plan-review-convergence.md)
- [commands/gsd/spec-phase.md](commands/gsd/spec-phase.md)
- [commands/gsd/ui-phase.md](commands/gsd/ui-phase.md)
- [commands/gsd/ui-review.md](commands/gsd/ui-review.md)
- [commands/gsd/ultraplan-phase.md](commands/gsd/ultraplan-phase.md)
- [get-shit-done/templates/UI-SPEC.md](get-shit-done/templates/UI-SPEC.md)
- [get-shit-done/workflows/forensics.md](get-shit-done/workflows/forensics.md)
- [tests/bug-3212-execute-phase-stall-safe-resume.test.cjs](tests/bug-3212-execute-phase-stall-safe-resume.test.cjs)
- [tests/forensics.test.cjs](tests/forensics.test.cjs)
- [tests/playwright-ui-verify.test.cjs](tests/playwright-ui-verify.test.cjs)

</details>



The **AI Integration Phase Workflow** (`/gsd:ai-integration-phase`) is a specialized design-contract generation process for phases involving the development of AI systems. It orchestrates four specialized agents to produce an `AI-SPEC.md` file, which serves as a locked technical agreement before implementation begins. This workflow prevents common AI development failures such as improper framework selection, neglected evaluation strategies, and "hallucinated" implementation patterns [get-shit-done/workflows/ai-integration-phase.md:1-11]().

## Workflow Architecture

The workflow inserts itself between the `discuss-phase` and `plan-phase` in the standard GSD lifecycle. It ensures that the "How" of AI implementation (frameworks, domain rubrics, and evals) is settled before the `gsd-planner` [agents/gsd-planner.md:2-5]() generates specific implementation tasks [get-shit-done/workflows/ai-integration-phase.md:2-11]().

### The Four Locked Outputs
The resulting `AI-SPEC.md` provides four critical pillars:
1.  **Framework Selection:** The chosen library (e.g., LangChain, DSPy) with rationale and alternatives [get-shit-done/workflows/ai-integration-phase.md:5-5]().
2.  **Implementation Guidance:** Syntax patterns and pitfalls extracted from official documentation [get-shit-done/workflows/ai-integration-phase.md:6-6]().
3.  **Domain Context:** Expert rubrics, failure modes, and regulatory constraints for the specific use case [get-shit-done/workflows/ai-integration-phase.md:7-7]().
4.  **Evaluation Strategy:** Scored dimensions, reference datasets, and online guardrails [get-shit-done/workflows/ai-integration-phase.md:8-8]().

### Sequential Orchestration Diagram
To prevent race conditions where multiple agents attempt to write to the same file simultaneously (Bug #3096), the workflow enforces strict sequential execution for the research steps [get-shit-done/workflows/ai-integration-phase.md:142-143]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDecision["User Preferences (CONTEXT.md)"]
        PhaseGoal["Phase Goal (ROADMAP.md)"]
    end

    subgraph "Orchestrator: ai-integration-phase.md"
        Init["Initialize & Resolve Models"]
        Selector["gsd-framework-selector"]
        ResearcherAI["gsd-ai-researcher"]
        ResearcherDomain["gsd-domain-researcher"]
        EvalPlanner["gsd-eval-planner"]
    end

    subgraph "Code Entity Space (Artifacts)"
        AISPEC["AI-SPEC.md"]
        Template["AI-SPEC.md Template"]
    end

    UserDecision --> Selector
    PhaseGoal --> Selector
    Selector -- "primary_framework" --> Template
    Template --> AISPEC
    
    AISPEC -- "Sequential Step 1" --> ResearcherAI
    ResearcherAI -- "Edit tool (disjoint sections)" --> AISPEC
    
    ResearcherAI -- "Wait for Completion" --> ResearcherDomain
    
    AISPEC -- "Sequential Step 2" --> ResearcherDomain
    ResearcherDomain -- "Edit tool (disjoint sections)" --> AISPEC
    
    ResearcherDomain -- "Wait for Completion" --> EvalPlanner
    EvalPlanner -- "Finalize Eval Strategy" --> AISPEC
```
**Sources:** [get-shit-done/workflows/ai-integration-phase.md:18-208](), [tests/bug-3212-execute-phase-stall-safe-resume.test.cjs:1-10]()

## Implementation Details

### Sequential vs Parallel Discipline
The workflow mandates a strict execution order to ensure data integrity [get-shit-done/workflows/ai-integration-phase.md:142-143]().
*   **Sequential Dispatch:** `gsd-domain-researcher` must wait for `gsd-ai-researcher` to finish [get-shit-done/workflows/ai-integration-phase.md:142-143]().
*   **Edit-Only Discipline:** Agents are strictly forbidden from using the `Write` tool on `AI-SPEC.md`; they must use `Edit` to target specific template placeholders to prevent overwriting other agents' work [get-shit-done/workflows/ai-integration-phase.md:153-156]().

### Agent Roles and Data Flow

| Agent | Responsibility | Key Input |
| :--- | :--- | :--- |
| `gsd-framework-selector` | Chooses the primary stack and identifies eval concerns [get-shit-done/workflows/ai-integration-phase.md:103-123](). | `CONTEXT.md`, `REQUIREMENTS.md` |
| `gsd-ai-researcher` | Extracts implementation patterns from official framework docs using Context7 or WebSearch [agents/gsd-ai-researcher.md:4-15](). | `primary_framework`, `system_type` |
| `gsd-domain-researcher` | Identifies domain-specific failure modes and expert rubrics [agents/gsd-domain-researcher.md:14-28](). | `phase_goal`, `domain_context` |
| `gsd-eval-planner` | Defines the evaluation dimensions and reference dataset spec [agents/gsd-eval-planner.md:2-10](). | `eval_concerns`, `domain_rubrics` |

**Sources:** [get-shit-done/workflows/ai-integration-phase.md:103-208](), [agents/gsd-ai-researcher.md:14-28](), [agents/gsd-domain-researcher.md:14-28]()

## Retroactive Audit: /gsd:eval-review

Once implementation is complete, the `/gsd:eval-review` command (orchestrating `gsd-eval-auditor`) performs an adversarial audit to ensure the code actually reflects the `AI-SPEC.md` contract [agents/gsd-eval-auditor.md:3-4]().

### Evaluation Scoring Logic
The auditor calculates an overall score based on two primary factors:
1.  **Dimension Coverage (60%):** Are the planned rubrics (e.g., faithfulness, relevancy) actually implemented in tests? [agents/gsd-eval-auditor.md:113-113]()
2.  **Infrastructure Audit (40%):** Are eval tools (Promptfoo, Ragas), reference datasets, and online guardrails actually present and configured? [agents/gsd-eval-auditor.md:114-114]()

```mermaid
graph LR
    subgraph "Audit Input"
        SPEC["AI-SPEC.md"]
        CODE["Source Code"]
        SUMM["SUMMARY.md Files"]
    end

    subgraph "gsd-eval-auditor"
        Scan["scan_codebase()"]
        Score["score_dimensions()"]
        Calc["calculate_scores()"]
    end

    subgraph "Output Artifact"
        REVIEW["EVAL-REVIEW.md"]
    end

    SPEC --> Scan
    CODE --> Scan
    SUMM --> Scan
    Scan --> Score
    Score --> Calc
    Calc --> REVIEW
```
**Sources:** [agents/gsd-eval-auditor.md:59-125]()

### Audit Verdicts
The `gsd-eval-auditor` issues one of four verdicts based on the calculated score [agents/gsd-eval-auditor.md:118-123]():
*   **PRODUCTION READY (80-100):** Deploy with monitoring.
*   **NEEDS WORK (60-79):** Address critical gaps before shipping.
*   **SIGNIFICANT GAPS (40-59):** Do not deploy.
*   **NOT IMPLEMENTED (0-39):** Re-implement based on `AI-SPEC.md`.

**Sources:** [agents/gsd-eval-auditor.md:118-123]()

---

# Page: Agent Reference

# Agent Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



## Purpose and Scope

This document provides a technical reference for GSD's specialized AI agents. Agents are autonomous subprocesses spawned by workflows to perform specific tasks with fresh context windows. Each agent has a defined role, tool access permissions, and structured input/output contracts.

For orchestration workflows that spawn these agents, see [Workflows Deep Dive](#5). For detailed implementation of individual agents, see subsections [gsd-planner](#6.1) through [Other Agents](#6.6).

---

## Agent Architecture Overview

GSD implements a **thin orchestrator pattern** where command workflows maintain minimal context and spawn specialized subagents with fresh 200k token contexts for heavy operations [docs/ARCHITECTURE.md:72-75](). This architecture prevents context rot and enables focused task execution.

**Core Agent Design**
- Each agent is defined by a Markdown file with YAML frontmatter specifying metadata, tools, and behavior [agents/gsd-planner.md:1-12]().
- Agents are spawned via `subagent_type` in Claude Code or runtime-equivalent mechanisms [agents/gsd-executor.md:17-18]().
- Fresh context per spawn ensures peak reasoning performance and eliminates contamination [docs/ARCHITECTURE.md:72-75]().
- Agents load context via initialization JSON and project state files (STATE.md) [agents/gsd-executor.md:65-82]().
- **Quality Degradation Curve**: GSD agents are instructed to target <50% context usage for peak performance; quality drops significantly above 70% [agents/gsd-planner.md:142-150]().

Sources: [docs/ARCHITECTURE.md:72-84](), [agents/gsd-planner.md:1-12](), [agents/gsd-planner.md:141-150]()

---

## Agent Execution Flow

```mermaid
graph TB
    Workflow["Workflow Orchestrator<br/>(execute-phase.md, plan-phase.md)"]
    
    Workflow -->|"subagent_type='gsd-phase-researcher'"| ResearcherSpawn["Spawn gsd-phase-researcher"]
    ResearcherSpawn -->|"Fresh 200k context"| Researcher["gsd-phase-researcher<br/>Tools: Read,Write,Bash,WebSearch,Context7"]
    Researcher -->|"RESEARCH.md created"| WorkflowReturn1["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-planner'"| PlannerSpawn["Spawn gsd-planner"]
    PlannerSpawn -->|"Fresh 200k context"| Planner["gsd-planner<br/>Tools: Read,Write,Bash,Grep,Context7"]
    Planner -->|"PLAN.md files created"| WorkflowReturn2["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-plan-checker'"| CheckerSpawn["Spawn gsd-plan-checker"]
    CheckerSpawn -->|"Fresh 200k context"| Checker["gsd-plan-checker<br/>Tools: Read,Bash,Grep (read-only)"]
    Checker -->|"Issues found"| Planner
    Checker -->|"Verification passed"| WorkflowReturn3["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-executor' (parallel)"| ExecutorSpawn["Spawn gsd-executor"]
    ExecutorSpawn -->|"Fresh 200k context"| Executor["gsd-executor<br/>Tools: Read,Write,Edit,Bash"]
    Executor -->|"SUMMARY.md + commits"| WorkflowReturn4["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-verifier'"| VerifierSpawn["Spawn gsd-verifier"]
    VerifierSpawn -->|"Fresh 200k context"| Verifier["gsd-verifier<br/>Tools: Read,Write,Bash,Grep"]
    Verifier -->|"VERIFICATION.md created"| WorkflowReturn5["Return to Workflow"]
    
    style Workflow fill:#f9f9f9
```

**Agent Execution Flow** - Shows how workflows spawn agents with fresh contexts and receive structured results.

Sources: [agents/gsd-planner.md:14-35](), [agents/gsd-executor.md:14-22](), [agents/gsd-plan-checker.md:8-27](), [agents/gsd-phase-researcher.md:14-34](), [agents/gsd-verifier.md:14-23]()

---

## Core Agent Catalog

GSD ships with over 30 specialized agents [docs/INVENTORY.md:13]().

### Primary Execution Agents

| Agent | Purpose | Spawned By | Input | Output | Write Access |
|-------|---------|------------|-------|--------|--------------|
| **gsd-planner** | Creates executable phase plans with task breakdown and dependency graphs | `/gsd:plan-phase` | CONTEXT.md, RESEARCH.md | PLAN.md files | Yes |
| **gsd-plan-checker** | Verifies plans WILL achieve phase goal before execution (9 dimensions) | `/gsd:plan-phase` | PLAN.md files, ROADMAP.md | Issues YAML | No |
| **gsd-executor** | Executes PLAN.md tasks atomically with commits and deviation handling | `/gsd:execute-phase` | PLAN.md, STATE.md | SUMMARY.md + commits | Yes |
| **gsd-verifier** | Verifies code DID achieve phase goal through goal-backward analysis | `/gsd:verify-work` | PLAN.md, codebase | VERIFICATION.md | Yes |
| **gsd-phase-researcher** | Investigates phase technical domain before planning | `/gsd:plan-phase` | Phase description, CONTEXT.md | RESEARCH.md | Yes |

Sources: [docs/INVENTORY.md:17-31](), [agents/gsd-planner.md:1-12](), [agents/gsd-executor.md:1-13](), [agents/gsd-plan-checker.md:1-6](), [agents/gsd-verifier.md:1-12]()

### Specialized Support Agents

| Agent | Purpose | Spawned By | Output |
|-------|---------|------------|--------|
| **gsd-project-researcher** | Researches domain during project initialization | `/gsd:new-project` | .planning/research/ |
| **gsd-codebase-mapper** | Maps existing codebase for brownfield projects | `/gsd:map-codebase` | .planning/codebase/ |
| **gsd-roadmapper** | Creates project roadmaps with phase breakdown | `/gsd:new-project` | ROADMAP.md, STATE.md |
| **gsd-debugger** | Systematic bug investigation using scientific method | `/gsd:debug` | Root cause findings |
| **gsd-code-reviewer** | Analyzes source files for quality and security issues | `/gsd:code-review` | REVIEW.md |

Sources: [docs/INVENTORY.md:19-42](), [agents/gsd-debugger.md:1-13](), [agents/gsd-roadmapper.md:1-13](), [agents/gsd-codebase-mapper.md:1-13]()

---

## Agent Lifecycle Protocol

```mermaid
sequenceDiagram
    participant W as Workflow
    participant A as Agent
    participant FS as File System
    participant G as Git
    
    W->>A: Task(subagent_type="gsd-executor")
    
    Note over A: Load Context
    A->>FS: Read STATE.md, PLAN.md, CONTEXT.md
    
    Note over A: Execute Tasks
    loop for each task
        A->>FS: Write/Edit implementation files
        A->>G: git commit -m "task description"
    end
    
    Note over A: Completion
    A->>FS: Write SUMMARY.md
    A->>W: Return structured result
```

**Agent Lifecycle Protocol** - Mandatory load → execute → return pattern.

Sources: [agents/gsd-executor.md:65-135](), [agents/gsd-planner.md:25-35](), [agents/gsd-verifier.md:79-185]()

---

## Tool Access Model

Agents have explicit tool permissions defined in frontmatter to ensure security and role focus [agents/gsd-planner.md:4]().

### Tool Permission Matrix

| Tool | Purpose | gsd-planner | gsd-checker | gsd-executor | gsd-verifier | gsd-researcher |
|------|---------|-------------|-------------|--------------|--------------|----------------|
| **Read** | Read file contents | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Write** | Create new files | ✓ | ✗ | ✓ | ✓ | ✓ |
| **Edit** | Modify existing files | ✗ | ✗ | ✓ | ✗ | ✗ |
| **Bash** | Execute shell commands | ✓ | ✓ | ✓ | ✓ | ✓ |
| **WebSearch** | Search the web | ✗ | ✗ | ✗ | ✗ | ✓ |
| **Context7** | Library documentation lookup | ✓ | ✗ | ✓ | ✗ | ✓ |

Sources: [agents/gsd-planner.md:4](), [agents/gsd-executor.md:4](), [agents/gsd-plan-checker.md:4](), [agents/gsd-verifier.md:4](), [agents/gsd-phase-researcher.md:4]()

---

## Agent Specialization Patterns

### Goal-Backward Methodology
Two agents use goal-backward verification at different stages to ensure requirements traceability [agents/gsd-verifier.md:62-69]():
- **gsd-plan-checker**: Verifies plans WILL achieve goals by checking requirement coverage, task completeness, and dependency correctness [agents/gsd-plan-checker.md:95-184]().
- **gsd-verifier**: Verifies code DID achieve goals by establishing "must-haves" (truths, artifacts, key links) and verifying them against the actual codebase [agents/gsd-verifier.md:42-53]().

### Deviation Handling
**gsd-executor** implements 4 deviation rules to handle discoveries during execution [agents/gsd-executor.md:137-185]():
1. **Rule 1: Auto-fix bugs** (broken behavior, errors, incorrect output) [agents/gsd-executor.md:146-152]().
2. **Rule 2: Auto-add critical functionality** (security, validation, error handling) [agents/gsd-executor.md:154-164]().
3. **Rule 3: Auto-fix blocking issues** (dependencies, imports, build config) [agents/gsd-executor.md:166-172]().
4. **Rule 4: Ask about architectural changes** (structural modifications, new tables) [agents/gsd-executor.md:174-184]().

### Scientific Debugging
**gsd-debugger** follows a falsifiable hypothesis testing framework to isolate root causes [agents/gsd-debugger.md:49-65](). It uses binary search techniques to isolate failure points in large codebases [agents/gsd-debugger.md:169-179]().

### Codebase Mapping
**gsd-codebase-mapper** performs domain-specific scans (tech, arch, quality, concerns) to produce documentation in `.planning/codebase/` [agents/gsd-codebase-mapper.md:17-22](). It supports an incremental-remap mode via the `--paths` hint to refresh specific subtrees [agents/gsd-codebase-mapper.md:98-105]().

---

## Project Context Discovery

All agents follow a standard discovery protocol to ensure alignment with project conventions [agents/gsd-planner.md:41-49]():
1. **Project instructions**: Read `./CLAUDE.md` for guidelines and conventions [agents/gsd-executor.md:54]().
2. **Project skills**: Check `.claude/skills/` or `.agents/skills/` for patterns and library rules [agents/gsd-plan-checker.md:56-64]().
3. **User Decisions**: Honor locked decisions from `CONTEXT.md` produced during discussion [agents/gsd-planner.md:52-73]().

Sources: [agents/gsd-planner.md:41-49](), [agents/gsd-executor.md:51-61](), [agents/gsd-verifier.md:47-55]()

---

## Agent-to-Agent Communication

Agents communicate through file artifacts produced in the `.planning/` directory, maintaining a persistent audit trail.

| Artifact | Producer | Consumer | Purpose |
|----------|----------|----------|---------|
| `RESEARCH.md` | gsd-phase-researcher | gsd-planner | Technical domain investigation [agents/gsd-phase-researcher.md:83-98]() |
| `PLAN.md` | gsd-planner | gsd-executor, gsd-plan-checker | Executable task breakdown [agents/gsd-planner.md:23-35]() |
| `SUMMARY.md` | gsd-executor | gsd-verifier | Execution results and commit history [agents/gsd-executor.md:15]() |
| `VERIFICATION.md` | gsd-verifier | gsd-planner (gap mode) | Goal achievement report [agents/gsd-verifier.md:3-4]() |

Sources: [agents/gsd-phase-researcher.md:83-98](), [agents/gsd-planner.md:23-35](), [agents/gsd-executor.md:15-22](), [agents/gsd-verifier.md:3-23]()

---

## Child Pages

- [gsd-planner](#6.1) — Document the planner agent's responsibilities, planning philosophy, task breakdown, dependency graphs, and must-haves derivation
- [gsd-plan-checker](#6.2) — Document the plan checker's 9 verification dimensions, revision loop, and validation criteria
- [gsd-executor](#6.3) — Document the executor's task execution flow, deviation rules, checkpoint protocols, TDD support, and atomic commits
- [gsd-verifier](#6.4) — Document the verifier's goal-backward methodology, three-level verification (truths/artifacts/key-links), and gap structure
- [gsd-phase-researcher](#6.5) — Document the researcher's investigation strategies, web search integration, and RESEARCH.md output format
- [Other Agents](#6.6) — Document additional agents: gsd-debugger, gsd-roadmapper, gsd-codebase-mapper, gsd-project-researcher, gsd-research-synthesizer, gsd-integration-checker, gsd-nyquist-auditor, gsd-ui-researcher, gsd-ui-checker, gsd-ui-auditor, gsd-user-profiler, gsd-assumptions-analyzer, gsd-advisor-researcher, gsd-indexer, gsd-entity-generator, gsd-code-reviewer, gsd-code-fixer, gsd-doc-classifier, gsd-doc-synthesizer, gsd-doc-writer, gsd-doc-verifier, gsd-pattern-mapper, gsd-intel-updater, gsd-security-auditor, gsd-framework-selector, gsd-ai-researcher, gsd-domain-researcher, gsd-eval-planner, gsd-eval-auditor, gsd-debug-session-manager

---

# Page: gsd-planner

# gsd-planner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



## Purpose and Scope

The `gsd-planner` agent is responsible for decomposing development phases into executable `PLAN.md` files that AI executors can implement without further interpretation. It acts as the bridge between high-level requirements and atomic, verifiable code changes. The planner specializes in dependency analysis, parallel execution wave assignment, and goal-backward verification derivation.

For information about plan execution, see [gsd-executor](6.3). For plan validation before execution, see [gsd-plan-checker](6.2). For phase research that precedes planning, see [gsd-phase-researcher](6.5).

**Sources:** [agents/gsd-planner.md:1-35](), [agents/gsd-planner.md:14-23]()

---

## Core Responsibilities

The planner is spawned by the `/gsd:plan-phase` orchestrator and follows a strict philosophy where **Plans are Prompts**—the output is not just documentation, but the literal instruction set for the next agent.

| Responsibility | Technical Detail |
|----------------|------------------|
| **User Decision Fidelity** | Parses `CONTEXT.md` to honor locked decisions (non-negotiable) and exclude deferred ideas. |
| **Phase Decomposition** | Breaks phases into 2-3 task plans to keep context usage below the 50% "Quality Degradation" threshold. |
| **Dependency Mapping** | Analyzes file ownership and interface requirements to assign execution **Waves**. |
| **Goal-Backward Derivation** | Generates `must_haves` (truths, artifacts, key_links) based on phase success criteria. |
| **Operational Modes** | Supports `Standard`, `Gap Closure` (fixing verification failures), and `Revision` (fixing checker issues). |

**Sources:** [agents/gsd-planner.md:14-36](), [agents/gsd-planner.md:52-73](), [agents/gsd-planner.md:142-150]()

---

## Agent Definition and Context Discovery

### Context Discovery Protocol

The planner does not plan in a vacuum. It follows a discovery protocol to align with the existing codebase and project-specific "Skills".

```mermaid
graph TB
    Start["/gsd:plan-phase spawn"]
    CheckClaude["Read ./CLAUDE.md<br/>(Conventions & Constraints)"]
    CheckSkills["Scan rules/*.md<br/>(Project Skills Discovery)"]
    LoadContext["Read CONTEXT.md<br/>(User Decisions)"]
    Research["Read RESEARCH.md<br/>(Technical Domain)"]
    FinalContext["Final Planning Context"]
    
    Start --> CheckClaude
    CheckClaude --> CheckSkills
    CheckSkills --> LoadContext
    LoadContext --> Research
    Research --> FinalContext
```
**Diagram: Project Context Discovery Flow**

**Sources:** [agents/gsd-planner.md:41-49](), [agents/gsd-planner.md:52-63](), [agents/gsd-phase-researcher.md:83-98]()

---

## Planning Philosophy: The Quality Curve

GSD planning is optimized for a **Solo Developer + AI** workflow. A critical constraint is the **Quality Degradation Curve**, which dictates that AI performance drops significantly as context windows fill.

| Context Usage | Quality | Planner Action |
|---------------|---------|----------------|
| **0-30%** | PEAK | Standard target for single plans. |
| **30-50%** | GOOD | Maximum threshold for a complex plan. |
| **50-70%** | DEGRADING | Planner must split tasks into a new `PLAN.md`. |
| **70%+** | POOR | Forbidden; results in "rushed" or "minimal" code. |

**Rule:** Each plan should complete within ~50% context. Each plan should contain **2-3 tasks maximum** to ensure the executor stays in the "Peak" or "Good" quality zones.

**Sources:** [agents/gsd-planner.md:142-150]()

---

## Scope Reduction Prohibition

The planner has no authority to judge a feature as "too hard" or "simplified." If the implementation would exceed the context budget, the planner must trigger a **Phase Split**.

### Legitimate Reasons to Split or Flag:
1. **Context Cost:** Implementation would consume >50% of a single agent's context window. [agents/gsd-planner.md:116]()
2. **Missing Information:** Required data not present in any source artifact. [agents/gsd-planner.md:117]()
3. **Dependency Conflict:** Feature cannot be built until another phase ships. [agents/gsd-planner.md:118]()

**Sources:** [agents/gsd-planner.md:75-106](), [agents/gsd-planner.md:108-121]()

---

## Task Anatomy and Types

Every plan consists of `<task>` blocks with specific metadata. GSD enforces specific schemas for different task types.

### Task Field Requirements
- **`<files>`**: Exact paths to be created or modified. [agents/gsd-executor.md:159]()
- **`<action>`**: Implementation instructions. [agents/gsd-executor.md:158]()
- **`<verify>`**: Automated command (e.g., `npm test`, `grep`) to confirm completion. [agents/gsd-executor.md:156]()
- **`<done>`**: Measurable acceptance criteria. [agents/gsd-executor.md:157]()

### Task Type Taxonomy
| Type | Purpose | Autonomy |
|------|---------|----------|
| `auto` | Standard implementation work. | Full |
| `tdd` | Red-Green-Refactor cycle for business logic. | Full |
| `checkpoint:*` | Pauses for human interaction (verify, decision, action). | Stops Execution |

**Sources:** [agents/gsd-executor.md:118-133](), [agents/gsd-plan-checker.md:148-154]()

---

## Dependency Graphs and Waves

The planner assigns a `wave` number to every plan in the frontmatter. This allows the `gsd-executor` to understand which plans can run in parallel.

### Wave Logic
1. **Wave 1**: No dependencies (`depends_on: []`).
2. **Wave 2+**: `wave = max(depends_on) + 1`.
3. **Validation**: The `gsd-plan-checker` verifies that waves are consistent with dependencies and that no circular references exist.

**Sources:** [agents/gsd-plan-checker.md:156-184]()

---

## Goal-Backward Methodology

The planner derives `must_haves` by starting at the phase goal and working backward to identify the "Truths" that must exist in the codebase.

```mermaid
graph BT
    Goal["Phase Goal<br/>(from ROADMAP.md)"]
    Truths["Observable Truths<br/>(What must be TRUE?)"]
    Artifacts["Required Artifacts<br/>(What must EXIST?)"]
    Links["Key Links<br/>(What must be WIRED?)"]
    
    Goal --> Truths
    Truths --> Artifacts
    Artifacts --> Links
```
**Diagram: Goal-Backward Verification Mapping**

### Verification Dimension Mapping
| Dimension | Code Entity Space |
|-----------|-------------------|
| **Truth** | Functional behavior (e.g., "User can see existing messages"). |
| **Artifact** | File paths (e.g., `src/components/Chat.tsx`). |
| **Key Link** | Connections (e.g., `Chat.tsx` fetches from `api/chat`). |

**Sources:** [agents/gsd-verifier.md:62-69](), [get-shit-done/workflows/verify-phase.md:7-19](), [get-shit-done/workflows/verify-phase.md:102]()

---

## Execution Flow: Operational Modes

### 1. Standard Planning
The default mode for `/gsd:plan-phase`. It parses `REQUIREMENTS.md` and `ROADMAP.md` to generate a suite of `PLAN.md` files. [agents/gsd-planner.md:18]()

### 2. Gap Closure Mode (`--gaps`)
Triggered when `gsd-verifier` finds failures. The planner:
1. Reads `VERIFICATION.md` to identify failed `must_haves`.
2. Creates new plans specifically to close the gaps. [agents/gsd-planner.md:19](), [agents/gsd-verifier.md:38]()

### 3. Revision Mode
Triggered by the `gsd-plan-checker`. The planner acts as a "surgeon," performing targeted updates to specific tasks or wave assignments based on the checker's validation report. [agents/gsd-planner.md:20](), [agents/gsd-plan-checker.md:8-13]()

**Sources:** [agents/gsd-planner.md:17-21](), [agents/gsd-plan-checker.md:29-34]()

---

## Technical Implementation Details

### Key SDK and Tool Integration
The planner relies on the `gsd-sdk` for state and roadmap management:
- **`init.execute-phase`**: Loads the execution environment and phase directory. [agents/gsd-executor.md:72-80]()
- **`roadmap.get-phase`**: Extracts the phase goal and success criteria. [agents/gsd-verifier.md:117](), [get-shit-done/workflows/verify-phase.md:40]()
- **`frontmatter.get`**: Extracts `must_haves` from existing plans. [get-shit-done/workflows/verify-phase.md:60]()

### Multi-Source Coverage Audit
Before finalizing, the planner must perform an audit across four source types:
- **GOAL**: ROADMAP phase goal.
- **REQ**: `phase_req_ids` from `REQUIREMENTS.md`.
- **RESEARCH**: `RESEARCH.md` features/constraints.
- **CONTEXT**: `D-XX` decisions from `CONTEXT.md`.

**Sources:** [agents/gsd-planner.md:97-106](), [agents/gsd-plan-checker.md:95-121]()

---

# Page: gsd-plan-checker

# gsd-plan-checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/code-review.md](commands/gsd/code-review.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/agent-skills-awareness.test.cjs](tests/agent-skills-awareness.test.cjs)
- [tests/autonomous-allowed-tools.test.cjs](tests/autonomous-allowed-tools.test.cjs)
- [tests/bug-2334-quick-gsd-sdk-preflight.test.cjs](tests/bug-2334-quick-gsd-sdk-preflight.test.cjs)
- [tests/bug-2346-agent-read-loop-guards.test.cjs](tests/bug-2346-agent-read-loop-guards.test.cjs)
- [tests/bug-3091-sdk-package-guidance-and-fallbacks.test.cjs](tests/bug-3091-sdk-package-guidance-and-fallbacks.test.cjs)
- [tests/code-review.test.cjs](tests/code-review.test.cjs)
- [tests/inline-plan-threshold.test.cjs](tests/inline-plan-threshold.test.cjs)
- [tests/plan-bounce.test.cjs](tests/plan-bounce.test.cjs)
- [tests/thinking-partner.test.cjs](tests/thinking-partner.test.cjs)

</details>



The `gsd-plan-checker` agent verifies that generated plans will achieve their phase goals **before** execution begins. It performs goal-backward analysis to ensure plans are complete, executable, and will deliver the intended outcomes within context budget constraints.

**Key distinction:** `gsd-plan-checker` verifies plans WILL work (pre-execution), while `gsd-verifier` verifies code DID work (post-execution). Both use goal-backward methodology but at different stages.

For information about plan creation, see [6.1 gsd-planner](). For post-execution verification, see [6.4 gsd-verifier](). For plan execution, see [6.3 gsd-executor]().

**Sources:** [agents/gsd-plan-checker.md:9-27](), [agents/gsd-plan-checker.md:97-101]()

---

## Agent Identity and Spawning

The `gsd-plan-checker` agent is defined in [agents/gsd-plan-checker.md]() with the following properties:

| Property | Value |
|----------|-------|
| **name** | `gsd-plan-checker` |
| **tools** | `Read`, `Bash`, `Glob`, `Grep` (read-only) |
| **color** | `green` |
| **spawned by** | `/gsd:plan-phase` orchestrator |

The agent is spawned in two contexts:
1. **Initial verification** — After `gsd-planner` creates `PLAN.md` files [agents/gsd-plan-checker.md:11-11]().
2. **Re-verification** — After `gsd-planner` revises plans based on previous checker feedback [agents/gsd-plan-checker.md:11-11]().

**Sources:** [agents/gsd-plan-checker.md:1-12]()

---

## Position in Planning Workflow

### Workflow Diagram

```mermaid
graph TB
    Orchestrator["Orchestrator<br/>/gsd:plan-phase"]
    Planner["gsd-planner<br/>(agents/gsd-planner.md)"]
    Checker["gsd-plan-checker<br/>(agents/gsd-plan-checker.md)"]
    Executor["Proceed to execution"]
    
    Orchestrator -->|"Spawn with context"| Planner
    Planner -->|"Returns plans"| Orchestrator
    Orchestrator -->|"Spawn for verification"| Checker
    Checker -->|"PASSED"| Executor
    Checker -->|"ISSUES FOUND"| Planner
    Planner -->|"Revises plans<br/>(max 3 loops)"| Checker
    
    Roadmap["ROADMAP.md<br/>Phase goal + requirements"]
    Context["CONTEXT.md<br/>User decisions"]
    Plans["XX-NN-PLAN.md<br/>files_modified, wave, depends_on"]
    
    Roadmap -.->|"Read"| Checker
    Context -.->|"Read"| Checker
    Plans -.->|"Read"| Checker
```

The checker acts as a quality gate between planning and execution. It prevents execution of incomplete or invalid plans that would waste context budget.

**Sources:** [agents/gsd-plan-checker.md:8-27](), [agents/gsd-planner.md:17-21]()

---

## Adversarial Stance and Sycophancy Hardening

Following the **Revision Gate** pattern, the checker operates with a **FORCE stance**. It assumes every plan set is flawed until evidence proves otherwise. This hardening prevents the checker from "going soft" and accepting plausible-sounding but incomplete plans [agents/gsd-plan-checker.md:30-30](), [agents/gsd-plan-checker.md:49-49]().

### Common Failure Modes Avoided
- Accepting a plausible-sounding task list without tracing each task back to a phase requirement [agents/gsd-plan-checker.md:33-33]().
- Crediting a decision reference (e.g., "D-26") without verifying the task actually delivers the full decision scope [agents/gsd-plan-checker.md:34-34]().
- Treating scope reduction ("v1", "static for now", "future enhancement") as acceptable when the user's decision demands full delivery [agents/gsd-plan-checker.md:35-35]().
- Letting dimensions that pass anchor judgment for the entire set [agents/gsd-plan-checker.md:36-36]().

**Sources:** [agents/gsd-plan-checker.md:29-43]()

---

## Core Verification Principle

The checker validates that **plan completeness ≠ goal achievement** [agents/gsd-plan-checker.md:82-82]().

A task can be "complete" (all fields filled) but still fail to achieve the goal:
- Task "create auth endpoint" exists, but password hashing is missing [agents/gsd-plan-checker.md:84-84]().
- Tasks create artifacts in isolation without wiring them together [agents/gsd-plan-checker.md:91-91]().

**Goal-backward verification process:**
1. What must be **TRUE** for the phase goal to be achieved? [agents/gsd-plan-checker.md:88-88]()
2. Which tasks address each truth? [agents/gsd-plan-checker.md:89-89]()
3. Are those tasks complete? [agents/gsd-plan-checker.md:90-90]()
4. Are artifacts wired together? [agents/gsd-plan-checker.md:91-91]()
5. Will execution complete within context budget? [agents/gsd-plan-checker.md:92-92]()

**Sources:** [agents/gsd-plan-checker.md:81-101]()

---

## Nine Verification Dimensions

The checker evaluates plans across nine dimensions. Every issue must carry an explicit severity: `BLOCKER` (goal won't be achieved) or `WARNING` (quality degraded) [agents/gsd-plan-checker.md:39-42]().

### Dimension Summary Table

| Dimension | Question | Fails On | Severity |
|-----------|----------|----------|----------|
| **1. Requirement Coverage** | Does every phase requirement have tasks? | Requirement has no coverage | `BLOCKER` |
| **2. Task Completeness** | Does every task have Files + Action + Verify + Done? | Missing required fields | `BLOCKER` |
| **3. Dependency Correctness** | Are dependencies valid and acyclic? | Circular deps, missing refs | `BLOCKER` |
| **4. Key Links Planned** | Are artifacts wired together? | Component created but not imported | `WARNING` |
| **5. Scope Sanity** | Will plans complete within context budget? | 5+ tasks per plan | `WARNING`/`BLOCKER` |
| **6. Verification Derivation** | Do must_haves trace back to goal? | Missing must_haves | `WARNING` |
| **7. Context Compliance** | Do plans honor user decisions? | Contradicts locked decision | `BLOCKER` |
| **8. Nyquist Compliance** | Does each task have automated verification? | Missing `<automated>` | `BLOCKER` |
| **9. Cross-Plan Data Contracts** | Are shared data transformations compatible? | Conflicting transforms | `WARNING`/`BLOCKER` |

**Sources:** [agents/gsd-plan-checker.md:103-403]()

---

## Dimension 1: Requirement Coverage

### Purpose
Ensures every phase requirement from `ROADMAP.md` has at least one task addressing it.

### Process

```mermaid
graph TD
    Roadmap["ROADMAP.md<br/>Extract requirement IDs"]
    Plans["All PLAN.md files<br/>Extract 'requirements:' frontmatter"]
    
    Roadmap -->|"Phase requirements"| Check
    Plans -->|"Plan requirements"| Check
    
    Check{"Each requirement<br/>in at least one plan?"}
    Check -->|"Yes"| Pass["✓ PASS"]
    Check -->|"No"| Fail["✗ FAIL<br/>Issue: requirement_coverage"]
    
    Fail --> Example["Example:<br/>AUTH-02 (logout)<br/>has no covering task"]
```

### Verification Steps

1. Extract phase goal from `ROADMAP.md` [agents/gsd-plan-checker.md:116-116]().
2. Extract requirement IDs from `**Requirements:**` line (strip brackets if present) [agents/gsd-plan-checker.md:117-117]().
3. For each plan, parse `requirements:` frontmatter field [agents/gsd-plan-checker.md:118-118]().
4. Verify each requirement ID appears in at least one plan [agents/gsd-plan-checker.md:118-118]().
5. For each requirement, find covering task(s) in the claiming plan [agents/gsd-plan-checker.md:119-119]().

**Critical rule:** If any requirement ID is absent from all plans' `requirements` fields, verification **FAILS** immediately [agents/gsd-plan-checker.md:122-122](). This is a blocking issue.

**Sources:** [agents/gsd-plan-checker.md:111-138]()

---

## Dimension 7: Context Compliance

### Purpose
Verifies plans honor user decisions from `CONTEXT.md` (output of `/gsd:discuss-phase`).

### User Decision Categories

| Section | How Checker Uses It |
|---------|---------------------|
| `## Decisions` | **LOCKED** — plans MUST implement these exactly [agents/gsd-plan-checker.md:71-71](). |
| `## Claude's Discretion` | Freedom areas — planner can choose approach [agents/gsd-plan-checker.md:72-72](). |
| `## Deferred Ideas` | Out of scope — plans must NOT include these [agents/gsd-plan-checker.md:73-73](). |

### Verification Process

```mermaid
graph TD
    Context["CONTEXT.md"]
    Plans["PLAN.md files"]
    
    Context -->|"Parse sections"| Decisions["Locked Decisions"]
    Context -->|"Parse sections"| Discretion["Claude's Discretion"]
    Context -->|"Parse sections"| Deferred["Deferred Ideas"]
    
    Plans -->|"Parse tasks"| Tasks["Task actions"]
    
    Decisions --> Check1{"Each decision<br/>has implementing task?"}
    Tasks --> Check2{"Any task<br/>implements deferred idea?"}
    Tasks --> Check3{"Task contradicts<br/>locked decision?"}
    
    Check1 -->|"No"| Issue1["✗ BLOCKER:<br/>Missing implementation"]
    Check2 -->|"Yes"| Issue2["✗ BLOCKER:<br/>Scope creep"]
    Check3 -->|"Yes"| Issue3["✗ BLOCKER:<br/>Contradiction"]
```

**Sources:** [agents/gsd-plan-checker.md:66-79](), [agents/gsd-plan-checker.md:284-325]()

---

## Dimension 8: Nyquist Compliance

### Purpose
Ensures every implementation task has automated verification to enable feedback loops [agents/gsd-plan-checker.md:327-327]().

### Verification Criteria

1. **Automated Verify Presence**: For each `<task>`, `<verify>` must contain `<automated>` command [agents/gsd-plan-checker.md:342-344]().
2. **Feedback Latency**: Full E2E suites or watch mode flags trigger warnings or blockers [agents/gsd-plan-checker.md:349-353]().
3. **Sampling Continuity**: Consecutive windows of 3 implementation tasks must have ≥2 with `<automated>` verify [agents/gsd-plan-checker.md:357-358]().
4. **Wave 0 Completeness**: Verification for Wave 0 plans must exist with matching `<files>` path [agents/gsd-plan-checker.md:363-365]().

**Sources:** [agents/gsd-plan-checker.md:327-383]()

---

## Revision Loop with Planner

When issues are found, the checker returns structured feedback to the orchestrator, which spawns the planner in **revision mode** [agents/gsd-planner.md:20-20]().

### Sequence Diagram: Revision Gate

```mermaid
sequenceDiagram
    participant O as Orchestrator (/gsd:plan-phase)
    participant P as gsd-planner (agents/gsd-planner.md)
    participant C as gsd-plan-checker (agents/gsd-plan-checker.md)
    participant F as File System (.planning/phases/)
    
    O->>P: Initial planning
    P->>F: Write PLAN.md files
    P->>O: Plans created
    
    O->>C: Verify plans
    C->>F: Read PLAN.md files
    C->>O: ISSUES FOUND
    
    Note over O: Loop 1
    O->>P: Revision mode (issues in context)
    P->>F: Update PLAN.md files
    P->>O: Plans revised
    
    O->>C: Re-verify plans
    C->>F: Read PLAN.md files
    C->>O: VERIFICATION PASSED
    
    O->>O: Proceed to execution
```

**Sources:** [agents/gsd-plan-checker.md:11-11](), [agents/gsd-planner.md:17-35](), [agents/gsd-plan-checker.md:49-49]()

---

# Page: gsd-executor

# gsd-executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



**Purpose**: This page documents the `gsd-executor` agent, which executes GSD phase plans (`PLAN.md` files) by implementing tasks, committing work atomically, handling deviations autonomously, managing checkpoints, and producing `SUMMARY.md` reports.

**Scope**: This page covers the executor's internal processes, deviation handling rules, checkpoint protocols, TDD execution patterns, and integration with the `execute-phase` and `execute-plan` workflow orchestrators.

---

## Overview

The `gsd-executor` agent is the primary implementation agent in the GSD system. It receives `PLAN.md` files as execution instructions and treats them as prompts rather than documentation [agents/gsd-executor.md:23-23](). Each plan execution results in:

- **Atomic git commits** per task [agents/gsd-executor.md:133-133]().
- **Automatic deviation handling** (bugs, missing features, blockers) [agents/gsd-executor.md:145-171]().
- **Checkpoint pauses** for human verification or architectural decisions [agents/gsd-executor.md:136-138]().
- **SUMMARY.md report** with substantive descriptions and self-check results [get-shit-done/workflows/execute-plan.md:129-136]().
- **State Synchronization** across `STATE.md` via the `gsd-sdk` [agents/gsd-executor.md:82-86]().

The executor operates with a fresh context when spawned by the orchestrator, ensuring peak quality throughout implementation without burning the orchestrator's context window [get-shit-done/workflows/execute-plan.md:100-100]().

Sources: [agents/gsd-executor.md:1-23](), [get-shit-done/workflows/execute-plan.md:1-3]().

---

## Spawning and Invocation

### Orchestrator Integration

The executor is spawned by the `execute-phase.md` or `execute-plan.md` workflow orchestrators. In the Claude Code runtime, it uses the `Agent()` tool with specific isolation settings [get-shit-done/workflows/execute-phase.md:11-11]().

```bash
# Orchestrator spawns gsd-executor via Agent tool
Agent(
  subagent_type="gsd-executor",
  model=executor_model,
  isolation="worktree" # Only if workflow.use_worktrees is true
)
```

The orchestrator determines the execution pattern based on task count thresholds (`workflow.inline_plan_threshold`) and checkpoint analysis [get-shit-done/workflows/execute-plan.md:76-82]():

| Pattern | Condition | Execution Strategy |
|---------|-----------|-------------------|
| **Inline (C)** | `TASK_COUNT <= INLINE_THRESHOLD` | Execute entirely in main context to save context overhead [get-shit-done/workflows/execute-plan.md:82-82](). |
| **Autonomous (A)** | No Checkpoints | Single subagent executes full plan + creates SUMMARY + commits [get-shit-done/workflows/execute-plan.md:90-90](). |
| **Segmented (B)** | Verify-only Checkpoints | Subagents for autonomous segments, main context for checkpoints [get-shit-done/workflows/execute-plan.md:91-91](). |
| **Main (C)** | Decision/Human-action | Execute entirely in main context [get-shit-done/workflows/execute-plan.md:92-92](). |

**Worktree Isolation and Submodules**: If the project uses git submodules, worktree isolation is dynamically disabled for specific plans that touch submodule paths to prevent commit corruption [get-shit-done/workflows/execute-phase.md:95-107]().

Sources: [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/execute-plan.md:65-94]().

---

## Execution Flow

### Implementation Logic

```mermaid
graph TD
    Start["gsd-executor spawned"] --> LoadState["load_project_state<br/>gsd-sdk query state.load"]
    LoadState --> LoadPlan["load_plan<br/>Parse PLAN.md objective/tasks"]
    LoadPlan --> RecordStart["record_start_time<br/>PLAN_START_EPOCH"]
    RecordStart --> DeterminePattern["determine_execution_pattern<br/>Pattern A/B/C via grep checkpoint"]
    
    DeterminePattern --> TaskLoop["For each task:"]
    TaskLoop --> TaskType{"type=?"}
    
    TaskType -->|"auto"| CheckTDD{"tdd='true'?"}
    CheckTDD -->|"Yes"| TDDFlow["TDD Flow<br/>Red-Green-Refactor"]
    CheckTDD -->|"No"| Implement["Implement task<br/>Apply deviation rules 1-3"]
    
    TDDFlow --> CriteriaCheck["Verify acceptance_criteria<br/>Check <done> criteria"]
    Implement --> CriteriaCheck
    
    CriteriaCheck --> Commit["task_commit_protocol<br/>Atomic commit per task"]
    Commit --> Track["Track completion<br/>Store hash for SUMMARY"]
    
    TaskType -->|"checkpoint:*"| StopReturn["STOP immediately<br/>Return structured message"]
    
    Track --> NextTask{"More<br/>tasks?"}
    NextTask -->|"Yes"| TaskLoop
    NextTask -->|"No"| CreateSummary["create_summary<br/>Generate SUMMARY.md"]
    
    CreateSummary --> SelfCheck["self_check<br/>Verify key-files.created exist"]
    SelfCheck --> FinalStatus["Finalize Status<br/>Update STATE.md via SDK"]
```

**Title**: Executor Main Flow Logic (agents/gsd-executor.md)

The executor follows a strictly ordered process. It leverages `gsd-sdk` to load project context and planning state [agents/gsd-executor.md:82-86](). Before finalizing the `SUMMARY.md`, it must re-run all `<acceptance_criteria>` from every task and the plan-level `<verification>` commands to ensure implementation success [get-shit-done/workflows/execute-plan.md:134-136]().

Sources: [agents/gsd-executor.md:70-143](), [get-shit-done/workflows/execute-plan.md:122-140]().

---

## Deviation Rules

The executor autonomously handles discovered work during execution using a prioritized rule system [agents/gsd-executor.md:145-146]().

### The Four Rules

| Rule | Trigger | Action | Permission |
|------|---------|--------|------------|
| **1: Auto-fix bugs** | Broken behavior or logic errors [agents/gsd-executor.md:154-158](). | Fix inline → test → verify → track [agents/gsd-executor.md:148-148](). | **Automatic** |
| **2: Auto-add critical** | Missing security/validation/essentials [agents/gsd-executor.md:162-168](). | Add inline → test → verify → track [agents/gsd-executor.md:148-148](). | **Automatic** |
| **3: Auto-fix blockers** | Prevents task completion (missing deps) [agents/gsd-executor.md:174-178](). | Fix blocker → verify → track [agents/gsd-executor.md:148-148](). | **Automatic** |
| **4: Ask architectural** | Major structural modification required [agents/gsd-executor.md:182-186](). | STOP → return checkpoint → wait for user [agents/gsd-executor.md:187-187](). | **User Required** |

**CLAUDE.md Precedence**: If a task action contradicts a directive in `./CLAUDE.md`, the executor must apply the `CLAUDE.md` rule and document the adjustment as a Rule 2 deviation [agents/gsd-executor.md:67-67]().

Sources: [agents/gsd-executor.md:145-187]().

---

## Checkpoint Protocol

When the executor encounters a `<task type="checkpoint:*">`, it immediately stops execution and returns a structured state message [agents/gsd-executor.md:136-138]().

### Checkpoint Types

```mermaid
graph LR
    Ckpt["Encounter Checkpoint"] --> Type{"Type?"}
    Type -->|"human-verify"| HV["Visual/Functional Check<br/>User checks UI/URL"]
    Type -->|"decision"| D["Architectural Choice<br/>User selects path"]
    Type -->|"human-action"| HA["Manual Step Required<br/>User provides secret/key"]
    
    HV --> Return["Return structured state<br/>Completed tasks + Hash"]
    D --> Return
    HA --> Return
```

**Title**: Checkpoint Routing Protocol (agents/gsd-executor.md)

### Continuation Protocol
If execution is interrupted, the orchestrator tracks the `agent_id` in `.planning/agent-history.json` [get-shit-done/workflows/execute-plan.md:105-113](). Upon resume, the fresh agent reads the `<completed_tasks>` block, verifies existing commits, and resumes from the specified task [agents/gsd-executor.md:116-117]().

Sources: [agents/gsd-executor.md:107-141](), [get-shit-done/workflows/execute-plan.md:103-120]().

---

## TDD and Atomic Commits

### Test-Driven Development (TDD)
If a task has `tdd="true"`, the executor follows the RED-GREEN-REFACTOR cycle [agents/gsd-executor.md:129-129](). It writes failing tests first, then minimal implementation, then refactors, following the guidance in `references/tdd.md` [get-shit-done/workflows/plan-phase.md:44-44]().

### Atomic Commit Protocol
The executor creates per-task commits immediately after verification [agents/gsd-executor.md:133-133]().
- **Format**: `{type}({phase}-{plan}): {description}`.
- **Rules**: Stage files individually; do not use `git add .` to avoid committing unintended changes.
- **Traceability**: Each commit hash is stored for inclusion in the final `SUMMARY.md`.
- **Worktree Guard**: In worktree isolation mode, the executor must assert it is not on a protected branch (e.g., `main`) before performing resets or commits [get-shit-done/workflows/execute-plan.md:94-94]().

Sources: [agents/gsd-executor.md:119-141](), [get-shit-done/workflows/execute-plan.md:94-94]().

---

## SUMMARY.md and Self-Verification

### Summary Generation
Upon plan completion, the executor generates a `SUMMARY.md` in the phase directory [get-shit-done/workflows/execute-plan.md:129-136]().
- **Artifact Check**: The agent verifies its own work by checking if `key-files.created` exist on disk [get-shit-done/workflows/execute-plan.md:135-135]().
- **Git Check**: It verifies that at least one commit was made for the specific plan using `git log` [get-shit-done/workflows/execute-plan.md:136-136]().
- **Verification Results**: It logs the results of all plan-level `<verification>` commands and appends a `## Self-Check: PASSED` or `FAILED` marker [get-shit-done/workflows/execute-plan.md:138-139]().

### State Synchronization
The executor uses `gsd-sdk query state.load` and other state management tools to ensure `STATE.md` is updated with session logs and progress metrics [agents/gsd-executor.md:82-86]().

Sources: [agents/gsd-executor.md:15-19](), [get-shit-done/workflows/execute-plan.md:122-140]().

---

# Page: gsd-verifier

# gsd-verifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)

</details>



**Purpose**: The `gsd-verifier` agent verifies that a phase achieved its goal through goal-backward analysis. It checks that the codebase actually delivers what the phase promised, not merely that tasks were marked complete. The verifier produces `VERIFICATION.md` reports that summarize the verification status (`passed`, `gaps_found`, `human_needed`) and provide structured gap data for autonomous closure planning.

**Scope**: This document details the verifier's goal-backward methodology, its three-level verification of truths, artifacts, and key-links, and the structured gap reporting system. For plan verification before execution, see [6.2 gsd-plan-checker](). For execution details, see [6.3 gsd-executor]().

---

## Agent Role and Responsibilities

The `gsd-verifier` agent is spawned by the `/gsd-execute-phase` orchestrator after the execution completes, or it may be invoked manually using the `/gsd:verify-work` command. Its principal objective is to prove that the codebase satisfies the "must-haves" defined during planning, which are derived from phase goals and success criteria.

Key responsibilities include:

- **Verify phase goal achievement** focusing on *outcomes*, not just that all tasks were marked complete [agents/gsd-verifier.md:14-18]().
- **Goal-backward verification** starting from what must be true, then what must exist, finally what must be wired in the implementation [agents/gsd-verifier.md:58-69]().
- **Three-level artifact verification** examining existence, substantive content, and correct wiring of code artifacts [get-shit-done/workflows/verify-phase.md:129-135]().
- **Key link verification** to detect hidden stubs by ensuring critical connections between components exist and function [get-shit-done/workflows/verify-phase.md:165-175]().
- **Anti-pattern detection** looking for TODOs, placeholders, empty implementations, or "vague" TODO-style comments in code that indicate incomplete work [agents/gsd-verifier.md:490-512]().
- **Human verification triggers** identifying items that require manual user review, especially for UI/UX elements which cannot be fully asserted programmatically [agents/gsd-verifier.md:173-174]().
- **Deferred item filtering** cross-referencing later milestone phases to identify intentional deferrals so as not to falsely flag these as gaps [get-shit-done/workflows/verify-phase.md:45-51]().

Crucially, the verifier **does NOT trust `SUMMARY.md` claims** of completeness or correctness. Summaries document what Claude *said* it did; verification confirms what *actually* exists in the codebase [agents/gsd-verifier.md:21-23]().

**Sources**: [agents/gsd-verifier.md:1-23](), [get-shit-done/workflows/verify-phase.md:1-51]()

---

## Adversarial Stance and Sycophancy Hardening

To ensure high-integrity verification, the verifier embodies a FORCE adversarial stance:

- Assumes the phase goal is NOT achieved until *codebase evidence* proves it [agents/gsd-verifier.md:26-27]().
- Avoids common pitfalls such as trusting that file existence equals truth verification, or allowing a high task-completion percentage to bias pass/fail judgment [agents/gsd-verifier.md:28-34]().
- Classification is strict: every finding is classified as either a **BLOCKER** (a must-have truth is failed and next phase progression must halt) or a **WARNING** (uncertain or partial wiring, requiring human decision) [agents/gsd-verifier.md:35-38]().

This strict adversarial methodology ensures that only solid evidence results in pass status, preventing silent acceptance of incomplete implementations.

**Sources**: [agents/gsd-verifier.md:25-39](), [tests/enh-2427-sycophancy-hardening.test.cjs:40-95]()

---

## Core Principle: Task Completion ≠ Goal Achievement

A critical insight guiding verification is that *task completion does not guarantee goal achievement*. For example, a task "Create chat component" might be complete if the file `src/components/Chat.tsx` exists, but the goal "working chat interface" is unmet if that file is a stub or unconnected.

### Goal-Backward Verification Methodology

Verification proceeds **backwards** from the desired goal in three tiers:

1. **What must be TRUE?**  
   These are the observable, testable truths or success criteria that indicate goal achievement.

2. **What must EXIST?**  
   The code artifacts (files, components, APIs) that must be implemented to realize the truths.

3. **What must be WIRED?**  
   The critical key-links or wiring connections that tie the artifacts together to form a functioning feature.

This structure ensures verification focuses on the *outcome* rather than the superficial completion of tasks.

### Bridging Natural Language to Code Entity Space

The verifier bridges the gap between abstract phase goals (natural language) and tangible code entities using the three layers above.

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space (Requirements)"]
    Goal ["Phase Goal: 'Enable User Comments'"]
    Truth1 ["Truth: User can see comments"]
    Truth2 ["Truth: User can post reply"]
  end

  subgraph CodeEntitySpace ["Code Entity Space (Implementation)"]
    Artifact1 ["Artifact: CommentList.tsx"]
    Artifact2 ["Artifact: api/comments/route.ts"]
    Link1 ["Key Link: Component → API Fetch"]
  end

  Goal --> Truth1
  Goal --> Truth2
  Truth1 -.-> Artifact1
  Truth2 -.-> Artifact2
  Artifact1 --> Link1
  Artifact2 --> Link1
```

**Sources**: [agents/gsd-verifier.md:57-70](), [get-shit-done/workflows/verify-phase.md:7-19]()

---

## Verification Levels

Verification involves tiered automated and manual checks to fully establish realization of the must-haves.

### 1. Observable Truths

Each *truth* is an observable behavior or success criterion the phase claims. The verifier seeks to prove these truths by assessing underlying artifacts and wiring [agents/gsd-verifier.md:165-180]().

### 2. Artifact Verification (Three Levels)

For each artifact backing a truth, the verifier applies a three-level check [get-shit-done/workflows/verify-phase.md:105-127]():

| Level | Check | Description |
|-----|-------|-------------|
| **L1** Existence | Is the file present at the specified path? [get-shit-done/workflows/verify-phase.md:118-119]() |
| **L2** Substance | Is it a substantive implementation or a trivial stub? Assessed by file size, presence of TODOs, minimal line count patterns [get-shit-done/workflows/verify-phase.md:118-120]() |
| **L3** Wiring | Is the artifact imported and used appropriately in the codebase? Determined by static analysis (grep imports and usage) [get-shit-done/workflows/verify-phase.md:122-127]() |

Artifacts passing all levels are verified; missing, stub, or orphaned (not wired) artifacts cause warnings or blockers.

### 3. Key Link Verification

To detect stubs or incomplete integration, key links—critical inter-artifact connections—are verified [get-shit-done/workflows/verify-phase.md:148-164]().

Common patterns include:
- **Component → API**: fetch/axios calls to API endpoints where responses are utilized.
- **API → Database**: database queries on models whose results are returned.
- **Form → Handler**: real form submission handling beyond console stubs.
- **State → Render**: state variables are used in JSX/render methods.

Each link is classified as **WIRED**, **PARTIAL**, or **NOT_WIRED** based on evidence from code inspection.

**Sources**: [agents/gsd-verifier.md:159-194](), [get-shit-done/workflows/verify-phase.md:95-175]()

---

## The Verification Workflow

The verification process follows a disciplined flow to assess completion status and surface gaps.

```mermaid
graph TB
    Start["gsd-verifier Start"]
    
    subgraph ContextLoading ["Context Loading"]
        Step0["Step 0: Check previous VERIFICATION.md"]
        Step1["Step 1: Load Context"]
        Step2["Step 2: Establish Must-Haves"]
    end
    
    subgraph CoreAnalysis ["Core Analysis"]
        Step3["Step 3: Verify Truths"]
        Step4["Step 4: Verify Artifacts"]
        Step5["Step 5: Verify Key Links"]
    end
    
    subgraph Reporting ["Reporting & Cleanup"]
        Step7["Step 7: Scan Anti-Patterns"]
        Step9b["Step 9b: Filter Deferred Items"]
        Step10["Step 10: Structure Gaps"]
    end
    
    Start --> Step0
    Step0 --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step7
    Step7 --> Step9b
    Step9b --> Step10
    Step10 --> End["Output VERIFICATION.md"]
```

### Step 0: Re-Verification Mode

- Detects if previous verification exists with open gaps.
- Performs full tri-level checks on failed items (gaps).
- Performs fast regression checks on previously passed items.
- Optimization reduces costs for repeated verifications [agents/gsd-verifier.md:79-94]().

### Step 1: Load Context

- Extracts context such as `PHASE_DIR`, phase number, and paths.
- Loads phase details, plans, summaries, and requirements from `.planning` directory and SDK queries [get-shit-done/workflows/verify-phase.md:29-51]().

### Step 2: Establish Must-Haves

- Pulls Success Criteria from `ROADMAP.md` as the authoritative contract.
- Merges must-haves from plan frontmatter if present — plans may add details but cannot reduce scope [agents/gsd-verifier.md:110-143]().

### Steps 3-5: Core Verification

- Verify observable truths individually.
- Verify each artifact with three-level checks.
- Verify key wiring links between artifacts.

### Step 7: Scan Anti-Patterns

- Greps codebase for TODOs, placeholders, empty implementations that negate conformance.
- Flags these as blockers or warnings [agents/gsd-verifier.md:490-512]().

### Step 9b: Deferred Item Filtering

- Loads all phases of the current milestone.
- Cross-checks gaps to identify those explicitly deferred to future phases or milestones.
- Moves deferred gaps to a distinct reporting section to avoid false alarms [get-shit-done/workflows/verify-phase.md:45-51]().

### Step 10: Generate Gap Structure

- Structures gaps as YAML items for automated processing by `gsd-planner` gap closure [agents/gsd-verifier.md:323-346]().

**Sources**: [agents/gsd-verifier.md:79-143, 490-512](), [get-shit-done/workflows/verify-phase.md:26-93](), [get-shit-done/workflows/verify-phase.md:45-51]()

---

## Gap Structure and Closure Reporting

When gaps are found, the verifier produces a detailed `gaps` section inside `VERIFICATION.md`:

| Field       | Description                                                                                     |
|-------------|-------------------------------------------------------------------------------------------------|
| `truth`     | Observable behavior or requirement that failed verification.                                    |
| `reason`    | Explanation for failure (e.g., "Artifact is a stub", "Wiring missing").                        |
| `severity`  | Inferred impact of the gap (`blocker`, `major`, `minor`, `cosmetic`).                          |
| `root_cause`| Diagnosis from debugging phase, filled during root cause analysis (optional at verification).  |
| `missing`   | Specific items or actions needed to close the gap (e.g., "Add missing import", "Fix endpoint").|

Example gap entry YAML snippet:

```yaml
- truth: "User can post a comment"
  status: failed
  reason: "API route handler missing"
  severity: blocker
  root_cause: "No POST /api/comments implemented - endpoint returns 404"
  missing:
    - "Implement POST handler in api/comments/route.ts"
    - "Add request validation for comment payload"
```

This structured format enables `gsd-planner` to consume gaps directly and generate targeted fix plans for resolution.

**Sources**: [agents/gsd-verifier.md:323-346](), [get-shit-done/workflows/diagnose-issues.md:155-174]()

---

## UAT and Diagnosis Lifecycle Integration

The verifier's logic powers the `/gsd:verify-work` command which orchestrates conversational **User Acceptance Testing (UAT)** with persistent state [get-shit-done/workflows/verify-work.md:1-40]().

The typical lifecycle:

1. **UAT Session**  
   The user is asked to confirm each observable truth with simple plain-text responses (e.g., "yes" vs describing issues).

2. **Gap Detection**  
   User-reported failures populate the gaps section in `{phase_num}-UAT.md`, capturing symptom details.

3. **Diagnosis**  
   Upon gaps existence, orchestration spawns parallel `gsd-debugger` agents with pre-filled symptom context to perform autonomous root cause analysis [agents/gsd-debugger.md:14-33](), [get-shit-done/workflows/diagnose-issues.md:1-27]().

4. **Gap Closure Planning**  
   Diagnosed gaps (enriched with root cause and missing fix hints) feed into `/gsd:plan-phase --gaps` command, which generates concrete repair plans ready for execution.

This integrated feedback loop ensures verification is comprehensive and that any failures are systematically diagnosed and addressed.

**Sources**: [get-shit-done/workflows/verify-work.md:1-40](), [get-shit-done/workflows/diagnose-issues.md:1-27](), [agents/gsd-debugger.md:14-33]()

---

# Summary Diagram: gsd-verifier in System Context

```mermaid
graph LR
  subgraph NaturalLanguage ["Natural Language Space"]
    PhaseGoal["ROADMAP.md Phase Goal"]
    SuccessCriteria["Success Criteria"]
    UserDecisions["CONTEXT.md Locked Decisions"]
  end

  subgraph Plans ["Planning Artifacts"]
    PlanFiles["PLAN.md Files"]
    MustHaves["Must-Haves (Truths/Artifacts/Key-Links)"]
  end

  subgraph Verification ["gsd-verifier"]
    Step0["Load previous VERIFICATION.md"]
    Step1["Load Phase Context (SDK calls)"]
    Step2["Establish Must-Haves (Merge Success Criteria & Plan must_haves)"]
    Step3["Verify Truths (Observable Behaviors)"]
    Step4["Verify Artifacts (3-level checks)"]
    Step5["Verify Wiring (Key Links)"]
    Step7["Scan Anti-Patterns"]
    Step9b["Filter Deferred Items"]
    Step10["Structure Gaps & Output VERIFICATION.md"]
    GapReport["Gaps as actionable YAML"]
  end

  subgraph Codebase ["Code Entity Space"]
    Files["Source Files/Folders"]
    Wiring["Component & API Wiring"]
    Tests["Tests & UAT Artifacts"]
  end

  PhaseGoal --> SuccessCriteria
  SuccessCriteria --> MustHaves
  UserDecisions --> MustHaves
  MustHaves --> PlanFiles
  PlanFiles --> Step2
  Step0 --> Step1 --> Step2
  Step2 --> Step3 --> Step4 --> Step5 --> Step7 --> Step9b --> Step10 --> GapReport
  Files --> Step4
  Wiring --> Step5
  Tests --> Step3
```

---

# Additional References

- See [agents/gsd-plan-checker.md]() for plan pre-execution verification.
- See [agents/gsd-executor.md]() for execution and commit management.
- See [get-shit-done/workflows/verify-phase.md]() for full stepwise verification process.
- See [get-shit-done/workflows/verify-work.md]() for conversational UAT implementation.
- See [get-shit-done/workflows/diagnose-issues.md]() for root cause debugging integration.

---

# Summary

`gsd-verifier` implements a rigorous, adversarial goal-backward verification process for GSD phases, verifying that code artifacts not only exist but fulfill the *observable truths* and *wiring* necessary for phase goal achievement. Its structured multi-level checks, gap reporting, and integration with UAT and debugging complete the full verification and gap closure lifecycle.

---

**Sources:**  
[agents/gsd-verifier.md:1-70, 79-143, 159-194, 323-346, 490-512]()  
[get-shit-done/workflows/verify-phase.md:1-51, 26-93, 45-51]()  
[get-shit-done/workflows/verify-work.md:1-40]()  
[get-shit-done/workflows/diagnose-issues.md:1-27]()  
[agents/gsd-debugger.md:14-33]()

---

# Page: gsd-phase-researcher

# gsd-phase-researcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



The `gsd-phase-researcher` agent investigates the technical domain of a phase before planning begins. It answers "What do I need to know to PLAN this phase well?" by researching libraries, patterns, pitfalls, and anti-patterns, producing a `RESEARCH.md` file that the `gsd-planner` agent consumes to create executable plans.

**Scope:** This document covers the researcher agent's responsibilities, investigation strategies, tool usage, and output format. For information about how research integrates into the planning workflow, see [Plan Phase Workflow](). For the planner that consumes research output, see [gsd-planner]().

---

## Role in the System

The researcher sits between discussion and planning in the development lifecycle. It fills knowledge gaps about implementation approaches before the planner creates executable tasks.

### System Architecture Layers

Title: System Architecture Layers
```mermaid
graph LR
    Discuss["/gsd:discuss-phase<br/>(CONTEXT.md)"]
    Research["gsd-phase-researcher<br/>(RESEARCH.md)"]
    Plan["gsd-planner<br/>(PLAN.md files)"]
    Execute["gsd-executor<br/>(SUMMARY.md)"]
    
    Discuss -->|"User decisions"| Research
    Research -->|"Standard stack<br/>Patterns<br/>Pitfalls"| Plan
    Plan --> Execute
    
    STATE["STATE.md<br/>Prior decisions"]
    ROADMAP["ROADMAP.md<br/>Phase goal"]
    REQ["REQUIREMENTS.md<br/>Phase requirements"]
    
    STATE -.->|"Context"| Research
    ROADMAP -.->|"Context"| Research
    REQ -.->|"Context"| Research
```
Sources: [agents/gsd-phase-researcher.md:14-28](), [agents/gsd-planner.md:3-4](), [agents/gsd-executor.md:15-20]()

### Key Characteristics

| Property | Value |
|----------|-------|
| Agent Name | `gsd-phase-researcher` |
| Color | cyan |
| Tools | Read, Write, Bash, Grep, Glob, WebSearch, WebFetch, mcp__context7__*, mcp__firecrawl__*, mcp__exa__* |
| Input | CONTEXT.md (user decisions), ROADMAP.md (phase goal), REQUIREMENTS.md |
| Output | RESEARCH.md |

Sources: [agents/gsd-phase-researcher.md:1-5]()

---

## Invocation Patterns

The researcher is spawned via two pathways: integrated (within `plan-phase`) or standalone.

### Integrated Invocation (Default)

Title: Integrated Planning Flow
```mermaid
stateDiagram-v2
    [*] --> CheckResearch: /gsd:plan-phase
    CheckResearch --> Research: No RESEARCH.md OR --research flag
    CheckResearch --> Planning: RESEARCH.md exists
    Research --> Planning: RESEARCH.md created
    Planning --> [*]
```
The `plan-phase` workflow automatically triggers research when needed based on discovery level heuristics. The orchestrator parses arguments and validates the phase before spawning the researcher.

### Standalone Invocation

Used when you need research without planning immediately, or want to re-research after planning is complete.

**When to use standalone:**
- Investigating feasibility before committing to a phase [agents/gsd-phase-researcher.md:17-18]().
- Re-researching after external changes (library updates, new tools).
- Exploring alternatives without triggering planning [agents/gsd-phase-researcher.md:17-18]().

Sources: [agents/gsd-phase-researcher.md:17-18]()

---

## Research Philosophy

The researcher operates on three core principles that distinguish it from typical AI responses.

### 1. Training Data as Hypothesis
Claude's training data is 6-18 months stale. The researcher treats pre-existing knowledge as unverified hypothesis [agents/gsd-phase-researcher.md:113-115]().
- **Verify before asserting:** Check Context7 or official docs [agents/gsd-phase-researcher.md:120]().
- **Date your knowledge:** "As of my training" is a warning flag [agents/gsd-phase-researcher.md:121]().
- **Prefer current sources:** Context7 and official docs trump training data [agents/gsd-phase-researcher.md:122]().

### 2. Honest Reporting
Research value comes from accuracy, not completeness theater [agents/gsd-phase-researcher.md:125-134]().
- "I couldn't find X" is valuable [agents/gsd-phase-researcher.md:130]().
- "This is LOW confidence" flags items for validation [agents/gsd-phase-researcher.md:131]().
- "Sources contradict" surfaces real ambiguity [agents/gsd-phase-researcher.md:132]().

### 3. Claim Provenance
Every factual claim in `RESEARCH.md` must be tagged with its source [agents/gsd-phase-researcher.md:28-36]():
- `[VERIFIED: npm registry]` — confirmed via tool (npm view, web search, codebase grep) AND discovered from authoritative source [agents/gsd-phase-researcher.md:29]().
- `[CITED: docs.example.com]` — referenced from official documentation [agents/gsd-phase-researcher.md:30]().
- `[ASSUMED]` — based on training knowledge; signals to the planner that user confirmation is needed [agents/gsd-phase-researcher.md:31-35]().

#### Package Name Provenance Rule
A package discovered via WebSearch or training data must be tagged `[ASSUMED]` even if `npm view` confirms existence, to protect against slopsquatting [agents/gsd-phase-researcher.md:33]().

Sources: [agents/gsd-phase-researcher.md:28-36](), [agents/gsd-phase-researcher.md:113-134]()

---

## Tool Strategy

The researcher uses a tiered tool hierarchy with strict verification requirements.

### Tool Priority Cascade

Title: Tool Selection Logic
```mermaid
graph TD
    Question["Research Question"]
    Context7["1. mcp__context7__*<br/>Library APIs, features, config"]
    WebFetch["2. WebFetch / Firecrawl<br/>Official docs/READMEs"]
    WebSearch["3. WebSearch / Brave / Exa<br/>Ecosystem patterns"]
    
    Question --> Context7
    Context7 -->|"Found"| HighConf["HIGH confidence<br/>State as fact"]
    Context7 -->|"Not found"| WebFetch
    WebFetch -->|"Found"| MedConf["MEDIUM confidence<br/>State with attribution"]
    WebFetch -->|"Not found"| WebSearch
    WebSearch -->|"Found"| Verify["Verify with official source"]
    Verify -->|"Verified"| MedConf
    Verify -->|"Unverified"| LowConf["LOW confidence<br/>Flag for validation"]
```
Sources: [agents/gsd-phase-researcher.md:145-179]()

### Documentation Lookup Fallback
If Context7 MCP tools are unavailable (due to upstream environment stripping), the researcher uses a CLI fallback via Bash:
1. Resolve library ID: `ctx7 library <name> "<query>"` [agents/gsd-phase-researcher.md:48-55]().
2. Fetch documentation: `ctx7 docs <libraryId> "<query>"` [agents/gsd-phase-researcher.md:57-63]().

Sources: [agents/gsd-phase-researcher.md:38-68]()

---

## Upstream Input: User Constraints

When `CONTEXT.md` exists (from `discuss-phase`), it constrains research scope by defining locked decisions, discretion areas, and deferred ideas [agents/gsd-phase-researcher.md:82-92]().

| Section | Research Constraint |
|---------|---------------------|
| `## Decisions` | **Locked choices** — research THESE, not alternatives [agents/gsd-phase-researcher.md:87](). |
| `## Claude's Discretion` | Freedom areas — research options and recommend [agents/gsd-phase-researcher.md:88](). |
| `## Deferred Ideas` | Out of scope — ignore completely [agents/gsd-phase-researcher.md:89](). |

Sources: [agents/gsd-phase-researcher.md:82-92]()

---

## Output Format: RESEARCH.md

The researcher produces a structured `RESEARCH.md` file consumed by the planner.

### Critical Sections

#### 1. User Constraints (FIRST section)
**CRITICAL:** This MUST be the first content section. Copy locked decisions, discretion areas, and deferred ideas verbatim from `CONTEXT.md` [agents/gsd-phase-researcher.md:108-109]().

#### 2. Project Constraints (from CLAUDE.md)
If `CLAUDE.md` exists, the researcher extracts actionable directives (required tools, forbidden patterns, security requirements) and includes a `## Project Constraints (from CLAUDE.md)` section [agents/gsd-phase-researcher.md:79]().

#### 3. Standard Stack & Patterns
- **Standard Stack:** Prescriptive list of libraries the planner must use [agents/gsd-phase-researcher.md:100]().
- **Architecture Patterns:** Defines how task structure should follow specific patterns [agents/gsd-phase-researcher.md:101]().
- **Don't Hand-Roll:** Lists problems for which the planner should never build custom solutions [agents/gsd-phase-researcher.md:102]().

Sources: [agents/gsd-phase-researcher.md:79](), [agents/gsd-phase-researcher.md:94-109]()

---

## Downstream Consumer: gsd-planner

The planner consumes `RESEARCH.md` to ensure technical decisions align with ecosystem best practices and user constraints.

Title: Researcher to Planner Data Flow
```mermaid
graph LR
    Research["RESEARCH.md"]
    UserConstraints["User Constraints"]
    StandardStack["Standard Stack"]
    Patterns["Architecture Patterns"]
    DontHandRoll["Don't Hand-Roll"]
    Pitfalls["Common Pitfalls"]
    CodeExamples["Code Examples"]
    
    Planner["gsd-planner"]
    
    Research --> UserConstraints
    Research --> StandardStack
    Research --> Patterns
    Research --> DontHandRoll
    Research --> Pitfalls
    Research --> CodeExamples
    
    UserConstraints -->|"MUST honor"| Planner
    StandardStack -->|"Use these libraries"| Planner
    Patterns -->|"Task structure follows"| Planner
    DontHandRoll -->|"NEVER build custom"| Planner
    Pitfalls -->|"Verification checks"| Planner
    CodeExamples -->|"Task actions reference"| Planner
```
Sources: [agents/gsd-phase-researcher.md:94-106](), [agents/gsd-planner.md:27-35]()

### Code Entity Mapping

| System Concept | Code Entity | Location |
|----------------|-------------|----------|
| Researcher agent | `gsd-phase-researcher` | [agents/gsd-phase-researcher.md:2]() |
| Output Artifact | `RESEARCH.md` | [agents/gsd-phase-researcher.md:15]() |
| Decision Context | `CONTEXT.md` | [agents/gsd-phase-researcher.md:83]() |
| Project Rules | `CLAUDE.md` | [agents/gsd-phase-researcher.md:73]() |
| Semantic Search | `mcp__exa__web_search_exa` | [agents/gsd-phase-researcher.md:4]() |
| Deep Scraping | `mcp__firecrawl__scrape` | [agents/gsd-phase-researcher.md:4]() |

Sources: [agents/gsd-phase-researcher.md:2-15](), [agents/gsd-phase-researcher.md:73-83]()

---

# Page: Other Agents

# Other Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/calm-birds-greet.md](.changeset/calm-birds-greet.md)
- [.changeset/eager-lynx-munch.md](.changeset/eager-lynx-munch.md)
- [.changeset/silly-foxes-wander.md](.changeset/silly-foxes-wander.md)
- [.changeset/sunny-ibex-wave.md](.changeset/sunny-ibex-wave.md)
- [agents/gsd-advisor-researcher.md](agents/gsd-advisor-researcher.md)
- [agents/gsd-ai-researcher.md](agents/gsd-ai-researcher.md)
- [agents/gsd-code-fixer.md](agents/gsd-code-fixer.md)
- [agents/gsd-code-reviewer.md](agents/gsd-code-reviewer.md)
- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-debug-session-manager.md](agents/gsd-debug-session-manager.md)
- [agents/gsd-doc-verifier.md](agents/gsd-doc-verifier.md)
- [agents/gsd-doc-writer.md](agents/gsd-doc-writer.md)
- [agents/gsd-domain-researcher.md](agents/gsd-domain-researcher.md)
- [agents/gsd-eval-auditor.md](agents/gsd-eval-auditor.md)
- [agents/gsd-eval-planner.md](agents/gsd-eval-planner.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-intel-updater.md](agents/gsd-intel-updater.md)
- [agents/gsd-nyquist-auditor.md](agents/gsd-nyquist-auditor.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [agents/gsd-security-auditor.md](agents/gsd-security-auditor.md)
- [agents/gsd-ui-auditor.md](agents/gsd-ui-auditor.md)
- [agents/gsd-ui-checker.md](agents/gsd-ui-checker.md)
- [agents/gsd-ui-researcher.md](agents/gsd-ui-researcher.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [commands/gsd/quick.md](commands/gsd/quick.md)
- [commands/gsd/thread.md](commands/gsd/thread.md)
- [commands/gsd/ui-phase.md](commands/gsd/ui-phase.md)
- [commands/gsd/ui-review.md](commands/gsd/ui-review.md)
- [get-shit-done/templates/UI-SPEC.md](get-shit-done/templates/UI-SPEC.md)
- [get-shit-done/workflows/code-review-fix.md](get-shit-done/workflows/code-review-fix.md)
- [get-shit-done/workflows/code-review.md](get-shit-done/workflows/code-review.md)
- [get-shit-done/workflows/graduation.md](get-shit-done/workflows/graduation.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [tests/bug-2351-intel-kilo-layout.test.cjs](tests/bug-2351-intel-kilo-layout.test.cjs)
- [tests/bug-2686-review-fix-worktree.test.cjs](tests/bug-2686-review-fix-worktree.test.cjs)
- [tests/bug-2839-review-fix-transactional-cleanup.test.cjs](tests/bug-2839-review-fix-transactional-cleanup.test.cjs)
- [tests/bug-2990-code-fixer-worktree-branch.test.cjs](tests/bug-2990-code-fixer-worktree-branch.test.cjs)
- [tests/bug-3290-intel-updater-layout-block.test.cjs](tests/bug-3290-intel-updater-layout-block.test.cjs)
- [tests/code-review-summary-parser.test.cjs](tests/code-review-summary-parser.test.cjs)
- [tests/debug-session-management.test.cjs](tests/debug-session-management.test.cjs)
- [tests/enh-2430-learnings-consumption.test.cjs](tests/enh-2430-learnings-consumption.test.cjs)
- [tests/playwright-ui-verify.test.cjs](tests/playwright-ui-verify.test.cjs)
- [tests/quick-research.test.cjs](tests/quick-research.test.cjs)
- [tests/quick-session-management.test.cjs](tests/quick-session-management.test.cjs)
- [tests/thread-session-management.test.cjs](tests/thread-session-management.test.cjs)

</details>



This page documents the utility and specialized agents in the GSD ecosystem. These agents handle tasks ranging from systematic debugging and codebase analysis to UI research, documentation generation, and intelligence gathering.

While core agents like `gsd-planner` and `gsd-executor` handle the primary development cycle, these "Other Agents" provide the specialized intelligence required for project initialization, quality gates, and automated maintenance.

---

## Codebase Intelligence and Mapping

### gsd-codebase-mapper
The `gsd-codebase-mapper` explores existing codebases to enable GSD integration into brownfield projects. It is spawned by `/gsd:map-codebase` with specific focus areas [get-shit-done/workflows/map-codebase.md:10-12](). It supports an incremental-remap mode via the `--paths` flag to scope exploration to specific directory prefixes [get-shit-done/workflows/map-codebase.md:30-49]().

**Focus Areas and Outputs:**
| Focus | Analysis Targets | Output Files |
| :--- | :--- | :--- |
| `tech` | Package manifests, SDK/API imports, config files [agents/gsd-codebase-mapper.md:115-127]() | `STACK.md`, `INTEGRATIONS.md` |
| `arch` | Directory structure, entry points, import patterns [agents/gsd-codebase-mapper.md:129-139]() | `ARCHITECTURE.md`, `STRUCTURE.md` |
| `quality` | Linting/formatting, test patterns, sample source files [agents/gsd-codebase-mapper.md:141-153]() | `CONVENTIONS.md`, `TESTING.md` |
| `concerns` | TODOs, technical debt, large files, stubs [agents/gsd-codebase-mapper.md:155-164]() | `CONCERNS.md` |

**Sources:** [agents/gsd-codebase-mapper.md:14-27](), [agents/gsd-codebase-mapper.md:89-164](), [get-shit-done/workflows/map-codebase.md:1-66]()

### gsd-intel-updater
The `gsd-intel-updater` agent analyzes project source files and writes structured intelligence to `.planning/intel/`. This output serves as a queryable knowledge base for other agents, reducing the need for expensive codebase exploration reads [agents/gsd-intel-updater.md:30-34]().

**Core Principles:**
*   **Machine-parseable:** Prefers structured JSON over prose.
*   **Evidence-based:** Every claim references actual file paths and is derived from reading files, not guessing [agents/gsd-intel-updater.md:36-40]().
*   **Cross-platform:** Uses `Glob`, `Read`, and `Grep` tools for filesystem operations, routing CLI invocations through a Shell Command Projection Module for OS compatibility [agents/gsd-intel-updater.md:41-44]().
*   **Security:** Explicitly forbids reading sensitive files like `.env`, private keys, or `node_modules/` [agents/gsd-intel-updater.md:95-104]().

**Intel File Schemas:**
The agent produces several JSON files, each with a `_meta` object containing `updated_at` and `version` [agents/gsd-intel-updater.md:108-110]():
*   `files.json`: Contains a file graph with exports, imports, and file types [agents/gsd-intel-updater.md:111-129]().
*   `apis.json`: Documents API surfaces, including method, path, parameters, and file location [agents/gsd-intel-updater.md:130-145]().
*   `deps.json`: Details dependency chains, including version, type, and files that use the dependency [agents/gsd-intel-updater.md:146-162]().

**Sources:** [agents/gsd-intel-updater.md:30-162]()

---

## Research and Roadmap Agents

### gsd-project-researcher
The `gsd-project-researcher` investigates a domain ecosystem before roadmap creation. It is spawned during the initialization of a new project or milestone [agents/gsd-project-researcher.md:1-3, 15]().

**Tool Strategy:**
It prioritizes `mcp__context7__*` for library documentation, followed by `mcp__exa__*` for semantic search and `mcp__firecrawl__*` for deep scraping [agents/gsd-project-researcher.md:95-166](). Findings are categorized by confidence levels (HIGH, MEDIUM, LOW) based on source authority [agents/gsd-project-researcher.md:167-179]().

**Sources:** [agents/gsd-project-researcher.md:14-33](), [agents/gsd-project-researcher.md:95-179]()

### gsd-research-synthesizer
This agent reads the outputs from parallel researcher agents and synthesizes them into a cohesive `SUMMARY.md` [agents/gsd-research-synthesizer.md:14-21]().

**Key Functions:**
1.  **Extraction:** Pulls key findings from `STACK.md`, `FEATURES.md`, `ARCHITECTURE.md`, and `PITFALLS.md` [agents/gsd-research-synthesizer.md:51-69]().
2.  **Implication:** Suggests phase structures and identifies phases requiring deeper research [agents/gsd-research-synthesizer.md:99-117]().
3.  **Commitment:** Handles the final git commit for all research artifacts via `gsd-sdk query commit` [agents/gsd-research-synthesizer.md:137-143]().

**Sources:** [agents/gsd-research-synthesizer.md:14-33](), [agents/gsd-research-synthesizer.md:51-143]()

### gsd-roadmapper
The `gsd-roadmapper` transforms requirements into a `ROADMAP.md` phase structure using goal-backward thinking [agents/gsd-roadmapper.md:14-21]().

**Logic Flow:**
```mermaid
graph TD
    "REQ"["REQUIREMENTS.md"] --> "Group"["Group by Category"]
    "Group" --> "Dep"["Identify Dependencies"]
    "Dep" --> "Bound"["Create Delivery Boundaries"]
    "Bound" --> "GoalBack"["Apply Goal-Backward Logic"]
    "GoalBack" --> "Criteria"["Derive Phase Success Criteria"]
    "Criteria" --> "Map"["ROADMAP.md"]
```
*Diagram: Roadmap Generation Logic mapping requirements to the ROADMAP.md artifact.*

**Sources:** [agents/gsd-roadmapper.md:14-44](), [agents/gsd-roadmapper.md:171-200]()

---

## Debugging and Session Management

### gsd-debugger
The `gsd-debugger` is a specialized agent for root-cause analysis and fixing bugs. It uses techniques like **Delta Debugging** to isolate failures [tests/debug-session-management.test.cjs:130-131]().

**Key Features:**
*   **Reasoning Checkpoints:** Produces structured `reasoning_checkpoint` blocks to maintain state across long debug sessions [tests/debug-session-management.test.cjs:108-114]().
*   **TDD Mode:** Supports a Test-Driven Development workflow where it must first reproduce a bug with a failing test before attempting a fix [tests/debug-session-management.test.cjs:116-123]().
*   **Specialist Hints:** Can identify and suggest specialized skills (e.g., `swift_concurrency`, `typescript-expert`) to the orchestrator if a bug is outside its primary domain [tests/debug-session-management.test.cjs:143-149]().

### gsd-debug-session-manager
This agent manages the lifecycle of a debug session, handling sub-orchestration and state persistence in `DEBUG.md` [agents/gsd-debug-session-manager.md:162-166](). It uses the `Agent` and `AskUserQuestion` tools to coordinate complex troubleshooting steps [tests/debug-session-management.test.cjs:163-166]().

**Sources:** [tests/debug-session-management.test.cjs:108-131](), [get-shit-done/workflows/debug.md:30-106](), [agents/gsd-debug-session-manager.md:162-175](), [tests/debug-session-management.test.cjs:163-166]()

---

## Code Review and Fixing

### gsd-code-reviewer
Analyzes phase changes at configurable depth (quick/standard/deep) and produces a `REVIEW.md` artifact [get-shit-done/workflows/code-review.md:1-5](). It evaluates code against project skills and `CLAUDE.md` conventions.

### gsd-code-fixer
Applies fixes to findings in `REVIEW.md`. It is spawned by `/gsd:code-review-fix` and produces a `REVIEW-FIX.md` report [agents/gsd-code-fixer.md:11-15]().

**Execution Protocol:**
*   **3-Tier Verification:** Every fix is verified via re-reading (Tier 1), syntax checking like `node -c` or `tsc --noEmit` (Tier 2), or fallback acceptance (Tier 3) [agents/gsd-code-fixer.md:95-132]().
*   **Atomic Commits:** Each finding is committed independently after verification passes [agents/gsd-code-fixer.md:15]().
*   **Transactional Rollback:** If verification fails, it uses `git checkout -- {file}` to revert uncommitted changes for that specific finding [agents/gsd-code-fixer.md:62-91]().

**Sources:** [agents/gsd-code-fixer.md:11-19](), [agents/gsd-code-fixer.md:62-141](), [get-shit-done/workflows/code-review-fix.md:1-10]()

---

## UI and Design Agents

### gsd-ui-researcher
The `gsd-ui-researcher` is responsible for investigating UI/UX patterns, component libraries, and design systems relevant to a phase. It produces `UI-SPEC.md` which serves as a design contract.

### gsd-ui-checker
The `gsd-ui-checker` validates UI implementation against the `UI-SPEC.md` or established design principles. It focuses on consistency, responsiveness, and adherence to design tokens.

### gsd-ui-auditor
Performs retroactive 6-pillar visual audits of implemented frontend code, producing a scored `UI-REVIEW.md` [agents/gsd-ui-auditor.md:2-3]().

**Pillar Standards:**
It scores the following pillars from 1-4: Copywriting, Visuals, Color, Typography, Spacing, and Registry Safety [agents/gsd-ui-auditor.md:186-188](). It uses Playwright (via MCP or CLI) to capture screenshots for visual verification [agents/gsd-ui-auditor.md:105-182]().

**Sources:** [agents/gsd-ui-auditor.md:14-28](), [agents/gsd-ui-auditor.md:105-188](), [agents/gsd-ui-researcher.md:1-5](), [agents/gsd-ui-checker.md:1-5]()

---

## Verification and Quality Agents

### gsd-integration-checker
Verifies that individual phases work together as a complete system by checking cross-phase wiring and E2E flows [agents/gsd-integration-checker.md:8-12]().

**Verification Process:**
1.  **Export/Import Map:** Extracts "provides/consumes" data from phase `SUMMARY.md` files [agents/gsd-integration-checker.md:88-117]().
2.  **Usage Verification:** Greps the codebase to ensure exported functions are actually imported and used [agents/gsd-integration-checker.md:118-156]().
3.  **API Coverage:** Traces `fetch`/`axios` calls to ensure every API route is reachable [agents/gsd-integration-checker.md:157-197]().

**Sources:** [agents/gsd-integration-checker.md:8-33](), [agents/gsd-integration-checker.md:88-197]()

### gsd-nyquist-auditor
Fills validation gaps by generating behavioral tests for requirements that lack automated coverage [agents/gsd-nyquist-auditor.md:2-3]().

**Rules of Engagement:**
*   **Read-Only:** Implementation files are read-only; the auditor only creates/modifies test files [agents/gsd-nyquist-auditor.md:21]().
*   **Debug Loop:** Max 3 iterations per failing test before escalating the requirement as unmet [agents/gsd-nyquist-auditor.md:103-116]().

**Sources:** [agents/gsd-nyquist-auditor.md:14-22](), [agents/gsd-nyquist-auditor.md:103-116]()

### gsd-security-auditor
The `gsd-security-auditor` reviews code for common security vulnerabilities, adherence to security best practices, and verifies threat mitigations outlined in `PLAN.md`.

**Sources:** [agents/gsd-security-auditor.md:1-5]()

---

## Documentation and Pattern Agents

### gsd-doc-classifier
The `gsd-doc-classifier` categorizes incoming documentation (e.g., ADRs, PRDs, SPECs) to determine their relevance and placement within the `.planning/` directory structure.

### gsd-doc-synthesizer
The `gsd-doc-synthesizer` aggregates information from various sources to create comprehensive documentation artifacts.

### gsd-doc-writer
The `gsd-doc-writer` generates new documentation based on project context, code changes, and specified requirements.

### gsd-doc-verifier
The `gsd-doc-verifier` checks generated documentation for accuracy, completeness, and consistency with the codebase and project state.

### gsd-pattern-mapper
Analyzes the codebase for existing patterns and produces a `PATTERNS.md` mapping new files to their closest existing analogs [agents/gsd-pattern-mapper.md:1-3]().

**Data Flow:**
```mermaid
graph LR
    "CONTEXT"["CONTEXT.md"] --> "Classify"["gsd-pattern-mapper Classify"]
    "RESEARCH"["RESEARCH.md"] --> "Classify"
    "Classify" --> "Search"["Search Codebase for Analogs"]
    "Search" --> "Extract"["Extract Code Excerpts"]
    "Extract" --> "Patterns"["PATTERNS.md"]
```
*Diagram: Pattern Mapping Pipeline associating context and research with codebase analogs.*

**Sources:** [agents/gsd-pattern-mapper.md:14-30](), [agents/gsd-doc-classifier.md:1-5](), [agents/gsd-doc-synthesizer.md:1-5](), [agents/gsd-doc-writer.md:1-5](), [agents/gsd-doc-verifier.md:1-5]()

---

## AI and Domain Specialization

### gsd-framework-selector
The `gsd-framework-selector` is part of the AI Integration Phase workflow. It selects the appropriate AI stack (e.g., LangChain vs. Vercel AI SDK) based on project requirements and constraints.

### gsd-ai-researcher
The `gsd-ai-researcher` provides implementation guidance for specific LLM capabilities, model selection, and integration patterns within the AI Integration Phase workflow.

### gsd-domain-researcher
The `gsd-domain-researcher` focuses on understanding the specific domain knowledge required for AI features, ensuring the AI models are trained or configured with relevant context.

### gsd-eval-planner
The `gsd-eval-planner` creates an evaluation strategy in `AI-SPEC.md` for AI features, defining metrics, test cases, and success criteria.

### gsd-eval-auditor
The `gsd-eval-auditor` performs retroactive audits of evaluation coverage to ensure AI outputs meet quality thresholds and the evaluation strategy was effectively executed.

**Sources:** [agents/gsd-ai-researcher.md:1-5](), [agents/gsd-eval-planner.md:1-5](), [agents/gsd-eval-auditor.md:1-5](), [agents/gsd-framework-selector.md:1-5](), [agents/gsd-domain-researcher.md:1-5]()

---

## Other Utility Agents

### gsd-user-profiler
The `gsd-user-profiler` analyzes user stories and requirements to create detailed user profiles, personas, and usage scenarios, informing design and development decisions.

### gsd-assumptions-analyzer
The `gsd-assumptions-analyzer` identifies, documents, and evaluates assumptions made during planning and execution, flagging potential risks or areas requiring further validation.

### gsd-advisor-researcher
The `gsd-advisor-researcher` provides expert advice and recommendations on specific technical challenges or architectural decisions by performing targeted research.

### gsd-indexer
The `gsd-indexer` creates and maintains indexes of codebase elements, documentation, and other project artifacts to facilitate quick retrieval and cross-referencing by other agents.

### gsd-entity-generator
The `gsd-entity-generator` creates boilerplate code, data models, or other structured entities based on predefined schemas or patterns.

**Sources:** [agents/gsd-user-profiler.md:1-5](), [agents/gsd-assumptions-analyzer.md:1-5](), [agents/gsd-advisor-researcher.md:1-5](), [agents/gsd-indexer.md:1-5](), [agents/gsd-entity-generator.md:1-5]()

---

# Page: File Format Reference

# File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [get-shit-done/bin/lib/frontmatter.cjs](get-shit-done/bin/lib/frontmatter.cjs)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [tests/enh-2447-roadmap-wave-deps.test.cjs](tests/enh-2447-roadmap-wave-deps.test.cjs)
- [tests/frontmatter.test.cjs](tests/frontmatter.test.cjs)

</details>



This page documents the structured markdown file formats used throughout the GSD system. These files serve as the primary data interchange format between orchestrators, agents, and workflows. Each format has a specific YAML frontmatter schema, required sections, and defined relationships with other files.

For information about the commands that create these files, see [Command Reference](#4). For workflow details on when these files are created, see [Workflows Deep Dive](#5).

---

## Document Lifecycle Overview

The following diagram illustrates the progression of file artifacts through a standard GSD phase lifecycle, mapping system names to their corresponding template and logic entities.

```mermaid
graph LR
    subgraph "Phase_Initialization"
        CONTEXT["XX-CONTEXT.md<br/>cmdInitPlanPhase"]
        RESEARCH["XX-RESEARCH.md<br/>gsd-phase-researcher"]
        ASSUMPTIONS["Assumptions Analysis<br/>list-phase-assumptions.md"]
    end
    
    subgraph "Planning_Stage"
        PLAN_TEMP["phase-prompt.md<br/>template fill plan"]
        PLAN1["XX-01-PLAN.md<br/>gsd-planner"]
        PLAN2["XX-02-PLAN.md"]
    end
    
    subgraph "Execution_Stage"
        SUM_TEMP["summary.md<br/>template fill summary"]
        SUM1["XX-01-SUMMARY.md<br/>gsd-executor"]
        SUM2["XX-02-SUMMARY.md"]
        USET["XX-USER-SETUP.md<br/>user-setup.md"]
    end
    
    subgraph "Verification_Stage"
        VERIF["XX-VERIFICATION.md<br/>gsd-verifier"]
        UAT["XX-UAT.md<br/>audit-uat"]
    end
    
    ASSUMPTIONS --> CONTEXT
    CONTEXT --> RESEARCH
    CONTEXT --> PLAN_TEMP
    RESEARCH --> PLAN_TEMP
    PLAN_TEMP --> PLAN1
    PLAN_TEMP --> PLAN2
    
    PLAN1 --> SUM1
    PLAN2 --> SUM2
    SUM1 --> USET
    
    SUM1 --> VERIF
    SUM2 --> VERIF
    
    VERIF --> UAT
    VERIF -.->|gaps| PLAN_TEMP
    UAT -.->|diagnosed gaps| PLAN_TEMP
```

**Phase file lifecycle**: User decisions captured in `CONTEXT`, research findings in `RESEARCH`, and assumptions surfaced in `list-phase-assumptions.md` [get-shit-done/workflows/list-phase-assumptions.md:1-5]() all inform `PLAN` creation. The `gsd-tools` utility provides commands like `template fill plan` [get-shit-done/bin/gsd-tools.cjs:121-123]() and `template fill summary` [get-shit-done/bin/gsd-tools.cjs:118-120]() to bootstrap these files from core templates. Each `PLAN` executes to a `SUMMARY`, potentially generating a `USER-SETUP.md` for human-only tasks. All `SUMMARY` files are verified in `VERIFICATION`, and gaps trigger `UAT` diagnosis via `audit-uat` [get-shit-done/bin/gsd-tools.cjs:75-76]().

**Sources**: [get-shit-done/bin/gsd-tools.cjs:118-126](), [get-shit-done/bin/gsd-tools.cjs:75-76](), [get-shit-done/bin/lib/init.cjs:70-89](), [get-shit-done/workflows/list-phase-assumptions.md:1-5]()

---

## File Relationship Diagram

This diagram bridges the "Natural Language Space" of project management to the "Code Entity Space" by showing how specific template files and logic scripts interact.

```mermaid
graph TB
    subgraph "Global_State_Code_Entities"
        PROJECT["PROJECT.md<br/>project_title extraction"]
        STATE_MD["STATE.md<br/>state.cjs logic"]
        ROADMAP_MD["ROADMAP.md<br/>roadmap.cjs logic"]
        GIT["git-integration.md<br/>execGit helper"]
    end
    
    subgraph "Phase_Artifacts_Template_Space"
        PLAN["XX-YY-PLAN.md<br/>verify-plan-structure"]
        SUMMARY["XX-YY-SUMMARY.md<br/>verify-summary"]
        SETUP["XX-USER-SETUP.md<br/>human_verification"]
        ARCHIVE["milestone complete<br/>milestone-archive logic"]
    end
    
    PROJECT -.->|"Informs"| PLAN
    ROADMAP_MD -->|"Provides Goals"| PLAN
    STATE_MD -->|"Tracks Position"| PLAN
    
    PLAN -->|"Triggers Execution"| SUMMARY
    PLAN -->|"Requires Human"| SETUP
    
    SUMMARY -->|"Updates via state.cjs"| STATE_MD
    SUMMARY -->|"Updates via roadmap.cjs"| ROADMAP_MD
    SUMMARY -->|"Task Commits"| GIT
    
    ROADMAP_MD -->|"Triggers Archive"| ARCHIVE
    STATE_MD -->|"Provides Metrics"| ARCHIVE
```

**File dependency graph**: Global files (`PROJECT.md`, `STATE.md`, `ROADMAP.md`) are the source of truth for all agents. `STATE.md` tracks the "Current Position" via `state.cjs` [get-shit-done/bin/lib/state.cjs:34-42](), while `ROADMAP.md` manages "Phase Details" via `roadmap.cjs` [get-shit-done/bin/lib/roadmap.cjs:142-180](). Execution results flow from `SUMMARY.md` back into these global state files using `state record-metric` [get-shit-done/bin/gsd-tools.cjs:129-131]() and `roadmap update-plan-progress` [get-shit-done/bin/gsd-tools.cjs:51]().

**Sources**: [get-shit-done/bin/lib/state.cjs:31-42](), [get-shit-done/bin/lib/roadmap.cjs:142-180](), [get-shit-done/bin/gsd-tools.cjs:51-52](), [get-shit-done/bin/lib/init.cjs:83-93]()

---

## PLAN.md Format

`PLAN.md` files are executable documents that define execution waves for parallelization and "must-haves" for goal-backward verification. These files follow a specific template [get-shit-done/templates/phase-prompt.md:1-126]() and their frontmatter is parsed by `extractFrontmatter` [get-shit-done/bin/lib/frontmatter.cjs:44-119](). For details, see [PLAN.md Format](#7.1).

### Key Fields
*   **wave**: Pre-computed execution wave (1, 2, 3...) [get-shit-done/templates/phase-prompt.md:19](). This is assigned during `/gsd:plan-phase` and used by `execute-phase` to group plans for parallel execution [get-shit-done/templates/phase-prompt.md:145]().
*   **must_haves**: Truths, artifacts, and key links for verification [get-shit-done/templates/phase-prompt.md:27-30](). These are checked by a verification subagent after all plans complete [get-shit-done/templates/phase-prompt.md:148]().
*   **autonomous**: Boolean flag indicating if human intervention is required (`false` if plan has checkpoints) [get-shit-done/templates/phase-prompt.md:22]().
*   **depends_on**: Array of plan IDs this plan requires (e.g., `["01-01"]`) [get-shit-done/templates/phase-prompt.md:20]().

**Sources**: [get-shit-done/templates/phase-prompt.md:1-126](), [get-shit-done/templates/phase-prompt.md:19-30](), [get-shit-done/templates/phase-prompt.md:145-148](), [get-shit-done/bin/lib/frontmatter.cjs:44-119]()

---

## SUMMARY.md Format

`SUMMARY.md` files document accomplishments, metrics, and deviations. They ensure machine-readability for future planning cycles and state updates. The template for these files is defined in `summary.md` [get-shit-done/templates/summary.md:1-130](). For details, see [SUMMARY.md Format](#7.2).

### Key Sections
*   **Performance Metrics**: Duration, task counts, and file modification counts [get-shit-done/templates/summary.md:53-58]().
*   **Task Commits**: Atomic commit hashes for every task [get-shit-done/templates/summary.md:65-71]().
*   **Deviations from Plan**: Documents auto-fixed issues and their impact [get-shit-done/templates/summary.md:84-105]().

**Sources**: [get-shit-done/templates/summary.md:1-130](), [get-shit-done/templates/summary.md:53-58](), [get-shit-done/templates/summary.md:65-71](), [get-shit-done/templates/summary.md:84-105]()

---

## VERIFICATION.md Format

`VERIFICATION.md` files document the results of the `gsd-verifier` agent, checking the actual codebase against the `must_haves` defined in the original plans. For details, see [VERIFICATION.md Format](#7.3).

---

## UAT.md Format

`UAT.md` (User Acceptance Testing) files capture conversational testing results and diagnosed gaps when automated verification isn't enough. For details, see [UAT.md Format](#7.4).

---

## CONTEXT.md Format

`CONTEXT.md` files capture user decisions from the `/gsd:discuss-phase` workflow, serving as a "Locked Choice" reference for the planner. For details, see [CONTEXT.md Format](#7.5).

---

## ROADMAP.md Format

`ROADMAP.md` defines the project's phase structure, milestone groupings, and requirement traceability. The template for this file is found at [get-shit-done/templates/roadmap.md:1-104](). The `roadmap annotate-dependencies` command [tests/enh-2447-roadmap-wave-deps.test.cjs:71-82]() can insert wave headers and cross-cutting constraints. For details, see [ROADMAP.md Format](#7.6).

### Structure
*   **Phases**: Integer (1, 2, 3) for planned milestone work and Decimal (2.1, 2.2) for urgent insertions [get-shit-done/templates/roadmap.md:16-18]().
*   **Progress Table**: Tracks plan completion status for each phase [get-shit-done/templates/roadmap.md:98-104]().
*   **Requirements Traceability**: Lists requirement IDs (e.g., `[REQ-01, REQ-02]`) that each phase addresses [get-shit-done/templates/roadmap.md:32]().

**Sources**: [get-shit-done/templates/roadmap.md:1-104](), [get-shit-done/templates/roadmap.md:16-18](), [get-shit-done/templates/roadmap.md:98-104](), [get-shit-done/templates/roadmap.md:32](), [tests/enh-2447-roadmap-wave-deps.test.cjs:71-82]()

---

## STATE.md Format

`STATE.md` is the "living memory" of the project, tracking high-level progress and cross-session continuity. It is designed to be a concise digest, typically under 100 lines [get-shit-done/templates/state.md:176](). The template is located at [get-shit-done/templates/state.md:1-82](). For details, see [STATE.md Format](#7.7).

### Sections
*   **Current Position**: Current phase/plan, status, last activity, and progress bar [get-shit-done/templates/state.md:20-26]().
*   **Performance Metrics**: Velocity, total plans completed, average duration, and recent trend [get-shit-done/templates/state.md:31-44]().
*   **Decisions**: Summary of recent decisions, with full log in `PROJECT.md` [get-shit-done/templates/state.md:50-55]().
*   **Blockers/Concerns**: Issues affecting future work [get-shit-done/templates/state.md:63-67]().
*   **Session Continuity**: Last session details and resume file path [get-shit-done/templates/state.md:78-81]().

**Sources**: [get-shit-done/templates/state.md:1-82](), [get-shit-done/templates/state.md:20-26](), [get-shit-done/templates/state.md:31-44](), [get-shit-done/templates/state.md:50-55](), [get-shit-done/templates/state.md:63-67](), [get-shit-done/templates/state.md:78-81](), [get-shit-done/templates/state.md:176]()

---

## Configuration Files

GSD uses `config.json` for global settings and runtime-specific files for environment integration. For details, see [Configuration Files](#7.8).

### Config Properties
*   **model_profile**: Selects model tiers (quality, balanced, budget) [get-shit-done/bin/lib/core.cjs:9]().
*   **sub_repos**: Defines multi-repo workspace structures [get-shit-done/bin/lib/core.cjs:103-112]().
*   **branching_strategy**: Controls git flow (none, phase, milestone) [get-shit-done/bin/lib/init.cjs:153-155]().

**Sources**: [get-shit-done/bin/lib/core.cjs:9-18](), [get-shit-done/bin/lib/core.cjs:100-117](), [get-shit-done/bin/lib/init.cjs:142-160]()

---

## Audit and Archival Formats

### Milestone Archive
The `milestone complete` command archives shipped work, moving phase directories to `milestones/vX.Y-phases/` and updating `MILESTONES.md` [get-shit-done/bin/gsd-tools.cjs:59-61](). The template for these archives is `milestone-archive.md` [get-shit-done/templates/milestone-archive.md:1-54]().

### Open Artifact Audit
The `audit-open` command scans all `.planning/` artifact types for unresolved items, ensuring no hollow artifacts or unverified plans remain before graduation [get-shit-done/bin/gsd-tools.cjs:79-80]().

**Sources**: [get-shit-done/bin/gsd-tools.cjs:59-61](), [get-shit-done/bin/gsd-tools.cjs:79-80](), [get-shit-done/bin/lib/init.cjs:41-56](), [get-shit-done/templates/milestone-archive.md:1-54]()

---

# Page: PLAN.md Format

# PLAN.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [get-shit-done/bin/lib/frontmatter.cjs](get-shit-done/bin/lib/frontmatter.cjs)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/enh-2447-roadmap-wave-deps.test.cjs](tests/enh-2447-roadmap-wave-deps.test.cjs)
- [tests/frontmatter.test.cjs](tests/frontmatter.test.cjs)

</details>



This document specifies the structure, fields, and conventions for `PLAN.md` files — the executable prompts that `gsd-executor` agents consume to implement phase work.

## Purpose and Scope

`PLAN.md` files are executable prompts, not documentation. Each file contains:  
- **YAML frontmatter** defining execution metadata (wave, dependencies, requirements).  
- **XML-structured tasks** with files, actions, verification commands, and acceptance criteria.  
- **Goal-backward verification criteria** (`must_haves`) for automated phase verification.  
- **Context references** (`@`-paths) that executors load at runtime.

Plans are spawned by the `gsd-planner` agent (via the `/gsd:plan-phase` workflow) and executed by the `gsd-executor` agent. The planner derives plans from `CONTEXT.md` (user decisions), `RESEARCH.md` (technical research), and `ROADMAP.md` (phase goals). The executor reads the `PLAN.md`, executes each task atomically with individual git commits, and produces a `SUMMARY.md` report.

Sources: [agents/gsd-planner.md:23-24](), [agents/gsd-executor.md:15-20](), [agents/gsd-executor.md:85-91]()

---

## File Location and Naming Convention

Plans are stored in phase directories within `.planning/phases/`. The orchestrator uses these paths to locate and parse plan metadata.

```
.planning/
└── phases/
    └── {padded_phase}-{phase_slug}/
        ├── {padded_phase}-{plan_number}-PLAN.md
        ├── {padded_phase}-{plan_number}-SUMMARY.md  (after execution)
        └── {padded_phase}-CONTEXT.md  (optional, from discuss-phase)
```

- **Naming pattern:** `{padded_phase}-{plan_number}-PLAN.md` (canonical) or simply `PLAN.md`.
  
| Component      | Format           | Example | Description                     |
|----------------|------------------|---------|---------------------------------|
| `padded_phase` | Zero-padded number | `01`    | Phase number from `ROADMAP.md`   |
| `plan_number`  | Zero-padded seq.  | `01`    | Sequential plan number in phase  |

Decimal phases are supported (e.g., `02.1-hotfix`). An extended form `{N}-PLAN-{NN}-{slug}.md` (e.g., `5-PLAN-01-setup.md`) is also recognized for descriptive naming.

Sources: [get-shit-done/bin/lib/phase.cjs:16-16](), [get-shit-done/bin/lib/phase.cjs:40-51](), [get-shit-done/bin/lib/roadmap.cjs:41-44]()

---

## Overall File Structure

### Data Flow and Component Hierarchy

The following diagram illustrates how the `PLAN.md` structure bridges Natural Language objectives (from `ROADMAP.md` and `CONTEXT.md`) to Code Entity execution, with key roles assigned to `gsd-planner` and `gsd-executor`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace [User Intent]"
        OBJ["<objective><br/>Phase Goals from ROADMAP.md"]
        DEC["CONTEXT.md<br/>User Decisions via /gsd:discuss-phase"]
    end

    subgraph "OrchestrationLogic [gsd-planner.md]"
        PLAN["PLAN.md File"]
        FM["YAML Frontmatter"]
        FM --> WAVE["wave: N<br/>(assigned by gsd-planner)"]
        FM --> REQS["requirements: []<br/>(Traceability to ROADMAP)"]
        FM --> MH["must_haves: {}<br/>(Verification Contract)"]
    end

    subgraph "CodeEntitySpace [gsd-executor.md]"
        TASKS["<tasks>"]
        TASK_A["<task type='auto'>"]
        TASK_C["<task type='checkpoint:*'>"]
        
        TASK_A --> FILES["<files><br/>File System Paths"]
        TASK_A --> ACT["<action><br/>Implementation via Write/Edit Tools"]
        TASK_A --> VER["<verify><br/>Bash Commands via Bash Tool"]
    end

    OBJ --> PLAN
    DEC --> PLAN
    PLAN --> FM
    PLAN --> TASKS
    TASKS --> TASK_A
    TASKS --> TASK_C
```

Sources: [agents/gsd-planner.md:27-35](), [agents/gsd-executor.md:84-90](), [get-shit-done/bin/lib/verify.cjs:109-168]()

---

## YAML Frontmatter Fields

The frontmatter contains execution metadata parsed by `gsd-executor` and the `gsd-tools` CLI. Parsing is handled by `extractFrontmatter` in `frontmatter.cjs`.

| Field            | Type      | Required | Purpose                                                  |
|------------------|-----------|----------|----------------------------------------------------------|
| `phase`          | string    | Yes      | Phase identifier (e.g., `01-foundation`)                 |
| `plan`           | integer   | Yes      | Plan number within phase (e.g., `01`)                    |
| `type`           | enum      | Yes      | `execute` or `tdd`                                       |
| `wave`           | integer   | Yes      | Execution wave number for parallelization (1,2,3...)    |
| `depends_on`     | array     | Yes      | List of plan IDs this plan depends on (e.g., `["01-01"]`)|
| `autonomous`     | boolean   | Yes      | `false` if plan contains blocking checkpoints            |
| `requirements`   | array     | Yes      | Requirement IDs from `ROADMAP.md` for traceability       |
| `must_haves`     | object    | Yes      | Goal-backward verification criteria: truths, artifacts, key_links |
| `files_modified` | array     | Yes      | List of files this plan expects to modify                 |
| `user_setup`     | array     | No       | Human-required external setup items (e.g., API keys)      |

### must_haves (Goal-Backward Verification)

This field carries requirements from planning phase to verification phase, capturing what must be true, what artifacts must exist, and key linkage for the phase goal.

```yaml
must_haves:
  truths: 
    - "User can see existing messages"
  artifacts: 
    - path: "src/components/Chat.tsx"
      provides: "Message list rendering"
  key_links:
    - from: "Chat.tsx"
      to: "api/chat"
      via: "fetch in useEffect"
```

This contract is used by `gsd-verifier` after execution to perform a comprehensive goal-backward audit of the codebase.

Sources: [get-shit-done/bin/lib/verify.cjs:120-123](), [agents/gsd-planner.md:31-33](), [agents/gsd-verifier.md:130-142]()

---

## Task XML Format

Tasks are the atomic units of work within `PLAN.md`. `gsd-executor` processes them sequentially, committing after each `auto` task.

### Supported Task Types:

| Type                   | Description                                             |
|------------------------|---------------------------------------------------------|
| `auto`                 | Fully autonomous implementation task                    |
| `tdd`                  | Tasks using test-driven development (flag `tdd="true"`)|
| `checkpoint:human-verify` | Pauses for visual or UX verification                   |
| `checkpoint:decision`  | Pauses to request human architectural or implementation decisions |
| `checkpoint:human-action` | Pauses for manual steps like verifying email or external actions |

---

### Anatomy of an `auto` Task

Each `auto` task should have the following XML structure with precise, actionable content:

```xml
<task type="auto" tdd="true">
  <name>Task 1: [Action-oriented name]</name>
  <files>path/to/file.ext</files>
  <read_first>path/to/reference.ext</read_first>
  <action>[Specific implementation instructions with WHY]</action>
  <verify>[Bash command to prove it worked]</verify>
  <acceptance_criteria>
    - [Grep-verifiable condition: "file.ext contains 'exact string'"]
    - [Measurable condition: "output.ext uses 'expected-value', NOT 'wrong-value'"]
  </acceptance_criteria>
  <done>[Measurable acceptance criteria]</done>
</task>
```

- `<name>`: Short but descriptive task name focusing on action.  
- `<files>`: Comma-separated file paths to be modified or created.  
- `<read_first>`: Files to read/reference before performing the action.  
- `<action>`: Detailed steps, including exact identifiers, parameters, expected outputs, and reasons. Avoid vague language.  
- `<verify>`: CLI command(s) that prove task success (e.g., `grep`, `npm run build`).  
- `<acceptance_criteria>`: List of measurable criteria, formatted as grep-able strings or output checks.  
- `<done>`: Summary of acceptance conditions.

Sources: [agents/gsd-executor.md:121-134](), [get-shit-done/bin/lib/verify.cjs:126-145](), [agents/gsd-planner.md:149-150]()

---

## TDD Plans (Test-Driven Development)

When the plan type is `tdd` or when a task has `tdd="true"` attribute, the executor follows the RED-GREEN-REFACTOR cycle.

```mermaid
graph LR
    subgraph "gsd-executor.md TDD Loop"
        RED["RED Phase<br/>Write Failing Test"]
        GREEN["GREEN Phase<br/>Minimal Implementation"]
        REF["REFACTOR Phase<br/>Cleanup"]
    end

    subgraph "PLAN.md <task tdd='true'>"
        BEH["<action><br/>Behavior + Implementation Strategy"]
        VER["<verify><br/>Test Commands"]
        DONE["<done><br/>Expected Outcomes"]
    end

    BEH --> RED
    RED -->|Commit: test(...)| GREEN
    VER --> GREEN
    GREEN -->|Commit: feat(...)| REF
    REF -->|Commit: refactor(...)| FIN["Task Complete"]
    DONE --> FIN
```

- RED phase: Write the failing test first.  
- GREEN phase: Implement minimal code that passes the test.  
- REFACTOR phase: Cleanup code and improve structure.  

This cyclic structure ensures quality and incremental progress.

Sources: [agents/gsd-executor.md:122-126](), [agents/gsd-planner.md:153-154]()

---

## Checkpoint Protocols

Checkpoints formalize human interaction points: verification, decision, or manual action. When the executor encounters a checkpoint task, it pauses execution and returns a structured message.

- The `autonomous` frontmatter flag must be `false` if any checkpoint tasks exist. Conflicts here raise structural errors.
- There are three execution patterns regarding checkpoints:
  
  | Pattern | Description                          |
  |---------|------------------------------------|
  | Pattern A | Fully autonomous, no checkpoints; executor runs all tasks. |
  | Pattern B | Has checkpoints; executor stops at checkpoint task, exits. |
  | Pattern C | Continuation; executor resumes from specified task after checkpoint when signaled. |

Checkpoint types and example structures:

- **Human-Verify (90% usage):** User visually verifies UI, functionality, or behavior.  
- **Decision (9% usage):** User selects among architectural or implementation choices.  
- **Human-Action:** Manual steps user must perform (e.g., third-party API onboarding).

Refer to [checkpoints.md](get-shit-done/references/checkpoints.md) for detailed XML examples and best practices.

Sources: [agents/gsd-executor.md:100-110](), [get-shit-done/references/checkpoints.md]()

---

## Context Management (`@` References)

Plans include `@`-paths that specify files or artifacts the executor should load into AI context. This explicit referencing manages context budgets and avoids rot.

| Context Level | Quality    | Claude's State                  |
|---------------|------------|--------------------------------|
| 0-30%         | PEAK       | Thorough, comprehensive        |
| 30-50%        | GOOD       | Confident, reasonable coverage |
| 50-70%        | DEGRADING  | Efficiency mode starts         |
| 70%+          | POOR       | Rushed, minimal, error-prone   |

`gsd-planner` targets roughly 50% context window use per plan to maintain quality and scope control.

Sources: [agents/gsd-planner.md:141-150](), [agents/gsd-executor.md:88-91]()

---

## Verification Criteria

The `must_haves` field in `PLAN.md` frontmatter encodes the essential goal-backward criteria used by the `gsd-verifier`.

Verification occurs across three major levels:

| Level          | Check             | Description                                  |
|----------------|-------------------|----------------------------------------------|
| **Level 1:**   | **Truths**        | Observable behaviors that must be true       |
| **Level 2:**   | **Artifacts**     | Specific code artifacts (files, modules)     |
| **Level 3:**   | **Key Links**    | Critical linkage between artifacts to verify wiring |

The verifier uses CLI queries and file inspection to validate truth fulfillment, artifact existence and substance, and code wiring such as imports and API usage.

Failure to meet any must-have marks the phase as incomplete and triggers gap closure planning.

Sources: [agents/gsd-verifier.md:130-180]()

---

# Summary

The `PLAN.md` format is a core component enabling GSD’s AI-driven, spec-driven development lifecycle. Through structured YAML frontmatter, XML task blocks, context references, and embedded verification logic, `PLAN.md` files encode precise executable plans bridging user requirements to code implementation.  

The planner produces these plans using inputs from discussions, research, and roadmap contracts. The executor reliably implements plans via atomic commits, handling checkpoints per protocol to balance autonomy and human oversight. Verification agents audit goal fulfillment based on the plan’s defined must-haves.

This structure facilitates high-assurance, iterative software delivery guided by AI orchestration.

---

**Technical References Used:**  
- [agents/gsd-planner.md:15-70]()  
- [agents/gsd-executor.md:15-150]()  
- [agents/gsd-verifier.md:130-180]()  
- [agents/gsd-plan-checker.md:8-120]()  
- [get-shit-done/bin/lib/frontmatter.cjs:10-190]()  
- [get-shit-done/references/checkpoints.md:1-160]()  
- [get-shit-done/templates/phase-prompt.md:1-200]()  
- [get-shit-done/bin/lib/verify.cjs:100-160]()

---

# Page: SUMMARY.md Format

# SUMMARY.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



## Purpose and Scope

This document specifies the structure and format of `SUMMARY.md` files, which are created after plan execution to record what was accomplished, how it was implemented, and what changed. `SUMMARY.md` serves as the historical record of plan execution and is the primary input for verification, state updates, and progress tracking.

For information about the `PLAN.md` format that `SUMMARY.md` corresponds to, see [7.1](). For the `VERIFICATION.md` format that consumes `SUMMARY.md` data, see [7.3]().

---

## File Location and Naming Convention

`SUMMARY.md` files are created in phase directories with a specific naming pattern:

```
.planning/phases/{phase}-{slug}/{phase}-{plan}-SUMMARY.md
```

Examples:
- `.planning/phases/03-api-layer/03-01-SUMMARY.md`
- `.planning/phases/05-auth/05-02-SUMMARY.md`
- `.planning/phases/02.1-hotfix/02.1-01-SUMMARY.md` (decimal phase)

**Naming Rules:**
- Phase numbers and plan numbers are used to organize execution artifacts [get-shit-done/templates/summary.md:3-8]().
- One `SUMMARY` per `PLAN` [get-shit-done/templates/summary.md:124-125]().
- File presence indicates plan execution completion, and the system uses `isCanonicalPlanFile` and similar logic to filter these artifacts [get-shit-done/bin/lib/phase.cjs:18-23](), [get-shit-done/bin/lib/roadmap.cjs:113-113]().

**Sources:** [get-shit-done/templates/summary.md:3-8](), [get-shit-done/templates/summary.md:124-125](), [get-shit-done/bin/lib/phase.cjs:18-23](), [get-shit-done/bin/lib/roadmap.cjs:113-113]()

---

## Document Lifecycle

**SUMMARY.md Creation Flow**

```mermaid
graph TD
    PLAN["{phase}-{plan}-PLAN.md<br/>in .planning/phases/"]
    
    ORCH["execute-phase workflow<br/>(orchestrator)"]
    EXEC["gsd-executor agent<br/>(implementation)"]
    
    TASKS["Execute tasks<br/>task_commit_protocol<br/>git commit per task"]
    WRITE["Write tool call<br/>NOT heredoc/cat"]
    TEMPLATE["templates/summary.md<br/>structure template"]
    
    SUMMARY["{phase}-{plan}-SUMMARY.md<br/>.planning/phases/{phase}-{slug}/"]
    
    VERIFIER["gsd-verifier agent<br/>(verification)"]
    
    STATE["STATE.md updates:<br/>advance-plan<br/>record-session<br/>add-decision"]
    ROADMAP["ROADMAP.md update:<br/>update-plan-progress"]
    REQS["REQUIREMENTS.md update:<br/>mark-complete"]
    
    PLAN -->|"Spawned by"| ORCH
    ORCH -->|"spawns"| EXEC
    EXEC -->|"Reads"| PLAN
    EXEC -->|"per-task commits"| TASKS
    TASKS -->|"all tasks done"| WRITE
    TEMPLATE -.->|"section structure"| WRITE
    WRITE --> SUMMARY
    SUMMARY --> VERIFIER
    VERIFIER -->|"status=passed"| STATE
    VERIFIER -->|"status=passed"| ROADMAP
    VERIFIER -->|"status=passed"| REQS
    
    PLAN -.->|"frontmatter get<br/>--field requirements"| SUMMARY
```

**Key Points:**
- The `gsd-executor` agent is responsible for creating the `SUMMARY.md` using established templates [get-shit-done/templates/summary.md:147-148]().
- `SUMMARY` is created only after all tasks complete or at checkpoint boundaries.
- The `gsd-verifier` agent validates the work described in the summary against the actual codebase.
- The system determines phase status by checking plan/summary counts and verification state via `determinePhaseStatus` [get-shit-done/bin/lib/commands.cjs:17-38]().

**Sources:** [get-shit-done/templates/summary.md:147-148](), [get-shit-done/bin/lib/commands.cjs:17-38]()

---

## YAML Frontmatter Structure

The `SUMMARY.md` frontmatter uses YAML format enclosed in `---` delimiters:

```yaml
---
phase: XX-name
plan: YY
subsystem: [primary category: auth, payments, ui, api, database, infra, testing, etc.]
tags: [searchable tech: jwt, stripe, react, postgres, prisma]

# Dependency graph
requires:
  - phase: [prior phase this depends on]
    provides: [what that phase built that this uses]
provides:
  - [bullet list of what this phase built/delivered]
affects: [list of phase names or keywords that will need this context]

# Tech tracking
tech-stack:
  added: [libraries/tools added in this phase]
  patterns: [architectural/code patterns established]

key-files:
  created: [important files created]
  modified: [important files modified]

key-decisions:
  - "Decision 1"
  - "Decision 2"

patterns-established:
  - "Pattern 1: description"
  - "Pattern 2: description"

requirements-completed: []  # REQUIRED — Copy ALL requirement IDs from this plan's `requirements` frontmatter field.

# Metrics
duration: Xmin
completed: YYYY-MM-DD
---
```

**Sources:** [get-shit-done/templates/summary.md:10-46]()

---

## Frontmatter Field Reference

### Basic Metadata Fields

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `phase` | string | Yes | Phase identifier with slug | `"03-api-layer"` |
| `plan` | string | Yes | Plan number (zero-padded) | `"01"` |
| `subsystem` | string | Yes | Primary category/system | `"auth"` |
| `tags` | array | No | Categorical tags | `["jwt", "react"]` |
| `duration` | string | Yes | Execution time | `"45min"` |
| `completed` | string | Yes | ISO date | `"2025-01-15"` |

### Dependency Graph Fields

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `requires` | array | No | What this plan depends on | See template above |
| `provides` | array | Yes | What this plan delivers | `["user-api"]` |
| `affects` | array | No | What systems are impacted | `["frontend"]` |

### Technical Change Fields

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `tech-stack.added` | array | No | New dependencies or tools | `["jose", "bcrypt"]` |
| `tech-stack.patterns` | array | No | New patterns introduced | `["Repository pattern"]` |
| `patterns-established` | array | No | Architectural patterns | `["Middleware chain"]` |
| `key-files.created` | array | No | Files created | `["src/lib/auth.ts"]` |
| `key-files.modified` | array | No | Files changed | `["package.json"]` |

### Decision and Traceability Fields

| Field | Type | Required | Description | Format |
|-------|------|----------|-------------|--------|
| `key-decisions` | array | No | Decisions made during execution | `["Decision 1"]` |
| `requirements-completed` | array | Yes | Requirement IDs completed | `["AUTH-01"]` |

**Critical:** The `requirements-completed` field **MUST** copy the `requirements` array from the corresponding `PLAN.md` frontmatter verbatim to maintain traceability [get-shit-done/templates/summary.md:41-41]().

**Sources:** [get-shit-done/templates/summary.md:10-46](), [get-shit-done/templates/summary.md:133-141]()

---

## Document Body Structure

### Required Sections

The `SUMMARY.md` body follows a structured format with specific sections:

```markdown
# Phase [X]: [Name] Summary

**[Substantive one-liner describing outcome]**

## Performance
- **Duration:** [time]
- **Started:** [ISO timestamp]
- **Completed:** [ISO timestamp]
- **Tasks:** [count completed]
- **Files modified:** [count]

## Accomplishments
- [Key outcome 1]
- [Key outcome 2]

## Task Commits
1. **Task 1: [name]** - `abc123f` (feat/fix/test/refactor)
2. **Task 2: [name]** - `def456g` (feat/fix/test/refactor)

## Files Created/Modified
- `path/to/file.ts` - What it does

## Decisions Made
[Rationale for changes or "None"]

## Deviations from Plan
[Rule X - Category] description

## User Setup Required
[Link to USER-SETUP.md if applicable]
```

**Sources:** [get-shit-done/templates/summary.md:48-130]()

---

## Section Details

### One-Liner (Substantive Summary)

**Location:** Immediately after title, in bold [get-shit-done/templates/summary.md:50-50]().

**Rules:**
- **Substantive:** Must describe the outcome (e.g., "JWT auth with refresh rotation") [get-shit-done/templates/summary.md:151-157]().
- **Avoid Generic:** Do not use "Phase complete" or "All tasks done" [get-shit-done/templates/summary.md:158-164]().

**Sources:** [get-shit-done/templates/summary.md:150-165]()

---

### Deviations Section

Documents work done outside the original plan scope using the deviation rules (Rule 1: Bug, Rule 2: Critical, Rule 3: Blocking).

**Format:**
```markdown
### Auto-fixed Issues
**1. [Rule X - Category] Brief description**
- **Found during:** Task [N]
- **Issue:** [What was wrong]
- **Fix:** [What was done]
- **Verification:** [How it was verified]
- **Committed in:** [hash]
```

**Sources:** [get-shit-done/templates/summary.md:84-106]()

---

### User Setup Section

If execution reveals configuration that Claude cannot automate (e.g., creating a Stripe account), a `{phase}-USER-SETUP.md` is referenced [get-shit-done/templates/summary.md:112-122]().

**Trigger:** Detected during execution when external manual steps are needed.

**Sources:** [get-shit-done/templates/summary.md:112-122]()

---

## Verification Logic

`SUMMARY.md` is the primary input for verification tools and agents. The `cmdVerifySummary` function in `verify.cjs` performs several automated checks on the file.

**Verification Logic Mapping:**

| Check Type | Code Entity / Function | Description |
|------------|------------------------|-------------|
| **Existence** | `cmdVerifySummary` | Verifies the `SUMMARY.md` file exists at the specified path [get-shit-done/bin/lib/verify.cjs:24-37](). |
| **Artifact Check** | `cmdVerifySummary` | Spot-checks files mentioned in the summary body (Created/Modified/Added) to ensure they exist on disk [get-shit-done/bin/lib/verify.cjs:42-66](). |
| **Commit Check** | `cmdVerifySummary` | Extracts commit hashes and verifies they exist in the git history via `execGit(['cat-file', '-t', hash])` [get-shit-done/bin/lib/verify.cjs:68-80](). |
| **Self-Check** | `cmdVerifySummary` | Scans the "Self-Check" or "Verification" section for pass/fail indicators [get-shit-done/bin/lib/verify.cjs:82-93](). |

**Sources:** [get-shit-done/bin/lib/verify.cjs:15-109]()

---

## Requirements Traceability

The system uses the `requirements-completed` field from the `SUMMARY.md` frontmatter to update the global project state.

**Traceability Flow**

```mermaid
graph LR
    PLAN["{phase}-{plan}-PLAN.md:<br/>requirements: [REQ-01]"]
    
    SUMMARY["{phase}-{plan}-SUMMARY.md:<br/>requirements-completed:<br/>[REQ-01]"]
    
    TOOLS["gsd-tools.cjs<br/>requirements mark-complete"]
    
    REQS["REQUIREMENTS.md updated"]
    
    PLAN -->|"Executor copies"| SUMMARY
    SUMMARY -->|"Orchestrator extracts"| TOOLS
    TOOLS --> REQS
```

**Sources:** [get-shit-done/templates/summary.md:41-41](), [get-shit-done/bin/gsd-tools.cjs:55-57]()

---

# Page: VERIFICATION.md Format

# VERIFICATION.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/graceful-geese-tumble.md](.changeset/graceful-geese-tumble.md)
- [.changeset/lucky-lynx-wave.md](.changeset/lucky-lynx-wave.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [sdk/src/query/validate.test.ts](sdk/src/query/validate.test.ts)
- [sdk/src/query/validate.ts](sdk/src/query/validate.ts)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)
- [tests/verify-health.test.cjs](tests/verify-health.test.cjs)

</details>



## Purpose and Scope

`VERIFICATION.md` is a post-execution verification report that documents whether a phase achieved its **goal**, not just completed its tasks. Created by the `gsd-verifier` agent after plan execution, it performs goal-backward analysis to verify that the codebase delivers observable behaviors promised by the phase. [agents/gsd-verifier.md:1-5]()

This document describes the structure and semantics of `VERIFICATION.md` files. While `VERIFICATION.md` provides a technical audit of code and artifacts, it is often paired with `UAT.md` (User Acceptance Testing), which captures conversational human verification. [get-shit-done/workflows/verify-work.md:1-5]()

**Key distinction:**
- **gsd-plan-checker**: Verifies plans WILL achieve goals (before execution). [agents/gsd-plan-checker.md:98-101]()
- **gsd-verifier**: Verifies code DID achieve goals (after execution) using goal-backward methodology. [agents/gsd-verifier.md:58-69]()
- **UAT.md**: Tracks live testing sessions and user-reported issues. [get-shit-done/templates/UAT.md:1-3]()

Sources: [agents/gsd-verifier.md:1-5](), [agents/gsd-plan-checker.md:98-101](), [agents/gsd-verifier.md:58-69](), [get-shit-done/workflows/verify-work.md:1-5]()

## File Location and Naming

`VERIFICATION.md` files are stored in phase directories. The canonical naming convention for automated discovery is `{phase-num}-VERIFICATION.md`. [get-shit-done/bin/lib/init.cjs:17-27]()

**Examples:**
- `.planning/phases/01-foundation/01-VERIFICATION.md`
- `.planning/phases/03-authentication/03-VERIFICATION.md`

Sources: [get-shit-done/bin/lib/init.cjs:17-27](), [get-shit-done/bin/lib/init.cjs:84-88]()

## Frontmatter Structure

The frontmatter contains structured metadata in YAML format, enabling programmatic consumption by the planner for gap closure. [agents/gsd-verifier.md:87-94]()

### Standard Fields

```yaml
---
phase: XX-name                          # Phase identifier (e.g., "01-foundation")
verified: YYYY-MM-DDTHH:MM:SSZ         # ISO 8601 timestamp
status: passed | gaps_found | human_needed | diagnosed
score: N/M must-haves verified          # Fraction of must-haves that passed
must_haves:                             # Truths extracted from PLAN.md
  truths: [...]
  artifacts: [...]
  key_links: [...]
---
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `phase` | string | Yes | Phase identifier matching directory name. |
| `verified` | ISO 8601 | Yes | Timestamp when verification completed. |
| `status` | enum | Yes | One of: `passed`, `gaps_found`, `human_needed`, `diagnosed`. [agents/gsd-verifier.md:169-173]() |
| `score` | string | Yes | Format: `"{verified}/{total} must-haves verified"`. |

**Status value determination:**
- **`passed`**: All must-haves verified, no blockers. [agents/gsd-verifier.md:171]()
- **`gaps_found`**: One or more critical gaps found (Blockers). [agents/gsd-verifier.md:36-38]()
- **`human_needed`**: Automated checks pass but human verification required (Uncertain). [agents/gsd-verifier.md:173]()
- **`diagnosed`**: Gaps have been investigated and root causes found. [get-shit-done/workflows/diagnose-issues.md:178]()

Sources: [agents/gsd-verifier.md:87-94](), [agents/gsd-verifier.md:169-173](), [agents/gsd-verifier.md:36-38](), [get-shit-done/workflows/diagnose-issues.md:178]()

## Gap Structure and Diagnosis

When `status: gaps_found`, the report includes a structured `Gaps Summary` section. If the `/gsd:verify-work` or `/gsd:diagnose-issues` workflows are run, these gaps are enriched with root causes. [get-shit-done/workflows/diagnose-issues.md:1-5]()

```yaml
## Gaps

- truth: "Comment appears immediately after submission"
  status: failed
  reason: "User reported: works but doesn't show until I refresh the page"
  severity: major
  test: 2
  root_cause: "useEffect in CommentList.tsx missing commentCount dependency"
  artifacts:
    - path: "src/components/CommentList.tsx"
      issue: "useEffect missing dependency"
  missing:
    - "Add commentCount to useEffect dependency array"
  debug_session: .planning/debug/comment-not-refreshing.md
```

The `Gaps` section uses YAML format to feed directly into `gsd-planner` via `/gsd:plan-phase --gaps`. [get-shit-done/templates/UAT.md:67-77]()

Sources: [get-shit-done/workflows/diagnose-issues.md:1-5](), [get-shit-done/templates/UAT.md:67-77](), [get-shit-done/workflows/diagnose-issues.md:162-176]()

## Body Sections

### Observable Truths Table

The core of goal-backward verification. Each truth is a user-observable behavior derived from `ROADMAP.md` Success Criteria or `PLAN.md` must-haves. [agents/gsd-verifier.md:110-120]()

```markdown
### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | {truth from must_haves} | ✓ VERIFIED | {what confirmed it} |
| 2 | {truth from must_haves} | ✗ FAILED | {what's wrong} |
| 3 | {truth from must_haves} | ? UNCERTAIN | {why can't verify} |
```

Sources: [agents/gsd-verifier.md:110-120](), [agents/gsd-verifier.md:169-173]()

### Required Artifacts Table

The `gsd-verifier` ensures artifacts are real implementations, not stubs, by checking existence and substantiveness. [agents/gsd-verifier.md:131-137]()

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `src/components/Chat.tsx` | Message list | ✓ EXISTS + SUBSTANTIVE | Exports ChatList, renders Message[], no stubs |
| `src/app/api/chat/route.ts` | Message CRUD | ✗ STUB | File exists but returns placeholder |

**Verification methodology:**
1. **Exists**: File is present at path. [agents/gsd-verifier.md:161]()
2. **Substantive**: Content is real implementation (checked via `grep` for stubs/placeholders). [agents/gsd-verifier.md:28-34]()
3. **Wired**: Connected to the rest of the system (Key Links). [agents/gsd-verifier.md:138-142]()

Sources: [agents/gsd-verifier.md:131-142](), [agents/gsd-verifier.md:28-34]()

## Diagram: Verification Logic Flow

This diagram shows how `gsd-verifier` transitions from high-level requirements to low-level code inspection to produce the report.

```mermaid
graph TD
    subgraph "Input Space"
        ROADMAP["ROADMAP.md (Success Criteria)"]
        PLAN["PLAN.md (must_haves)"]
        CODE["Actual Codebase"]
    end

    subgraph "Verification Engine (gsd-verifier)"
        LOAD["Step 1: Load Context"]
        MUST["Step 2: Establish Must-Haves"]
        V_TRUTH["Step 3: Verify Observable Truths"]
        V_ART["Step 4: Verify Artifacts (Exists/Substantive)"]
        V_WIRE["Step 5: Verify Wiring (Key Links)"]
    end

    subgraph "Output Artifact"
        REPORT["VERIFICATION.md"]
    end

    ROADMAP --> LOAD
    PLAN --> LOAD
    LOAD --> MUST
    MUST --> V_TRUTH
    V_TRUTH --> V_ART
    V_ART --> V_WIRE
    CODE --> V_ART
    CODE --> V_WIRE
    V_TRUTH --> REPORT
    V_ART --> REPORT
    V_WIRE --> REPORT
```

Sources: [agents/gsd-verifier.md:99-187]()

## Diagram: Code Entity Verification Mapping

This diagram maps verification concepts to specific code entities and detection tools used in the `gsd-verifier` implementation.

```mermaid
graph LR
    subgraph "Verification Concept"
        TRUTH["Observable Truth"]
        ARTIFACT["Substantive Artifact"]
        LINK["Key Link (Wiring)"]
    end

    subgraph "Code Entity Space"
        UI["React Component (JSX/Props)"]
        API["API Route (Handlers/JSON)"]
        DB["Database Schema (Models)"]
    end

    subgraph "Detection Logic (gsd-verifier)"
        GREP["Grep (Stub Patterns)"]
        BASH["Bash (File Existence)"]
        SDK["gsd-sdk query (verifyKeyLinks)"]
    end

    TRUTH --> UI
    TRUTH --> API
    ARTIFACT --> UI
    ARTIFACT --> DB
    LINK --> UI
    LINK --> API

    UI --> GREP
    API --> BASH
    DB --> BASH
    LINK --> SDK
```

Sources: [agents/gsd-verifier.md:4-5](), [agents/gsd-verifier.md:117-121](), [agents/gsd-verifier.md:131-142](), [sdk/src/query/validate.ts:161-187]()

## Key Link Verification

A critical part of the verification format is the validation of `key_links` defined in `PLAN.md`. The `gsd-sdk` provides a `verifyKeyLinks` handler that checks for specific code patterns (e.g., imports, function calls) to ensure components are correctly wired. [sdk/src/query/validate.ts:161-187]()

**Key Link Criteria:**
- **Source Found**: The `from` file exists.
- **Target Found**: The `to` file exists.
- **Pattern Match**: The specified `pattern` (regex) exists in either the source or target. [sdk/src/query/validate.ts:189-213]()

Sources: [sdk/src/query/validate.ts:161-213](), [sdk/src/query/validate.test.ts:53-87]()

---

# Page: UAT.md Format

# UAT.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/bin/lib/security.cjs](get-shit-done/bin/lib/security.cjs)
- [get-shit-done/bin/lib/uat.cjs](get-shit-done/bin/lib/uat.cjs)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)
- [tests/reachability-check.test.cjs](tests/reachability-check.test.cjs)
- [tests/security.test.cjs](tests/security.test.cjs)
- [tests/uat.test.cjs](tests/uat.test.cjs)

</details>





## Purpose and Scope

This document specifies the structure and format of `UAT.md` files (User Acceptance Testing), which track conversational testing sessions for phase deliverables. UAT.md files record test results, diagnose failures, and feed gaps into the fix planning workflow. 

The UAT format is designed to bridge "Natural Language Space" (user feedback) and "Code Entity Space" (structured gap data for agents) to ensure high-fidelity verification of requirements.

---

## Overview

UAT.md files implement persistent test state that survives context resets (`/clear`). They follow a structured format with YAML frontmatter and four main sections: Current Test, Tests, Summary, and Gaps. The file evolves through states like `testing`, `partial`, `complete`, and `diagnosed`.

**Key characteristics:**
- **Conversational testing**: User responds with natural language; severity is inferred by the orchestrator [get-shit-done/templates/UAT.md:185-198]().
- **Persistent state**: The `## Current Test` section shows exactly where to resume after `/clear` [get-shit-done/bin/lib/uat.cjs:121-163]().
- **Structured gaps**: YAML format enables automated diagnosis by `gsd-debugger` and fix planning by `gsd-planner` [get-shit-done/templates/UAT.md:65-77]().
- **MVP Mode UAT**: When a phase is in MVP mode, the UAT script is generated as a user-flow walk-through derived from a User Story goal, deferring technical checks until the user flow passes [get-shit-done/workflows/verify-work.md:144-164]().
- **Automated UI Verification**: Integration with Playwright-MCP to auto-verify visual components via screenshots and visual comparison before manual UAT begins [get-shit-done/workflows/verify-work.md:89-123]().

**Sources:** [commands/gsd/verify-work.md:14-20](), [get-shit-done/templates/UAT.md:1-111](), [get-shit-done/workflows/verify-work.md:1-25]()

---

## File Location and Naming

UAT.md files are stored in phase directories within the `.planning/` hierarchy:

```
.planning/phases/{phase_dir}/
  └── {phase_num}-UAT.md
```

**Example:**
`.planning/phases/04-auth/04-UAT.md`

**Sources:** [get-shit-done/templates/UAT.md:3](), [get-shit-done/bin/lib/uat.cjs:30-45]()

---

## Document Structure

### Frontmatter Schema

The frontmatter tracks the session metadata and the link to the execution results (`SUMMARY.md`) being verified.

```yaml
---
status: testing | partial | complete | diagnosed
phase: XX-name
source: [list of SUMMARY.md files tested]
started: [ISO timestamp]
updated: [ISO timestamp]
---
```

| Field   | Type   | Description                                                                           |
|---------|--------|---------------------------------------------------------------------------------------|
| status  | string | `testing` (active), `partial` (paused), `complete` (finished), `diagnosed` (gaps analyzed) [get-shit-done/templates/UAT.md:11](). |
| phase   | string | Immutable phase directory name set on creation [get-shit-done/templates/UAT.md:12]().                                               |
| source  | array  | List of `SUMMARY.md` files that generated these tests [get-shit-done/templates/UAT.md:13]().                                          |
| started | string | ISO 8601 timestamp of test session start [get-shit-done/templates/UAT.md:14]().                                                        |
| updated | string | ISO 8601 timestamp updated on every file modification [get-shit-done/templates/UAT.md:15]().                                           |

**Sources:** [get-shit-done/templates/UAT.md:10-16](), [get-shit-done/bin/lib/uat.cjs:47-48]()

---

### Current Test Section

The `## Current Test` section is a high-volatility block overwritten on every test transition. It serves as the "instruction pointer" for the `verify-work` workflow, indicating which test is active and what input is awaited from the user.

Example:

```markdown
## Current Test
<!-- OVERWRITE each test - shows where we are -->

number: 3
name: Submit Button Loading State
expected: |
  Submitting the form should display a loading spinner on the button.
awaiting: user response
```

When all tests are completed, this section is replaced with a marker indicating testing completion:

```markdown
## Current Test

[testing complete]
```

This usage allows the workflow to resume precisely after interruptions such as `/clear` commands.

**Sources:** [get-shit-done/templates/UAT.md:18-25](), [get-shit-done/bin/lib/uat.cjs:121-134]()

---

### Tests Section

This section is a historical log of all individual tests conducted during the UAT session. Each test is represented as a level-3 markdown heading with a structured key-value format.

Example test entry:

```markdown
### 1. Login Form Displays Correctly
expected: The login form displays email and password input fields.
result: pass
```

For tests that result in issues or other statuses, additional fields appear:

```markdown
### 2. Submit Button Behavior
expected: Submitting shows a loading indicator.
result: issue
reported: "On slow network, button doesn't show loading spinner."
severity: major
```

Other valid `result` values include: `pending`, `pass`, `issue`, `skipped`, `blocked`.

If `result` is `skipped`, the optional `reason` field should describe why the test was skipped.

If `result` is `blocked`, it must include a `blocked_by` tag (e.g. `server`, `physical-device`) and optionally a reason why it was blocked.

**Severity inference:**

Severity labels such as `blocker`, `major`, `minor`, and `cosmetic` are **inferred automatically** from the natural language user input to avoid disrupting the user flow:

| Severity | Example User Descriptions                      |
|----------|-----------------------------------------------|
| blocker  | Crash, error, exception, completely unusable  |
| major    | Doesn't work, nothing happens, missing feature |
| minor    | Works but slow, weird behavior, minor glitch  |
| cosmetic | Color, font, spacing, visual appearance issues |

**Sources:** [get-shit-done/templates/UAT.md:27-54](), [get-shit-done/bin/lib/uat.cjs:181-205]()

---

### Summary Section

This section aggregates test results with counters for progress tracking.

Example:

```markdown
## Summary

total: 10
passed: 7
issues: 2
pending: 1
skipped: 0
blocked: 0
```

The summary counts are updated after each test completion or status change, providing an at-a-glance view of test progress.

**Sources:** [get-shit-done/templates/UAT.md:56-63]()

---

### Gaps Section

The `## Gaps` section records detailed structured information about test failures, serving as the input for diagnosis and fix planning. It uses a YAML list format appended only when an issue is reported.

Example:

```yaml
## Gaps

- truth: "Comment appears immediately after submission"
  status: failed
  reason: "User reported: works but doesn't show until I refresh the page"
  severity: major
  test: 2
  root_cause: ""     # Filled by diagnosis (gsd-debugger)
  artifacts: []      # Filled by diagnosis (list of file issues)
  missing: []        # Missing functionality details filled by diagnosis
  debug_session: ""  # Path to debug session file (.planning/debug/...)
```

After the automated diagnosis workflow runs, each gap gets augmented with:

- `root_cause`: succinct root cause description
- `artifacts`: list of implicated files and issues
- `missing`: recommended missing fixes
- `debug_session`: pointer to .planning debug file with detailed investigation logs

This structured format is directly consumed by `/gsd:plan-phase --gaps` to generate fix plans.

**Sources:** [get-shit-done/templates/UAT.md:65-77](), [get-shit-done/templates/UAT.md:126-141](), [get-shit-done/workflows/diagnose-issues.md:155-181]()

---

## Data Flow and Orchestration

The UAT.md file coordinates among several GSD entities linking human verification to automated diagnosis and fix planning.

### UAT & Verification Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Feedback (Natural Language)"]
    end

    subgraph "Code Entity Space"
        Summary["{phase_num}-SUMMARY.md"]
        UAT_File["{phase_num}-UAT.md"]
        VerifyCmd["/gsd:verify-work command"]
        Debugger["gsd-debugger agent"]
        Planner["gsd-planner agent"]
        FixPlan["{phase_num}-PLAN.md (--gaps)"]
        Playwright["Playwright-MCP (UI auto-verification)"]
        Tools["gsd-tools.cjs audit, render"]
    end

    User -->|4. Responds in natural language| VerifyCmd
    VerifyCmd -->|1. Extract tests & deliverables| Summary
    VerifyCmd -->|2. Creates/updates tests and progress| UAT_File
    Playwright -->|3. Auto-verifies UI components visually| UAT_File
    VerifyCmd -->|5. Infers severity & updates test results| UAT_File
    Tools -->|6. Reads UAT to render checkpoints| VerifyCmd
    UAT_File -->|7. Provides failure context per gap| Debugger
    Debugger -->|8. Returns root causes and artifacts| UAT_File
    UAT_File -->|9. Supplies diagnosed gaps| Planner
    Planner -->|10. Generates fix plan| FixPlan

    style UAT_File stroke-width:4px
```

This diagram highlights the continuous loop from human feedback (Natural Language) to code artifacts (PLAN.md) that drive fixes.

**Sources:** [commands/gsd/verify-work.md:14-25](), [get-shit-done/templates/UAT.md:113-143](), [get-shit-done/templates/debug-subagent-prompt.md:63-66](), [get-shit-done/bin/lib/uat.cjs:94-119](), [get-shit-done/workflows/verify-work.md:89-123]()

---

## Tooling and Validation

The `gsd-tools.cjs` utilities handle UAT.md programmatic inspection during audits and progress reporting.

- `cmdAuditUat` scans across all phases for UAT.md and VERIFICATION.md files,
  extracting all pending or failed test items. Results are structured JSON for CLI or other workflows. This enables health monitoring and automated gating [get-shit-done/bin/lib/uat.cjs:15-93]().

- `cmdRenderCheckpoint` isolates the current test checkpoint from UAT.md to display an actionable prompt in the CLI [get-shit-done/bin/lib/uat.cjs:95-120]().

### Audit Process Flow

```mermaid
sequenceDiagram
    participant CLI as gsd-tools.cjs CLI
    participant Lib as lib/uat.cjs
    participant FS as File System

    CLI->>Lib: cmdAuditUat(cwd, raw)
    Lib->>FS: readdirSync('.planning/phases')
    FS-->>Lib: phase directories list
    loop For each phase directory
        Lib->>FS: readFileSync('*-UAT.md')
        Lib->>Lib: parseUatItems(filter failed/pending tests)
    end
    Lib-->>CLI: { results: [...], summary: {...} }
```

---

## Security and Integrity

UAT.md files can contain user-supplied feedback which may be processed by downstream LLM agents; thus, they are subject to security safeguards.

- **Path Traversal Defense:**
  All file path references such as in `artifacts` or when reading the UAT file itself are validated via `requireSafePath` utility to prevent directory traversal exploits. The utility resolves absolute paths, follows symlinks safely, and rejects paths escaping the `.planning` workspace [get-shit-done/bin/lib/security.cjs:33-109](), [get-shit-done/bin/lib/uat.cjs:101]().
  
- **Prompt Injection Scanning:**
  Natural language user input is scanned with defensive regex patterns that detect suspicious phrases attempting to override system instructions or inject LLM instructions, e.g., "ignore previous instructions" or hidden system tags like `<system>`. This is important because UAT.md contents can form part of system prompts and agent instructions [get-shit-done/bin/lib/security.cjs:121-153]().
  
- **Sanitization for Display:**
  When user strings are rendered in CLI outputs or logs, they are sanitized to remove shell metacharacters, invisible unicode characters, and other anomalies to prevent malformed output or command injection [get-shit-done/bin/lib/security.cjs:17-22](), [get-shit-done/bin/lib/uat.cjs:161-162]().

**Sources:** [get-shit-done/bin/lib/security.cjs:1-153](), [get-shit-done/bin/lib/uat.cjs:12-13](), [get-shit-done/bin/lib/uat.cjs:100-101]()

---

## Summary

The `UAT.md` file is a critical persistent data artifact that underpins user acceptance testing in GSD, bridging natural language human feedback to structured defect data that agents consume for automated diagnosis and fix planning.

Its format balances readability for manual review and robustness for agent orchestration. It enables incremental test execution, root cause capture, and comprehensive issue tracking across phases and milestones.

---

# Appendix: Mapping Natural Language to Code Entities

### Mapping UAT Concepts to Code Components

```mermaid
graph TD
    NL_UAT["User Feedback (Natural Language)"]
    NL_UAT -->|start verify-work| CmdVerify["/gsd:verify-work command"]
    CmdVerify -->|reads| FileSummary["{phase_num}-SUMMARY.md"]
    CmdVerify -->|creates/updates| FileUAT["{phase_num}-UAT.md"]
    FileUAT -->|provides context| AgentDebugger["gsd-debugger subagent"]
    AgentDebugger -->|writes root cause| FileUAT
    FileUAT -->|feeds gaps| AgentPlanner["gsd-planner subagent"]
    AgentPlanner -->|creates fix plan| FilePlan["{phase_num}-PLAN.md"]
```

### UAT File Data Flow in Workflow

```mermaid
flowchart LR
    UserInteraction["User Input (pass/fail report)"]
    VerifyWork["/gsd:verify-work Workflow"]
    UATFile["{phase_num}-UAT.md"]
    DebugSubagent["gsd-debugger Agent"]
    PlanPhase["/gsd:plan-phase --gaps"]

    UserInteraction --> VerifyWork
    VerifyWork --> UATFile
    UATFile --> DebugSubagent
    DebugSubagent --> UATFile
    UATFile --> PlanPhase
```

---

**Sources:**  
- [get-shit-done/templates/UAT.md:1-143]()  
- [commands/gsd/verify-work.md:14-25]()  
- [get-shit-done/bin/lib/uat.cjs:1-205]()  
- [get-shit-done/workflows/verify-work.md:89-123]()  
- [get-shit-done/workflows/diagnose-issues.md:31-176]()  
- [get-shit-done/bin/lib/security.cjs:1-153]()

---

# Page: CONTEXT.md Format

# CONTEXT.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)

</details>



**Purpose:** This document specifies the structure, content, and usage of `CONTEXT.md` files, which capture implementation decisions distilled from user discussions to guide downstream planning and research agents. `CONTEXT.md` serves as the authoritative decision record that prevents repetitive user prompts and preserves clarity on locked-in choices.

**Scope:** Covers the file format, section definitions, creation workflow, and consumption patterns essential to the GSD phase lifecycle. For the discussion workflow producing `CONTEXT.md`, see [5.2 Discuss Phase Workflow](). For how planners consume these decisions, see [6.1 gsd-planner]().

---

## File Identity and Location

### Naming Convention

Each `CONTEXT.md` file is named with its zero-padded phase number prefix:

| Example File   | Phase    |
|---------------|----------|
| `01-CONTEXT.md` | Phase 1  |
| `03-CONTEXT.md` | Phase 3  |
| `16-CONTEXT.md` | Phase 16 |

### Storage Location

Stored inside the phase-specific directory under `.planning/phases`:

```
.planning/phases/{phase_number}-{phase_name}/{phase_num}-CONTEXT.md
```

Example paths:
- `.planning/phases/01-foundation/01-CONTEXT.md`
- `.planning/phases/03-post-feed/03-CONTEXT.md`

**Sources:** [get-shit-done/templates/context.md:1-20](), [get-shit-done/workflows/discuss-phase.md:161-165]()

---

## Document Purpose and Flow

### Lifecycle Position and Data Flow

`CONTEXT.md` files act as the immutable contract extracted from phase discussion, feeding subsequent AI agents responsible for research and planning.

```mermaid
graph LR
    DiscussPhase["/gsd:discuss-phase"]
    ContextMD["N-CONTEXT.md"]
    Researcher["gsd-phase-researcher"]
    Planner["gsd-planner"]
    PlanMD["N-0X-PLAN.md"]
    
    DiscussPhase -->|"creates"| ContextMD
    ContextMD -->|"constrains research"| Researcher
    ContextMD -->|"locks decisions"| Planner
    Researcher -->|"produces RESEARCH.md"| Planner
    Planner -->|"creates"| PlanMD
```

**Summary:**  
- `/gsd:discuss-phase` collects user input, refines and locks decisions in `CONTEXT.md`.  
- `gsd-phase-researcher` consumes decisions to focus investigations, avoiding re-asking or exploring excluded options.  
- `gsd-planner` treats decisions in `CONTEXT.md` as strictly locked, generating plans that implement exactly those choices.  

**Sources:** [commands/gsd/discuss-phase.md:17-29](), [get-shit-done/templates/context.md:9-12]()

### Consumer Requirements

| Agent                | Consumes         | Use Case                                                                |
|----------------------|------------------|------------------------------------------------------------------------|
| `gsd-phase-researcher`| `<decisions>`    | Guide focused research on specifically chosen technology and approaches.|
| `gsd-planner`        | `<decisions>`    | **LOCKED**: Tasks MUST follow these decisions exactly without deviation.|
| `gsd-planner`        | `<deferred>`     | **PROHIBITED**: Tasks MUST NOT include deferred (out-of-scope) ideas.  |

Decisions in `CONTEXT.md` are non-negotiable: user commitments are binding directives for downstream AI agents.

**Sources:** [get-shit-done/templates/context.md:5-12](), [get-shit-done/workflows/discuss-phase.md:36-44]()

---

## Document Structure

### File Header

Unlike other `.md` files, `CONTEXT.md` does **not** use YAML frontmatter. Instead, its header includes inline metadata:

```markdown
# Phase [X]: [Name] - Context

**Gathered:** [YYYY-MM-DD]  
**Status:** Ready for planning
```

**Sources:** [get-shit-done/templates/context.md:18-21]()

### Core Sections

The body consists of six mandatory XML-style tagged sections. Each carries distinct semantic meaning:

---

#### 1. `<domain>`

- **Purpose:** Define the immutable phase boundary as established in `ROADMAP.md`.
- **Principle:** Clarify *how* to implement within a fixed scope, never *whether* to add new capabilities beyond that boundary.
- **Content:** Natural language description of domain scope and constraints.

Example snippet:

```markdown
<domain>
## Phase Boundary
Display posts from followed users in a scrollable feed. Users can view posts and see engagement counts.
</domain>
```

**Sources:** [get-shit-done/templates/context.md:23-28](), [get-shit-done/workflows/discuss-phase.md:56-64]()

---

#### 2. `<decisions>`

- **Purpose:** Capture user-locked implementation choices and delineate areas for Claude's discretion.
- **Category Emergence:** Categories arise from discussion context; no predefined checklist.
- **Content Guidelines:**  
  - Concrete, actionable statements e.g., "Card-based layout, not timeline".  
  - Avoid vague aspirations like "Should feel modern".
- **Subsections:**  
  - Implementation decisions  
  - “Claude's Discretion” for design or behavior decisions Claude may autonomously fill in.

Example snippet:

```markdown
<decisions>
## Implementation Decisions

### Layout style
- Card-based layout, not timeline or list
- Cards have subtle shadows, rounded corners

### Loading behavior
- Infinite scroll, not pagination
- Pull-to-refresh on mobile

### Claude's Discretion
- Loading skeleton design
- Error state handling
</decisions>
```

**Sources:** [get-shit-done/templates/context.md:30-46](), [get-shit-done/workflows/discuss-phase.md:76-93]()

---

#### 3. `<canonical_refs>`

- **Purpose:** List all authoritative reference materials establishing requirements for this phase.
- **Requirement:** This section **MUST** exist even if no external specs are available; include explicit statement in that case.
- **Sources Include:**  
  - `Canonical refs:` line from `ROADMAP.md`  
  - ADRs or specs referenced in `REQUIREMENTS.md` or `PROJECT.md`  
  - Documentation discovered during codebase scouting.

Example snippet:

```markdown
<canonical_refs>
## Canonical References
- `docs/features/social-feed.md` — Feed requirements
- `docs/decisions/adr-012-infinite-scroll.md` — Scroll strategy
</canonical_refs>
```

**Sources:** [get-shit-done/templates/context.md:57-73](), [get-shit-done/workflows/discuss-phase.md:294-302]()

---

#### 4. `<code_context>`

- **Purpose:** Capture codebase scouting insights: reusable components, integration points, design patterns.
- **Populated By:** The `scout_codebase` step within the `discuss-phase` workflow—before user question prompt begins.
- **Function:** Provides factual, code-level base knowledge for research and planning agents.

Example snippet:

```markdown
<code_context>
## Existing Code Insights
- Card component (src/components/ui/Card.tsx): reusable for post display
- useInfiniteQuery hook: configured for pagination
</code_context>
```

**Sources:** [get-shit-done/templates/context.md:75-87](), [get-shit-done/workflows/discuss-phase.md:245-285]()

---

#### 5. `<specifics>`

- **Purpose:** Document user-provided specific references, examples, or "I want it like X" style notes.
- **Use:** Helps calibrate the implementation with user expectations beyond abstract decisions.

Example snippet:

```markdown
<specifics>
## User Provided Examples
- "I want the animation to match the iOS Photos app pull-to-refresh effect."
- "Loading screen should have company branding colors."
</specifics>
```

**Sources:** [get-shit-done/templates/context.md:48-55](), [get-shit-done/workflows/discuss-phase.md:585-591]()

---

#### 6. `<deferred>`

- **Purpose:** Capture scope creep and nice-to-have ideas to defer, not lose.
- **Scope Guardrail:** When users propose out-of-scope capabilities, respond with:  
  _"That's its own phase. I'll note it for the backlog."_  
- **Content:** List of deferred ideas for roadmap consideration.

Example snippet:

```markdown
<deferred>
## Deferred Ideas
- Commenting on posts — Phase 5
- Social sharing integration
</deferred>
```

**Sources:** [get-shit-done/templates/context.md:89-96](), [get-shit-done/workflows/discuss-phase.md:65-74]()

---

## Creation Workflow

### Entry Point

The `CONTEXT.md` is generated by running:

```bash
/gsd:discuss-phase <phase_number> [--all] [--auto] [--chain] [--text] [--power]
```

Workflow defined in [commands/gsd/discuss-phase.md:1-15]() orchestrates the entire context gathering session.

- `--all`: Process all gray areas without user selection.  
- `--auto`: Skip questions by choosing defaults and immediately plan.  
- `--text`: Disable TUI selectors; use plain-text inputs for remote/CLI only modes.  
- `--power`: Load advanced mode overlay for power users.

### Workflow Implementation

The discuss-phase workflow uses the GSD SDK to initialize project context for the phase:

```mermaid
graph TB
    Start["/gsd:discuss-phase N"]
    Init["gsd-sdk query init.phase-op N"]
    CheckExists{"CONTEXT.md exists?"}
    
    LoadPrior["Load PROJECT.md, REQUIREMENTS.md,<br/>STATE.md, Prior Contexts"]
    Scout["Scout Codebase:<br/>Identify Reusable Assets"]
    Analyze["Identify Gray Areas:<br/>Phase-specific decisions"]
    
    Discuss["AskUserQuestion:<br/>Deep-dive selected areas"]
    Write["Write N-CONTEXT.md"]
    
    Start --> Init
    Init --> CheckExists
    CheckExists -->|"No"| LoadPrior
    CheckExists -->|"Yes"| OfferUpdate["Update or Skip?"]
    OfferUpdate -->|"Update"| LoadPrior
    LoadPrior --> Scout
    Scout --> Analyze
    Analyze --> Discuss
    Discuss --> Write
```

**Additional Implementation Details:**

- **Answer Validation:** Every AskUserQuestion call validates non-empty answers. If empty, fallback to retry or plain list selection [get-shit-done/workflows/discuss-phase.md:95-102]().  
- **Gray Areas:** Concrete, phase-specific questions derived dynamically (no generic categories).  
- **Express Path:** Users with a PRD or acceptance criteria document can bypass discussion using `/gsd:plan-phase --prd`.

**Sources:** [get-shit-done/workflows/discuss-phase.md:75-144](), [commands/gsd/discuss-phase.md:1-15]()

---

## SDK Integration and Query Dispatch

### Query Dispatch Architecture

The SDK handles `CONTEXT.md` metadata queries via a layered dispatch system, maintaining consistent behavior across CLI and SDK invocations.

```mermaid
graph TD
    CLI["gsd-sdk query phase.list-artifacts"]
    Bridge["SDK Runtime Bridge Module<br/>(sdk/src/query-runtime-bridge.ts)"]
    Policy["Dispatch Policy Module<br/>(runQueryDispatch)"]
    Topology["Command Topology Module<br/>(createCommandTopology)"]
    Native["Native Dispatch Adapter<br/>(dispatchNative)"]
    CJS["Query Subprocess Adapter<br/>(runCjsFallback)"]

    CLI --> Bridge
    Bridge --> Policy
    Policy --> Topology
    Topology --> Native
    Policy -.->|"fallback"| CJS
```

- **Runtime Bridge (`query-runtime-bridge.ts`):** Coordinates dispatch policy wiring, supports strict native mode and event observability [sdk/src/query/QUERY-HANDLERS.md:27-43]().  
- **Dispatch Policy:** Classifies timeouts and errors into structured union types.  
- **Phase Artifact Listing:** Use `phase.list-artifacts <phase> --type context` to discover existing `CONTEXT.md` files programmatically.  

**Sources:** [sdk/src/query/QUERY-HANDLERS.md:1-100](), [docs/adr/0001-dispatch-policy-module.md:1-42](), [sdk/src/query/query-dispatch-contract.ts:1-30]()

---

## Consumption and Progress Tracking

The presence and state of the `CONTEXT.md` file drives routing and status display, ensuring that downstream workflows have the prerequisite decisions before planning.

```mermaid
graph TD
    ProgCmd["/gsd:progress"]
    InitTools["gsd-sdk query init.progress"]
    Report["Generate Status Report"]
    
    InitTools --> Report
    Report --> CheckContext{"Check has_context"}
    CheckContext -->|"True"| UI_Check["Display ✓ CONTEXT"]
    CheckContext -->|"False"| UI_Dash["Display - CONTEXT"]
```

The `progress` workflow routes to the discussion phase if no plans exist and the context is missing:

| Condition        | Meaning                 | Next Action         |
|------------------|-------------------------|---------------------|
| `plans == 0`     | Phase unplanned          | Route to discuss-phase|

**Sources:** [get-shit-done/workflows/progress.md:11-20](), [get-shit-done/workflows/progress.md:196-202]()

---

## Concrete Example: Visual Feature Context.md

Taken from `get-shit-done/templates/context.md`:

```markdown
# Phase 3: Post Feed - Context

**Gathered:** 2025-01-20  
**Status:** Ready for planning

<domain>
## Phase Boundary
Display posts from followed users in a scrollable feed. Users can view posts and see engagement counts.
</domain>

<decisions>
## Implementation Decisions

### Layout style
- Card-based layout, not timeline or list
- Cards have subtle shadows, rounded corners

### Loading behavior
- Infinite scroll, not pagination
- Pull-to-refresh on mobile

### Claude's Discretion
- Loading skeleton design
- Error state handling
</decisions>

<canonical_refs>
## Canonical References
- `docs/features/social-feed.md` — Feed requirements
- `docs/decisions/adr-012-infinite-scroll.md` — Scroll strategy
</canonical_refs>

<code_context>
## Existing Code Insights
- Card component (src/components/ui/Card.tsx): reusable for post display
- useInfiniteQuery hook: configured for pagination
</code_context>

<deferred>
## Deferred Ideas
- Commenting on posts — Phase 5
</deferred>
```

This example shows how natural language domain scope, hard decisions, references, code insights, and deferred ideas are structured clearly for downstream AI agents.

**Sources:** [get-shit-done/templates/context.md:104-177]()

---

# Summary

The `CONTEXT.md` format is critical for structuring and freezing implementation decisions captured during the discussion phase. It ensures a clear contract for the research and planning agents, enforcing rigid boundaries on what is settled and what is deferred. Its modular XML-section design allows granular information capture: domain scope, locked decisions, canonical reference docs, code insights, special user examples, and deferred ideas.

Through SDK-facilitated queries and status routing, `CONTEXT.md` files orchestrate smooth, informed transitions between GSD workflow stages while maintaining detailed, machine-readable traceability of all phase decisions.

---

# References

- [get-shit-done/templates/context.md]()
- [get-shit-done/workflows/discuss-phase.md]()
- [commands/gsd/discuss-phase.md]()
- [sdk/src/query/QUERY-HANDLERS.md]()
- [docs/adr/0001-dispatch-policy-module.md]()
- [get-shit-done/workflows/progress.md]()

---

*End of 7.5 CONTEXT.md Format*

---

# Page: ROADMAP.md Format

# ROADMAP.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3493-extract-milestone-generic-heading.md](.changeset/3493-extract-milestone-generic-heading.md)
- [.changeset/steady-bears-purr.md](.changeset/steady-bears-purr.md)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [sdk/src/query/index.ts](sdk/src/query/index.ts)
- [sdk/src/query/roadmap.test.ts](sdk/src/query/roadmap.test.ts)
- [sdk/src/query/roadmap.ts](sdk/src/query/roadmap.ts)
- [sdk/src/query/state-mutation.test.ts](sdk/src/query/state-mutation.test.ts)
- [sdk/src/query/state-mutation.ts](sdk/src/query/state-mutation.ts)
- [sdk/src/query/verify.ts](sdk/src/query/verify.ts)
- [tests/roadmap-phase-fallback.test.cjs](tests/roadmap-phase-fallback.test.cjs)

</details>



**Purpose:** This document specifies the structure, syntax, and parsing rules for `ROADMAP.md`, the foundational file that defines milestone structure and phase definitions in GSD projects. It documents phase numbering (including decimal phases), milestone sections, and the archival of shipped milestones.

`ROADMAP.md` serves as the single source of truth for:
- Milestone versioning and naming [sdk/src/query/roadmap.ts:103-156]()
- Phase ordering and numbering within each milestone [get-shit-done/bin/lib/core.cjs:257-292]()
- Phase goals, modes, and success criteria [get-shit-done/bin/lib/roadmap.cjs:114-139]()
- Shipped milestone archiving using `<details>` tags and status markers [sdk/src/query/roadmap.ts:59-72]()

---

## File Location and Purpose

`ROADMAP.md` is located at `.planning/ROADMAP.md` [get-shit-done/bin/lib/roadmap.cjs:143](). It is created during project initialization and continuously updated throughout the project lifecycle.

The file serves three primary functions:
1. **Milestone Definition:** Declares the current milestone version (e.g., `v1.0`) and name with support for in-flight markers indicating active development status. [sdk/src/query/roadmap.ts:103-156]()
2. **Phase Registry:** Lists all phases in the current milestone with their numbers, names, goals, and success criteria. This enumerates the development roadmap in sequential or decimal order. [get-shit-done/bin/lib/roadmap.cjs:142-180]()
3. **Archive Boundary:** Wraps shipped milestones in `<details>` collapse blocks or marks them with `✅ SHIPPED` status markers, clearly separating active from historical work and preventing context rot during planning. [sdk/src/query/roadmap.ts:59-72]()

**Sources:** [get-shit-done/bin/lib/roadmap.cjs:142-180](), [sdk/src/query/roadmap.ts:54-156]()

---

## Document Structure Formats

GSD's `ROADMAP.md` format transitions from a flat phase list to a milestone-grouped roadmap as the project evolves.

### Diagram: ROADMAP.md Logical Flow and Parsing Components

```mermaid
graph TD
    subgraph "File Space"
        RM[".planning/ROADMAP.md"]
    end

    subgraph "Parsing Logic (sdk/src/query/roadmap.ts)"
        Strip["stripShippedMilestones()"]
        ExtractM["extractCurrentMilestone()"]
    end

    subgraph "Code Logic (get-shit-done/bin/lib/roadmap.cjs)"
        Analyze["cmdRoadmapAnalyze()"]
        GetPhase["cmdRoadmapGetPhase()"]
        Search["searchPhaseInContent()"]
    end

    RM --> Strip
    Strip --> ExtractM
    ExtractM --> Search
    Search --> Analyze
    Search --> GetPhase
```

This flow shows how the raw markdown content is processed:
- `stripShippedMilestones()` removes shipped milestone blocks to focus workflow on active phases.
- `extractCurrentMilestone()` isolates the current milestone section.
- `searchPhaseInContent()` searches phase definitions inside the milestone.
- Analysis and phase extraction handlers work on the final content slices.

**Sources:** [sdk/src/query/roadmap.ts:59-178](), [get-shit-done/bin/lib/roadmap.cjs:75-140]()

---

## Milestone Sections

### Current Milestone Identification

The current milestone is determined using a prioritized strategy that ensures authoritative and fallback extraction:

1. **STATE.md Frontmatter:**  
   Reads the `milestone` and `milestone_name` keys from `.planning/STATE.md` frontmatter as the primary source. This is authoritative since STATE tracked progression is always up to date. [sdk/src/query/roadmap.ts:78-90]()

2. **In-Flight Markers in ROADMAP.md:**  
   Matches lines with indicators:
   - `🚧` (legacy blocked/in-progress milestone UI)  
   - `🟡` (new active milestone marker used in the GSD ROADMAP template).  
   These mark the active milestone bullet in a list before detailed phases. [sdk/src/query/roadmap.ts:117-128]()

3. **Milestone Headings:**  
   Searches for a markdown heading like `## ... vX.Y: Name` after stripping shipped milestones `<details>` blocks and inline `✅ SHIPPED` headings for accuracy. [sdk/src/query/roadmap.ts:129-134]()

4. **Milestone Bullet List:**  
   When headings are missing, extracts the last bold bullet of the form `**vX.Y Title**` before the `## Phases` section. This caters to milestone lists without full section headings. [sdk/src/query/roadmap.ts:136-142]()

5. **Fallback:**  
   If none of the above produce a valid milestone, the function falls back to the earliest bare version found or defaults to `v1.0` with a generic name.

### Shipped Milestone Archiving

To avoid "context rot" from completed milestones crowding active planning, shipped milestones are archived in a way that excludes them from active queries:

- **Explicit Collapse Blocks:**  
  Shipped milestone sections are wrapped in `<details>...</details>` tags to collapse their content visually and logically. This also means roadmap parsers strip their content out during analysis to prevent stale phase overlap. The regex supports attribute-bearing `<details>` tags for compatibility with GitHub and markdown flavors. [sdk/src/query/roadmap.ts:59-72]()

- **Inline Status Markers:**  
  Phase and milestone headings marked with `✅ SHIPPED` (case-insensitive, anchored to level 2 or 3 headings) are filtered out in queries and viewed as archived. These headings may appear as `## Milestone v1.0 — ✅ SHIPPED` or `### Phase 1 — ✅ SHIPPED`. [sdk/src/query/roadmap.ts:67-71]()

By applying these filters, the system ensures active phase queries are lean and focused only on current and pending work.

**Sources:** [sdk/src/query/roadmap.ts:59-156](), [get-shit-done/bin/lib/roadmap.cjs:151-165]()

---

## Phase Definitions

### Phase Heading Structure

Phases are defined by markdown headings starting at level 2, 3, or sometimes 4 with this canonical pattern:

```
### Phase <number>: <name>
```

where `<number>` is the phase identifier (e.g., `1`, `10`, `2.1`) and `<name>` is a short descriptive phase name. This heading anchors all metadata and detailed description of the phase. [get-shit-done/bin/lib/roadmap.cjs:76-81]()

### Phase Numbering Schemes

Phases use a flexible numbering scheme supporting:

| Scheme     | Format        | Purpose                                      |
|------------|---------------|----------------------------------------------|
| **Integer**| `1`, `2`, `10`| Regular sequential milestone phases          |
| **Decimal**| `2.1`, `4.2`  | Urgent or inserted phases between integers (marked with `(INSERTED)` tag) |

Decimal phases represent emergency insertions or hotfix phases that are injected into existing milestone workflows and ordered properly between their integer neighbors. All phases sort numerically using the compare logic below. [get-shit-done/bin/lib/core.cjs:257-292]()

### Phase Sorting (`comparePhaseNum` logic)

Phase numbers are parsed by splitting tokens into numeric and optional character suffix parts. The comparison:
- compares numeric parts segment-by-segment numerically,
- compares trailing character suffixes lexicographically,
- supports hybrid identifiers like `01A`, `10B` for advanced sorting.

This ensures consistent ordering even with decimal or alphanumeric phase numbering.

### Phase Metadata Fields

Each phase section contains structured metadata using bold markdown lines:

| Field             | Required | Format / Content                                   | Description / Purpose                                                        |
|-------------------|----------|--------------------------------------------------|------------------------------------------------------------------------------|
| **Goal**          | Yes      | `**Goal**: <text>`                               | Clear statement of what the phase delivers.                                 |
| **Mode**          | No       | `**Mode**: mvp`                                  | Optional vertical MVP slice mode flag enabling specialized workflows.       |
| **Requirements**  | No       | `**Requirements**: [REQ-01, REQ-02, ...]`        | List of requirement IDs this phase satisfies.                               |
| **Success Criteria**| Yes     | Bullet or numbered list of observable results     | Conditions to verify phase completion, e.g., `1. Feature X works as expected`.|

These metadata fields are parsed by roadmap query handlers and drive planning, execution, and verification workflows. [get-shit-done/bin/lib/roadmap.cjs:114-139](), [get-shit-done/bin/lib/init.cjs:136-140]()

**Example Phase Section:**

```markdown
### Phase 10: Read-Only Queries
**Goal:** Port all read-only query operations.
**Depends on:** Phase 9
**Requirements:** [REQ-10, REQ-11]
**Success Criteria**:
  1. All read queries return expected data.
  2. Golden file tests pass.
**Plans:** 3 plans

Plans:
- [ ] 10-01: Implement query handlers
- [ ] 10-02: Add unit tests
- [ ] 10-03: Integrate with API
```

**Sources:** [get-shit-done/bin/lib/roadmap.cjs:114-139](), [get-shit-done/bin/lib/init.cjs:136-140]()

---

## System Parsing and Disk Status

The internal `roadmapAnalyze` command correlates textual phase definitions in `ROADMAP.md` with the actual folder structure and files in `.planning/phases/` to determine the health, progress, and status of phases on disk.

Phases have associated disk statuses representing development lifecycle stages:
- `no_directory` (phase folder absent)
- `empty` (folder present but no plans)
- `discussed` (CONTEXT.md generated)
- `researched` (RESEARCH.md exists)
- `planned` (PLAN.md available)
- `complete` (SUMMARY.md completed, phase finished)

This mapping enables GSD to display phase progress accurately and drive transitions between discuss → plan → execute → verify workflows. [get-shit-done/bin/lib/roadmap.cjs:182-195]()

### Diagram: Roadmap Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language (ROADMAP.md)"
        R_Phase["### Phase 10: Read-Only Queries"]
        R_Goal["**Goal**: Port read-only query operations"]
        R_Mode["**Mode**: mvp (optional)"]
        R_Success["**Success Criteria**: 2 items"]
    end

    subgraph "Code Entity (sdk/src/query/roadmap.ts)"
        Search["searchPhaseInContent()"]
        Analyze["cmdRoadmapAnalyze()"]
        DiskStatus["diskStatus (phase file states)"]
    end

    subgraph "Disk Status States"
        S1["no_directory"]
        S2["empty"]
        S3["discussed (CONTEXT.md)"]
        S4["researched (RESEARCH.md)"]
        S5["planned (PLAN.md)"]
        S6["complete (SUMMARY.md)"]
    end

    R_Phase --> Search
    R_Goal --> Search
    R_Mode --> Search
    Search --> Analyze
    Analyze --> DiskStatus
    DiskStatus --> S1
    DiskStatus --> S2
    DiskStatus --> S3
    DiskStatus --> S4
    DiskStatus --> S5
    DiskStatus --> S6
```

This illustrates the flow from markup to analyzed phase representation and disk-state correlation.

**Sources:** [get-shit-done/bin/lib/roadmap.cjs:182-195](), [get-shit-done/bin/lib/roadmap.cjs:39-68](), [get-shit-done/bin/lib/phase.cjs:103-132]()

---

## Milestone Archiving and Summaries

When a milestone completes and ships, GSD archives the milestone to preserve its state and to avoid namespace collisions between phases across milestones.

### Archive Procedure and State Synchronization

1. **Extract Latest Milestone:**  
   The system scans `MILESTONES.md` for headings containing `(Shipped: ...)` timestamps to identify the most recently completed milestone version. This drives official archival and version tracking. [get-shit-done/bin/lib/init.cjs:41-56]()

2. **Update STATE.md Frontmatter:**  
   The `.planning/STATE.md` frontmatter keys (`milestone` and `milestone_name`) are updated to reflect the latest shipped milestone. This authoritative version propagates to phase queries and milestone-aware workflows. [sdk/src/query/roadmap.ts:77-89]()

3. **Phase Verification:**  
   During `init execute-phase` and milestone transition, the system verifies that no phase number exists both in the archive and current roadmap to prevent overlapping phase namespaces. This protects consistency in the project structure. [get-shit-done/bin/lib/init.cjs:108-116]()

### Archival Presentation in ROADMAP.md

- Shipped milestones move to collapsed `<details>` sections in `ROADMAP.md` with `✅ SHIPPED` markers.
- Current and future milestones remain expanded for visibility.
- Phase numbering continues monotonically to ensure no resetting or duplication.

---

**Sources:** [get-shit-done/bin/lib/init.cjs:41-56](), [get-shit-done/bin/lib/init.cjs:108-116](), [sdk/src/query/roadmap.ts:77-89]()

---

# Summary

The `ROADMAP.md` file in the `.planning` directory is a carefully structured, markdown-based manifest of the entire project roadmap. It encodes:

- **Milestones** identified by semantic version-like tags and status emoji.
- **Phases** defined by headings with rich metadata describing their goals, dependencies, and success criteria.
- **Archival** mechanisms through `<details>` and status markers to separate shipped milestones cleanly and preserve history.
- **Parsing and Querying** by the GSD SDK to correlate roadmap phases with actual on-disk artifacts and execution state.

This rigorous format enables GSD workflows to reliably plan, execute, verify, and archive project progress through an AI-assisted, spec-driven development lifecycle.

---

# Additional Diagram: ROADMAP.md Phases and Milestones in Relation to Code Entities

```mermaid
graph LR
    subgraph "ROADMAP.md Milestone Sections"
        M1["## ✅ v1.0 MVP - Shipped"]
        M2["## 🚧 v1.1 In Progress"]
        M3["## 📋 v2.0 Planned"]
    end

    subgraph "Phases inside Milestones (Markdown)"
        P1["### Phase 1: Foundation"]
        P2["### Phase 2: API"]
        P3["### Phase 3: UI"]
        Px["### Phase 999.6: Hotfix (INSERTED)"]
    end

    subgraph "On-Disk Structure"
        PD1[".planning/phases/01-foundation"]
        PD2[".planning/phases/02-api"]
        PD3[".planning/phases/03-ui"]
        PDX[".planning/phases/999.6-hotfix"]
    end

    subgraph "SDK Query Handlers (roadmap.ts)"
        ExtractM["extractCurrentMilestone()"]
        Strip["stripShippedMilestones()"]
        SearchPhase["searchPhaseInContent()"]
        Analyze["roadmapAnalyze()"]
        GetPhase["roadmapGetPhase()"]
    end

    M1 --> Strip
    M2 --> Strip
    M3 --> Strip
    Strip --> ExtractM
    ExtractM --> SearchPhase
    SearchPhase --> Analyze
    SearchPhase --> GetPhase
    P1 --> PD1
    P2 --> PD2
    P3 --> PD3
    Px --> PDX
```

This diagram bridges the conceptual roadmap with the underlying code and disk artifacts, showing how markdown structure maps to on-disk phase folders and how SDK query functions parse and analyze this structure dynamically.

**Sources:** [sdk/src/query/roadmap.ts:59-156](), [get-shit-done/bin/lib/roadmap.cjs:70-180]()

---

# References

- `sdk/src/query/roadmap.ts` (lines 50-160) — core parsing logic and milestone extraction  
- `get-shit-done/bin/lib/roadmap.cjs` (lines 70-180, 140-165) — phase metadata extraction and phase sorting  
- `get-shit-done/bin/lib/core.cjs` (lines 250-292) — phase numbering and comparison algorithm  
- `get-shit-done/bin/lib/init.cjs` (lines 40-60, 100-120) — milestone archiving and state updates  
- `get-shit-done/templates/roadmap.md` — roadmap markdown template and format guidelines  

---

This completes the detailed, technical documentation of `ROADMAP.md` structure and behavior in the GSD codebase.

---

# Page: STATE.md Format

# STATE.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3600-milestone-phase-filter-project-code.md](.changeset/3600-milestone-phase-filter-project-code.md)
- [.changeset/fix-3153-statusline-percent-next-phases.md](.changeset/fix-3153-statusline-percent-next-phases.md)
- [.changeset/sharp-badgers-squeak.md](.changeset/sharp-badgers-squeak.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [docs/STATE-MD-LIFECYCLE.md](docs/STATE-MD-LIFECYCLE.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [hooks/gsd-check-update.js](hooks/gsd-check-update.js)
- [hooks/gsd-statusline.js](hooks/gsd-statusline.js)
- [sdk/src/query/check-decision-coverage.test.ts](sdk/src/query/check-decision-coverage.test.ts)
- [sdk/src/query/check-decision-coverage.ts](sdk/src/query/check-decision-coverage.ts)
- [sdk/src/query/config-gates.ts](sdk/src/query/config-gates.ts)
- [sdk/src/query/state.test.ts](sdk/src/query/state.test.ts)
- [sdk/src/query/state.ts](sdk/src/query/state.ts)
- [sdk/src/query/workstream.test.ts](sdk/src/query/workstream.test.ts)
- [sdk/src/query/workstream.ts](sdk/src/query/workstream.ts)
- [tests/bug-2451-context-monitor-over-report.test.cjs](tests/bug-2451-context-monitor-over-report.test.cjs)
- [tests/bug-3275-fmstr-non-string-scalars.test.cjs](tests/bug-3275-fmstr-non-string-scalars.test.cjs)
- [tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs](tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs)
- [tests/check-update-config-dir.test.cjs](tests/check-update-config-dir.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/enh-2833-phase-lifecycle-statusline.test.cjs](tests/enh-2833-phase-lifecycle-statusline.test.cjs)
- [tests/gsd-statusline.test.cjs](tests/gsd-statusline.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/managed-hooks.test.cjs](tests/managed-hooks.test.cjs)
- [tests/orphaned-hooks.test.cjs](tests/orphaned-hooks.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/semver-compare.test.cjs](tests/semver-compare.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



STATE.md is the project's living state file that tracks current position, progress, decisions, blockers, and session continuity. It serves as the single source of truth for "where are we now?" across sessions. The file uses a hybrid format: a markdown body for human readability with automatic YAML frontmatter generation for machine parsing.

---

## File Location and Lifecycle

STATE.md lives at `.planning/STATE.md` [get-shit-done/bin/lib/state.cjs:27-29]() and is created during project initialization. It evolves continuously throughout the project lifecycle and is never archived—it always represents the current project state.

The file is updated by:
- **execute-plan** (via `state advance-plan`) after each plan completes [get-shit-done/bin/gsd-tools.cjs:128-128]()
- **milestone complete** at milestone boundaries to update archived phase references [get-shit-done/bin/gsd-tools.cjs:59-62]()
- **resume-work** (via `state record-session`) when resuming sessions [get-shit-done/bin/gsd-tools.cjs:139-139]()
- **gsd-tools state** commands for atomic updates [get-shit-done/bin/gsd-tools.cjs:16-23]()

Sources: [get-shit-done/bin/lib/state.cjs:27-29](), [get-shit-done/bin/gsd-tools.cjs:16-139]()

---

## File Structure Overview

STATE.md consists of a YAML frontmatter block (auto-generated) followed by a markdown body with bold fields and structured sections.

### Structure Diagram

```mermaid
graph TB
    STATE["STATE.md"]
    
    subgraph Frontmatter["YAML Frontmatter (auto-generated)"]
        FMVersion["gsd_state_version: 1.0"]
        FMFields["current_phase<br/>current_plan<br/>status<br/>milestone<br/>active_phase<br/>next_action"]
    end
    
    subgraph Body["Markdown Body (human-editable)"]
        ProjectRef["## Project Reference<br/>Core value<br/>Current focus"]
        Position["**Current Phase:** XX<br/>**Current Phase Name:** Name<br/>**Total Phases:** N<br/>**Status:** ..."]
        Progress["**Progress:** [████░░] XX%<br/>**Last Activity:** date"]
        Decisions["## Decisions Made<br/>Table or list"]
        Blockers["## Blockers<br/>List of concerns"]
        Metrics["## Performance Metrics<br/>Table of durations"]
        Session["## Session<br/>Last Date<br/>Stopped At<br/>Resume File"]
    end
    
    STATE --> Frontmatter
    STATE --> Body
    
    Frontmatter -.auto-sync.-> Body
    Body -.parsed by.-> FrontmatterSync["buildStateFrontmatter()"]
    FrontmatterSync --> Frontmatter
```

Sources: [get-shit-done/bin/lib/state.cjs:558-707](), [tests/state.test.cjs:34-63](), [get-shit-done/bin/lib/state-document.cjs:17-19]()

---

## Core Fields

STATE.md uses bold markdown fields (`**Field:** value`) that are both human-readable and machine-parsable. All fields are optional but recommended for full functionality.

### Position and Progress Fields

| Field | Format | Purpose | Updated By |
|-------|--------|---------|------------|
| `**Current Phase:**` | `03` | Phase number (zero-padded) | `cmdStateAdvancePlan` |
| `**Current Phase Name:**` | `API Layer` | Human-readable phase name | `cmdStateUpdate` |
| `**Total Phases:**` | `6` | Total phases in milestone | `buildStateFrontmatter` |
| `**Current Plan:**` | `03-02` | Current plan number | `cmdStateAdvancePlan` |
| `**Total Plans in Phase:**` | `3` | Plans in current phase | `buildStateFrontmatter` |
| `**Status:**` | Text | Current status (see Status Values) | Multiple commands |
| `**Progress:**` | `[████░░] 45%` | Visual progress bar | `cmdStateUpdateProgress` |
| `**Last Activity:**` | `2024-01-15` | ISO date | `cmdStateRecordSession` |
| `**Paused At:**` | Text | Mid-task pause point | `cmdStateRecordSession` |

### Field Extraction Implementation

The `stateExtractField` function uses regular expressions to find field values in the markdown content, supporting both bolded (`**Field:**`) and plain text (`Field:`) formats [get-shit-done/bin/lib/state.cjs:97-126](). In the case of a collision where a field name appears in both frontmatter and body, the `state-snapshot` logic ensures frontmatter values take precedence for machine consumption [tests/state.test.cjs:196-210]().

```mermaid
graph LR
    Content["STATE.md content"]
    Extract["stateExtractField(content, fieldName)"]
    
    Extract --> BoldPattern["Try **Field:** pattern<br/>RegExp: \\*\\*{field}:\\*\\*\\s*(.+)"]
    BoldPattern -->|Match| Return1["Return captured value"]
    BoldPattern -->|No match| PlainPattern["Try Field: pattern<br/>RegExp: ^{field}:\\s*(.+)"]
    PlainPattern -->|Match| Return2["Return captured value"]
    PlainPattern -->|No match| ReturnNull["Return null"]
    
    Content --> Extract
```

Sources: [get-shit-done/bin/lib/state.cjs:97-126](), [tests/state.test.cjs:196-210](), [get-shit-done/bin/lib/state-document.cjs:17-19]()

### Status Values

The `**Status:**` field uses freeform text but is normalized during frontmatter generation in `buildStateFrontmatter` via `normalizeStateStatus` [get-shit-done/bin/lib/state-document.cjs:15-15]().

| Status Text | Normalized | When Set |
|-------------|------------|----------|
| `Ready to plan` | `planning` | After `/gsd:discuss-phase` |
| `Ready to execute` | `executing` | After `/gsd:plan-phase` |
| `In progress` | `executing` | During `/gsd:execute-phase` |
| `Phase complete — ready for verification` | `verifying` | After last plan in phase |
| `Paused at Plan X` | `paused` | Session interrupted |
| `Milestone complete` | `completed` | After `/gsd:complete-milestone` |

Sources: [get-shit-done/bin/lib/state-document.cjs:15-15](), [tests/state.test.cjs:139-154]()

---

## Structured Sections

STATE.md includes several markdown sections for accumulated context.

### Decisions Table

Tracks decisions made during execution. Added via `cmdStateAddDecision` [get-shit-done/bin/lib/state.cjs:316-352](). It preserves special characters to prevent corruption during regex replacement [tests/state.test.cjs:205-223]().

```markdown
## Decisions Made

| Phase | Decision | Rationale |
|-------|----------|-----------|
| 01 | Use Prisma | Better DX than raw SQL |
```

### Blockers List

Managed via `cmdStateAddBlocker` and `cmdStateResolveBlocker` [get-shit-done/bin/lib/state.cjs:354-417]().

```markdown
## Blockers

- Waiting for API credentials
- Need design review for dashboard
```

### Performance Metrics Table

Updated via `cmdStateRecordMetric` after each plan execution to track velocity [get-shit-done/bin/lib/state.cjs:239-271]().

```markdown
## Performance Metrics

| Execution | Duration | Tasks | Files |
|-----------|----------|-------|-------|
| Phase 03 P1 | 45 min | 8 tasks | 12 files |
```

### Session Continuity

Enables seamless resumption across sessions. Updated via `cmdStateRecordSession` [get-shit-done/bin/lib/state.cjs:419-452](). This section is critical for `/gsd:resume-work`.

```markdown
## Session

**Last Date:** 2024-01-15
**Stopped At:** Phase 3, Plan 2, Task 1
**Resume File:** .planning/phases/03-api/03-02-PLAN.md
```

Sources: [get-shit-done/bin/lib/state.cjs:239-452](), [tests/state.test.cjs:65-137]()

---

## Frontmatter Synchronization

STATE.md automatically generates YAML frontmatter from the markdown body whenever the file is written via `writeStateMd()` [get-shit-done/bin/lib/state.cjs:695-707]().

### Sync Mechanism Diagram

```mermaid
graph TB
    subgraph Write["Write Operation"]
        WriteCmd["cmdStateUpdate<br/>cmdStatePatch<br/>cmdStateAddDecision"]
        WriteCmd --> ReadBody["Read markdown body"]
        ReadBody --> BuildFM["buildStateFrontmatter(bodyContent)"]
        BuildFM --> Extract["Extract fields:<br/>stateExtractField()"]
        Extract --> CountDisk["Count plans/summaries<br/>from .planning/phases/"]
        CountDisk --> Normalize["Normalize status"]
        Normalize --> FrontmatterObj["Frontmatter object"]
        FrontmatterObj --> Reconstruct["reconstructFrontmatter()"]
        Reconstruct --> WriteFile["Write file with --- headers"]
    end
    
    subgraph Read["Read Operation"]
        ReadCmd["cmdStateJson"]
        ReadCmd --> ReadFM["extractFrontmatter()"]
        ReadFM --> ReturnJSON["Return frontmatter as JSON"]
    end
```

Sources: [get-shit-done/bin/lib/state.cjs:558-707](), [get-shit-done/bin/lib/frontmatter.cjs:11-88]()

### Frontmatter Fields

The generated frontmatter contains a snapshot of the project state used by statuslines and orchestration hooks [get-shit-done/bin/lib/state.cjs:558-693]():

| Field | Type | Source |
|-------|------|--------|
| `gsd_state_version` | String | Hardcoded "1.0" |
| `current_phase` | String | Body field `**Current Phase:**` |
| `status` | String | Body field `**Status:**` (normalized) |
| `progress` | Object | Calculated from disk files (completed/total/percent) |
| `last_updated` | ISO String | Generation timestamp |

Sources: [get-shit-done/bin/lib/state.cjs:558-693]()

---

## State Operations via gsd-tools

All STATE.md operations use atomic commands from `lib/state.cjs` to ensure consistency. The `readModifyWriteStateMd` function is used for concurrent-safe updates, employing a process-level lock mechanism [get-shit-done/bin/lib/state.cjs:159-171]().

### Command Reference Diagram

```mermaid
graph TB
    subgraph ReadOps["Read Operations"]
        StateLoad["cmdStateLoad"]
        StateGet["cmdStateGet"]
        StateJson["cmdStateJson"]
        StateSnapshot["cmdStateSnapshot"]
    end
    
    subgraph WriteOps["Write Operations"]
        StateUpdate["cmdStateUpdate"]
        StatePatch["cmdStatePatch"]
        AdvancePlan["cmdStateAdvancePlan"]
        RecordMetric["cmdStateRecordMetric"]
        UpdateProgress["cmdStateUpdateProgress"]
        AddDecision["cmdStateAddDecision"]
        AddBlocker["cmdStateAddBlocker"]
        RecordSession["cmdStateRecordSession"]
    end
    
    StateLoad --> Result["Config + Raw State"]
    StateSnapshot --> Structured["Parsed Sections + Fields"]
    WriteOps --> Sync["writeStateMd() syncs frontmatter"]
```

Sources: [get-shit-done/bin/lib/state.cjs:27-452](), [get-shit-done/bin/lib/state.cjs:454-771]()

---

## State Progression Engine

The progression engine advances the project position based on disk state and current fields.

### Progression Logic

The `cmdStateAdvancePlan` function [get-shit-done/bin/lib/state.cjs:210-237]() follows this logic:
1. Determines current phase and plan from STATE.md fields using `stateExtractField`.
2. Scans `.planning/phases/` to find the next available PLAN.md.
3. If a next plan exists:
   - Updates `**Current Plan:**` to the next number.
   - Sets `**Status:**` to "Ready to execute".
4. If no more plans exist in the current phase:
   - Sets `**Status:**` to "Phase complete — ready for verification".

### Progress Calculation

Progress is calculated by `cmdStateUpdateProgress` [get-shit-done/bin/lib/state.cjs:273-314]() by comparing the count of `*-SUMMARY.md` files (completed) against `*-PLAN.md` files (total) across all phase directories, including archived ones.

Sources: [get-shit-done/bin/lib/state.cjs:210-314]()

---

## Shell-Safe Text Handling

STATE.md supports file-based input for fields containing shell-sensitive characters via the `readTextArgOrFile` helper [get-shit-done/bin/lib/state.cjs:128-143](). This function includes a path traversal guard via `validatePath` [get-shit-done/bin/lib/state.cjs:132-136]().

```javascript
// Example usage in cmdStateAddDecision
const summary = readTextArgOrFile(cwd, options.summary, options.summary_file, 'summary');
const rationale = readTextArgOrFile(cwd, options.rationale, options.rationale_file, 'rationale');
```

This prevents corruption when decisions or blockers contain characters like `$`, backticks, or quotes that shells might interpret during command-line execution.

Sources: [get-shit-done/bin/lib/state.cjs:128-143](), [get-shit-done/bin/lib/state.cjs:324-325]()

---

## Related Files and Functions

### Core Implementation

| File | Key Functions | Purpose |
|------|---------------|---------|
| `bin/lib/state.cjs` | `writeStateMd` [get-shit-done/bin/lib/state.cjs:695-707]() | Main entry point for writing state with frontmatter sync |
| `bin/lib/state.cjs` | `buildStateFrontmatter` [get-shit-done/bin/lib/state.cjs:558-693]() | Logic for generating YAML from markdown body |
| `bin/lib/state.cjs` | `cmdStateGet` [get-shit-done/bin/lib/state.cjs:83-126]() | Regex-based field extraction from markdown |
| `bin/lib/frontmatter.cjs` | `extractFrontmatter` [get-shit-done/bin/lib/frontmatter.cjs:11-88]() | Low-level YAML block parsing |
| `bin/lib/frontmatter.cjs` | `reconstructFrontmatter` [get-shit-done/bin/lib/frontmatter.cjs:90-152]() | Object to YAML serialization |

Sources: [get-shit-done/bin/lib/state.cjs](), [get-shit-done/bin/lib/frontmatter.cjs]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3571-configuration-manifest-install-layout.md](.changeset/3571-configuration-manifest-install-layout.md)
- [get-shit-done/bin/lib/config-schema.cjs](get-shit-done/bin/lib/config-schema.cjs)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/bin/lib/configuration.generated.cjs](get-shit-done/bin/lib/configuration.generated.cjs)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [scripts/gen-inventory-manifest.cjs](scripts/gen-inventory-manifest.cjs)
- [sdk/scripts/gen-configuration.mjs](sdk/scripts/gen-configuration.mjs)
- [sdk/src/configuration/index.test.ts](sdk/src/configuration/index.test.ts)
- [sdk/src/configuration/index.ts](sdk/src/configuration/index.ts)
- [sdk/src/query/config-schema.ts](sdk/src/query/config-schema.ts)
- [tests/bug-2492-context-coverage-gate.test.cjs](tests/bug-2492-context-coverage-gate.test.cjs)
- [tests/bug-2530-valid-config-keys.test.cjs](tests/bug-2530-valid-config-keys.test.cjs)
- [tests/config-schema-docs-parity.test.cjs](tests/config-schema-docs-parity.test.cjs)
- [tests/config-schema-sdk-parity.test.cjs](tests/config-schema-sdk-parity.test.cjs)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)
- [tests/gsd-sdk-query-registry-integration.test.cjs](tests/gsd-sdk-query-registry-integration.test.cjs)
- [tests/inventory-manifest-sync.test.cjs](tests/inventory-manifest-sync.test.cjs)
- [tests/inventory-source-parity.test.cjs](tests/inventory-source-parity.test.cjs)

</details>



This page documents the structure and usage of configuration files within the GSD (Get Shit Done) system. It covers the main project-level configuration (`config.json`), runtime-specific configuration files (`settings.json`, `opencode.jsonc`, `config.toml`), and the mechanism for hook registration in various AI runtimes. Implementation details, data flow, key classes and functions, and diagrams bridging natural language concepts to code entities are included.

---

## Overview

GSD uses configuration files across multiple scopes and formats. The primary configuration for a project is `.planning/config.json`. This file controls workflow agent toggles, model profiles, branching strategies, and other settings that drive GSD's behavior.

User-level default settings are stored separately in `~/.gsd/defaults.json` and merged on new project creation.

Additionally, integration with different AI runtimes (Claude, Codex, OpenCode, GitHub Copilot, etc.) requires runtime-specific config files where GSD registers hooks and ensures compatibility.

The configuration system gracefully supports legacy key normalization, runtime-aware model selection profiles, and per-agent overrides.

---

## Configuration Files Overview

| File                | Scope              | Location                      | Purpose                                                                                      |
|---------------------|--------------------|-------------------------------|----------------------------------------------------------------------------------------------|
| `config.json`        | Project            | `.planning/config.json`        | Main per-project configuration, controlling workflow toggles, model profiles, git strategies. |
| `defaults.json`      | User               | `~/.gsd/defaults.json`         | User-level defaults applied on project creation.                                            |
| `settings.json`      | Runtime (Claude)   | `~/.claude/settings.json`      | Runtime hook registration and attribution settings for Claude.                              |
| `opencode.jsonc`     | Runtime (OpenCode) | `~/.opencode/opencode.jsonc`  | OpenCode-specific runtime configuration and permissions.                                    |
| `config.toml`        | Runtime (Codex)    | `~/.codex/config.toml`         | Codex multi-agent configuration including GSD agents and sandbox permissions.               |
| `copilot-instructions.md` | Runtime (GitHub Copilot) | `~/.copilot/copilot-instructions.md` | Global instructions for Copilot with GSD integration.                                       |

**Sources:** [bin/install.js:19-186](), [get-shit-done/bin/lib/config.cjs:5-184](), [tests/config.test.cjs:30-170]()

---

## config.json Structure and Loading

### Location and Creation

The canonical project configuration file is located at `.planning/config.json` within the project directory (or inside a workstream subfolder such as `.planning/workstreams/<name>/config.json`).

Creation and initialization of this file happens primarily when running `/gsd:new-project` via the `buildNewProjectConfig(userChoices)` function, which builds a completely merged configuration from hardcoded defaults, user-level global defaults, and explicit user choices during project setup. The `gsd-tools config-ensure-section` command also creates this file if missing.

### Merging Logic and Defaults

`buildNewProjectConfig(userChoices)` merges three layers (in increasing priority):

1. Hardcoded defaults (e.g., from `CONFIG_DEFAULTS`),
2. User-level defaults from `~/.gsd/defaults.json`,
3. User explicit choices made interactively.

This merge ensures new projects reflect global and user preferences.

```mermaid
graph TD
    HD["Hardcoded Defaults\n(config.cjs:86-136)"]
    UD["User Defaults\n(~/.gsd/defaults.json)"]
    PC["Project Config\n(.planning/config.json)"]
    
    HD -->|override by| UD
    UD -->|override by| PC
    
    NP["/gsd:new-project\n(workflow)"]
    ST["/gsd:settings\n(workflow)"]
    SD["Save as Global Defaults?\n(user choice)"]
    
    NP -->|calls buildNewProjectConfig| PC
    ST -->|calls config-set| PC
    ST -.->|writes to ~/.gsd/defaults.json| SD
    SD --> UD
```

**Sources:** [get-shit-done/bin/lib/config.cjs:110-164](), [get-shit-done/workflows/settings.md:9-60]()

---

### Config Keys and Schema Validation

- Allowed configuration keys are defined centrally and validated via the `VALID_CONFIG_KEYS` set, sourced from a generated manifest [`config-schema.manifest.json`].
- Legacy flat keys (e.g., `branching_strategy` at top level) are normalized to their canonical nested forms (e.g., `git.branching_strategy`).
- Dynamic key patterns allow flexible, namespaced config keys.
- Validation occurs primarily in `isValidConfigKey(keyPath)` function. Invalid keys can trigger suggestions for correct property names.

**Sources:** [get-shit-done/bin/lib/config-schema.cjs:16-31](), [sdk/src/query/config-schema.ts:10-36](), [get-shit-done/bin/lib/configuration.generated.cjs:112-157]()

---

### Excerpt from Default config.json Template

```json
{
  "mode": "interactive",
  "granularity": "standard",
  "workflow": {
    "research": true,
    "plan_check": true,
    "verifier": true,
    "auto_advance": false,
    "nyquist_validation": true,
    "security_enforcement": true,
    "security_asvs_level": 1,
    "security_block_on": "high",
    "discuss_mode": "discuss",
    "research_before_questions": false,
    "code_review_command": null,
    "plan_bounce": false,
    "plan_bounce_passes": 2,
    "cross_ai_execution": false,
    "cross_ai_command": "",
    "cross_ai_timeout": 300
  },
  "ship": {
    "pr_body_sections": []
  },
  "planning": {
    "commit_docs": true,
    "search_gitignored": false,
    "sub_repos": []
  },
  "git": {
    "create_tag": true
  },
  "parallelization": {
    "enabled": true,
    "plan_level": true,
    "task_level": false,
    "skip_checkpoints": true,
    "max_concurrent_agents": 3,
    "min_plans_for_parallel": 2
  },
  "gates": {
    "confirm_project": true,
    "confirm_phases": true,
    "confirm_roadmap": true,
    "confirm_breakdown": true,
    "confirm_plan": true,
    "execute_next_plan": true,
    "issues_review": true,
    "confirm_transition": true
  },
  "safety": {
    "always_confirm_destructive": true,
    "always_confirm_external_services": true
  },
  "hooks": {
    "context_warnings": true
  },
  "project_code": null,
  "agent_skills": {},
  "claude_md_path": "./CLAUDE.md"
}
```

**Sources:** [get-shit-done/templates/config.json:1-62]()

---

## Workflow Toggle Fields in config.json

The `workflow` nested object controls core GSD pipeline functionality via boolean toggles and minor configuration:

| Key                     | Default    | Description                                                                |
|-------------------------|------------|----------------------------------------------------------------------------|
| `research`              | `true`     | Enables spawning the `gsd-phase-researcher` agent before planning phases. |
| `plan_check`            | `true`     | Enables `gsd-plan-checker` agent to verify plans during plan-phase.       |
| `verifier`              | `true`     | Enables `gsd-verifier` agent to verify deliverables after execution.      |
| `nyquist_validation`    | `true`     | Architecture validation research during plan-phase.                        |
| `auto_advance`          | `false`    | Automatically progress phases after completion without manual commands.   |
| `security_enforcement`  | `true`     | Enforce security controls from threat models in planning.                  |
| `code_review`           | `true`     | Enable automated code review commands.                                    |
| `ui_phase`              | `true`     | Include UI phase design contract generation (`UI-SPEC.md`).                |
| `use_worktrees`         | `true`     | Use Git worktrees for parallel plan execution isolation.                   |

Many other workflow toggles exist, controlling gates, confirmations, and safety checks.

**Sources:** [get-shit-done/workflows/settings.md:15-57](), [get-shit-done/bin/lib/config.cjs:86-136]()

---

## Git and Branching Configuration

The `git` section controls version-control integration, including:

- `branching_strategy`: Options like `"none"`, `"phase"`, `"milestone"` controlling branch naming and workflow.
- Branch name templates such as `phase_branch_template` and `milestone_branch_template`.
- `create_tag`: Whether to create git tags on milestone completion (default true).

These keys are normalized and validated consistently.

---

## Model Profiles and Agent Model Mapping

Model profiles define which LLM model tier different agents use. Profiles include `"quality"`, `"balanced"` (default), `"budget"`, and `"inherit"` (using the session's default).

The mapping from profiles to agent-to-model selections occurs via `getAgentToModelMapForProfile(profileName)`.

```mermaid
graph LR
    MP["Model Profiles"]
    MP --> Quality["Quality"]
    MP --> Balanced["Balanced"]
    MP --> Budget["Budget"]
    MP --> Inherit["Inherit"]
    
    Balanced --> Agents["Agent model map"]
    Agents --> Planner["gsd-planner: Sonnet"]
    Agents --> Researcher["gsd-phase-researcher: Sonnet"]
    Agents --> Verifier["gsd-verifier: Sonnet"]
```

**Sources:** [get-shit-done/bin/lib/install.js:64-74](), [get-shit-done/workflows/settings.md:110-118]()

---

## Runtime-Specific Configurations and Hook Registration

### Claude Runtime

- User-level configuration in `~/.claude/settings.json`.
- Holds hook registrations and attribution settings (e.g., `gsd` as a hook).
- Managed and updated by the GSD installer to ensure runtime hooks for agents are present.

### OpenCode Runtime

- Uses `~/.opencode/opencode.jsonc` for configuration.
- Contains specific permissions and runtime setup.
- GSD inserts necessary markers and hooks during installation.

### Codex Runtime (`config.toml`)

- Location: `~/.codex/config.toml`.
- GSD appends `GSD_CODEX_MARKER` for hook registration.
- Agents registered under `[agents.gsd-executor]`, `[agents.gsd-plan-checker]`, etc.
- Controls sandbox permissions per agent for read/write access.
- Written and verified during installation via `bin/install.js`.

```mermaid
graph TD
    A[~/.codex/config.toml]
    A --> B[GSD_CODEX_MARKER (install.js)]
    B --> C[Agent definitions: gsd-executor, gsd-plan-checker]
    C --> D[Sandbox permissions]
    D --> E[workspace-write (gsd-executor)]
    D --> F[read-only (gsd-plan-checker)]
```

**Sources:** [bin/install.js:19-38]()

### GitHub Copilot Integration

- Global instructions file: `~/.copilot/copilot-instructions.md`.
- GSD inserts hooks marked by `GSD_COPILOT_INSTRUCTIONS_MARKER`.
- Translates Claude model tool names to Copilot equivalents via mapping like `Read -> read`, `Write -> edit`.
- Establishes GSD compatibility and skill hooks in Copilot environment.

**Sources:** [bin/install.js:23-55]()

---

## Key Functions and Classes for Configuration

### `buildNewProjectConfig(userChoices)` [bin/lib/config.cjs:110-164]

- Constructs fully merged project config based on:
   - Hardcoded defaults,
   - User-level defaults (`~/.gsd/defaults.json`),
   - Explicit user selections during initialization.
- Detects API keys for Brave, Firecrawl, Exa search engines from environment or local files, enabling related features.
- Returns fully materialized config object but does NOT write to disk.

### `loadConfig(cwd: string, options?)` [bin/lib/configuration.generated.cjs:165-195]

- Reads `.planning/config.json` or workstream specific variant.
- Parses JSON, applies legacy key normalization (`normalizeLegacyKeys`),
- Deep merges with defaults,
- Returns merged config object for runtime consumption.

### `isValidConfigKey(keyPath)` [bin/lib/config-schema.cjs:16-31]

- Validates config keys against exact keys, dynamic patterns, and runtime state keys.
- Used for command validation and config set/get operations.

---

## Configuration Commands and Runtime Flow

- `gsd-tools config-ensure-section` creates fresh `config.json` with defaults and environment probes.
- `gsd-tools config-set <key> <value>` updates keys with type coercion and validation.
- `/gsd:settings` workflow interactively allows user to change config settings and save global defaults.
- Runtime commands read config values dynamically to enable/disable agents and pipeline steps.
- Config values like `workflow.research` dictate agent spawning; `git.branching_strategy` influences branch naming logic.

---

## Diagrams Bridging Natural Language and Code Entities

### Diagram 1: Conceptual Config Elements to Code Representations

```mermaid
graph LR
    UserInput["User choices during /gsd:new-project"]
    GlobalDefaults["~/.gsd/defaults.json"]
    HardcodedDefaults["CONFIG_DEFAULTS (config.cjs)"]
    ConfigFile[".planning/config.json on disk"]
    LoadConfig["loadConfig() function (config.cjs)"]
    AgentToggle["workflow.research, workflow.verifier ... toggles"]
    Branching["git.branching_strategy"]
    
    UserInput --> ConfigFile
    GlobalDefaults --> ConfigFile
    HardcodedDefaults --> ConfigFile
    ConfigFile --> LoadConfig
    LoadConfig --> AgentToggle
    LoadConfig --> Branching
```

**Sources:** [get-shit-done/bin/lib/config.cjs:110-164](), [get-shit-done/bin/lib/configuration.generated.cjs:165-195]()

---

### Diagram 2: Runtime Hook Registration Across Different AI Runtimes

```mermaid
graph LR
    Installer["GSD Installer (bin/install.js)"]
    ClaudeSettings["~/.claude/settings.json"]
    CodexToml["~/.codex/config.toml"]
    OpencodeJsonc["~/.opencode/opencode.jsonc"]
    CopilotInstructions["~/.copilot/copilot-instructions.md"]

    Installer --> ClaudeSettings
    Installer --> CodexToml
    Installer --> OpencodeJsonc
    Installer --> CopilotInstructions

    ClaudeSettings -->|register hooks| ClaudeAgentRuntime["Claude Runtime"]
    CodexToml -->|register agents| CodexAgentRuntime["Codex Runtime"]
    OpencodeJsonc -->|permissions| OpenCodeAgentRuntime["OpenCode Runtime"]
    CopilotInstructions -->|instructions| CopilotAgentRuntime["GitHub Copilot"]
```

**Sources:** [bin/install.js:19-55]()

---

## Summary

- `.planning/config.json` is the main hub for per-project configuration, managing toggles, model profiles, branching, parallelism, and other key workflow behaviors.
- It merges hardcoded defaults, per-user defaults (`~/.gsd/defaults.json`), and explicit user choices via `buildNewProjectConfig()`.
- The schema of allowed config keys is validated centrally; legacy keys are normalized.
- Specialized runtime config files are maintained by the installer for integration with Claude, Codex, OpenCode, and GitHub Copilot.
- Configuration commands (`config-ensure-section`, `config-set`, `config-get`) and interactive workflows allow manipulation of these configs.
- Workflow toggles in config directly drive spawning of agents like `gsd-phase-researcher`, `gsd-verifier`, or enabling plan checking.
- The system is designed for extensibility via dynamic key patterns and agent-specific overrides.

This tightly integrated configuration ecosystem enables GSD's AI-driven spec-first development approach to adapt flexibly to runtime environment and user preferences.

---

# References and Sources

- `get-shit-done/bin/lib/config.cjs:2-184`
- `get-shit-done/bin/lib/config-schema.cjs:1-31`
- `get-shit-done/bin/lib/configuration.generated.cjs:5-195`
- `sdk/src/configuration/index.ts:1-154`
- `get-shit-done/templates/config.json:1-62`
- `get-shit-done/workflows/settings.md:1-75`
- `bin/install.js:19-55`
- `tests/config.test.cjs:30-170`
- `sdk/src/query/config-schema.ts:1-36`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



## Purpose and Scope

This section provides in-depth coverage of advanced features and architectural patterns in GSD (Get Shit Done) for power users and contributors who require fine-grained knowledge of internal mechanisms. These advanced topics optimize project execution, control agent behavior, and improve integration with existing workflows beyond the standard user guides and command references.

Key advanced areas include:

- Parallel Execution and Waves  
- Checkpoints and User Interaction  
- Deviation Rules  
- Quick Mode  
- Git Integration and Branching  
- Brownfield Projects  
- Auto-Advance and Workflow Chaining  
- Test-Driven Development (TDD)  
- Model Profiles and Cost Optimization  
- Local Patch Preservation  
- Spike and Sketch Workflows  
- Namespace Meta-Skills  
- Skill Surface Budgeting

For foundational understanding, refer to [Development Lifecycle](#3.2), and for agent behaviors see [Agent Reference](#6).

---

## Overview of Advanced Features

GSD offers a rich set of features to address complex workflows, optimize AI runtimes, and handle real-world project scenarios. These features are often toggled via configuration or invoked through dedicated commands:

| Feature                  | Command / Config                          | Purpose / Use Case                                                  |
|--------------------------|-----------------------------------------|-------------------------------------------------------------------|
| **Parallel Execution / Waves**  | `parallelization.enabled: true`             | Runs independent plans concurrently using a wave assignment algorithm to maximize throughput [docs/CONFIGURATION.md:85-91]() |
| **Checkpoint System**         | Checkpoint tasks (e.g. `type="checkpoint:*"`)  | Pauses execution for human verification, decisions, or manual actions [docs/USER-GUIDE.md:160-165]() |
| **Deviation Rules**            | Built-in automatic handling                 | Allows controlled divergence during execution for bugs, critical issues, blocking problems, or architectural concerns [docs/USER-GUIDE.md:150-165]() |
| **Quick Mode**                | `/gsd:quick`                              | Runs single or small numbers of tasks without the full phase lifecycle overhead [docs/FEATURES.md:20]() |
| **Git Integration and Branching** | Config settings for atomic commits and branch templates | Maintains clean git history with atomic commits and flexible branching (none/phase/milestone) [docs/CONFIGURATION.md:93-99]() |
| **Brownfield Projects**        | `/gsd:map-codebase`                        | Enables integration with existing codebases by codebase scanning and mapping [docs/COMMANDS.md:150]() |
| **Auto-Advance and Workflow Chaining** | `--auto` flag, workflow._auto_chain_active          | Controls automatic progression through phase steps or chaining of related workflows without interruptions [docs/FEATURES.md:24]() |
| **Test-Driven Development (TDD)** | `workflow.tdd_mode: true`                     | Enforces RED-GREEN-REFACTOR discipline and specialized task plans to optimize test coverage and code correctness [docs/CONFIGURATION.md:43-44]() |
| **Model Profiles and Cost Optimization** | `model_profile` setting, `model_overrides`           | Maps abstract model tiers (opus/sonnet/haiku) to runtime-specific models for cost/performance balance; supports dynamic escalation [docs/CONFIGURATION.md:110-146]() |
| **Local Patch Preservation**   | `/gsd:reapply-patches`                     | Preserves local source modifications when updating or changing workflows [docs/COMMANDS.md:168]() |
| **Spike and Sketch Workflows**  | `/gsd:spike` and `/gsd:sketch`              | Rapid feasibility validation and UI design prototyping with risk-ordered breakdowns and variant generation [docs/COMMANDS.md:213-241]() |
| **Namespace Meta-Skills**       | `/gsd-ns-*` commands                       | Utilizes two-stage hierarchical routing to reduce runtime prompt overhead dramatically while preserving skill discoverability [docs/COMMANDS.md:17-32]() |
| **Skill Surface Budgeting**     | `/gsd:surface`                            | Dynamically toggles clusters of skills without reinstall, using install profiles and skill-state files to optimize load and prompt cost |

Sources: [docs/CONFIGURATION.md:11-110](), [docs/FEATURES.md:10-50, 120-130](), [docs/COMMANDS.md:17-241](), [docs/USER-GUIDE.md:150-180]()

---

## Advanced Execution Architecture

### Wave-Based Parallel Execution

To improve efficiency, GSD divides plan tasks into *waves* based on dependency graphs generated by the `gsd-planner` agent. Tasks without mutual dependencies are grouped into the same wave to execute in parallel, while sequential waves depend on completion of prior waves.

This strategy balances maximizing parallelism while respecting task ordering and file ownership. Execution agents (`gsd-executor`) are spawned per task, each with fresh isolated context windows, avoiding context rot.

**Wave Execution System Diagram**

```mermaid
graph TB
    subgraph "Planning_Space"
        "gsd-planner" --> "Dependency_Analysis"
        "Dependency_Analysis" --> "Wave_Assignment"
    end

    subgraph "Execution_Space"
        "gsd-sdk query init.execute-phase" --> "Group_Plans_By_Wave"

        subgraph "Wave 1 (Parallel Tasks)"
            "gsd-executor: 01-01-PLAN.md"
            "gsd-executor: 01-02-PLAN.md"
        end

        "Group_Plans_By_Wave" --> "gsd-executor: 01-01-PLAN.md"
        "Group_Plans_By_Wave" --> "gsd-executor: 01-02-PLAN.md"

        "gsd-executor: 01-01-PLAN.md" --> "Wave1_Complete"
        "gsd-executor: 01-02-PLAN.md" --> "Wave1_Complete"

        subgraph "Wave 2 (Sequential Task)"
            "gsd-executor: 01-03-PLAN.md"
        end

        "Wave1_Complete" --> "gsd-executor: 01-03-PLAN.md"
    end

    subgraph "Post-Execution"
        "Wave 2" --> "gsd-tools state advance-plan"
        "gsd-tools state advance-plan" --> "gsd-verifier Checks"
    end
```

Sources: [docs/AGENTS.md:150-180](), [docs/USER-GUIDE.md:160-180](), [docs/ARCHITECTURE.md:122-140]()

---

### Checkpoints and User Interaction

GSD supports three main checkpoint types during execution that involve human interaction or decision-making:

- **human-verify:** Requires human confirmation after an automated step, typically post-execution verification.
- **decision:** Pauses workflow awaiting choices (e.g., approve or reject).
- **human-action:** Prompts manual intervention or external effects before continuing.

Checkpoints enable safe pauses for user input or quality gates and can spawn continuations upon resolution. Auto-approval logic is configurable for batch or unattended runs.

For details on checkpoint logic and continuation spawning, see [Checkpoints and User Interaction](#8.2).

---

### Deviation Rules

During execution, deviations from the original plan may occur. GSD classifies deviations into four categories:

- **Bug:** Implementation bugs needing fix attempts.
- **Critical:** Critical design or implementation issues.
- **Blocking:** Issues that block further progress.
- **Architectural:** Architectural divergences or significant refactors.

The system enforces limits on automated fix attempts and routes deviations to human review or checkpoint tasks when necessary.

See [Deviation Rules](#8.3) for how these rules are applied and managed.

---

### Quick Mode

The `/gsd:quick` command executes planned tasks or commands rapidly by skipping some agents (planning or checking) and using streamlined workflows. This mode is useful for running small, isolated tasks or scripts that do not require full phase orchestration.

Quick Mode trades off thorough verification and context against speed and manual control.

Details are covered under [Quick Mode](#8.4).

---

### Git Integration and Branching

GSD integrates tightly with Git to maintain clean, atomic commits per executed task. It supports multiple branching strategies configurable in `.planning/config.json`:

- **none:** No automatic branching.
- **phase:** Each phase uses a unique branch prefix.
- **milestone:** Branches correspond to milestones for long-term feature collections.

Commit message patterns are standardized to support traceability.

Refer to [Git Integration and Branching](#8.5) for configuration options, operational details, and how GSD manages clean git histories.

---

### Brownfield Projects

GSD can integrate into existing ("brownfield") codebases using `/gsd:map-codebase`. This command performs a deep analysis and mapping of the project’s source files, directory structure, and documentation to generate structured context artifacts.

This facilitates adopting GSD workflows incrementally without disrupting existing project layouts.

See [Brownfield Projects](#8.6) for usage and integration guidance.

---

### Auto-Advance and Workflow Chaining

The `--auto` flag enables workflows to proceed through multiple phases or steps without pauses or manual confirmation, facilitating end-to-end automation.

The internal flag `workflow._auto_chain_active` tracks chaining state. GSD distinguishes between chaining *Skills* (reusable modular workflows) versus chained *Tasks*.

The `--no-transition` flag prevents workflow advancement to the next phase or step, useful for controlled pauses.

Details are in [Auto-Advance and Workflow Chaining](#8.7).

---

### Test-Driven Development (TDD)

Enabling TDD mode (`workflow.tdd_mode`) configures GSD to generate plans that follow the RED-GREEN-REFACTOR cycle, creating tests first, then implementation, then refactoring.

TDD plans differ structurally to optimize context budgets and verification coverage.

See [Test-Driven Development (TDD)](#8.8) for plan format specifics and operational guidance.

---

### Model Profiles and Cost Optimization

GSD maps abstract model tiers — `quality`, `balanced`, `budget` (mapped internally to `opus`, `sonnet`, `haiku`) — to runtime-specific model identifiers. This allows seamless switching between AI runtimes (Claude Code, Gemini, Codex, etc.) without changing config logic.

**Model Tier Examples**

| Tier      | Claude Default Model          | Description                          |
|-----------|------------------------------|------------------------------------|
| Opus      | `claude-3-5-opus`             | Highest reasoning effort tier      |
| Sonnet    | `claude-3-5-sonnet`           | Standard execution tier             |
| Haiku     | `claude-3-5-haiku`            | Budget or fast tier                 |

Dynamic routing optionally escalates model tiers on failures.

Sources: [docs/CONFIGURATION.md:130-146](), [docs/FEATURES.md:38]()

---

### Local Patch Preservation

The `/gsd:reapply-patches` command allows local source patches or changes to be preserved and re-applied automatically during GSD updates, thereby avoiding loss of local manual edits when refreshing project artifacts.

Refer to [Local Patch Preservation](#8.10) for usage patterns.

---

### Spike and Sketch Workflows

GSD supports fast, exploratory workflows to validate technical feasibility or UI prototypes:

- **Spike (`/gsd:spike`):** Decomposes a technical question into prioritized risk-ordered tasks to rapidly assess risks or unknowns before fuller commitment.
- **Sketch (`/gsd:sketch`):** Generates multiple UI variants and HTML mockups for client or stakeholder review.

These workflows produce findings that can be integrated into standard discussion and planning phases.

See [Spike and Sketch Workflows](#8.11) for details on commands, task breakdown, and integration.

---

### Namespace Meta-Skills

Version 1.41 introduced a **two-stage hierarchical routing** system replacing the prior flat listing of 86 skills with six namespace routers:

- `gsd:workflow` — phase lifecycle commands  
- `gsd:project` — project management and milestones  
- `gsd:review` — quality gates and audits  
- `gsd:context` — codebase intelligence commands  
- `gsd:manage` — config, updates, workspace, thread  
- `gsd:ideate` — exploration, spike, sketch, capture  

This approach reduces cold-start system prompt overhead from about 2,150 tokens to ~120 tokens while keeping all sub-skills accessible directly.

The `--minimal` install mode further reduces overhead by limiting skills installed.

**Namespace Routing Diagram**

```mermaid
graph LR
    subgraph "User Intent (Natural Language)"
        "UserMsg[I need to review code quality]"
    end

    subgraph "Namespace Routers"
        "UserMsg" --> "Router[gsd:review]"
    end

    subgraph "Concrete Commands (Code Entity Space)"
        "Router" -- "routes to" --> "Cmd1[/gsd-code-review]"
        "Router" -- "routes to" --> "Cmd2[/gsd-debug]"
        "Router" -- "routes to" --> "Cmd3[/gsd-secure-phase]"
    end
```

Sources: [docs/COMMANDS.md:17-32](), [docs/USER-GUIDE.md:37-51](), [CHANGELOG.md:26-46]()

---

### Skill Surface Budgeting

The `/gsd:surface` command allows dynamic toggling of skill clusters without reinstalling, letting users tailor the skill footprint for faster startup or smaller context windows.

Install profiles include:

- **core:** Minimal essential skills  
- **standard:** Typical default skill set  
- **full:** Complete feature and command surface  

GSD maintains `.gsd-surface.json` to persist surface state. The `runtime-artifact-layout` module resolves skill staging paths per runtime.

See [Skill Surface Budgeting](#8.13) for management details.

---

## Related Advanced Topics and Further Reading

For deep technical detail, recommended next steps:

- [Parallel Execution and Waves](#8.1) — Wave assignment algorithm, dependency analysis, vertical-horizon slicing, and file ownership strategy.  
- [Checkpoints and User Interaction](#8.2) — Types of checkpoints, auto-approval policies, and continuation spawning.  
- [Deviation Rules](#8.3) — Classification of deviations, auto-fix limits, and resolution strategies.  
- [Quick Mode](#8.4) — Fast workflows with limited agent involvement.  
- [Git Integration and Branching](#8.5) — Commit atomicity, message conventions, and branching strategies.  
- [Brownfield Projects](#8.6) — Codebase mapping and adaptation for existing repositories.  
- [Auto-Advance and Workflow Chaining](#8.7) — Automating step progression and chaining workflows.  
- [Test-Driven Development (TDD)](#8.8) — Plan format and RED-GREEN-REFACTOR cycles.  
- [Model Profiles and Cost Optimization](#8.9) — Model tier mapping, overrides, and adaptive routing.  
- [Local Patch Preservation](#8.10) — Managing local edits through GSD updates.  
- [Spike and Sketch Workflows](#8.11) — Rapid prototyping commands and workflows.  
- [Namespace Meta-Skills](#8.12) — Hierarchical command routing and prompt cost reduction.  
- [Skill Surface Budgeting](#8.13) — Dynamic skill toggling and install profiles.

---

This page frames the landscape of GSD's advanced mechanisms and prepares the user to dive into targeted child pages for each feature's implementation and usage details.

Sources:  
- [docs/CONFIGURATION.md:11-108]()  
- [docs/FEATURES.md:1-50,120-130]()  
- [docs/COMMANDS.md:17-241]()  
- [docs/USER-GUIDE.md:150-180]()  
- [docs/AGENTS.md:150-180]()  
- [docs/ARCHITECTURE.md:120-140]()  
- [CHANGELOG.md:20-47]()

---

# Page: Parallel Execution and Waves

# Parallel Execution and Waves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



This document explains GSD's wave-based execution model, enabling parallel execution of phase plans while respecting task dependencies and file ownership constraints. Waves are the fundamental grouping mechanism that allows the orchestrator to run independent plans concurrently, reducing total phase execution time without conflicts.

---

## Core Concepts

### What Are Waves?

A **wave** represents a collection of plans that can safely run in parallel because they have no interdependencies, avoiding conflicts during execution. Each plan is assigned a wave number (`wave` frontmatter field) by the `gsd-planner` during the planning phase. The `execute-phase` workflow queries these assignments during execution orchestration [get-shit-done/workflows/execute-phase.md:70-75]().

#### Properties of Waves
- **Dependency Isolation:** Plans inside a wave have empty or non-overlapping `depends_on` arrays, signifying no cross-plan dependencies within the wave [get-shit-done/workflows/execute-phase.md:5-7]().
- **Sequential Wave Execution:** Waves execute sequentially in ascending order (Wave 1 → Wave 2 → Wave 3, etc.), guaranteeing that dependent plans start only after their prerequisites finish [get-shit-done/workflows/execute-phase.md:154-211]().
- **Parallel Plan Execution:** Plans within the same wave run concurrently if parallelization is enabled in config [get-shit-done/workflows/execute-phase.md:117-117]().
- **Runtime Specific Behavior:**
  - **Claude Code:** Uses `Agent(subagent_type="gsd-executor", isolation="worktree")` calls to spawn isolated parallel subagents for each plan [get-shit-done/workflows/execute-phase.md:11-11]().
  - **GitHub Copilot:** Lacks reliable subagent completion signal detection, so defaults to sequential inline execution unless explicitly overridden [get-shit-done/workflows/execute-phase.md:12-16]().

---

#### Wave Dependency and Parallelization Flow

```mermaid
graph TB
    subgraph Wave1["Wave 1 (Parallel Execution)"]
        P01["01-01-PLAN.md<br/>wave: 1<br/>depends_on: []<br/>files: [src/models/user.ts]"]
        P02["01-02-PLAN.md<br/>wave: 1<br/>depends_on: []<br/>files: [src/models/product.ts]"]
    end
    
    subgraph Wave2["Wave 2 (Parallel Execution)"]
        P03["01-03-PLAN.md<br/>wave: 2<br/>depends_on: ['01-01']<br/>files: [src/api/users.ts]"]
        P04["01-04-PLAN.md<br/>wave: 2<br/>depends_on: ['01-02']<br/>files: [src/api/products.ts]"]
    end
    
    subgraph Wave3["Wave 3 (Sequential)"]
        P05["01-05-PLAN.md<br/>wave: 3<br/>depends_on: ['01-03', '01-04']<br/>files: [src/components/Dashboard.tsx]"]
    end
    
    P01 -->|"files_modified no overlap"| P03
    P02 -->|"files_modified no overlap"| P04
    P03 -->|"both dependencies met"| P05
    P04 -->|"both dependencies met"| P05
    
    Wave1 -->|"gsd-sdk query init.execute-phase<br/>orchestrator blocks here"| Wave2
    Wave2 -->|"gsd-sdk query init.execute-phase<br/>orchestrator blocks here"| Wave3
```

#### Explanation
- Each wave groups plans that have no conflicting files in their `files_modified` listing.
- Later waves depend on the completion of one or more previous waves via `depends_on` references.
- The orchestrator waits for all plans in a wave to complete before advancing to the next wave.

Sources: [get-shit-done/workflows/execute-phase.md:5-24](), [get-shit-done/workflows/execute-phase.md:70-75](), [tests/execute-phase-wave.test.cjs:132-179]()

---

### Dependency-Based Wave Assignment

The `gsd-planner` builds a dependency graph from all plans in the phase based on their `depends_on` fields. During planning, it assigns wave numbers using the following algorithm [get-shit-done/workflows/plan-phase.md:43-47]().

#### Wave Assignment Algorithm

1. **Parse dependencies:** Extract `depends_on` arrays and other dependency metadata from all PLAN.md files.
2. **Construct dependency graph:** Create a graph where each node is a plan, edges represent `depends_on` relationships.
3. **Compute wave values:** For each node (plan),
   ```
   wave = max(wave of dependencies) + 1
   ```
   For root nodes (no dependencies), wave = 1.
4. **File ownership conflicts:** The planner verifies that plans in the same wave have non-overlapping `files_modified` lists to avoid concurrency conflicts.
5. **Checkpoint handling:** Plans containing checkpoint tasks (requiring user interaction) might be assigned different execution patterns but maintain wave-dependent ordering.

#### Planner Wave Analysis Logic Diagram

```mermaid
graph TB
    Planner["gsd-planner (Agent Entity)"]
    
    Planner --> BuildGraph["Build dependency graph:<br/>- depends_on (plan IDs)<br/>- requirements (IDs)<br/>- has_checkpoint (user interaction)"]
    
    BuildGraph --> WaveAnalysis["Wave Analysis:<br/>Wave 1: depends_on: []<br/>Wave N: max(dep waves) + 1"]
    
    WaveAnalysis --> FileCheck["File Ownership Check:<br/>Exclusive files array<br/>per parallel plan"]
    
    FileCheck --> WriteFM["Write PLAN.md frontmatter:<br/>wave: N<br/>depends_on: [...]<br/>requirements: [...]<br/>autonomous: true/false"]
    
    WriteFM --> PlanFile["PLAN.md (File Entity)<br/>YAML frontmatter"]
```

Sources: [get-shit-done/workflows/plan-phase.md:43-47](), [get-shit-done/workflows/execute-plan.md:76-83](), [tests/execute-phase-wave.test.cjs:171-182]()

---

### Parallelization vs Sequential Execution Modes

Parallel execution within a wave depends on the `parallelization` configuration in `.planning/config.json` and runtime capabilities.

| Mode                           | Behavior                                                                                                         | Notes                                                                                   |
|--------------------------------|-----------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| **Parallel (parallelization: true)** | gsd-executor agents spawned simultaneously for each plan in the wave. Each runs in isolated git worktree if enabled. | Default for Claude Code. Optimizes total runtime with concurrency and worktree isolation. |
| **Sequential (parallelization: false or Copilot runtime)** | Plans execute one after another, inline in main context without subagent spawning.                           | Ensures reliable completion signals. Workaround for runtimes with limited agent support.|

Submodule safety is ensured by disabling worktree isolation on plans touching `.gitmodules` paths to avoid git submodule corruption [get-shit-done/workflows/execute-phase.md:86-98]().

#### Execution Mode Comparison Diagram

```mermaid
graph LR
    subgraph Parallel["parallelization: true (Claude Code)"]
        P1A["gsd-executor (Plan 01)"]
        P1B["gsd-executor (Plan 02)"]
        P1A -.->|"Agent(isolation='worktree')"| Sync1["Wave 1 completion"]
        P1B -.->|"Agent(isolation='worktree')"| Sync1
    end
    
    subgraph Sequential["parallelization: false (or Copilot)"]
        S1A["Plan 01"] --> S1B["Plan 02"] --> Sync2["Wave 1 completion"]
    end
```

Sources: [get-shit-done/workflows/execute-phase.md:11-16](), [get-shit-done/workflows/execute-phase.md:81-100](), [get-shit-done/workflows/execute-plan.md:76-83]()

---

## Plan Frontmatter for Wave Control

The planner encodes wave grouping and dependencies in the PLAN.md frontmatter fields, which control execution orchestration.

### Important PLAN.md Frontmatter Fields

| Field          | Type       | Description                                                                                   |
|----------------|------------|-----------------------------------------------------------------------------------------------|
| `wave`         | Integer    | Assigned wave number, determining sequential execution order (1, 2, 3...) [execute-phase.md:58]() |
| `depends_on`   | Array      | List of plan IDs that must complete before this plan starts [execute-phase-wave.test.cjs:142-144]() |
| `autonomous`   | Boolean    | `true` if plan runs without manual intervention, `false` if user decisions/checkpoints exist [execute-plan.md:80-82]() |
| `files_modified`| Array      | List of files this plan modifies; used by planner for wave assignment and concurrency safety [execute-phase.md:86-98]() |

---

## Wave Analysis and Grouping Algorithm in execute-phase

The `execute-phase` workflow spawns `gsd-executor` subagents per plan grouped by waves, waiting for all plans in a wave to complete before moving to the subsequent wave. It obtains plan and wave metadata via `gsd-sdk query init.execute-phase` [get-shit-done/workflows/execute-phase.md:69-75]().

### Orchestrator to SDK Communication

```mermaid
sequenceDiagram
    participant Orch as "execute-phase.md (Orchestrator)"
    participant SDK as "gsd-sdk (Query Engine)"
    participant FS as "File System (.planning/)"
    
    Orch->>SDK: query init.execute-phase {PHASE_ARG}
    SDK->>FS: Read ROADMAP.md & phase dir
    SDK->>FS: Parse *-PLAN.md frontmatter
    FS-->>SDK: YAML data (wave, depends_on)
    SDK-->>Orch: JSON (plans[], incomplete_plans[])
    
    Note over Orch: Orch groups plans by wave ID
```

---

## Execution Flow in execute-phase

The execute-phase workflow coordinates the wave-based execution:

1. **Initialize:** Load phase and config context, acquire plan inventory including wave assignments [execute-phase.md:62-63]().

2. **Per Wave:**
   - Spawn executor subagents (agents of type `gsd-executor`) for all incomplete plans in the current wave [execute-phase.md:11-11]().
   - Each subagent runs isolated in a git worktree if enabled, or inline for sequential fallback.
   - The orchestrator blocks until all plans in the wave complete, verifying by presence of `SUMMARY.md` and git commits [execute-phase.md:20-23]().
   - Move to next wave after successful completion.

3. **Checkpoint Handling:**
   - Plans with checkpoint tasks (`<task type="checkpoint">`) may follow segmented execution patterns (Pattern B): executing segments autonomously, pausing at human verify checkpoints, then continuing [execute-plan.md:76-83]().

4. **Spot-check Fallback:**
   - If a subagent finishes but the orchestrator never receives the completion signal (common in Copilot), the system performs spot-checks via git and file system state to decide success and proceed [execute-phase.md:20-23]().

---

## Troubleshooting and Additional Details

### Subagent Completion Signal Issues

If a subagent completes work (SUMMARY.md + commits exist), but no completion signal is received, the orchestrator uses "spot-check" fallback to avoid blocking indefinitely and continues execution [get-shit-done/workflows/execute-phase.md:20-23]().

### Vertical Slices and File Ownership

To avoid file conflicts across parallel executions:
- The planner creates **vertical slices** by grouping related tasks that touch the same files into a single plan.
- Cross-cutting horizontal layers (e.g., shared database schema changes) are assigned to earlier waves, so dependent features execute later [get-shit-done/workflows/execute-phase.md:86-98]().
- Plans in the same wave have **non-overlapping** `files_modified` arrays, verified during planning [tests/execute-phase-wave.test.cjs:132-179]().

### Inline Plan Threshold

To optimize for very small plans, `workflow.inline_plan_threshold` config allows execution of plans inline (without spawning subagents) if their task count is below a configured threshold (default 2) [get-shit-done/workflows/execute-plan.md:66-72]().

---

# Glossary of Relevant Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concepts"]
        Wave["Wave<br/>(Group of parallelizable plans)"]
        Dependency["Dependency<br/>(Plan dependencies)"]
        VerticalSlice["Vertical Slice<br/>(File ownership group)"]
    end

    subgraph CodeEntitySpace["Code Artifacts & Agents"]
        GsdPlanner["gsd-planner<br/>Agent for plan creation"]
        PhasePlan["PLAN.md files<br/>(Have frontmatter: wave, depends_on, etc.)"]
        ExecutePhase["execute-phase.md<br/>Orchestrator workflow"]
        GsdExecutor["gsd-executor<br/>Agent for plan execution"]
        GsdSdk["gsd-sdk query init.execute-phase<br/>Query tool returning plan metadata"]
    end

    Wave --> PhasePlan
    Dependency --> PhasePlan
    VerticalSlice --> PhasePlan

    GsdPlanner --> PhasePlan
    PhasePlan --> ExecutePhase
    ExecutePhase --> GsdExecutor
    ExecutePhase --> GsdSdk
```

```mermaid
graph TD
    ExecutePhase["execute-phase.md (Orchestrator)"]
    GsdSdk["gsd-sdk query init.execute-phase"]
    FileSystem[".planning/ file system structure"]
    Plans["PLAN.md frontmatter"]
    Agents["gsd-executor agents"]
    Checkpoints["Checkpoint tasks in plans"]

    ExecutePhase --> GsdSdk
    GsdSdk --> FileSystem
    FileSystem --> Plans
    ExecutePhase --> Agents
    Agents --> FileSystem
    Plans --> Checkpoints
    Checkpoints --> ExecutePhase
```

---

# Summary

- Waves group independent plans for **parallel execution**, respecting dependencies and file ownership.
- The `gsd-planner` assigns wave numbers based on dependency graph analysis and file conflict detection.
- The `execute-phase` orchestrates waves, spawning subagents for parallel plans in each wave.
- Runtime-specific handling affects worktree isolation and parallelism, with fallback to sequential execution for runtimes like Copilot.
- File ownership is strictly enforced to prevent conflicts, with vertical slicing organizing plans around ownership.
- Checkpoints in plans influence execution patterns, requiring segmented or main-context execution.
- Inline plan threshold optimizes quick small tasks to run inline, avoiding subagent overhead.

Sources:  
[get-shit-done/workflows/execute-phase.md:5-24](),  
[get-shit-done/workflows/execute-phase.md:70-75](),  
[get-shit-done/workflows/plan-phase.md:43-47](),  
[tests/execute-phase-wave.test.cjs:132-179](),  
[get-shit-done/workflows/execute-plan.md:76-83](),  
[get-shit-done/workflows/execute-phase.md:20-23](),  
[get-shit-done/workflows/execute-phase.md:81-100](),  
[get-shit-done/workflows/execute-plan.md:66-72]()

---

# Page: Checkpoints and User Interaction

# Checkpoints and User Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



**Purpose**: This document explains how GSD pauses execution at checkpoints to enable user interaction, verification, and decision-making. Checkpoints allow human involvement in the otherwise automated execution workflow while maintaining proper state management and continuation.

**Scope**: Covers checkpoint types (`human-verify`, `decision`, `human-action`), the checkpoint protocol during execution, auto-approval logic, continuation spawning, and how orchestrators handle checkpoints in parallel execution waves.

---

## Overview

Checkpoints are planned pause points in plan execution where the executor agent stops and returns control to the orchestrator for verification, decisions, or manual actions. Unlike traditional execution errors, checkpoints are explicitly defined in `PLAN.md` files [get-shit-done/templates/phase-prompt.md:88-104]().

**Key principle**: Claude automates everything with CLI/API. Checkpoints are for verification and decisions, not manual work. Users verify, decide, or provide credentials—they do not perform tasks that Claude can automate [get-shit-done/references/checkpoints.md:4-10]().

### Checkpoint vs Continuation

Title: Checkpoint Execution Flow (Natural Language to Code Entity Space)
```mermaid
graph TB
    Executor["gsd-executor Agent<br/>(executing tasks)"]
    Checkpoint["Encounters<br/>checkpoint:* task"]
    Return["Returns structured state<br/>(completed tasks + blocker)"]
    Orchestrator["execute-phase.md<br/>(Orchestrator)"]
    User["User interaction"]
    Continuation["NEW gsd-executor Agent<br/>(continuation prompt)"]
    
    Executor --> Checkpoint
    Checkpoint --> Return
    Return --> Orchestrator
    Orchestrator --> User
    User --> |"Response"| Orchestrator
    Orchestrator --> |"Spawns fresh agent"| Continuation
    Continuation --> |"Continues from resume point"| Executor
    
    Note1["Why fresh agent:<br/>Resume breaks with parallel tool calls.<br/>Explicit state more reliable."]
    Return -.-> Note1
```

**Critical**: When a checkpoint is reached, the current executor session typically ends or pauses. For plans with multiple segments separated by checkpoints, GSD uses **Pattern B (segmented)** execution where the orchestrator handles the checkpoint in the main context and then spawns a fresh subagent for the next segment [agents/gsd-executor.md:112-117]().

**Sources**: [get-shit-done/references/checkpoints.md:1-12](), [get-shit-done/templates/phase-prompt.md:90-104](), [agents/gsd-executor.md:107-118]()

---

## Checkpoint Types

GSD supports three checkpoint types defined in `PLAN.md` tasks [get-shit-done/templates/phase-prompt.md:90-104]():

### Type Distribution and Usage

| Type | Frequency | Purpose | Example Use Cases |
|------|-----------|---------|-------------------|
| `checkpoint:human-verify` | 90% | Verify automated work visually/functionally | UI appearance, interactive flows, animation quality [get-shit-done/references/checkpoints.md:17-27]() |
| `checkpoint:decision` | 9% | User makes implementation choice | Tech stack selection, architecture decisions [get-shit-done/references/checkpoints.md:100-110]() |
| `checkpoint:human-action` | 1% | Unavoidable manual step (no CLI/API) | 2FA codes, credit card 3D Secure [get-shit-done/references/checkpoints.md:185-195]() |

### Checkpoint Type Decision Tree

Title: Logic for Selecting Checkpoint Types (System Names to Code)
```mermaid
graph TD
    Start["Need user involvement?"]
    CanAutomate["Can Claude automate<br/>via CLI/API/tool?"]
    WhatNeeded["What's needed?"]
    Choice["Implementation<br/>choice?"]
    Verify["Verification after<br/>automation?"]
    
    Start --> |"Yes"| CanAutomate
    CanAutomate --> |"Yes"| WhatNeeded
    CanAutomate --> |"No"| HumanAction["checkpoint:human-action"]
    
    WhatNeeded --> |"Decision"| Choice
    WhatNeeded --> |"Verification"| Verify
    
    Choice --> |"Yes"| Decision["checkpoint:decision"]
    Verify --> |"Yes"| HumanVerify["checkpoint:human-verify"]
    
    Start --> |"No"| Auto["type='auto'"]
    
    Example1["Example: Deploy to Vercel<br/>→ type='auto'"]
    Example2["Example: Check UI appearance<br/>→ checkpoint:human-verify"]
    Example3["Example: 2FA Code<br/>→ checkpoint:human-action"]
    
    Auto -.-> Example1
    HumanVerify -.-> Example2
    HumanAction -.-> Example3
```

**Sources**: [get-shit-done/references/checkpoints.md:16-186](), [get-shit-done/templates/phase-prompt.md:63-106]()

---

## Standard Checkpoint Protocol

When an executor encounters a `type="checkpoint:*"` task, it follows this protocol:

### 1. Stop Immediately
The executor **stops** at the checkpoint task. It does not attempt to proceed or guess user responses [agents/gsd-executor.md:136-138]().

### 2. Type-Specific Content Format

#### checkpoint:human-verify
Used when Claude completed automated work and the human confirms it works correctly [get-shit-done/references/checkpoints.md:17-19](). Claude must set up the verification environment (e.g., start dev servers) **before** the checkpoint [get-shit-done/references/checkpoints.md:46-61]().

**Note on Batching**: By default (`workflow.human_verify_mode = end-of-phase`), mid-flight halts are suppressed. Verification details are harvested into a consolidated `HUMAN-UAT.md` flow at the end of the phase to save token costs associated with executor cold-starts [get-shit-done/references/checkpoints.md:21-25]().

```xml
<task type="checkpoint:human-verify" gate="blocking">
  <what-built>[What Claude automated and deployed/built]</what-built>
  <how-to-verify>[Exact steps to test - URLs, commands]</how-to-verify>
  <resume-signal>Type "approved" or describe issues</resume-signal>
</task>
```

#### checkpoint:decision
Used when a human must make a choice that affects implementation direction [get-shit-done/references/checkpoints.md:100-104]().

```xml
<task type="checkpoint:decision" gate="blocking">
  <decision>[What's being decided]</decision>
  <context>[Why this decision matters]</context>
  <options>
    <option id="option-a"><name>[Name]</name><pros>[Benefits]</pros><cons>[Tradeoffs]</cons></option>
  </options>
  <resume-signal>Select: option-a or option-b</resume-signal>
</task>
```

**Sources**: [get-shit-done/references/checkpoints.md:30-153](), [get-shit-done/templates/phase-prompt.md:90-104](), [agents/gsd-executor.md:136-138]()

---

## Auto-Mode Checkpoint Handling

When auto-advance is active (via `workflow.auto_advance` or `workflow._auto_chain_active`), checkpoint behavior changes to prevent workflow stalling [get-shit-done/references/checkpoints.md:11]().

### Auto-Approval Logic

Title: Automated Checkpoint Resolution
```mermaid
graph LR
    Checkpoint["Executor encounters<br/>checkpoint task"]
    CheckAuto{"Auto mode active?"}
    CheckType{"Checkpoint type?"}
    
    Checkpoint --> CheckAuto
    CheckAuto --> |"No"| Standard["Standard protocol:<br/>Wait for user"]
    CheckAuto --> |"Yes"| CheckType
    
    CheckType --> |"human-verify"| AutoVerify["Auto-approve<br/>Log: ⚡ Auto-approved"]
    CheckType --> |"decision"| AutoDecision["Auto-select first option<br/>Log: ⚡ Auto-selected: [option]"]
    CheckType --> |"human-action"| Standard2["Cannot automate<br/>Wait for user"]
    
    AutoVerify --> Continue["Continue to next task"]
    AutoDecision --> Continue
    Standard2 --> Standard
```

**Rules**:
1. **human-verify**: Auto-approves the task [get-shit-done/references/checkpoints.md:11]().
2. **decision**: Auto-selects the **first** option provided in the `<options>` block [get-shit-done/references/checkpoints.md:11]().
3. **human-action**: Still stops. Authentication gates or physical actions cannot be bypassed [get-shit-done/references/checkpoints.md:11]().

**Sources**: [get-shit-done/references/checkpoints.md:11]()

---

## Parallel Execution and Waves

Checkpoints interact with GSD's parallel execution engine. Plans are grouped into **waves** based on dependencies [get-shit-done/templates/phase-prompt.md:19]().

1. **Autonomous vs Non-Autonomous**: A plan is marked `autonomous: false` in its frontmatter if it contains any checkpoints [get-shit-done/templates/phase-prompt.md:22]().
2. **Execution Patterns**:
   - **Pattern A (Fully autonomous)**: No checkpoints. Executes all tasks in one session [agents/gsd-executor.md:112]().
   - **Pattern B (Has checkpoints)**: Stops immediately at checkpoint. A fresh agent is spawned for the next segment [agents/gsd-executor.md:113-114]().
   - **Pattern C (Continuation)**: Resumes from a specific task using state provided in the prompt [agents/gsd-executor.md:116-117]().
3. **Wave Blocking**: Waves are pre-computed at plan time [get-shit-done/templates/phase-prompt.md:145](). The execution engine groups plans by wave number and will not advance until all plans in the current wave are complete [get-shit-done/templates/phase-prompt.md:145]().

**Sources**: [get-shit-done/templates/phase-prompt.md:15-22](), [agents/gsd-executor.md:107-118](), [get-shit-done/templates/phase-prompt.md:145]()

---

## Continuation and Tracking

To ensure reliability across interruptions, GSD tracks agent execution and state [agents/gsd-executor.md:72-90]().

### State Restoration Protocol
1. **Load Project State**: The executor uses the SDK to load planning state (position, decisions, blockers) via `gsd-sdk query state.load` [agents/gsd-executor.md:83-86]().
2. **Identify Completion Point**: For Pattern C (Continuation), the executor checks `<completed_tasks>` in the prompt and verifies commits exist before resuming from the specified task [agents/gsd-executor.md:116-117]().
3. **Summary Creation**: Upon completion of all tasks (or segment completion), the executor produces a `SUMMARY.md` documenting task commits, accomplishments, and any deviations encountered [get-shit-done/templates/summary.md:1-46]().

**Sources**: [agents/gsd-executor.md:72-118](), [get-shit-done/templates/summary.md:1-46]()

---

# Page: Deviation Rules

# Deviation Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



Deviation rules are automatic guidelines that the `gsd-executor` agent applies when it discovers work not explicitly defined in a `PLAN.md` file during execution. These rules determine when executors can fix issues autonomously (Rules 1-3) versus when they must pause execution and request user approval (Rule 4). Deviation rules prevent executors from getting stuck on minor issues while maintaining control over significant architectural decisions.

For information about checkpoint protocols that complement deviation handling, see [8.2 Checkpoints and User Interaction](). For details on how executors commit deviations, see [8.5 Git Integration and Branching]().

---

## Core Philosophy

During plan execution, the executor **will** discover unplanned work. This is expected and normal. Plans cannot anticipate every edge case, missing dependency, or correctness requirement. Deviation rules provide a decision framework that balances:

-   **Autonomy**: Fixing obvious bugs and missing critical functionality without interrupting the user.
-   **Control**: Requiring user decisions for architectural changes that affect project structure or long-term maintainability.
-   **Progress**: Preventing executors from blocking on minor issues while maintaining forward momentum.

The executor applies these rules automatically during task execution, tracking all deviations for documentation in the `SUMMARY.md` report.

**Sources:** [agents/gsd-executor.md:146-151](), [agents/gsd-executor.md:19-20]()

---

## The Four Deviation Rules

### RULE 1: Auto-fix bugs

**Trigger:** Code doesn't work as intended (broken behavior, errors, incorrect output).

**Action:** Fix inline → add/update tests if applicable → verify fix → continue task → track as `[Rule 1 - Type] description`.

**User Permission:** Not required (automatic).

**Examples:**
-   Wrong queries, logic errors, type errors.
-   Null pointer exceptions, broken validation.
-   Security vulnerabilities, race conditions, memory leaks.

**Sources:** [agents/gsd-executor.md:154-160](), [agents/gsd-executor.md:148-149]()

---

### RULE 2: Auto-add missing critical functionality

**Trigger:** Code missing essential features for correctness, security, or basic operation.

**Action:** Fix inline → add/update tests → verify fix → continue task → track as `[Rule 2 - Type] description`.

**User Permission:** Not required (automatic).

**Definition of "Critical":** Required for correct, secure, or performant operation. These aren't "features"—they're correctness requirements.

**Examples:**
-   Missing error handling or input validation.
-   No auth on protected routes or missing authorization checks.
-   No CSRF/CORS, no rate limiting, missing DB indexes.
-   Missing error logging.
-   **Threat Model Compliance:** If the plan's `<threat_model>` assigns `mitigate` dispositions to files being touched, Rule 2 is used to apply those mitigations if they are absent. [agents/gsd-executor.md:170-172]()
-   **CLAUDE.md Enforcement:** If code violates directives in `CLAUDE.md`, Rule 2 is applied to bring it into compliance. [agents/gsd-executor.md:67-67]()

**Sources:** [agents/gsd-executor.md:162-172](), [agents/gsd-executor.md:67-67]()

---

### RULE 3: Auto-fix blocking issues

**Trigger:** Something prevents completing the current task—missing dependencies or broken references that block forward progress.

**Action:** Fix inline → verify fix → continue task → track as `[Rule 3 - Type] description`.

**User Permission:** Not required (automatic).

**Examples:**
-   Missing dependency, wrong types, broken imports.
-   Missing env var, DB connection error, build config error.
-   Missing referenced file, circular dependency.

**Sources:** [agents/gsd-executor.md:174-180](), [agents/gsd-executor.md:148-149]()

---

### RULE 4: Ask about architectural changes

**Trigger:** Fix requires significant structural modification that affects long-term maintainability or project architecture.

**Action:** **STOP** → return checkpoint with: what found, proposed change, why needed, impact, alternatives. **User decision required.**

**User Permission:** **Required** (executor must pause).

**Examples:**
-   New DB table (not column), major schema changes.
-   New service layer, switching libraries/frameworks.
-   Changing auth approach, new infrastructure, breaking API changes.

**Sources:** [agents/gsd-executor.md:182-188]()

---

## Rule Priority and Routing Logic

### Decision Tree

```mermaid
graph TD
    Start["Executor discovers<br/>unplanned work"] --> Assess["Assess the issue"]
    
    Assess --> Q1{"Rule 4 applies?<br/>(Architectural)"}
    
    Q1 -->|Yes| R4["RULE 4:<br/>STOP and ask"]
    Q1 -->|No| Q2{"Rules 1-3 apply?<br/>(Bug/Critical/Blocker)"}
    
    Q2 -->|Yes| Fix["Fix automatically"]
    Q2 -->|No| Q3{"Genuinely unsure?"}
    
    Q3 -->|Yes| R4B["Default to<br/>RULE 4 (Ask)"]
    Q3 -->|No| Continue["Continue task"]
    
    R4 --> Checkpoint["Create checkpoint<br/>return state"]
    R4B --> Checkpoint
    
    Fix --> Track["Track deviation<br/>for SUMMARY.md"]
    Track --> Continue
```

**Priority Order:**
1.  **Rule 4 applies** → **STOP** (architectural decision).
2.  **Rules 1-3 apply** → **Fix automatically**.
3.  **Genuinely unsure** → **Rule 4** (ask).

**Sources:** [agents/gsd-executor.md:192-195]()

---

### Edge Case Routing

| Scenario | Classification | Rationale |
| :--- | :--- | :--- |
| Missing validation | **Rule 2** | Security/Correctness |
| Crashes on null | **Rule 1** | Bug |
| Need new table | **Rule 4** | Architectural |
| Need new column | **Rule 1 or 2** | Depends on context |

**Heuristic:** "Does this affect correctness, security, or ability to complete task?"
-   **YES** → Rules 1-3.
-   **MAYBE** → Rule 4.

**Sources:** [agents/gsd-executor.md:197-203]()

---

## Scope Boundaries and Fix Attempt Limits

### In-Scope vs Out-of-Scope Issues

Deviation rules apply **only** to issues directly caused by the current task's changes. Pre-existing warnings, linting errors, or failures in unrelated files are out of scope.

**Out-of-Scope Protocol:**
1.  Log out-of-scope discoveries to `deferred-items.md` in the phase directory.
2.  Do **NOT** fix them.
3.  Do **NOT** re-run builds hoping they resolve themselves.

**Sources:** [agents/gsd-executor.md:207-211]()

---

### Fix Attempt Limits

To prevent infinite loops and wasted context, executors track auto-fix attempts per task.

**Limit:** After **3 auto-fix attempts** on a single task:
1.  **STOP** fixing.
2.  Document remaining issues in `SUMMARY.md` under "Deferred Issues".
3.  Continue to the next task (or return a checkpoint if completely blocked).

**Sources:** [agents/gsd-executor.md:213-217]()

---

## Deviation Documentation

All deviations—regardless of rule—are documented in the `SUMMARY.md` file for transparency and traceability.

### SUMMARY.md Deviation Section

Executors must document every deviation using the following format:

-   **Rule Classification:** (e.g., `[Rule 1 - Bug]`)
-   **Description:** What was found and fixed.
-   **Files Modified:** List of affected files.
-   **Verification:** How the fix was confirmed.
-   **Commit Hash:** The atomic commit for the fix.

**Sources:** [agents/gsd-executor.md:15-19](), [agents/gsd-executor.md:133-134]()

---

## Code Entity Mapping

### Execution Flow and Rule Application

The diagram below maps the natural language "Deviation Rules" to the specific code sections in `gsd-executor.md`.

```mermaid
graph TB
    subgraph "Agent: gsd-executor.md"
        GE_EXEC["Step: execute_tasks<br/>(Line 119)"] --> GE_RULES["Section: deviation_rules<br/>(Line 145)"]
        
        GE_RULES --> R1["Rule 1: Bug<br/>(Line 154)"]
        GE_RULES --> R2["Rule 2: Critical<br/>(Line 162)"]
        GE_RULES --> R3["Rule 3: Blocking<br/>(Line 174)"]
        GE_RULES --> R4["Rule 4: Architectural<br/>(Line 182)"]
        
        R1 --> GE_FIX["Apply Fix Inline"]
        R2 --> GE_FIX
        R3 --> GE_FIX
        
        GE_FIX --> GE_LIMIT["Check Fix Attempt Limit<br/>(Line 213)"]
        GE_LIMIT --> GE_TRACK["Track for Summary"]
        
        R4 --> GE_STOP["STOP → return checkpoint<br/>(Line 188)"]
    end

    subgraph "Filesystem State"
        GE_TRACK --> SUM["SUMMARY.md<br/>## Deviations from Plan"]
        GE_LIMIT --> DEF["deferred-items.md<br/>(Line 209)"]
    end
```

**Sources:** [agents/gsd-executor.md:119-217]()

### Rule Logic and State Transitions

This diagram illustrates the state transitions during the execution of a task when a deviation is encountered.

```mermaid
graph LR
    state_task["State: Executing Task"] -- "Issue Found" --> state_eval["Evaluate Issue<br/>(gsd-executor.md:192)"]
    
    state_eval -- "Rules 1-3" --> state_fix["State: Auto-Fixing<br/>(Attempts < 3)"]
    state_eval -- "Rule 4" --> state_checkpoint["State: Checkpoint<br/>(gsd-executor.md:188)"]
    
    state_fix -- "Success" --> state_commit["Task Commit Protocol"]
    state_fix -- "Attempt 3 Reached" --> state_defer["Log to deferred-items.md<br/>(gsd-executor.md:215)"]
    
    state_commit --> state_task
    state_defer --> state_task
    state_checkpoint --> exit["Exit Agent Context"]
```

**Sources:** [agents/gsd-executor.md:188-217]()

---

# Page: Quick Mode

# Quick Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/eager-lynx-munch.md](.changeset/eager-lynx-munch.md)
- [agents/gsd-debug-session-manager.md](agents/gsd-debug-session-manager.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [commands/gsd/quick.md](commands/gsd/quick.md)
- [commands/gsd/thread.md](commands/gsd/thread.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/graduation.md](get-shit-done/workflows/graduation.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [tests/debug-session-management.test.cjs](tests/debug-session-management.test.cjs)
- [tests/enh-2430-learnings-consumption.test.cjs](tests/enh-2430-learnings-consumption.test.cjs)
- [tests/quick-research.test.cjs](tests/quick-research.test.cjs)
- [tests/quick-session-management.test.cjs](tests/quick-session-management.test.cjs)
- [tests/thread-session-management.test.cjs](tests/thread-session-management.test.cjs)

</details>



This page documents Quick Mode, a streamlined execution path for ad-hoc tasks that provide GSD's quality guarantees (atomic commits, `STATE.md` tracking, structured plans) without the overhead of full milestone ceremony.

## Purpose and Scope

Quick Mode is designed for small, well-understood tasks that do not require full phase planning, requirements traceability, or multi-wave parallel execution. It bypasses optional workflow agents by default while maintaining the core `gsd-planner` and `gsd-executor` pipeline [commands/gsd/quick.md:18-24](). Quick Mode tasks are tracked in `.planning/quick/` and use unique identifiers rather than phase numbers [workflows/quick.md:2]().

Key characteristics:
- **Speed:** Skips research, discussion, and verification by default [commands/gsd/quick.md:23-24]().
- **Isolation:** Operates in a dedicated directory structure to avoid context contamination [workflows/quick.md:197-199]().
- **Guarantees:** Maintains atomic commits and `STATE.md` tracking [workflows/quick.md:2-3]().
- **Composability:** Optional flags allow re-enabling specific high-quality agents (research, discussion, plan-checking) as needed [workflows/quick.md:12-13]().
- **Persistence:** Supports listing, status checks, and resuming interrupted quick tasks via subcommands [commands/gsd/quick.md:35-39]().

Sources: [workflows/quick.md:1-13](), [commands/gsd/quick.md:1-39]()

---

## Workflow Comparison

Quick Mode provides a shorter path through the GSD system by making several agents optional via flags.

### Logic Flow: Standard vs. Quick

| Feature | Standard Phase Workflow | Quick Mode (Default) | Quick Mode (`--full`) |
| :--- | :--- | :--- | :--- |
| **Discussion** | `/gsd:discuss-phase` (Required) | Skipped | Enabled [workflows/quick.md:35]() |
| **Research** | `/gsd:research-phase` (Optional) | Skipped | Enabled [workflows/quick.md:36]() |
| **Planning** | `gsd-planner` | `gsd-planner` (Quick) | `gsd-planner` |
| **Plan Check** | `gsd-plan-checker` (Required) | Skipped | Enabled (Max 2 iterations) [workflows/quick.md:6]() |
| **Execution** | `gsd-executor` | `gsd-executor` | `gsd-executor` |
| **Verification** | `gsd-verifier` | Skipped | Enabled [workflows/quick.md:6]() |
| **Traceability** | `REQUIREMENTS.md` | `STATE.md` only | `STATE.md` only |

Sources: [workflows/quick.md:2-13](), [commands/gsd/quick.md:15-34]()

---

## Workflow Implementation

The `quick.md` workflow orchestrates subagents based on the presence of composable flags. It also supports `TEXT_MODE` for runtimes that do not support interactive TUI menus [workflows/quick.md:44-54]().

### Quick Mode Orchestration Logic

The following diagram illustrates how the `quick.md` orchestrator routes the task based on user-provided arguments and runtime detection.

```mermaid
graph TD
    Start["/gsd:quick [args]"] --> Parse["Parse $ARGUMENTS"]
    Parse --> Subcmd{"Subcommand?"}
    
    Subcmd -- "list" --> ListProc["ls .planning/quick/"]
    Subcmd -- "status" --> StatProc["Read PLAN/SUMMARY"]
    Subcmd -- "resume" --> ResProc["Load Quick Context"]
    Subcmd -- "run" --> Init["gsd-sdk query init.quick"]

    Init --> Branch{"Branch set?"}
    Branch -- "Yes" --> GitBr["git checkout -b branch_name"]
    Branch -- "No" --> Dir["mkdir .planning/quick/ID-slug"]
    
    GitBr --> Dir
    Dir --> Discuss{"$DISCUSS_MODE?"}
    
    Discuss -- "true" --> GSA["Identify Gray Areas"]
    GSA --> UserD["AskUserQuestion / Text Mode"]
    UserD --> Research{"$RESEARCH_MODE?"}
    Discuss -- "false" --> Research
    
    Research -- "true" --> GPR["Task(gsd-phase-researcher)"]
    GPR --> Plan["Task(gsd-planner)"]
    Research -- "false" --> Plan
    
    Plan --> Valid{"$VALIDATE_MODE?"}
    Valid -- "true" --> GPC["Task(gsd-plan-checker)"]
    GPC --> Exec["Task(gsd-executor)"]
    Valid -- "false" --> Exec
    
    Exec --> Verify{"$VALIDATE_MODE?"}
    Verify -- "true" --> GV["Task(gsd-verifier)"]
    GV --> Finish["Update STATE.md"]
    Verify -- "false" --> Finish
    
    Finish --> End["Report Result"]

    subgraph "Code Entities"
        Init["gsd-sdk query init.quick"]
        GPR["gsd-phase-researcher"]
        Plan["gsd-planner"]
        GPC["gsd-plan-checker"]
        Exec["gsd-executor"]
        GV["gsd-verifier"]
    end
```

Sources: [workflows/quick.md:29-148](), [workflows/quick.md:151-209](), [commands/gsd/quick.md:53-61]()

---

## Data Flow and Artifacts

Quick Mode generates specific artifacts within the `.planning/` directory. Unlike phases, these are not indexed in `ROADMAP.md` but are recorded in `STATE.md` [commands/gsd/quick.md:162-166]().

### Artifact Organization

- **Directory:** `.planning/quick/${quick_id}-${slug}/` [workflows/quick.md:197-199]().
- **Plan:** `PLAN.md` (Generated by `gsd-planner`).
- **Results:** `SUMMARY.md` (Generated by `gsd-executor`).
- **Research:** `RESEARCH.md` (Generated if `$RESEARCH_MODE` is active) [workflows/quick.md:111-121]().

### State Management Mapping

The orchestrator bridges the natural language task description to structured code entities and state updates.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'Fix CSS in navbar'"]
        Decision["'Use flexbox'"]
    end

    subgraph "Code Entity Space"
        SDK["gsd-sdk"]
        StateMD["STATE.md"]
        QuickDir[".planning/quick/"]
        
        Input -->|init.quick| SDK
        SDK -->|mkdir| QuickDir
        Decision -->|record| StateMD
    end

    subgraph "Agent Space"
        Planner["gsd-planner"]
        Executor["gsd-executor"]
        
        QuickDir -->|PLAN.md| Planner
        Planner -->|write| QuickDir
        QuickDir -->|SUMMARY.md| Executor
        Executor -->|update table| StateMD
    end
```

Sources: [workflows/quick.md:2-3](), [workflows/quick.md:141-149](), [workflows/quick.md:197-199]()

---

## Session Management Subcommands

The `/gsd:quick` command provides built-in tools for managing multiple ad-hoc tasks [commands/gsd/quick.md:35-39]().

| Subcommand | Action | Security/Implementation |
| :--- | :--- | :--- |
| `list` | Lists all quick tasks with their current status (`complete ✓`, `in-progress`, `abandoned`) | Sanitizes directory names to strip ANSI and non-printable chars [commands/gsd/quick.md:83-84](). |
| `status <slug>` | Displays the plan, status from `SUMMARY.md`, and last action for a specific task | Uses `gsd-sdk query frontmatter.get` to read status safely [commands/gsd/quick.md:117](). |
| `resume <slug>` | Reloads the context and spawns the executor to continue an interrupted task | Sanitizes slugs to `[a-z0-9-]` and rejects path traversal [commands/gsd/quick.md:60](). |

Sources: [commands/gsd/quick.md:62-151]()

---

## Composable Flags

Flags can be combined (e.g., `/gsd:quick --discuss --research --validate`) to increase the rigor of the task execution [workflows/quick.md:12-13]().

### `--discuss`
Initiates a lightweight discussion phase. The orchestrator identifies "gray areas" and captures decisions in `CONTEXT.md` so the planner treats them as locked [workflows/quick.md:8-9]().

### `--research`
Spawns a focused `gsd-phase-researcher` agent before planning to investigate technical approaches or library options [workflows/quick.md:10-11]().

### `--validate`
Enables plan-checking (max 2 iterations) and post-execution verification only. This ensures the plan meets GSD quality standards and that the results are verified against the original intent [workflows/quick.md:6-7]().

### `--full`
Enables the complete quality pipeline: discussion, research, plan-checking, and verification. It is functionally equivalent to passing all three granular flags [workflows/quick.md:4-5]().

Sources: [workflows/quick.md:4-13](), [commands/gsd/quick.md:25-33]()

---

## Technical Implementation Details

### Initialization and Validation
The workflow calls `gsd-sdk query init.quick "$DESCRIPTION"` [workflows/quick.md:141](). This function resolves models, generates IDs, and verifies that `planning_exists` is true—Quick Mode requires an active project context even if it doesn't modify the roadmap [workflows/quick.md:141-149]().

### Branching and Submodules
If a `branch_name` is provided, the orchestrator checks it out before work begins [workflows/quick.md:174-178](). If the project contains git submodules, worktree isolation is automatically disabled to prevent silent corruption of submodule state [workflows/quick.md:155-162](). A fail-loud commit-time guard is used: if the executor stages any path that falls inside `SUBMODULE_PATHS`, it must abort the commit [workflows/quick.md:158-163]().

### Routing and Thresholds
The executor uses `workflow.inline_plan_threshold` (default: 2) [get-shit-done/references/planning-config.md:39](). If a quick task results in a plan with fewer than this many tasks, it executes "inline" in the main context to save token overhead and preserve prompt cache [get-shit-done/workflows/execute-plan.md:80-82]().

Sources: [workflows/quick.md:141-178](), [get-shit-done/workflows/execute-plan.md:80-82](), [workflows/quick.md:155-163](), [get-shit-done/references/planning-config.md:39]()

---

# Page: Git Integration and Branching

# Git Integration and Branching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/fix-3129-validate-commit-bypass.md](.changeset/fix-3129-validate-commit-bypass.md)
- [.changeset/portable-bash-shebang-hooks.md](.changeset/portable-bash-shebang-hooks.md)
- [.changeset/typed-rivers-flow.md](.changeset/typed-rivers-flow.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [hooks/gsd-phase-boundary.sh](hooks/gsd-phase-boundary.sh)
- [hooks/gsd-session-state.sh](hooks/gsd-session-state.sh)
- [hooks/gsd-validate-commit.sh](hooks/gsd-validate-commit.sh)
- [hooks/lib/git-cmd.js](hooks/lib/git-cmd.js)
- [tests/bug-1834-sh-hooks-installed.test.cjs](tests/bug-1834-sh-hooks-installed.test.cjs)
- [tests/bug-2136-sh-hook-version.test.cjs](tests/bug-2136-sh-hook-version.test.cjs)
- [tests/bug-2916-handle-branching-default-base.test.cjs](tests/bug-2916-handle-branching-default-base.test.cjs)
- [tests/bug-3129-validate-commit-git-bypass.test.cjs](tests/bug-3129-validate-commit-git-bypass.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/quick-branching.test.cjs](tests/quick-branching.test.cjs)
- [tests/qwen-install.test.cjs](tests/qwen-install.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



**Purpose**: This document explains GSD's Git integration features, including atomic commit patterns, commit message conventions, branching strategies (none, phase, milestone), and the technical implementation of Git operations used across the GSD toolchain.

---

## Overview

GSD integrates deeply with Git to automate commits reflecting meaningful project progress and to provide flexible branching workflows tailored for spec-driven AI development. The foundational principle is to **commit outcomes, not process** — ensuring the Git history reads as a coherent changelog of shipped features, avoiding noisy AI planning activity logs.

The Git integration covers these primary phases:

1. **Initialization**: Commit project setup artifacts such as project brief and roadmap.
2. **Execution**: Automated atomic commits for each task completion within a phase plan.
3. **Finalization**: Metadata commits marking plan completion, status updates, verification, and milestone archiving.

This tight Git coupling allows GSD to track progress, rollback changes granularly, and enable AI agents to use the commit log as a trusted source of truth.

Sources: [get-shit-done/references/git-integration.md:1-33](), [get-shit-done/bin/gsd-tools.cjs:26-27]()

---

## Git Configuration and Initialization

GSD's Git behavior is configured via `.planning/config.json`. When executing in a directory lacking a Git repository, GSD auto-initializes git (`git init`) to ensure version control is always enabled in projects.

### Core Configuration Fields

| Setting | Description | Source Reference |
|---------|-------------|------------------|
| `git.branching_strategy` | Defines the branch creation approach: `none` (default), `per-phase`, or `per-milestone`. | [tests/core.test.cjs:89-93]() |
| `planning.commit_docs` | Boolean flag indicating if `.planning/` files are tracked in Git (default: `true`). | [tests/core.test.cjs:68-68]() |
| `sub_repos` | List of subdirectories to detect independent Git repos within complex monorepos. Commits are routed accordingly. | [get-shit-done/bin/lib/core.cjs:52-67]() |

The `gsd-tools commit` CLI command (and its SDK equivalent) abstracts Git staging and commit creation ensuring artifacts are committed atomically and with standardized messages.

Sources: [get-shit-done/bin/lib/core.cjs:52-67](), [tests/core.test.cjs:89-93](), [get-shit-done/references/git-integration.md:26-33]()

---

## Atomic Commit Patterns

GSD enforces **Per-Task Commits** for fine-grained Git history discipline. This enables:

- Use of `git bisect` for troubleshooting.
- Reliable session recovery after interruptions.
- AI agents to reference commit history as project context.

### Commit Points and Formats

| Event | Should Commit? | Commit Message Pattern | Details |
|-------|----------------|-----------------------|---------|
| **Project Initialization** | Yes | `docs: initialize [project-name] ([N] phases)` | Captures early roadmap and project metadata. |
| **Task Completion** | Yes | `{type}({phase}-{plan}): {task-name}` | `type` = `feat`, `fix`, `refactor`, etc.; active phase and plan info included. |
| **Plan Completion** | Yes | `docs({phase}-{plan}): complete [plan-name] plan` | Marks plan finalization. |
| **Work In Progress (WIP) Handoff** | Yes | `wip: [phase-name] paused at task [X]/[Y]` | Signals manual pause for resumption later. |

The commit messages follow a **Conventional Commits-inspired** format, allowing semantic parsing and tooling support. Typical types include:

- `feat`: Feature additions.
- `fix`: Bug fixes.
- `test`: Test-only changes.
- `refactor`: Code restructuring.
- `chore`: Tooling or dependency updates.
- `docs`: Updates to planning or documentation files.

### Commit Hook Validation

If enabled, the community `gsd-validate-commit.sh` Git hook validates commit messages for Conventional Commit compliance (type prefix and message length <= 72 chars), blocking commits that violate conventions to maintain disciplined history.

```mermaid
sequenceDiagram
    participant Executor as gsd-executor
    participant Tools as gsd-tools (commit)
    participant Hook as gsd-validate-commit.sh
    participant Git as Git

    Note over Executor: Task completed and verified
    Executor->>Tools: commit "{type}({phase}-{plan}): {task}" --files [f1, f2]
    Tools->>Git: git add [f1, f2]
    Tools->>Git: git commit -m "{message}"
    Git->>Hook: Trigger pre-commit
    Hook->>Hook: Validate message pattern ^(feat|fix|docs|...)(.+):
    alt Valid commit message
        Hook-->>Git: exit 0 (allow commit)
        Git-->>Tools: Commit successful
    else Invalid commit message
        Hook-->>Git: exit 2 (abort commit)
        Git-->>Tools: Commit rejected with error
    end
```

Sources: [get-shit-done/references/git-integration.md:59-141](), [hooks/gsd-validate-commit.sh:33-54](), [get-shit-done/bin/gsd-tools.cjs:26-27]()

---

## Branching Strategies

GSD supports three configurable branching modes, selectable by setting `git.branching_strategy` in configuration:

### 1. `none` (Default)

- All work is committed on the current branch without creating new branches.
- Ideal for fast installs or simpler workflows.

### 2. `per-phase`

- Creates a dedicated branch per phase, e.g., `gsd/phase-01-foundation`.
- Decimal phases (e.g., 06.1) accept suffixes for urgent fixes or gap closure.
- Branch names follow a templated pattern using `phase_branch_template` from config for customization.

### 3. `per-milestone`

- Creates a single long-lived branch per milestone, e.g. `gsd/v1.0-mvp`.
- All phases within the milestone commit to that branch.
- Milestone branch templates can be customized via `milestone_branch_template`.

This branching flexibility supports projects of varying complexity, allowing teams to isolate work or consolidate commits by development phases or delivery milestones.

Sources: [tests/core.test.cjs:89-93](), [get-shit-done/bin/lib/core.cjs:52-67]()

---

## Technical Implementation Details

### Multi-Repository Support

In some setups, `.planning/` directory lives at the project root but source code spans multiple Git sub-repositories (e.g., `backend/`, `frontend/`). GSD scans using the `detectSubRepos(cwd)` function to detect such child repos with `.git` subdirectories and supports routing commits to these appropriately.

When the `commit-to-subrepo` command is used, GSD interns the file paths to determine target subrepo and executes Git commands in those repositories, ensuring consistent versioning across polyrepo layouts.

### State and Roadmap Synchronization with Git

The `STATE.md`, `ROADMAP.md`, and other planning artifacts form the project state and progress source-of-truth. GSD updates these files atomically using helper commands in `gsd-tools` such as:

- `state update` and `state patch` for safe concurrent updates.
- Verification of roadmap consistency and milestone status before Git commits.

These commands ensure that the planning state remains aligned with the actual version history, avoiding drift and enabling project audits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PLAN_MD["PLAN.md (tasks & metadata)"]
        SUMMARY_MD["SUMMARY.md (phase outcomes)"]
    end

    subgraph "Code Entity Space (gsd-tools.cjs)"
        CMD_STATE_UP["cmdStateUpdate()"]
        CMD_COMMIT["cmdCommit()"]
        CMD_COMMIT_SUBREPO["cmdCommitToSubrepo()"]
    end

    subgraph "Git System"
        GIT_ADD["git add <files>"]
        GIT_COMMIT["git commit -m <message>"]
        GIT_COMMIT_SUB["git -C <subrepo> commit"]
    end

    PLAN_MD --> CMD_STATE_UP
    SUMMARY_MD --> CMD_COMMIT
    CMD_STATE_UP --> CMD_COMMIT
    CMD_COMMIT --> GIT_ADD
    CMD_COMMIT --> GIT_COMMIT
    CMD_COMMIT_SUBREPO --> GIT_COMMIT_SUB
```

Sources: [get-shit-done/bin/lib/core.cjs:52-67](), [get-shit-done/bin/lib/state.cjs:145-177](), [get-shit-done/bin/gsd-tools.cjs:26-27]()

---

## Anti-Patterns for Git Commits

GSD defines some explicit anti-patterns to preserve the clarity of the Git history:

- **Do not commit** intermediate or exploratory artifacts such as `RESEARCH.md`, `DISCOVERY.md`, and work-in-progress `PLAN.md` files.
- Avoid committing minor roadmap corrections or planning tweaks that do not represent delivered progress or code changes.
- Commit only working code aligned with a task, final summaries, and initialization documents to keep history meaningful.

This helps maintain the Git log as a reliable narrative of project milestones and concrete deliverables.

Sources: [get-shit-done/references/git-integration.md:212-228]()

---

# Summary

The GSD Git integration supports precise atomic commits that mirror tasks and plans, conventional commit message patterns for clarity and tooling, and configurable branching strategies to accommodate different team workflows. Technical implementation empowers multi-repo support, atomic state updates, and automated validation of commit quality. These mechanisms collectively enable GSD to provide a clean, informative, and robust version history that guides autonomous, spec-driven software development.

---

# References

- [get-shit-done/references/git-integration.md:1-141]()
- [get-shit-done/bin/lib/core.cjs:52-67]()
- [get-shit-done/bin/lib/state.cjs:145-177]()
- [get-shit-done/bin/gsd-tools.cjs:20-30,26-30]()
- [tests/core.test.cjs:89-93]()
- [hooks/gsd-validate-commit.sh:33-54]()

---

# Page: Brownfield Projects

# Brownfield Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)

</details>



## Purpose and Scope

This page explains how to integrate GSD into existing codebases (brownfield projects). It covers codebase analysis via `/gsd:map-codebase`, pattern extraction, incremental remapping, and integrating existing code context into the GSD development lifecycle.

For creating new projects from scratch, see [Getting Started](). For the overall project initialization workflow, see [Development Lifecycle]().

---

## Overview

Brownfield integration allows GSD to analyze an existing codebase before starting a new milestone or feature. The system extracts architectural patterns, tech stack details, coding conventions, and technical debt, then stores this in structured documents. This ensures that new work aligns with existing patterns rather than introducing inconsistencies.

**Key workflow:**
1. Run `/gsd:map-codebase` to analyze existing code [get-shit-done/workflows/map-codebase.md:1-3]().
2. Parallel `gsd-codebase-mapper` agents investigate specific focus areas (tech, arch, quality, concerns) [get-shit-done/workflows/map-codebase.md:139-200]().
3. Results are stored in the `.planning/codebase/` folder as 7 structured documents [get-shit-done/workflows/map-codebase.md:6-7]().
4. Subsequent commands like `/gsd:new-project` or `/gsd:new-milestone` load this context to inform requirements and roadmaps [get-shit-done/workflows/map-codebase.md:77-78](), [get-shit-done/workflows/new-milestone.md:3-5]().

**Sources:** [get-shit-done/workflows/map-codebase.md:1-26](), [agents/gsd-codebase-mapper.md:14-23](), [get-shit-done/workflows/new-milestone.md:1-5]()

---

## The `/gsd:map-codebase` Command

### Command Logic
The mapping process is designed to be non-destructive and context-aware. It uses the `gsd-tools.cjs` utility (via the SDK) to initialize the environment and detect existing maps.

1. **Path Parsing:** Supports an optional `--paths <p1,p2>` flag for **incremental-remap mode**. This restricts exploration to specific subtrees and stamps the `last_mapped_commit` into frontmatter [get-shit-done/workflows/map-codebase.md:30-43]().
2. **Check Existing:** If `.planning/codebase/` already exists, the orchestrator offers to **Refresh** (delete and remap), **Update** (keep existing, update specific docs), or **Skip** [get-shit-done/workflows/map-codebase.md:81-104]().
3. **Initialization:** Calls `gsd-sdk query init.map-codebase` to extract `mapper_model`, `existing_maps`, and `subagent_timeout` [get-shit-done/workflows/map-codebase.md:72-78]().
4. **Runtime Detection:** The orchestrator checks for `Agent` tool availability. If missing, it falls back to sequential mapping in-context [get-shit-done/workflows/map-codebase.md:129-136]().
5. **Parallel Spawning:** If supported, 4 parallel `gsd-codebase-mapper` agents are spawned with `run_in_background=true` [get-shit-done/workflows/map-codebase.md:139-144]().

**Sources:** [get-shit-done/workflows/map-codebase.md:28-144](), [get-shit-done/bin/lib/config.cjs:156-175]()

---

## Parallel Analysis Architecture

### Diagram: Codebase Mapping Data Flow
This diagram shows how the `gsd-codebase-mapper` agents bridge the "Code Entity Space" (files on disk) to the "Natural Language Space" (GSD documentation).

```mermaid
graph TB
    subgraph "Natural Language Space (Orchestrator)"
        CMD["/gsd:map-codebase"]
        WORKFLOW["workflows/map-codebase.md"]
        SUMM["Mapping Summary"]
    end

    subgraph "Parallel Agent Execution"
        A1["gsd-codebase-mapper Focus: tech"]
        A2["gsd-codebase-mapper Focus: arch"]
        A3["gsd-codebase-mapper Focus: quality"]
        A4["gsd-codebase-mapper Focus: concerns"]
    end

    subgraph "Code Entity Space (.planning/codebase/)"
        STACK["STACK.md<br/>INTEGRATIONS.md"]
        ARCH["ARCHITECTURE.md<br/>STRUCTURE.md"]
        CONV["CONVENTIONS.md<br/>TESTING.md"]
        CONC["CONCERNS.md"]
    end

    CMD --> WORKFLOW
    WORKFLOW -- "Agent(subagent_type='gsd-codebase-mapper')" --> A1
    WORKFLOW -- "Agent(subagent_type='gsd-codebase-mapper')" --> A2
    WORKFLOW -- "Agent(subagent_type='gsd-codebase-mapper')" --> A3
    WORKFLOW -- "Agent(subagent_type='gsd-codebase-mapper')" --> A4

    A1 -- "Write" --> STACK
    A2 -- "Write" --> ARCH
    A3 -- "Write" --> CONV
    A4 -- "Write" --> CONC

    A1 -. "Confirmation" .-> SUMM
    A2 -. "Confirmation" .-> SUMM
    A3 -. "Confirmation" .-> SUMM
    A4 -. "Confirmation" .-> SUMM
```
**Sources:** [get-shit-done/workflows/map-codebase.md:139-213](), [agents/gsd-codebase-mapper.md:14-23]()

### Agent Specializations
Each `gsd-codebase-mapper` instance is given a specific focus to ensure depth and prevent token contamination [get-shit-done/workflows/map-codebase.md:146-200]():

| Agent Focus | Responsibilities | Target Documents |
|:---|:---|:---|
| **tech** | Languages, runtimes, frameworks, external APIs, databases [agents/gsd-codebase-mapper.md:18]() | `STACK.md`, `INTEGRATIONS.md` |
| **arch** | Patterns, layers, entry points, directory layout [agents/gsd-codebase-mapper.md:19]() | `ARCHITECTURE.md`, `STRUCTURE.md` |
| **quality** | Code style, naming, error handling, testing patterns [agents/gsd-codebase-mapper.md:20]() | `CONVENTIONS.md`, `TESTING.md` |
| **concerns** | Tech debt, security risks, performance bottlenecks, fragile areas [agents/gsd-codebase-mapper.md:21]() | `CONCERNS.md` |

**Sources:** [get-shit-done/workflows/map-codebase.md:146-200](), [agents/gsd-codebase-mapper.md:14-23]()

---

## Codebase Map Artifacts

The output of the mapping process is a set of structured markdown files in `.planning/codebase/` [get-shit-done/workflows/map-codebase.md:110-125]().

### 1. STACK.md (Technology Focus)
Captures the execution foundation.
*   **Discovery:** Agents inspect `package.json`, `requirements.txt`, `Cargo.toml`, etc. [agents/gsd-codebase-mapper.md:115-119]().
*   **Runtime:** Identifies environment via `.nvmrc`, `.python-version`, or `tsconfig.json` [agents/gsd-codebase-mapper.md:122]().
*   **External APIs:** Greps for SDK imports like `stripe`, `supabase`, or `aws` [agents/gsd-codebase-mapper.md:125-127]().

### 2. STRUCTURE.md (Architecture Focus)
Documents physical organization.
*   **Directory Layout:** Maps top-level directories while ignoring `node_modules` or `.git` [agents/gsd-codebase-mapper.md:131-132]().
*   **Entry Points:** Locates `src/index.*`, `src/main.*`, `app/page.*` [agents/gsd-codebase-mapper.md:135]().
*   **Placement Logic:** Answers "where do I put this?" for new code [agents/gsd-codebase-mapper.md:70]().

### 3. CONCERNS.md (Concerns Focus)
Surfaces actionable warnings for future planning.
*   **Tech Debt:** Identified via `TODO`, `FIXME`, `HACK`, or `XXX` comments [agents/gsd-codebase-mapper.md:157-158]().
*   **Complexity:** Detects large files via `wc -l` and empty stubs/returns [agents/gsd-codebase-mapper.md:160-164]().
*   **Guidance:** Informs future phases on what to refactor or avoid [agents/gsd-codebase-mapper.md:68]().

**Sources:** [agents/gsd-codebase-mapper.md:88-169](), [get-shit-done/workflows/map-codebase.md:110-125]()

---

## Integration with Milestone Lifecycle

Once a codebase is mapped, GSD uses this context to bootstrap new work. The `gsd-roadmapper` uses these findings to ensure requirements map to the existing tech stack [agents/gsd-roadmapper.md:15-21]().

### Diagram: Research and Roadmapping Flow
This diagram illustrates how brownfield research informs the transition from "What to build" to "How to build it" using GSD's specialized agents.

```mermaid
graph LR
    subgraph "Research Agents"
        PR["gsd-project-researcher"]
        CM["gsd-codebase-mapper"]
    end

    subgraph "Synthesis & Planning"
        RS["gsd-research-synthesizer"]
        RM["gsd-roadmapper"]
    end

    subgraph "Planning Artifacts"
        ROADMAP["ROADMAP.md"]
        REQ["REQUIREMENTS.md"]
    end

    CM -- "Writes .planning/codebase/" --> RS
    PR -- "Writes .planning/research/" --> RS
    RS -- "Produces SUMMARY.md" --> RM
    RM -- "Validates Requirement Coverage" --> REQ
    RM -- "Derives Success Criteria" --> ROADMAP
```
**Sources:** [agents/gsd-research-synthesizer.md:15-33](), [agents/gsd-roadmapper.md:15-44](), [agents/gsd-project-researcher.md:14-33]()

### Key Integration Points:
*   **Requirement Traceability:** Every requirement must map to exactly one phase [agents/gsd-roadmapper.md:95-102]().
*   **Incremental Drift Detection:** The `/gsd:execute-phase` workflow can trigger incremental remapping when codebase drift is detected [get-shit-done/workflows/map-codebase.md:31-33]().
*   **Project Skills:** Agents check `.claude/skills/` or `.agents/skills/` to apply project-specific patterns and conventions during mapping and planning [agents/gsd-codebase-mapper.md:31-38](), [agents/gsd-roadmapper.md:28-34]().
*   **Milestone Transitions:** When starting a new milestone in a brownfield project, `/gsd:new-milestone` loads existing `PROJECT.md`, `MILESTONES.md`, and `STATE.md` to maintain continuity [get-shit-done/workflows/new-milestone.md:22-33]().

**Sources:** [get-shit-done/workflows/new-milestone.md:1-33](), [agents/gsd-codebase-mapper.md:29-38](), [agents/gsd-roadmapper.md:28-34]()

---

## Best Practices for Brownfield Integration

| Practice | Implementation |
|:---|:---|
| **Initial Mapping** | Run `/gsd:map-codebase` before starting a new project in an existing repo [get-shit-done/workflows/map-codebase.md:1-3](). |
| **Incremental Updates** | Use the `--paths` flag to refresh specific subtrees after significant refactors [get-shit-done/workflows/map-codebase.md:30-49](). |
| **File Path Precision** | Ensure mapper agents use actual backticked file paths (e.g. `src/services/user.ts`) for direct navigation [agents/gsd-codebase-mapper.md:77-78](). |
| **Tech Stack Rationale** | Use the `gsd-project-researcher` to document *why* certain tech was chosen based on the ecosystem [agents/gsd-project-researcher.md:32](). |
| **Skill-Aware Mapping** | Leverage project-specific skills to surface architecture patterns in the codebase map [agents/gsd-codebase-mapper.md:31-38](). |

**Sources:** [get-shit-done/workflows/map-codebase.md:50-70](), [agents/gsd-codebase-mapper.md:60-85](), [agents/gsd-project-researcher.md:58-83]()

---

# Page: Auto-Advance and Workflow Chaining

# Auto-Advance and Workflow Chaining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/autonomous.md](commands/gsd/autonomous.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/autonomous-smart-discuss.md](get-shit-done/references/autonomous-smart-discuss.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/copilot-instructions.md](get-shit-done/templates/copilot-instructions.md)
- [get-shit-done/workflows/autonomous.md](get-shit-done/workflows/autonomous.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/do.md](get-shit-done/workflows/do.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/help.md](get-shit-done/workflows/help.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [tests/autonomous-decomposition.test.cjs](tests/autonomous-decomposition.test.cjs)
- [tests/autonomous-interactive.test.cjs](tests/autonomous-interactive.test.cjs)
- [tests/autonomous-to-flag.test.cjs](tests/autonomous-to-flag.test.cjs)
- [tests/bug-2643-skill-frontmatter-name.test.cjs](tests/bug-2643-skill-frontmatter-name.test.cjs)
- [tests/copilot-install.test.cjs](tests/copilot-install.test.cjs)
- [tests/kilo-install.test.cjs](tests/kilo-install.test.cjs)
- [tests/multi-runtime-select.test.cjs](tests/multi-runtime-select.test.cjs)
- [tests/path-replacement.test.cjs](tests/path-replacement.test.cjs)

</details>



## Purpose and Scope

This document explains GSD's auto-advance and workflow chaining features, which allow the system to transition automatically between development stages (e.g., `discuss-phase` → `plan-phase` → `execute-phase` → `verify-work`). It details the implementation of the `--auto` flag, the session-based `workflow._auto_chain_active` state, the use of the `Skill` tool for flat orchestration, and the role of the `--no-transition` flag in maintaining control flow.

---

## Overview

Auto-advance eliminates manual command invocation between workflow stages. Instead of running `/gsd:discuss-phase 3`, waiting for completion, then manually running `/gsd:plan-phase 3`, the user provides the `--auto` flag. The orchestrator then manages the transition between agents and workflows by invoking downstream skills directly.

### Auto-Advance Chain Flow

```mermaid
graph TB
    User["User invocation<br/>/gsd:discuss-phase 3 --auto"]
    
    DiscussWF["discuss-phase.md<br/>workflow execution"]
    DiscussCheck{"Step: initialize<br/>Auto-Advance Check<br/>[discuss-phase.md:146-160]"}
    
    PlanSkill["Skill tool invocation<br/>gsd-plan-phase 3 --auto"]
    PlanWF["plan-phase.md<br/>workflow execution"]
    PlanCheck{"Step: auto_advance_check<br/>[plan-phase.md:579-612]"}
    
    ExecuteSkill["Skill tool invocation<br/>gsd-execute-phase 3<br/>--auto --no-transition"]
    ExecuteWF["execute-phase.md<br/>workflow execution"]
    ExecuteVerify["Step: verify_phase_goal<br/>[execute-phase.md:331-392]"}
    ExecuteOffer{"Step: offer_next<br/>[execute-phase.md:415-476]"}
    
    TransitionInline["transition.md<br/>executed inline<br/>(not Task spawn)"]
    
    NextPhase["Next phase routing<br/>(manual invocation)"]
    StopGaps["Chain stops<br/>gaps_found in verification"]
    
    User --> DiscussWF
    DiscussWF --> DiscussCheck
    DiscussCheck -->|"AUTO_CHAIN=true OR<br/>--auto present"| PlanSkill
    DiscussCheck -->|"ALL false"| NextPhase
    
    PlanSkill --> PlanWF
    PlanWF --> PlanCheck
    PlanCheck -->|"AUTO_CHAIN=true OR<br/>--auto present"| ExecuteSkill
    PlanCheck -->|"ALL false"| NextPhase
    
    ExecuteSkill --> ExecuteWF
    ExecuteWF --> ExecuteVerify
    ExecuteVerify --> ExecuteOffer
    ExecuteOffer -->|"passed AND<br/>--no-transition absent"| TransitionInline
    ExecuteOffer -->|"gaps_found"| StopGaps
    
    TransitionInline --> NextPhase
```

Sources: [get-shit-done/workflows/discuss-phase.md:146-160](), [get-shit-done/workflows/execute-phase.md:415-476]()

---

## Configuration and State Flags

Mechanisms controlling auto-advance behavior differ in persistence and intent. Note that command names in code use hyphen form (e.g., `gsd-next`) for compatibility [tests/bug-2643-skill-frontmatter-name.test.cjs:11-15]().

| Flag | Type | Scope | Persistence | Purpose |
|------|------|-------|-------------|---------|
| `--auto` | CLI argument | Single invocation | None (argument) | User explicitly triggers a chain for the current run. [commands/gsd/discuss-phase.md:4-4]() |
| `--all` | CLI argument | Single invocation | None | Auto-selects all gray areas but does **not** auto-advance to planning. [get-shit-done/workflows/discuss-phase.md:21-21]() |
| `workflow.auto_advance` | `config.json` | Project-wide | Permanent | Persistent user preference to always use auto-mode. |
| `workflow._auto_chain_active` | `config.json` | Session | Ephemeral | Internal flag to ensure the chain survives context compaction. [get-shit-done/workflows/discuss-phase.md:22-22]() |
| `--chain` | CLI argument | Single invocation | None | Interactive discussion followed by automatic plan/execute. [get-shit-done/workflows/discuss-phase.md:23-23]() |

### Intent Synchronization

To prevent stale auto-chains, workflows synchronize the internal `_auto_chain_active` flag. If a command is run *without* the `--auto` or `--chain` flag, the internal state is reset to `false` [get-shit-done/workflows/discuss-phase.md:152-163]().

### Context Compaction Survival

When the AI's context window fills up, the `$ARGUMENTS` variable may be lost. GSD persists the intent to `.planning/config.json`. Subsequent steps read this disk-based state to determine if they should continue chaining [get-shit-done/workflows/discuss-phase.md:152-163]().

Sources: [get-shit-done/workflows/discuss-phase.md:21-23](), [get-shit-done/workflows/discuss-phase.md:152-163](), [commands/gsd/discuss-phase.md:4-4](), [tests/bug-2643-skill-frontmatter-name.test.cjs:11-15]()

---

## Workflow Chaining Logic

### Skill vs Task for Chaining

GSD uses the `Skill()` tool (same-session execution) rather than the `Task()` tool (sub-agent spawning) for workflow chaining. This prevents "Task Nesting," where deep stacks of agents consume excessive context.

| Tool | Nesting | Use Case |
|------|---------|----------|
| `Task()` | Deep (spawns new agent) | Used for specialized work (e.g., `gsd-planner`). [commands/gsd/discuss-phase.md:11-12]() |
| `Skill()` | Flat (same agent session) | Used for chaining commands within `autonomous` or `discuss-phase`. [get-shit-done/workflows/autonomous.md:3-3]() |

### The --no-transition Flag

The `--no-transition` flag tells execution workflows to perform work and verification but *not* to invoke the `transition.md` workflow internally [get-shit-done/workflows/transition.md:5-7](). This allows the calling orchestrator (like `/gsd:autonomous`) to maintain control over the phase advancement and decide when to move to the next roadmap item.

Sources: [get-shit-done/workflows/autonomous.md:3-3](), [get-shit-done/workflows/transition.md:5-7](), [commands/gsd/discuss-phase.md:11-12]()

---

## Autonomous Mode and Global Chaining

The `/gsd:autonomous` command provides higher-level orchestration for chaining multiple phases together. It uses `Skill()` invocations for each phase and supports specific filters to control the execution range [get-shit-done/workflows/autonomous.md:3-3]().

| Flag | Purpose | Implementation |
|------|---------|----------------|
| `--from N` | Start chain from phase N | `FROM_PHASE` filter in `autonomous.md` [get-shit-done/workflows/autonomous.md:23-25]() |
| `--to N` | Stop after phase N completes | `TO_PHASE` variable used for iteration halting [get-shit-done/workflows/autonomous.md:28-30]() |
| `--only N` | Execute only a single phase | Sets `ONLY_PHASE` and filters discovery [get-shit-done/workflows/autonomous.md:33-36]() |
| `--interactive` | Inline discussion, background execution | `INTERACTIVE` flag dispatches `Task` for plan/execute [get-shit-done/workflows/autonomous.md:38-42]() |

### Natural Language to Code Entity Bridge: Autonomous Dispatch

```mermaid
sequenceDiagram
    participant U as "User (Natural Language)"
    participant A as "get-shit-done/workflows/autonomous.md"
    participant T as "gsd-sdk query roadmap.analyze"
    participant D as "gsd-discuss-phase (Skill)"
    participant P as "gsd-plan-phase (Task)"

    U->>A: "/gsd:autonomous --interactive"
    A->>T: "gsd-sdk query roadmap.analyze"
    T-->>A: "{ phases: [...] }"
    Note over A: "Mode: INTERACTIVE=true"
    A->>D: "Skill(skill='gsd-discuss-phase', args='5')"
    Note right of D: "User answers questions inline"
    D-->>A: "CONTEXT.md Created"
    A->>P: "Task(skill='gsd-plan-phase', args='5')"
    Note over A: "Proceeds to next phase loop"
```

Sources: [get-shit-done/workflows/autonomous.md:19-42](), [get-shit-done/workflows/autonomous.md:85-88](), [get-shit-done/workflows/autonomous.md:200-210](), [tests/autonomous-interactive.test.cjs:76-80]()

---

## Checkpoint Handling in Auto-Mode

During execution, workflows may encounter checkpoints. Auto-mode (`--auto`) modifies behavior to ensure non-blocking progress:

1.  **Context Reuse**: If `has_context` is true, the system skips discussion and uses existing context [get-shit-done/workflows/autonomous.md:177-181]().
2.  **Skip Discuss**: If `workflow.skip_discuss` is `true`, the system uses the roadmap goal as the spec directly [get-shit-done/workflows/autonomous.md:188-195]().
3.  **Handoff Restoration**: The `resume-project` workflow checks for `HANDOFF.json` or `.continue-here` files to restore mid-plan state [get-shit-done/workflows/resume-project.md:66-70]().

### Natural Language to Code Entity Bridge: Resumption Flow

```mermaid
graph LR
    subgraph "Resumption Sources (Code Entities)"
        H["HANDOFF.json"]
        C[".continue-here*.md"]
        I["agent-history.json"]
    end

    subgraph "Logic (resume-project.md)"
        INIT["gsd-sdk query init.resume"]
        CHECK["Step: check_incomplete_work"]
        NEXT["Step: determine_next_action"]
    end

    INIT --> CHECK
    CHECK --> H
    CHECK --> C
    CHECK --> I
    H --> NEXT
    C --> NEXT
    I --> NEXT
```

Sources: [get-shit-done/workflows/resume-project.md:23-27](), [get-shit-done/workflows/resume-project.md:63-83](), [get-shit-done/workflows/resume-project.md:156-160]()

---

## Milestone Boundaries and Quality Gates

The auto-advance chain respects milestone boundaries and quality gates.

1.  **Verification Debt**: The `transition.md` workflow scans for outstanding items in `*-UAT.md` or `*-VERIFICATION.md` before advancing [get-shit-done/workflows/transition.md:82-86]().
2.  **Milestone Readiness**: Before closing a milestone, `complete-milestone.md` performs an `audit-open` check via the SDK to ensure no pending debug or quick tasks remain [get-shit-done/workflows/complete-milestone.md:43-45]().
3.  **Halt on Incomplete Plans**: If plans are missing summaries, the `transition.md` workflow triggers a safety rail prompt even in auto-mode [get-shit-done/workflows/transition.md:126-130]().

Sources: [get-shit-done/workflows/transition.md:82-86](), [get-shit-done/workflows/complete-milestone.md:43-45](), [get-shit-done/workflows/transition.md:126-130]()

---

# Page: Test-Driven Development (TDD)

# Test-Driven Development (TDD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



**Purpose:** This document explains GSD's Test-Driven Development (TDD) workflow, including when to create `type: tdd` plans, the RED-GREEN-REFACTOR execution cycle, and how TDD plans differ from standard `type: execute` plans. For general plan structure and frontmatter fields, see [PLAN.md Format](). For plan execution mechanics, see [Execute Phase Workflow]().

**Scope:** Covers TDD plan structure, execution flow, commit patterns, test framework setup, and the decision criteria for choosing TDD vs standard plans. Does not cover general plan creation (see [Plan Phase Workflow]()) or executor agent internals (see [gsd-executor]()).

---

## Overview

TDD in GSD is **design-focused, not coverage-focused**. The RED-GREEN-REFACTOR cycle encourages behavior-first thinking, producing cleaner interfaces and more testable code. The TDD process uses dedicated `type: tdd` plans to maintain full context visibility throughout the multiple execution cycles, increasing reliability and quality of delivered code. [get-shit-done/references/tdd.md:1-7]()

**Core principle:** If you can specify behavior as `expect(fn(input)).toBe(output)` prior to implementing `fn`, TDD is beneficial for improving outcomes. [get-shit-done/references/tdd.md:4-5]()

**Key architectural note:** TDD work is heavier than standard tasks and involves multiple execution passes (RED → GREEN → REFACTOR), each including file operations, test execution, and debugging. To optimize context window usage, GSD allocates each TDD feature its own plan capped at ~40% context budget, preventing plan overloading. [get-shit-done/references/tdd.md:6-7]()

---

## TDD Plan vs Standard Plan

### Type Field Comparison

| Field             | Standard Plan                   | TDD Plan                      |
|-------------------|--------------------------------|-------------------------------|
| `type`            | `execute`                      | `tdd`                         |
| Context budget    | ~50%                           | ~40% (reduced due to multi-cycle overhead) |
| Commits produced  | 1 per task (typically 2-4 total) | 2-3 per feature (RED, GREEN, REFACTOR)  |
| Task structure    | `<task type="auto">`           | `<feature>` block              |
| Scope             | Multiple tasks per plan        | Single feature through full cycle |

**Sources:** [get-shit-done/references/tdd.md:34-88](), [agents/gsd-planner.md:149](), [agents/gsd-plan-checker.md:133-138]()

### TDD Plan Structure (Code Entity Mapping)

This diagram maps the natural language TDD requirements to the specific XML blocks used in the PLAN.md file format for TDD plans:

```mermaid
graph TB
  subgraph "PLAN.md Frontmatter"
    Type["type: tdd"]
    Phase["phase: XX-name"]
    Plan["plan: NN"]
  end

  subgraph "Feature Block (<feature>)"
    Name["<name>: Feature name"]
    Files["<files>: source and test files"]
    Behavior["<behavior>: Testable expectations"]
    Impl["<implementation>: Implementation logic"]
  end

  subgraph "Execution Elements"
    Context["@file references in <context>"]
    Verification["<verification>: Test command"]
    Success["<success_criteria>: Cycle checkpoints"]
    Output["<output>: SUMMARY.md spec"]
  end

  Type --> Feature["Feature Block"]
  Feature --> Name
  Feature --> Files
  Feature --> Behavior
  Feature --> Impl

  Context -.informs.-> Feature
  Verification -.validates.-> Feature
  Success -.tracks.-> Commits["2-3 atomic commits in RED-GREEN-REFACTOR"]
  Output -.documents.-> Commits
```

**Sources:** [get-shit-done/references/tdd.md:34-88](), [agents/gsd-planner.md:132-140]()

---

## When to Use TDD

### Two TDD Patterns in GSD

GSD supports two distinct TDD usage patterns:

1. **Dedicated TDD plans** (`type: tdd`) — used for full features requiring the complete RED-GREEN-REFACTOR cycle. [get-shit-done/references/tdd.md:37-38]()
2. **Task-level TDD** using the attribute `tdd="true"` on individual tasks within a standard `type: execute` plan. [agents/gsd-executor.md:122]()

### Decision Heuristic

When choosing between TDD plan types, GSD applies the following heuristic:

```mermaid
graph TD
  Question["Can you write expect(fn input).toBe(output) BEFORE writing fn?"]
  
  Question -->|Yes| CheckScope["Is this a standalone feature?"]
  Question -->|No| StandardTask["Use standard task in execute plan"]
  
  CheckScope -->|Yes| DedicatedTDD["Create 'type: tdd' plan"]
  CheckScope -->|No| TaskLevelTDD["Use tdd='true' attribute on task"]
  
  DedicatedTDD --> TDDCandidates["Typical candidates:"]
  TaskLevelTDD --> TaskTDDCandidates["Task-level TDD applies to:"]
  
  TDDCandidates --> BusinessLogic["Business logic with defined inputs/outputs"]
  TDDCandidates --> API["API endpoints with clear request/response contracts"]
  TDDCandidates --> Transforms["Data transformation functions"]
  TDDCandidates --> Validation["Validation logic"]
  
  StandardTask --> UI["UI layout and styling"]
  StandardTask --> Config["Configuration files"]
  StandardTask --> Glue["Glue code bundling tested components"]
  StandardTask --> CRUD["Simple CRUD features"]
```

**Sources:** [get-shit-done/references/tdd.md:9-32](), [agents/gsd-executor.md:122]()

### Task-Level TDD Exceptions

Certain task types are explicitly excluded from using `tdd="true"` even if they produce code:

| Task Type                 | Reason                           |
|---------------------------|---------------------------------|
| `type="checkpoint:*"`     | Checkpoints do not produce code, only control flow. [agents/gsd-executor.md:129-131]() |
| Configuration-only files  | Lack behavioral logic to test. [get-shit-done/references/tdd.md:23]() |
| Documentation             | Non-executable content.          |
| Glue code                 | Only wires existing tested components. [get-shit-done/references/tdd.md:24]() |
| Styling-only changes      | Visual verification, not assertions. [get-shit-done/references/tdd.md:22]() |

---

## RED-GREEN-REFACTOR Cycle

### Execution Flow

The `gsd-executor` implements the RED-GREEN-REFACTOR pattern using a clear state machine over the TDD plan lifecycle:

```mermaid
stateDiagram-v2
    [*] --> RED

    state RED {
        [*] --> CreateTest
        CreateTest --> WriteTest
        WriteTest --> RunTest
        RunTest --> TestFails
        TestFails --> Commit1
        Commit1 --> [*]
    }

    RED --> GREEN

    state GREEN {
        [*] --> Implement
        Implement --> RunTest2
        RunTest2 --> TestPasses
        TestPasses --> Commit2
        Commit2 --> [*]
    }

    GREEN --> REFACTOR

    state REFACTOR {
        [*] --> CheckImprovements
        CheckImprovements --> Cleanup
        CheckImprovements --> Skip
        Cleanup --> RunTest3
        RunTest3 --> Commit3
        Commit3 --> [*]
        Skip --> [*]
    }

    REFACTOR --> [*]

    CreateTest: "Create test file"
    WriteTest: "Write test describing behavior"
    RunTest: "Run test command"
    TestFails: "Verify test FAILS"
    Commit1: "git commit: add failing test"

    Implement: "Write minimal code to pass"
    RunTest2: "Run test command"
    TestPasses: "Verify test PASSES"
    Commit2: "git commit: implement feature"

    CheckImprovements: "Obvious improvements?"
    Cleanup: "Yes: refactor"
    Skip: "No: skip"
    RunTest3: "Verify no regressions"
    Commit3: "git commit: clean up refactor"
```

**Sources:** [get-shit-done/references/tdd.md:91-113]()

### Phase Details

#### RED Phase: Write Failing Test

1. Create a test file following project conventions (e.g., `*.test.ts`, `tests/`). [get-shit-done/references/tdd.md:180-184]()
2. Write a test describing the expected behavior from the `<behavior>` element.
3. Run the test command, confirming the test fails to validate correctness of the test.
4. Commit the change with message format:  
   ``` 
   test({phase}-{plan}): add failing test for [feature]
   ```

#### GREEN Phase: Implement to Pass

1. Write minimal implementation code necessary to pass the test.
2. Run tests to confirm passing.
3. Commit with message:  
   ```
   feat({phase}-{plan}): implement [feature]
   ```

#### REFACTOR Phase: Clean Up (Optional)

1. Identify any obvious code improvements such as simplifying logic or extracting constants.
2. Apply refactoring changes and rerun tests to ensure no regressions.
3. Commit only if changes are made:  
   ```
   refactor({phase}-{plan}): clean up [feature]
   ```

---

## Test Framework Setup

If a test framework is not already set up, `gsd-executor` will initialize a minimal framework during the RED phase by detecting the project type and installing necessary dependencies:

| Project Type     | Detection File    | Test Framework | Install Command                  |
|------------------|-------------------|----------------|---------------------------------|
| Node.js          | `package.json`    | Jest           | `npm install -D jest @types/jest ts-jest` |
| Node.js (Vite)   | `package.json`    | Vitest         | `npm install -D vitest`          |
| Python           | `requirements.txt`| Pytest         | `pip install pytest`             |
| Go               | `go.mod`          | Built-in testing | No install (built-in)           |
| Rust             | `Cargo.toml`      | cargo test     | No install (built-in)            |

**Sources:** [get-shit-done/references/tdd.md:141-164]()

### Implementation vs Code Entity Space

The following diagram illustrates how `gsd-executor` interfaces with the local environment to establish the test framework and execute the TDD cycle:

```mermaid
graph LR
  Executor["gsd-executor"]

  Executor -- "Checks for" --> ProjFiles["package.json / go.mod / Cargo.toml / requirements.txt"]

  Executor -- "Runs" --> InitCmd["gsd-sdk query init.execute-phase"]

  subgraph "Infrastructure Setup"
    Install["Bash: `npm install` / `pip install` / cargo"]
    Config["Write config files (jest.config.js, pytest.ini, etc.)"]
  end

  Executor -- "Triggers" --> Install
  Executor -- "Triggers" --> Config

  subgraph "Execution Cycle"
    TestFile["Test files (*.test.ts, test_*.py, etc.)"]
    SourceFile["Source files (*.ts, *.py, etc.)"]
  end

  Executor -- "Writes" --> TestFile
  Executor -- "Writes" --> SourceFile
  Executor -- "Runs" --> TestRunner["Runs tests: npm test, pytest, go test"]

```

**Sources:** [get-shit-done/workflows/execute-plan.md:19-25](), [get-shit-done/references/tdd.md:141-186]()

---

## Context Budget Optimization

TDD plans are optimized for **lower context usage** compared to standard plans, as the multi-cycle workflow requires repeated tool usage (Read, Write, Bash):

**Context consumption phases:**  
- **RED:** Reading source code, writing tests, analyzing failing test output.  
- **GREEN:** Re-reading tests and source, writing implementation, debugging cycles.  
- **REFACTOR:** Final code cleanup and regression verification.

**Rule:** Each TDD plan covers a single feature from start to finish within ~40-50% of the context window to maintain quality and avoid degradation in prompt performance. [agents/gsd-planner.md:149]()

---

## Integration with GSD Workflows

### Configuration

TDD mode is controlled by the global setting `workflow.tdd_mode` in `.planning/config.json`. Users can enable or disable this mode with the `/gsd:settings` command.  
[References: get-shit-done/bin/lib/config.cjs:111](), [get-shit-done/workflows/settings.md:47]()

### Plan Creation

The `gsd-planner` consults the current workflow config and heuristics to determine if a feature should be planned as a TDD plan (`type: tdd`) or a standard plan (`type: execute`). This decision is based on the nature of the feature: business logic and API features typically use dedicated TDD plans, while UI and simple tasks use standard plans. The planner produces PLAN.md files with appropriate frontmatter and XML blocks accordingly.  
[References: agents/gsd-planner.md:23-35](), [get-shit-done/references/tdd.md:34-66](), [get-shit-done/workflows/plan-phase.md:40-44]()

### Plan Verification

`gsd-plan-checker` applies specific checks for TDD plans during pre-execution verification, focusing on task completeness and correctness of behavioral descriptions within `<feature>` blocks.  
[References: agents/gsd-plan-checker.md:133-138]()

### Verification Audit

During phase verification, `gsd-verifier` conducts **Test Quality Audits** to ensure tests meet quality criteria, including:  
- Detecting disabled tests (e.g., `it.skip`, `describe.skip`)  
- Detecting circular test dependencies (e.g., tests that import and recreate fixtures)  
- Assessing assertion strength to confirm tests do not rely solely on existence checks but validate specific outputs  
[References: tests/verify-test-quality.test.cjs:28-164]()

---

**Sources:**  
- [get-shit-done/references/tdd.md:1-7,9-32,34-88,91-113,139-164]()  
- [agents/gsd-planner.md:23-35,132-140]()  
- [agents/gsd-executor.md:122-134]()  
- [agents/gsd-plan-checker.md:133-138]()  
- [get-shit-done/workflows/plan-phase.md:40-44]()  
- [get-shit-done/bin/lib/config.cjs:111]()  
- [get-shit-done/workflows/settings.md:47]()  
- [tests/verify-test-quality.test.cjs:28-164]()

---

# Page: Model Profiles and Cost Optimization

# Model Profiles and Cost Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3643-resolve-model-claude-runtime.md](.changeset/3643-resolve-model-claude-runtime.md)
- [.changeset/fix-3509-path-spaces-test-suite.md](.changeset/fix-3509-path-spaces-test-suite.md)
- [get-shit-done/bin/lib/config.cjs](get-shit-done/bin/lib/config.cjs)
- [get-shit-done/bin/lib/model-profiles.cjs](get-shit-done/bin/lib/model-profiles.cjs)
- [get-shit-done/references/model-profile-resolution.md](get-shit-done/references/model-profile-resolution.md)
- [get-shit-done/references/model-profiles.md](get-shit-done/references/model-profiles.md)
- [get-shit-done/templates/config.json](get-shit-done/templates/config.json)
- [get-shit-done/workflows/new-milestone.md](get-shit-done/workflows/new-milestone.md)
- [get-shit-done/workflows/new-project.md](get-shit-done/workflows/new-project.md)
- [get-shit-done/workflows/settings.md](get-shit-done/workflows/settings.md)
- [sdk/src/query/config-query.test.ts](sdk/src/query/config-query.test.ts)
- [sdk/src/query/config-query.ts](sdk/src/query/config-query.ts)
- [tests/bug-2601-inherit-model-profile.test.cjs](tests/bug-2601-inherit-model-profile.test.cjs)
- [tests/bug-2803-config-get-default-flag.test.cjs](tests/bug-2803-config-get-default-flag.test.cjs)
- [tests/bug-3509-path-spaces.test.cjs](tests/bug-3509-path-spaces.test.cjs)
- [tests/config.test.cjs](tests/config.test.cjs)
- [tests/dispatcher.test.cjs](tests/dispatcher.test.cjs)
- [tests/execute-phase-wave.test.cjs](tests/execute-phase-wave.test.cjs)
- [tests/frontmatter-cli.test.cjs](tests/frontmatter-cli.test.cjs)
- [tests/model-profiles.test.cjs](tests/model-profiles.test.cjs)
- [tests/profile-output.test.cjs](tests/profile-output.test.cjs)
- [tests/profile-pipeline.test.cjs](tests/profile-pipeline.test.cjs)
- [tests/template.test.cjs](tests/template.test.cjs)

</details>



**Purpose:** Model profiles provide centralized control over which AI model each GSD agent uses, enabling you to balance quality against token costs. This page covers profile options, per-agent model assignments, override mechanisms, configuration methods, and cost optimization strategies.

**Scope:** This page focuses on model selection configuration. For agent orchestration patterns and context management, see page [3.5](). For workflow behavior toggles, see page [2.3]().

---

## Overview

GSD agents (planner, executor, researcher, verifier, etc.) can use different models based on their task complexity. Model profiles provide preset configurations that assign models to agents based on common quality/cost tradeoffs.

| Profile | Use Case | Characteristics |
|---------|----------|-----------------|
| `quality` | Maximum accuracy | Uses Opus for most agents; Sonnet for verification. |
| `balanced` | Default tradeoff | Opus for planning; Sonnet for execution and verification. |
| `budget` | Cost optimization | Sonnet for code-writing; Haiku for research and verification. |
| `adaptive` | Role-based | Opus for reasoning; Sonnet for execution; Haiku for mapping. |
| `inherit` | Runtime-specific | All agents inherit the runtime's current model selection. |

**Sources:** [get-shit-done/references/model-profiles.md:5-21](), [get-shit-done/bin/lib/model-profiles.cjs:1-13]()

---

## Model Profiles

### Profile Configurations

Each profile assigns models across agent categories. The resolution logic ensures that critical reasoning tasks (Planning) receive higher-tier models than observational tasks (Mapping).

**Natural Language Profile to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Model Profiles (.planning/config.json)"
        Quality["'quality' profile"]
        Balanced["'balanced' profile"]
        Budget["'budget' profile"]
        Adaptive["'adaptive' profile"]
        Inherit["'inherit' profile"]
    end
    
    subgraph "Agent Logic (model-catalog.cjs)"
        Planning["gsd-planner<br/>gsd-debugger"]
        Execution["gsd-executor<br/>gsd-roadmapper"]
        Verification["gsd-verifier<br/>gsd-plan-checker"]
        Mapping["gsd-codebase-mapper<br/>gsd-pattern-mapper"]
    end
    
    subgraph "Model Resolution (resolveModel)"
        Opus["'opus'"]
        Sonnet["'sonnet'"]
        Haiku["'haiku'"]
        RuntimeModel["'inherit'"]
    end
    
    Quality --> Planning
    Quality --> Execution
    
    Planning -->|quality| Opus
    Planning -->|balanced| Opus
    Planning -->|budget| Sonnet
    Planning -->|adaptive| Opus
    
    Execution -->|quality| Opus
    Execution -->|balanced| Sonnet
    Execution -->|budget| Sonnet
    Execution -->|adaptive| Sonnet
    
    Verification -->|quality| Sonnet
    Verification -->|balanced| Sonnet
    Verification -->|budget| Haiku
    Verification -->|adaptive| Sonnet
    
    Mapping -->|balanced| Haiku
    Mapping -->|adaptive| Haiku
    
    Inherit --> RuntimeModel
```

**Sources:** [get-shit-done/references/model-profiles.md:7-21](), [sdk/src/query/config-query.ts:26-34](), [get-shit-done/bin/lib/model-profiles.cjs:1-13]()

### Profile Philosophy

*   **quality**: Maximum reasoning power. Opus is used for all decision-making agents. Use when quota is available or for critical architecture work [get-shit-done/references/model-profiles.md:71-75]().
*   **balanced (default)**: Smart allocation. Opus is reserved for planning (where architecture decisions happen), while Sonnet handles execution and research [get-shit-done/references/model-profiles.md:76-81]().
*   **budget**: Minimal Opus usage. Sonnet for code-writing, Haiku for research and verification. Best for high-volume work or less critical phases [get-shit-done/references/model-profiles.md:82-86]().
*   **adaptive**: Role-based cost optimization. Uses Opus for reasoning-heavy tasks (planning, debugging), Sonnet for following instructions (execution, research), and Haiku for structured output tasks (mapping, auditing) [get-shit-done/references/model-profiles.md:87-92]().
*   **inherit**: Follows the current session model. Best when switching models interactively (e.g., OpenCode `/model`) or using non-Anthropic providers via OpenRouter/Local models [get-shit-done/references/model-profiles.md:93-98]().

---

## Per-Agent and Per-Phase Overrides

GSD provides three layers of precision for model selection, allowing users to override global profiles with specific requirements.

### Resolution Precedence (Highest to Lowest)

1.  **Per-agent `model_overrides`**: Targeted exceptions for specific agents (e.g., `gsd-codebase-mapper`). Full model IDs are accepted here [get-shit-done/references/model-profiles.md:54-57]().
2.  **Phase-type `models`**: Coarse tuning for categories of work (e.g., `planning`, `execution`, `verification`). Accepts tier aliases like `opus` or `sonnet` [get-shit-done/references/model-profiles.md:22-26]().
3.  **Profile table**: The agent's assigned model from the active `model_profile` [get-shit-done/references/model-profiles.md:58]().
4.  **Runtime default**: Fallback when no configuration is provided [get-shit-done/references/model-profiles.md:59]().

### Configuration Example
```json
{
  "model_profile": "balanced",
  "models": {
    "planning": "opus",
    "execution": "opus"
  },
  "model_overrides": {
    "gsd-codebase-mapper": "haiku"
  }
}
```

**Sources:** [get-shit-done/references/model-profiles.md:26-41](), [sdk/src/query/config-query.ts:162-174]()

---

## Dynamic Routing and Escalation

Dynamic routing allows the orchestrator to automatically escalate model quality when a subagent fails a task.

### Tier Escalation Flow
When `dynamic_routing.enabled` is `true`, agents are assigned to a default tier (`light`, `standard`, or `heavy`). If an agent fails a task, the orchestrator re-spawns it with a model from the next tier up [get-shit-done/references/model-profiles.md:136-153]().

| Tier | Agents | Escalation Path |
|------|--------|-----------------|
| `light` | Mappers, Scanners, Audits | `light` → `standard` → `heavy` |
| `standard` | Executor, Researchers, Verifier | `standard` → `heavy` |
| `heavy` | Planner, Roadmapper, Debugger | Already at top (no escalation) |

**Sources:** [get-shit-done/references/model-profiles.md:155-165](), [get-shit-done/bin/lib/model-profiles.cjs:8-10]()

---

## Model Resolution Algorithm

The `resolveModel` query handler in the SDK manages the selection logic, traversing configuration overrides before falling back to profile defaults.

**Model Resolution Data Flow**
```mermaid
graph TD
    Start["gsd-sdk query resolve-model [agent]"] --> LoadConfig["Read .planning/config.json"]
    LoadConfig --> ResolveProfile["Resolve model_profile<br/>(Default: 'balanced')"]
    
    ResolveProfile --> CheckOverride{"model_overrides[agent]?"}
    
    CheckOverride -->|Yes| UseOverride["Use Override ID"]
    CheckOverride -->|No| CheckPhase{"models[phase_type]?"}
    
    CheckPhase -->|Yes| UsePhase["Use Phase Tier"]
    CheckPhase -->|No| CheckInherit{"Profile == 'inherit'?"}
    
    CheckInherit -->|Yes| UseInherit["Use 'inherit'"]
    CheckInherit -->|No| LookupTable["Lookup MODEL_PROFILES[agent][profile]"]
    
    LookupTable --> FinalID["Return { model, profile }"]
    UseOverride --> FinalID
    UsePhase --> FinalID
    UseInherit --> FinalID
```

**Sources:** [sdk/src/query/config-query.ts:111-155](), [sdk/src/query/config-query.ts:162-174](), [get-shit-done/references/model-profiles.md:54-59]()

---

## Runtime Awareness and Non-Claude Providers

GSD supports runtime-aware model resolution to ensure that profile tiers (opus/sonnet/haiku) map to appropriate models for the specific environment.

### Runtime Mapping
When a `runtime` is specified in the configuration, GSD maps the abstract tiers to runtime-native model IDs. For example, on `codex`, `opus` resolves to `gpt-5.4` [get-shit-done/workflows/settings.md:67-71]().

### Non-Anthropic Providers (OpenRouter, Local)
If using Claude Code with OpenRouter or local models, the `inherit` profile is recommended. This prevents GSD from calling Anthropic models for subagents, which could incur unexpected costs [get-shit-done/references/model-profiles.md:119-135]().

### Non-Claude Runtimes (Codex, OpenCode, Gemini)
For non-Claude runtimes, the installer typically sets `resolve_model_ids: "omit"`. This results in an empty model parameter for all agents, causing them to use the runtime's default model [get-shit-done/references/model-profiles.md:99-102](). Users can still assign specific models via `model_overrides` using IDs recognized by that runtime [get-shit-done/references/model-profiles.md:103-118]().

---

## Cost Optimization Strategies

### Selective Reasoning Tiers
Planning involves architecture decisions and task design, where model quality has the highest impact; hence `gsd-planner` defaults to `opus` in the `balanced` profile [get-shit-done/references/model-profiles.md:77-78](). Conversely, `gsd-executor` follows explicit instructions from `PLAN.md` and can effectively use `sonnet` [get-shit-done/references/model-profiles.md:79]().

### Interactive Configuration
Users can tune model tiers via the `/gsd:settings` command. For non-Claude runtimes, GSD provides specific guidance on how tiers resolve to runtime-native models [get-shit-done/workflows/settings.md:63-77]().

**Sources:** [get-shit-done/workflows/settings.md:106-118](), [get-shit-done/bin/lib/config.cjs:156-170]()

### Workflow Toggles
Costs are further optimized by disabling entire agent workflows in `config.json`, such as `workflow.research`, `workflow.plan_check`, or `workflow.verifier`.

**Sources:** [get-shit-done/bin/lib/config.cjs:172-175](), [get-shit-done/workflows/settings.md:39-41]()

---

## Configuration Reference

### config.json Fields
| Setting | Type | Options | Default | Description |
|---------|------|---------|---------|-------------|
| `model_profile` | string | `quality`, `balanced`, `budget`, `adaptive`, `inherit` | `balanced` | Global model tier strategy. |
| `models` | object | Phase-to-Tier map | `null` | Coarse phase-level tuning. |
| `model_overrides` | object | Agent-to-Model map | `null` | Per-agent model precision. |
| `runtime` | string | `claude`, `codex`, etc. | `null` | Target runtime for tier resolution. |

**Sources:** [get-shit-done/bin/lib/config.cjs:156-175](), [get-shit-done/references/model-profiles.md:22-41]()

---

# Page: Local Patch Preservation

# Local Patch Preservation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3608-antigravity-update-runtime.md](.changeset/3608-antigravity-update-runtime.md)
- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.changeset/fix-3130-update-npx-robust.md](.changeset/fix-3130-update-npx-robust.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [get-shit-done/workflows/update.md](get-shit-done/workflows/update.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/bug-2248-local-install-statusline.test.cjs](tests/bug-2248-local-install-statusline.test.cjs)
- [tests/bug-2698-crlf-install.test.cjs](tests/bug-2698-crlf-install.test.cjs)
- [tests/bug-2784-update-cache-clear-path.test.cjs](tests/bug-2784-update-cache-clear-path.test.cjs)
- [tests/bug-2966-cherry-pick-context-missing.test.cjs](tests/bug-2966-cherry-pick-context-missing.test.cjs)
- [tests/bug-2969-verify-reapply-patches.test.cjs](tests/bug-2969-verify-reapply-patches.test.cjs)
- [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs](tests/bug-3050-update-backup-eacces-nonfatal.test.cjs)
- [tests/bug-3130-update-npx-robust-invocation.test.cjs](tests/bug-3130-update-npx-robust-invocation.test.cjs)
- [tests/bug-3608-antigravity-update-runtime-classification.test.cjs](tests/bug-3608-antigravity-update-runtime-classification.test.cjs)
- [tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs](tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



## Purpose and Scope

Local Patch Preservation is a system that protects user modifications to GSD files during updates and reinstallations. When users customize GSD workflows, agents, or utility files and then update GSD to a newer version via `/gsd:update`, their changes are automatically backed up and can be restored using the `/gsd:reapply-patches` command [get-shit-done/workflows/update.md:1-3]().

This page covers the detection, backup, and restoration mechanisms for locally modified GSD files, focusing on the technical implementation of the patch lifecycle, the three-way merge strategy, and robust error handling during the update process.

---

## Overview

GSD installs system files (commands, agents, workflows, utilities) to runtime-specific directories (e.g., `~/.claude/get-shit-done/`). Because the update process performs a "clean installation with cache clearing" [get-shit-done/workflows/update.md:2](), a preservation layer is required to prevent loss of local customizations.

**Core Components:**

| Component | Purpose |
|-----------|---------|
| **Update Workflow** | Detects existing versions, validates integrity, and triggers the update process [get-shit-done/workflows/update.md:11-12](). |
| **`gsd-file-manifest.json`** | Stores SHA-256 hashes of pristine files to detect user modifications. |
| **`gsd-tools detect-custom-files`** | Utility that identifies files added by users that are not in the official manifest. |
| **Backup Directory** | `gsd-local-patches/` stores modified files before they are overwritten. |
| **`backup-meta.json`** | Metadata manifest describing the backed-up modifications, including pristine hashes for three-way merging. |
| **`/gsd:reapply-patches`** | Command to merge backed-up changes back into the new version using three-way comparison [docs/INVENTORY-MANIFEST.json:168](). |

**Sources:** [get-shit-done/workflows/update.md:1-12](), [docs/INVENTORY-MANIFEST.json:168]()

---

## Update and Backup Lifecycle

The preservation process begins during the `/gsd:update` workflow. Before the installer replaces files, it identifies local modifications and custom files.

### Update Detection Logic

The system first determines the active runtime and installation scope to locate the correct directory [get-shit-done/workflows/update.md:14-21](). It reorders runtime candidates to ensure `/gsd:update` targets the runtime that invoked it [get-shit-done/workflows/update.md:24](). It handles complex path normalization to ensure compatibility between Windows (Git Bash) and POSIX systems [get-shit-done/workflows/update.md:88-100]().

**Natural Language to Code Entity Space: Update Detection**

```mermaid
graph TD
    Start["/gsd:update"] --> DetectRuntime["Detect PREFERRED_RUNTIME"]
    DetectRuntime --> CheckContext["Check execution_context path"]
    CheckContext --> Match["Match .claude, .gemini, .codex, .kilo, or .opencode"]
    Match --> LocateDir["Locate RUNTIME_DIRS"]
    LocateDir --> IdentifyScope["Identify GLOBAL vs LOCAL install"]
    IdentifyScope --> CompareVersion["Compare INSTALLED_VERSION vs cat VERSION"]
    
    subgraph "Backup Logic (Code Entities)"
    CompareVersion --> HashCheck["fileHash() vs gsd-file-manifest.json"]
    HashCheck --> DetectCustom["gsd-tools detect-custom-files"]
    DetectCustom --> Backup["saveLocalPatches() to gsd-local-patches/"]
    Backup --> TryCatch["try/catch copyFileSync per-file"]
    end
    
    TryCatch --> Wipe["Wipe and Replace get-shit-done/ and agents/"]
    Wipe --> Finish["Update Complete"]
```

**Sources:** [get-shit-done/workflows/update.md:14-118](), [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:1-16]()

---

## Robustness and Reliability

The update process includes several guards to ensure that local patches are preserved even when environmental issues occur.

### Non-Fatal Backup Skips
If a file in the backup loop cannot be read (e.g., due to `EACCES` permission errors), the workflow wraps the file operation in a `try/catch` block [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:1-16](). It logs a "Skipped (non-fatal)" message and continues with the rest of the backup rather than aborting the entire update [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:18-22]().

### Atomic Installation
To prevent corruption during the write phase, GSD uses atomic writes for its internal build steps. `build-hooks.js` stages each output to a sibling `.dist-staging/` directory and uses `fs.renameSync` to swap into place [CHANGELOG.md:20](). This ensures that concurrent readers (like a parallel install test) always observe a complete file [CHANGELOG.md:20]().

### Robust NPX Invocations
The update workflow uses a hardened `npx` invocation form to avoid cache-stale issues and shell token-routing failures [tests/bug-3130-update-npx-robust-invocation.test.cjs:13-18]():
`npx -y --package=get-shit-done-cc@latest -- get-shit-done-cc $ARGS`

The `--package=` flag forces a fresh registry fetch, and the `--` separator prevents Bash wrappers from misrouting the `@` token [tests/bug-3130-update-npx-robust-invocation.test.cjs:16-18]().

**Sources:** [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:18-22](), [CHANGELOG.md:20](), [tests/bug-3130-update-npx-robust-invocation.test.cjs:13-18]()

---

## Restoration via `/gsd:reapply-patches`

After an update, the user can invoke `/gsd:reapply-patches` to restore their modifications. This command implements a three-way merge strategy to integrate local changes with the new upstream version.

**Natural Language to Code Entity Space: Merge Strategy**

```mermaid
sequenceDiagram
    participant User
    participant Cmd as gsd:reapply-patches
    participant FS as File System
    participant Meta as backup-meta.json

    User->>Cmd: Invoke command
    Cmd->>FS: Detect PATCHES_DIR (runtime-specific)
    FS-->>Cmd: Found gsd-local-patches/
    Cmd->>Meta: Read backup-meta.json
    
    loop For each file in backup-meta.json
        Cmd->>FS: Read pristine baseline (old version)
        Cmd->>FS: Read user's version (from gsd-local-patches)
        Cmd->>FS: Read new version (freshly installed)
        
        Cmd->>Cmd: Calculate User changes: diff(baseline -> user)
        Cmd->>Cmd: Calculate Upstream changes: diff(baseline -> new)
        
        alt No Conflict
            Cmd->>FS: Write merged result to target path
            Cmd->>User: Status: Merged
        else Upstream Conflict
            Cmd->>User: Flag as CONFLICT (Manual intervention required)
        end
    end
```

**Sources:** [get-shit-done/workflows/update.md:111-126](), [docs/INVENTORY-MANIFEST.json:168]()

---

## Troubleshooting

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| **"Skipped (non-fatal)" during backup** | Permission error (`EACCES`) on a custom file [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:18-22](). | Check file permissions in the GSD installation directory and manually back up the file. |
| **"Unknown command: get-shit-done-cc@latest"** | Bash-tool misrouting the `@` token [tests/bug-3130-update-npx-robust-invocation.test.cjs:9-11](). | Ensure you are using the latest version of GSD which includes the `--package` flag fix. |
| **Empty hook files after update** | Race condition during non-atomic write [CHANGELOG.md:20](). | Fixed in v1.41.0+ via `fs.renameSync` atomic swaps. Re-run the update. |
| **Stale update notifications** | Update check cache not cleared [tests/bug-2784-update-cache-clear-path.test.cjs:7-12](). | The update workflow now clears the cache automatically upon successful installation. |

**Sources:** [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs:18-22](), [tests/bug-3130-update-npx-robust-invocation.test.cjs:9-11](), [CHANGELOG.md:20](), [tests/bug-2784-update-cache-clear-path.test.cjs:7-12]()

---

# Page: Spike and Sketch Workflows

# Spike and Sketch Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-advisor-researcher.md](agents/gsd-advisor-researcher.md)
- [agents/gsd-ai-researcher.md](agents/gsd-ai-researcher.md)
- [agents/gsd-domain-researcher.md](agents/gsd-domain-researcher.md)
- [agents/gsd-eval-planner.md](agents/gsd-eval-planner.md)
- [agents/gsd-ui-auditor.md](agents/gsd-ui-auditor.md)
- [agents/gsd-ui-checker.md](agents/gsd-ui-checker.md)
- [agents/gsd-ui-researcher.md](agents/gsd-ui-researcher.md)
- [commands/gsd/sketch.md](commands/gsd/sketch.md)
- [commands/gsd/spike.md](commands/gsd/spike.md)
- [commands/gsd/ui-phase.md](commands/gsd/ui-phase.md)
- [commands/gsd/ui-review.md](commands/gsd/ui-review.md)
- [get-shit-done/templates/UI-SPEC.md](get-shit-done/templates/UI-SPEC.md)
- [get-shit-done/workflows/sketch-wrap-up.md](get-shit-done/workflows/sketch-wrap-up.md)
- [get-shit-done/workflows/sketch.md](get-shit-done/workflows/sketch.md)
- [get-shit-done/workflows/spike-wrap-up.md](get-shit-done/workflows/spike-wrap-up.md)
- [get-shit-done/workflows/spike.md](get-shit-done/workflows/spike.md)
- [tests/bug-2948-spike-wrap-up-dispatch.test.cjs](tests/bug-2948-spike-wrap-up-dispatch.test.cjs)
- [tests/bug-2949-sketch-wrap-up-dispatch.test.cjs](tests/bug-2949-sketch-wrap-up-dispatch.test.cjs)
- [tests/playwright-ui-verify.test.cjs](tests/playwright-ui-verify.test.cjs)

</details>



The Spike and Sketch workflows provide high-speed, low-ceremony entry points for technical feasibility validation and design exploration. Unlike standard GSD workflows that require a formal project initialization (`/gsd:new-project`), these commands operate in a "discovery" mode, allowing users to build confidence in an approach before committing it to the project roadmap. They do not require an existing `.planning/` directory and will auto-create one if needed [commands/gsd/spike.md:28-29](), [commands/gsd/sketch.md:28-29]().

## Spike Workflow (/gsd:spike)

The `/gsd:spike` command is designed for rapid technical investigation through experiential exploration [get-shit-done/workflows/spike.md:1-3](). It prioritizes high-risk technical unknowns to produce verified knowledge for future builds.

### Spike Modes
- **Idea Mode (Default)**: The user describes a specific technical concept to validate [get-shit-done/workflows/spike.md:7](), [commands/gsd/spike.md:25-26]().
- **Frontier Mode**: Triggered by the `frontier` argument, the agent analyzes the existing spike landscape in `.planning/spikes/` and proposes "Integration Spikes" (testing how prior validated spikes work together) or "Frontier Spikes" (unproven capabilities) [get-shit-done/workflows/spike.md:40-83]().

### Spike Decomposition and Risk-Ordering
The workflow decomposes the idea into 2-5 independent questions framed as Given/When/Then scenarios [get-shit-done/workflows/spike.md:143-154]().
- **Standard Spikes**: One approach to answer one question [get-shit-done/workflows/spike.md:157]().
- **Comparison Spikes**: Testing multiple approaches (e.g., `002a` vs `002b`) for the same question [get-shit-done/workflows/spike.md:158]().
- **Risk Assignment**: Tasks are labeled as **High**, **Medium**, or **Low** risk. High-risk items that could invalidate the entire project are prioritized [get-shit-done/workflows/spike.md:149-154]().

### Implementation and Stack Detection
The workflow checks for existing conventions in `.planning/spikes/CONVENTIONS.md` or detects the project stack via `package.json`, `pyproject.toml`, `Cargo.toml`, or `go.mod` [get-shit-done/workflows/spike.md:103-112](). It deliberately avoids complex tooling (Docker, bundlers, config systems) to maintain speed [get-shit-done/workflows/spike.md:115-120]().

**Sources:** [get-shit-done/workflows/spike.md:1-162](), [commands/gsd/spike.md:1-58]()

---

## Sketch Workflow (/gsd:sketch)

The `/gsd:sketch` command enables rapid UI/UX prototyping through throwaway HTML mockups [get-shit-done/workflows/sketch.md:1-3](). It focuses on "feeling" the interface before committing to a framework.

### Process Flow
1.  **Mood Intake**: Unless `--quick` is used, the agent explores design intent via questions about Feel, References, and Core Actions [get-shit-done/workflows/sketch.md:106-124]().
2.  **Spike Context Loading**: If spikes exist, the sketch grounds itself in reality by using real data shapes and validated interaction patterns discovered during spiking [get-shit-done/workflows/sketch.md:126-144]().
3.  **Decomposition**: Breaks the idea into 2-5 design questions (e.g., "Does a two-panel layout feel right?") [get-shit-done/workflows/sketch.md:146-160]().
4.  **Variant Generation**: For each question, the agent produces 2-3 "dramatically different" variants [get-shit-done/workflows/sketch.md:195-200]().
5.  **Theme System**: Uses a shared `theme.css` with CSS variables for colors and spacing to maintain consistency [get-shit-done/workflows/sketch.md:173-177]().

### Frontier Mode (Design)
In Frontier Mode, the agent analyzes `.planning/sketches/MANIFEST.md` and prior findings to propose "Consistency Sketches" (testing independent choices together) or "Frontier Sketches" (unsketched screens or edge case UI) [get-shit-done/workflows/sketch.md:45-86]().

**Sources:** [get-shit-done/workflows/sketch.md:1-210](), [commands/gsd/sketch.md:1-61]()

---

## Wrap-up and Skill Packaging

Findings are persisted via the `--wrap-up` flag on either command (e.g., `/gsd:spike --wrap-up`). These commands package experiments into **Project-Local Skills** located in `./.claude/skills/` [get-shit-done/workflows/spike-wrap-up.md:3-5](), [get-shit-done/workflows/sketch-wrap-up.md:3-4]().

### Dispatch Logic
The command files handle the routing of the `--wrap-up` flag to the appropriate wrap-up workflow [commands/gsd/spike.md:52-54](), [commands/gsd/sketch.md:54-57](). This ensures that findings are correctly summarized and the flag is stripped before execution [tests/bug-2948-spike-wrap-up-dispatch.test.cjs:117-138]().

### Skill Synthesis
- **Spike Wrap-up**: Groups spikes by feature area and writes "Implementation Blueprints" (recipes for building the feature) into `references/*.md` [get-shit-done/workflows/spike-wrap-up.md:93-122](). It also generates a `CONVENTIONS.md` to guide future spikes [get-shit-done/workflows/spike-wrap-up.md:210-213]().
- **Sketch Wrap-up**: Curates winning variants, extracts CSS/HTML patterns, and documents "What to Avoid" [get-shit-done/workflows/sketch-wrap-up.md:111-135]().
- **Auto-Loading**: Both workflows update the project's `CLAUDE.md` to ensure the new skills are auto-loaded during future implementation phases [get-shit-done/workflows/spike-wrap-up.md:197-207](), [get-shit-done/workflows/sketch-wrap-up.md:219-229]().

**Sources:** [get-shit-done/workflows/spike-wrap-up.md:1-223](), [get-shit-done/workflows/sketch-wrap-up.md:1-240](), [commands/gsd/spike.md:51-56](), [commands/gsd/sketch.md:53-57](), [tests/bug-2948-spike-wrap-up-dispatch.test.cjs:117-138]()

---

## Technical Architecture

### Discovery Path Orchestration
The following diagram illustrates how discovery workflows bypass the standard lifecycle while feeding into it via Skill packaging.

**Title: GSD Discovery to Implementation Pipeline**
```mermaid
graph TD
    User["User"] -- "/gsd:spike" --> Spike["get-shit-done/workflows/spike.md"]
    User -- "/gsd:sketch" --> Sketch["get-shit-done/workflows/sketch.md"]
    
    subgraph "Discovery Space"
        Spike --> S_Manifest[".planning/spikes/MANIFEST.md"]
        Sketch --> Sk_Manifest[".planning/sketches/MANIFEST.md"]
        S_Manifest -- "--wrap-up" --> S_Wrap["get-shit-done/workflows/spike-wrap-up.md"]
        Sk_Manifest -- "--wrap-up" --> Sk_Wrap["get-shit-done/workflows/sketch-wrap-up.md"]
    end
    
    subgraph "Skill Space (Code Entities)"
        S_Wrap --> S_Skill["./.claude/skills/spike-findings-project/SKILL.md"]
        Sk_Wrap --> Sk_Skill["./.claude/skills/sketch-findings-project/SKILL.md"]
    end
    
    subgraph "Formal Lifecycle"
        S_Skill -- "Auto-load" --> Planner["gsd-planner"]
        Sk_Skill -- "Auto-load" --> Planner
        Planner --> Plan["PLAN.md"]
    end
```
**Sources:** [get-shit-done/workflows/spike-wrap-up.md:1-5](), [get-shit-done/workflows/sketch-wrap-up.md:1-5](), [commands/gsd/spike.md:51-56](), [agents/gsd-planner.md:1-20]()

### Data Flow: Discovery Artifacts
This diagram maps the natural language intent to the specific file entities created during discovery.

**Title: Discovery Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Idea["'I want to try X'"]
        Design["'Make it feel like Y'"]
    end

    subgraph "Code Entity Space"
        Idea --> SM["/gsd:spike"]
        SM --> S_File[".planning/spikes/NNN-name/README.md"]
        SM --> S_Code[".planning/spikes/NNN-name/main.py"]
        
        Design --> SK["/gsd:sketch"]
        SK --> SK_HTML[".planning/sketches/NNN-name/index.html"]
        SK --> SK_Theme[".planning/sketches/themes/default.css"]
        
        S_File --> WRAP["get-shit-done/workflows/spike-wrap-up.md"]
        SK_HTML --> WRAP
        WRAP --> SKILL["SKILL.md"]
    end
```
**Sources:** [get-shit-done/workflows/spike.md:143-162](), [get-shit-done/workflows/sketch.md:127-131](), [get-shit-done/workflows/spike-wrap-up.md:124-173](), [get-shit-done/workflows/sketch-wrap-up.md:138-187]()

### Discovery Artifact Summary
| Artifact | Location | Purpose |
| :--- | :--- | :--- |
| **Spike Manifest** | `.planning/spikes/MANIFEST.md` | Tracks technical questions, risk levels, and verdicts [get-shit-done/workflows/spike.md:49](). |
| **Spike Conventions**| `.planning/spikes/CONVENTIONS.md` | Records established stack and patterns for the project [get-shit-done/workflows/spike.md:106](), [get-shit-done/workflows/spike-wrap-up.md:210-213](). |
| **Sketch Manifest** | `.planning/sketches/MANIFEST.md` | Tracks design questions and winning variants [get-shit-done/workflows/sketch.md:54](). |
| **Findings Skill** | `./.claude/skills/*-findings-*/` | The persistent implementation blueprint for the real build [get-shit-done/workflows/spike-wrap-up.md:71-76](). |

**Sources:** [get-shit-done/workflows/spike.md:1-9](), [get-shit-done/workflows/sketch.md:1-9](), [get-shit-done/workflows/spike-wrap-up.md:1-6](), [get-shit-done/workflows/sketch-wrap-up.md:1-6]()

---

# Page: Namespace Meta-Skills

# Namespace Meta-Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/calm-tigers-frolic.md](.changeset/calm-tigers-frolic.md)
- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.changeset/shell-projection-io-seam.md](.changeset/shell-projection-io-seam.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [commands/gsd/health.md](commands/gsd/health.md)
- [commands/gsd/ns-context.md](commands/gsd/ns-context.md)
- [commands/gsd/ns-ideate.md](commands/gsd/ns-ideate.md)
- [commands/gsd/ns-manage.md](commands/gsd/ns-manage.md)
- [commands/gsd/ns-project.md](commands/gsd/ns-project.md)
- [commands/gsd/ns-review.md](commands/gsd/ns-review.md)
- [commands/gsd/ns-workflow.md](commands/gsd/ns-workflow.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [docs/adr/0010-skill-surface-budget-module.md](docs/adr/0010-skill-surface-budget-module.md)
- [docs/adr/0011-review-default-reviewers-prd.md](docs/adr/0011-review-default-reviewers-prd.md)
- [docs/adr/0011-review-default-reviewers.md](docs/adr/0011-review-default-reviewers.md)
- [get-shit-done/bin/lib/context-utilization.cjs](get-shit-done/bin/lib/context-utilization.cjs)
- [get-shit-done/bin/lib/install-profiles.cjs](get-shit-done/bin/lib/install-profiles.cjs)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [get-shit-done/workflows/health.md](get-shit-done/workflows/health.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/enh-2446-milestones-drift.test.cjs](tests/enh-2446-milestones-drift.test.cjs)
- [tests/enh-2792-namespace-skills.test.cjs](tests/enh-2792-namespace-skills.test.cjs)
- [tests/install-minimal-backcompat.test.cjs](tests/install-minimal-backcompat.test.cjs)
- [tests/install-minimal.test.cjs](tests/install-minimal.test.cjs)
- [tests/install-profiles-resolve.test.cjs](tests/install-profiles-resolve.test.cjs)
- [tests/install-profiles-stage.test.cjs](tests/install-profiles-stage.test.cjs)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



This page documents the **two-stage hierarchical routing system** introduced in GSD v1.41.0. This system replaces the previous flat listing of 86+ skills with a structured namespace approach, significantly reducing the initial token overhead and improving model routing accuracy.

## Overview

As the GSD command surface grew to over 80 specialized commands, the "eager skill listing" (the list of available tools presented to the AI at the start of a session) became a significant source of context bloat. In v1.41, GSD introduced **Namespace Meta-Skills** to solve this [CHANGELOG.md:26-32]().

The system uses six top-level "routers" that represent logical domains of the GSD lifecycle. Instead of seeing 86 individual commands, the AI sees 6 namespace routers, selects the appropriate one based on the user's intent, and then identifies the specific sub-skill to execute [CHANGELOG.md:27-31]().

### Key Benefits
*   **Token Reduction:** Reduces cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens [CHANGELOG.md:30-31]().
*   **Routing Accuracy:** Uses pipe-separated keyword-tag descriptions (≤ 60 chars) which outperform prose for model routing [CHANGELOG.md:30-31]().
*   **Backward Compatibility:** All existing sub-skills remain directly invocable by the user or by agents [CHANGELOG.md:31-32]().

Sources: [CHANGELOG.md:26-32]()

---

## Hierarchical Routing Architecture

The routing system operates as a two-stage dispatch mechanism. Stage 1 presents the model with the namespace routers. Stage 2 routes to the concrete sub-skill.

### Namespace Routers

| Namespace | Router Name | Logical Domain | Command File |
|:---|:---|:---|:---|
| **Workflow** | `gsd:workflow` | Phase pipeline execution | `commands/gsd/ns-workflow.md` |
| **Project** | `gsd:project` | Lifecycle & milestones | `commands/gsd/ns-project.md` |
| **Review** | `gsd:review` | Quality & Security gates | `commands/gsd/ns-review.md` |
| **Context** | `gsd:context` | Intelligence & Docs | `commands/gsd/ns-context.md` |
| **Manage** | `gsd:manage` | Configuration & Environment | `commands/gsd/ns-manage.md` |
| **Ideate** | `gsd:ideate` | Exploration & Prototyping | `commands/gsd/ns-ideate.md` |

Sources: [CHANGELOG.md:26-32](), [docs/INVENTORY.md:65-67]()

---

## Data Flow and Implementation

The transition from Natural Language Space to Code Entity Space is handled by the `gsd-sdk` and the underlying command manifest.

### Hierarchical Dispatch Flow
The following diagram illustrates how a user request for a code review flows through the namespace system to reach the specialized `gsd-code-reviewer` agent.

**Natural Language to Code Entity Mapping: Review Flow**
```mermaid
graph TD
    User["User Intent: 'Review my changes'"] --> Router["gsd:review (Namespace Router)"]
    
    subgraph "Namespace Meta-Skill (Stage 1)"
        Router --> RoutingTable["Internal Routing Table"]
    end
    
    subgraph "Concrete Sub-Skill (Stage 2)"
        RoutingTable --> SubSkill["/gsd-code-review (Command)"]
    end
    
    subgraph "Agent Execution"
        SubSkill --> Agent["gsd-code-reviewer (Agent)"]
        Agent --> Tool["gsd-tools (CLI Bridge)"]
    end
    
    Tool --> FS[".planning/phases/XX-REVIEW.md"]
```
Sources: [CHANGELOG.md:26-32](), [docs/INVENTORY.md:42, 67]()

### Implementation in the SDK
The routing logic is supported by the `gsd-sdk` and the `Sync Runtime Bridge Module`. This module allows the CJS dispatcher to invoke SDK query handlers in-process [CONTEXT.md:22-23]().

**Command Resolution Logic**
```mermaid
graph LR
    Input["'gsd:workflow execute'"] --> Resolver["executeForCjs()"]
    Resolver --> Registry["sdk/src/runtime-bridge-sync/index.ts"]
    Registry --> Handler["execute-phase handler"]
    Handler --> SDK["@gsd-build/sdk"]
```
Sources: [CONTEXT.md:22-23](), [package.json:7-8]()

---

## Minimal Install Mode (`--minimal`)

To further optimize for local LLMs or environments with restricted context windows (e.g., 32K–128K), GSD introduced the `--minimal` (alias `--core-only`) installation flag [CHANGELOG.md:43-48]().

### Characteristics
*   **Token Impact:** Reduces cold-start overhead from ~12,000 tokens (full suite) to **~700 tokens** [CHANGELOG.md:45-46]().
*   **Skill Surface:** Installs only the "main-loop" core skills [CHANGELOG.md:43-45]():
    *   `new-project`
    *   `discuss-phase`
    *   `plan-phase`
    *   `execute-phase`
    *   `help`
    *   `update`
*   **Agent Pruning:** Installs zero `gsd-*` subagents [CHANGELOG.md:44-45]().
*   **Profile Composition:** Profiles are resolved using transitive closure over a manifest. The `core` profile includes the 6 skills listed above [get-shit-done/bin/lib/install-profiles.cjs:58-67]().

### Profile Definitions
The `Skill Surface Budget Module` defines how these profiles are composed:

| Profile | Base Skills | Description |
|:---|:---|:---|
| `core` | 6 | Minimum viable loop [get-shit-done/bin/lib/install-profiles.cjs:59-67]() |
| `standard` | 13 | Core + management + workspace [get-shit-done/bin/lib/install-profiles.cjs:68-85]() |
| `full` | All | Identity set (default) [get-shit-done/bin/lib/install-profiles.cjs:86]() |

Sources: [CHANGELOG.md:43-48](), [get-shit-done/bin/lib/install-profiles.cjs:1-37, 58-87]()

---

## Technical Comparison: Flat vs. Hierarchical

| Metric | Flat Listing (v1.40) | Hierarchical (v1.41+) | Minimal Mode |
|:---|:---|:---|:---|
| **Total Skills Visible** | 86+ | 6 | 6 (Core only) |
| **System Prompt Cost** | ~2,150 tokens | ~120 tokens | ~700 tokens* |
| **Discovery Method** | Linear Search | Domain Routing | Hardcoded Core |
| **Recommended Models** | Claude 3.5/3.7 | Any (incl. local) | Local (32k-128k) |

*\*Note: Minimal mode cost includes the full core skill definitions rather than just namespace headers.*

Sources: [CHANGELOG.md:26-32, 43-48](), [get-shit-done/bin/lib/install-profiles.cjs:58-87]()

---

# Page: Skill Surface Budgeting

# Skill Surface Budgeting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3541-installer-migration-prompt-user-resolution.md](.changeset/3541-installer-migration-prompt-user-resolution.md)
- [.changeset/3610-codex-install-bundled-hooks-blocker.md](.changeset/3610-codex-install-bundled-hooks-blocker.md)
- [.changeset/3628-bundled-hook-whitelist.md](.changeset/3628-bundled-hook-whitelist.md)
- [.changeset/calm-tigers-frolic.md](.changeset/calm-tigers-frolic.md)
- [.changeset/shell-projection-io-seam.md](.changeset/shell-projection-io-seam.md)
- [.changeset/vivid-foxes-romp.md](.changeset/vivid-foxes-romp.md)
- [commands/gsd/surface.md](commands/gsd/surface.md)
- [docs/adr/0010-skill-surface-budget-module.md](docs/adr/0010-skill-surface-budget-module.md)
- [docs/adr/0011-review-default-reviewers-prd.md](docs/adr/0011-review-default-reviewers-prd.md)
- [docs/adr/0011-review-default-reviewers.md](docs/adr/0011-review-default-reviewers.md)
- [docs/adr/3660-runtime-artifact-layout-module.md](docs/adr/3660-runtime-artifact-layout-module.md)
- [get-shit-done/bin/lib/install-profiles.cjs](get-shit-done/bin/lib/install-profiles.cjs)
- [get-shit-done/bin/lib/installer-migration-report.cjs](get-shit-done/bin/lib/installer-migration-report.cjs)
- [get-shit-done/bin/lib/runtime-artifact-layout.cjs](get-shit-done/bin/lib/runtime-artifact-layout.cjs)
- [get-shit-done/bin/lib/surface.cjs](get-shit-done/bin/lib/surface.cjs)
- [tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs](tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs)
- [tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs](tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs)
- [tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs](tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs)
- [tests/install-minimal-backcompat.test.cjs](tests/install-minimal-backcompat.test.cjs)
- [tests/install-minimal.test.cjs](tests/install-minimal.test.cjs)
- [tests/install-profiles-resolve.test.cjs](tests/install-profiles-resolve.test.cjs)
- [tests/install-profiles-stage.test.cjs](tests/install-profiles-stage.test.cjs)
- [tests/installer-migration-install-integration.test.cjs](tests/installer-migration-install-integration.test.cjs)
- [tests/installer-migration-report.test.cjs](tests/installer-migration-report.test.cjs)
- [tests/runtime-artifact-layout-resolve.test.cjs](tests/runtime-artifact-layout-resolve.test.cjs)
- [tests/surface-apply.test.cjs](tests/surface-apply.test.cjs)
- [tests/surface-state.test.cjs](tests/surface-state.test.cjs)

</details>



Skill Surface Budgeting is a mechanism introduced to manage the token overhead of AI-driven development. In many AI runtimes (e.g., Claude Code), every available skill is enumerated in the system prompt on every turn. As the GSD skill library grew, this enumeration began consuming a significant portion of the default skill-listing budget (often 1% of the context window), leading to "dropped skills" when users installed multiple plugins [get-shit-done/bin/lib/install-profiles.cjs:5-9]().

## Overview

The surface management system allows users to toggle clusters of functionality (skills and their associated sub-agents) without performing a full reinstallation of the GSD package [get-shit-done/bin/lib/surface.cjs:3-6](). It operates by materializing or pruning files in the runtime's configuration directory based on a resolved "effective profile."

### Key Components

| Component | Description |
| :--- | :--- |
| **Install Profile** | The baseline set of skills chosen during installation (`core`, `standard`, `full`) [get-shit-done/bin/lib/install-profiles.cjs:11-14](). |
| **Skill Cluster** | Logical groupings of skills (e.g., `core_loop`, `audit_review`) defined in `clusters.cjs` [get-shit-done/bin/lib/surface.cjs:33](). |
| **Surface State** | A runtime-specific JSON file (`.gsd-surface.json`) that records manual overrides to the base profile [get-shit-done/bin/lib/surface.cjs:36](). |
| **Runtime Layout** | A module that resolves exactly where different AI runtimes (Claude, Cursor, etc.) expect their artifacts to be placed [get-shit-done/bin/lib/runtime-artifact-layout.cjs:4-5](). |

Sources: [get-shit-done/bin/lib/install-profiles.cjs:1-37](), [get-shit-done/bin/lib/surface.cjs:1-34](), [get-shit-done/bin/lib/runtime-artifact-layout.cjs:1-10]()

---

## The `/gsd:surface` Command

The `/gsd:surface` command provides a user interface for managing the skill surface at runtime. It supports several sub-commands to manipulate the `.gsd-surface.json` state and re-sync the filesystem [commands/gsd/surface.md:16-17]().

### Sub-command Routing

| Command | Action |
| :--- | :--- |
| `list` / `status` | Displays currently enabled/disabled clusters and estimated token costs [commands/gsd/surface.md:25-26](). |
| `profile <name>` | Switches the `baseProfile` (e.g., switching from `core` to `full`) [commands/gsd/surface.md:27](). |
| `disable <cluster>` | Adds a cluster to the `disabledClusters` list in the state file [commands/gsd/surface.md:29](). |
| `enable <cluster>` | Removes a cluster from the `disabledClusters` list [commands/gsd/surface.md:30](). |
| `reset` | Deletes `.gsd-surface.json` and reverts to the original install-time profile [commands/gsd/surface.md:31](). |

### Logic Flow: Surface Update
When a user modifies the surface, the system follows a specific resolution and application pipeline:

1. **Read State**: Load existing state from `.gsd-surface.json` via `readSurface()` [get-shit-done/bin/lib/surface.cjs:56]().
2. **Resolve Surface**: Compute the effective set of skills using `resolveSurface()`. This starts with the `baseProfile`, removes `disabledClusters`, and adds `explicitAdds` [get-shit-done/bin/lib/surface.cjs:125-180]().
3. **Resolve Layout**: Determine the target directories for the current runtime using `resolveRuntimeArtifactLayout()` [get-shit-done/bin/lib/runtime-artifact-layout.cjs:226]().
4. **Apply Surface**: Synchronize the physical files on disk using `applySurface()`, which adds missing skills and prunes those no longer in the surface [get-shit-done/bin/lib/surface.cjs:206-210]().

Sources: [commands/gsd/surface.md:19-32](), [get-shit-done/bin/lib/surface.cjs:56-111](), [get-shit-done/bin/lib/surface.cjs:125-191]()

---

## Profiles and Composition

GSD uses a transitive closure model for profiles. If a skill in a profile requires another skill (defined via `requires:` in frontmatter), the dependency is automatically included [get-shit-done/bin/lib/install-profiles.cjs:178-182]().

### Default Profiles
*   **core**: Minimal set for the project loop (`new-project`, `discuss-phase`, `plan-phase`, `execute-phase`, `phase`, `help`, `update`) [get-shit-done/bin/lib/install-profiles.cjs:59-67]().
*   **standard**: Adds workspace management and progress tracking [get-shit-done/bin/lib/install-profiles.cjs:68-85]().
*   **full**: Includes every available skill [get-shit-done/bin/lib/install-profiles.cjs:86]().

### State File Structure (`.gsd-surface.json`)
The surface state is persisted in the runtime's configuration directory:
```json
{
  "baseProfile": "standard",
  "disabledClusters": ["utility", "docs"],
  "explicitAdds": ["sketch"],
  "explicitRemoves": []
}
```
Sources: [get-shit-done/bin/lib/install-profiles.cjs:58-87](), [get-shit-done/bin/lib/surface.cjs:43-48]()

---

## Runtime Artifact Layout

The `runtime-artifact-layout` module acts as a translation layer between GSD's internal artifact types and the varied directory structures of AI runtimes [get-shit-done/bin/lib/runtime-artifact-layout.cjs:4-10]().

### Layout Resolution Logic
The module defines how different runtimes store `commands`, `agents`, and `skills`. For example:
*   **Claude Global**: Uses a `skills` kind where each skill is a directory containing a `SKILL.md` file [get-shit-done/bin/lib/runtime-artifact-layout.cjs:234-239]().
*   **Gemini**: Uses a `commands` kind where skills are flat `.md` files in a `commands/gsd` subdirectory [get-shit-done/bin/lib/runtime-artifact-layout.cjs:251-255]().
*   **Hermes**: Uses a specific `skills/gsd` nested structure [docs/adr/3660-runtime-artifact-layout-module.md:20]().

### Artifact Entities Diagram
This diagram maps the abstract "Surface" concepts to the concrete code entities that manage them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCommand["/gsd:surface profile core"]
        Cluster["Cluster: 'utility'"]
    end

    subgraph "Code Entity Space (surface.cjs)"
        UserCommand --> ResolveSurface["resolveSurface()"]
        ResolveSurface --> ReadSurface["readSurface()"]
        ReadSurface -.-> SurfaceFile[".gsd-surface.json"]
        
        ResolveSurface --> ResolveProfile["resolveProfile()"]
        ResolveProfile -.-> ProfilesMap["PROFILES Map"]
        
        ResolveSurface --> ApplySurface["applySurface()"]
    end

    subgraph "Layout & Staging (runtime-artifact-layout.cjs)"
        ApplySurface --> ResolveLayout["resolveRuntimeArtifactLayout()"]
        ResolveLayout --> LayoutObj["Layout Object"]
        LayoutObj --> ArtifactKind["ArtifactKind (commands|agents|skills)"]
        
        ApplySurface --> SyncDir["_syncGsdDir()"]
        SyncDir --> StageFn["ArtifactKind.stage()"]
        StageFn --> StagingLogic["stageSkillsForProfile()"]
    end

    style SurfaceFile stroke-dasharray: 5 5
```
Sources: [get-shit-done/bin/lib/surface.cjs:125-210](), [get-shit-done/bin/lib/runtime-artifact-layout.cjs:51-61](), [get-shit-done/bin/lib/install-profiles.cjs:178-191]()

---

## Implementation Details

### Data Flow for Skill Materialization
The following diagram illustrates the data flow from the installation source to the final runtime destination during a surface apply operation.

```mermaid
sequenceDiagram
    participant CLI as surface.md (Execution)
    participant SRF as surface.cjs
    participant RTA as runtime-artifact-layout.cjs
    participant IP as install-profiles.cjs
    participant FS as File System

    CLI->>SRF: applySurface(runtimeConfigDir, layout, manifest)
    loop for each kind in layout.kinds
        SRF->>RTA: kind.stage(resolvedProfile)
        RTA->>IP: stageSkillsForProfile(srcDir, resolved)
        IP->>FS: Create Temp Staging Dir
        IP->>FS: Copy/Convert files from srcDir to Staging
        IP-->>RTA: return stagedDir
        RTA-->>SRF: return stagedDir
        SRF->>SRF: _syncGsdDir(stagedDir, destDir, kind)
        SRF->>FS: rm stale files in destDir
        SRF->>FS: cp -R stagedDir/* destDir/
    end
    SRF-->>CLI: Done
```

### Manifest and Transitive Closure
The `loadSkillsManifest` function scans the `commands/gsd` directory to build a dependency graph [get-shit-done/bin/lib/install-profiles.cjs:151-152](). It uses `parseRequires` to read YAML frontmatter and `parseCallsAgents` to scan body text for agent references (e.g., `gsd-planner`) [get-shit-done/bin/lib/install-profiles.cjs:160-164](). This ensures that enabling a high-level skill also enables the specific sub-agents it relies on to function [get-shit-done/bin/lib/install-profiles.cjs:183-187]().

Sources: [get-shit-done/bin/lib/surface.cjs:206-230](), [get-shit-done/bin/lib/install-profiles.cjs:93-171](), [get-shit-done/bin/lib/runtime-artifact-layout.cjs:157-200]()

---

# Page: gsd-tools CLI Reference

# gsd-tools CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/gentle-birds-caper.md](.changeset/gentle-birds-caper.md)
- [.changeset/kind-foxes-click.md](.changeset/kind-foxes-click.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [docs/CLI-TOOLS.md](docs/CLI-TOOLS.md)
- [docs/adr/0001-dispatch-policy-module.md](docs/adr/0001-dispatch-policy-module.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/QUERY-HANDLERS.md](sdk/src/query/QUERY-HANDLERS.md)
- [sdk/src/query/commit.test.ts](sdk/src/query/commit.test.ts)
- [sdk/src/query/commit.ts](sdk/src/query/commit.ts)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



`gsd-tools.cjs` is the centralized CLI utility that provides programmatic interfaces for GSD workflow operations. It replaces repetitive inline bash patterns across ~50 GSD command, workflow, and agent files with a unified set of atomic operations and compound initializers. This tool is invoked by workflows and agents to perform state management, phase operations, verification, template filling, and other low-level operations. [get-shit-done/bin/gsd-tools.cjs:1-11]()

For command-line user interfaces, see [Command Reference](#4). For workflow implementation details, see [Workflows Deep Dive](#5). For agent implementation details, see [Agent Reference](#6).

**Scope**: This section documents the `gsd-tools.cjs` CLI utility and its programmatic command API, including all atomic commands, compound initializers, output formats, and module organization.

---

## Architecture Overview

`gsd-tools.cjs` follows a command router pattern that dispatches to specialized modules in the `lib/` directory. Each module encapsulates a domain of operations (state, phase, roadmap, verification, etc.) and exposes command handler functions. [get-shit-done/bin/gsd-tools.cjs:142-145]()

### CLI Router Architecture

The diagram below illustrates how the CLI entry point routes natural language-like commands to specific code entities within the `lib/` directory.

**CLI Command Routing**
```mermaid
graph TB
    Entry["gsd-tools.cjs<br/>CLI Entry Point<br/>#!/usr/bin/env node"]
    Router["main()<br/>Command Router"]
    
    Entry --> Router
    
    Router --> ["state *"] StateModule["lib/state.cjs<br/>cmdStateLoad<br/>cmdStateUpdate<br/>cmdStatePatch<br/>cmdStateSnapshot"]
    Router --> ["phase *"] PhaseModule["lib/phase.cjs<br/>cmdPhasesList<br/>cmdPhaseNextDecimal<br/>cmdPhasePlanIndex"]
    Router --> ["roadmap *"] RoadmapModule["lib/roadmap.cjs<br/>cmdRoadmapGetPhase<br/>cmdRoadmapAnalyze"]
    Router --> ["verify *"] VerifyModule["lib/verify.cjs<br/>cmdVerifySummary<br/>cmdVerifyPlanStructure<br/>cmdValidateConsistency"]
    Router --> ["frontmatter *"] FrontmatterModule["lib/frontmatter.cjs<br/>cmdFrontmatterGet<br/>cmdFrontmatterSet<br/>cmdFrontmatterMerge"]
    Router --> ["template *"] TemplateModule["lib/template.cjs<br/>cmdTemplateSelect<br/>cmdTemplateFill"]
    Router --> ["milestone *"] MilestoneModule["lib/milestone.cjs<br/>cmdMilestoneComplete"]
    Router --> ["init *"] InitModule["lib/init.cjs<br/>cmdInitExecutePhase<br/>cmdInitPlanPhase"]
    Router --> [utilities] CommandsModule["lib/commands.cjs<br/>cmdCommit<br/>cmdGenerateSlug<br/>cmdStats"]
    
    StateModule --> Output["output(result, raw, rawValue)<br/>[get-shit-done/bin/lib/core.cjs:119-142]"]
    PhaseModule --> Output
    RoadmapModule --> Output
    VerifyModule --> Output
```
Sources: [get-shit-done/bin/gsd-tools.cjs:1-15](), [get-shit-done/bin/lib/state.cjs:1-9](), [get-shit-done/bin/lib/core.cjs:119-142]()

### Module Organization

The `lib/` directory contains domain-specific modules that expose command handler functions:

| Module | Responsibilities | Key Functions |
|--------|------------------|---------------|
| `state.cjs` | `STATE.md` read/write, progression engine, frontmatter sync | `cmdStateLoad`, `cmdStateUpdate`, `cmdStatePatch`, `cmdStateSnapshot` |
| `phase.cjs` | Phase directory operations, `ROADMAP.md` phase management | `cmdPhasesList`, `cmdPhaseNextDecimal`, `cmdPhasePlanIndex` |
| `roadmap.cjs` | `ROADMAP.md` parsing, phase extraction, progress tracking | `cmdRoadmapGetPhase`, `cmdRoadmapAnalyze` |
| `frontmatter.cjs` | YAML frontmatter parsing and serialization | `extractFrontmatter`, `reconstructFrontmatter` |
| `init.cjs` | Compound initializers for workflow bootstrapping | `cmdInitExecutePhase`, `cmdInitPlanPhase`, `cmdInitProgress` |
| `core.cjs` | Path resolution, project root detection, output helpers | `findProjectRoot`, `loadConfig`, `output` |

Sources: [get-shit-done/bin/lib/state.cjs:1-10](), [get-shit-done/bin/lib/phase.cjs:1-7](), [get-shit-done/bin/lib/init.cjs:1-8](), [get-shit-done/bin/lib/core.cjs:1-15]()

---

## Command Categories

Commands are organized into functional categories. Each category maps to one or more modules and provides related operations.

### Data Flow: From CLI to File System

This diagram bridges the CLI commands to the physical file entities they manipulate in the `.planning/` directory.

**Command to File Entity Mapping**
```mermaid
graph LR
    subgraph CLI["gsd-tools.cjs"]
        SC["state update"]
        PC["phase add"]
        RC["roadmap analyze"]
        FC["frontmatter set"]
    end

    subgraph Files["Code Entity Space (.planning/)"]
        SFile["STATE.md"]
        RFile["ROADMAP.md"]
        PDir["phases/XX-name/"]
        PlanFile["XX-YY-PLAN.md"]
    end

    SC --> ["updates fields in"] SFile
    PC --> ["creates"] PDir
    PC --> ["appends to"] RFile
    RC --> ["parses"] RFile
    RC --> ["verifies disk in"] PDir
    FC --> ["modifies YAML in"] PlanFile
```
Sources: [get-shit-done/bin/lib/state.cjs:179-210](), [get-shit-done/bin/gsd-tools.cjs:41-46](), [get-shit-done/bin/gsd-tools.cjs:48-52](), [get-shit-done/bin/gsd-tools.cjs:98-106]()

---

## Command Invocation Patterns

### Basic Invocation

```bash
node gsd-tools.cjs <command> [subcommand] [args] [--raw] [--cwd <path>]
```

**Examples:**

```bash
# State operations
gsd-tools state load
gsd-tools state update Status "Executing Plan 1"

# Phase operations
gsd-tools phase next-decimal 03
gsd-tools find-phase 03

# Utility
gsd-tools history-digest
```

Sources: [get-shit-done/bin/gsd-tools.cjs:13-14](), [get-shit-done/bin/gsd-tools.cjs:34]()

### Global Flags

| Flag | Purpose | Example |
|------|---------|---------|
| `--raw` | Output shell-friendly format instead of JSON | `gsd-tools state load --raw` |
| `--cwd <path>` | Override working directory | `gsd-tools state snapshot --cwd /path/to/project` |
| `--pick <field>` | Extract specific field from JSON output | `gsd-tools state json --pick current_phase` |
| `--json-errors` | Emit structured JSON to stderr instead of plain text | `gsd-tools state load --json-errors` |

The CLI handles `--raw` and `--pick` to format output generated by the `output()` helper. [get-shit-done/bin/lib/core.cjs:119-142]()

---

## Output Formats

### JSON Output (Default)

By default, all commands output structured JSON to stdout. Large payloads (over 50KB) are written to a temporary file in `GSD_TEMP_DIR` to avoid buffer limits, and the path is returned prefixed with `@file:`. [get-shit-done/bin/lib/core.cjs:124-136]()

### Raw Output (`--raw`)

The `--raw` flag produces shell-friendly output. For `state load`, it provides `key=value` pairs of configuration and state flags. For other commands, it extracts the primary string value or renders a condensed format. [get-shit-done/bin/lib/state.cjs:59-78]()

---

## State Management Commands

State commands manipulate `STATE.md` fields and sections. For details, see [State Management Commands](#9.2).

| Command | Purpose |
|---------|---------|
| `state load` | Load project config + state status [get-shit-done/bin/lib/state.cjs:41-81]() |
| `state patch` | Batch update multiple STATE.md fields atomically [get-shit-done/bin/lib/state.cjs:145-177]() |
| `state snapshot` | Full structured parse of STATE.md (decisions, blockers, metrics) [get-shit-done/bin/gsd-tools.cjs:36]() |
| `state add-decision` | Append a decision to the STATE.md decision table [get-shit-done/bin/gsd-tools.cjs:133-135]() |

Sources: [get-shit-done/bin/lib/state.cjs:1-10](), [get-shit-done/bin/gsd-tools.cjs:15-23]()

---

## Phase and Roadmap Commands

Phase commands manage phase directories and `ROADMAP.md` phase sections. For details, see [Phase and Roadmap Commands](#9.3).

| Command | Purpose |
|---------|---------|
| `phase next-decimal` | Calculate next available decimal phase number (e.g., 01.1) [get-shit-done/bin/lib/phase.cjs:148-189]() |
| `phase plan-index` | Index plans within a phase including wave assignments [get-shit-done/bin/gsd-tools.cjs:37]() |
| `roadmap get-phase` | Extract a specific phase section from ROADMAP.md [get-shit-done/bin/lib/roadmap.cjs:130-188]() |
| `roadmap analyze` | Full roadmap parse synchronized with disk status [get-shit-done/bin/gsd-tools.cjs:50]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:41-52]()

---

## Verification Commands

Verification commands check the integrity and completeness of planning artifacts. For details, see [Verification Commands](#9.4).

| Command | Purpose |
|---------|---------|
| `verify-summary` | Verify a SUMMARY.md file contains required metadata [get-shit-done/bin/lib/verify.cjs:15-109]() |
| `verify plan-structure` | Check PLAN.md structure, tasks, and frontmatter [get-shit-done/bin/lib/verify.cjs:111-170]() |
| `validate health` | Check `.planning/` directory integrity and repair missing files [get-shit-done/bin/gsd-tools.cjs:65]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:63-67](), [get-shit-done/bin/gsd-tools.cjs:107-116]()

---

## Frontmatter and Template Commands

Frontmatter commands provide CRUD operations on YAML frontmatter blocks. For details, see [Frontmatter and Template Commands](#9.5).

| Command | Purpose |
|---------|---------|
| `frontmatter get` | Extract frontmatter as JSON from any markdown file [get-shit-done/bin/gsd-tools.cjs:99]() |
| `frontmatter set` | Update a single frontmatter field while preserving markdown [get-shit-done/bin/gsd-tools.cjs:100-101]() |
| `template fill plan` | Create a pre-filled PLAN.md with phase/wave context [get-shit-done/bin/gsd-tools.cjs:121-123]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:98-126]()

---

## Init and Utility Commands

Init commands are compound operations that gather all context needed for a workflow to start. For details, see [Init and Utility Commands](#9.6).

| Command | Purpose |
|---------|---------|
| `init execute-phase` | Aggregate context for the execute-phase workflow [get-shit-done/bin/lib/init.cjs:150-234]() |
| `init plan-phase` | Aggregate context for the plan-phase workflow [get-shit-done/bin/lib/init.cjs:236-320]() |
| `history-digest` | Aggregate all SUMMARY.md data into a project history JSON [get-shit-done/bin/lib/commands.cjs:134-201]() |
| `commit` | Commit planning docs with automated message generation [get-shit-done/bin/gsd-tools.cjs:26]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:34](), [get-shit-done/bin/gsd-tools.cjs:142-146]()

---

# Page: Overview and Architecture

# Overview and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3591-gsdtools-native-workstream.md](.changeset/3591-gsdtools-native-workstream.md)
- [.changeset/gentle-birds-caper.md](.changeset/gentle-birds-caper.md)
- [.changeset/kind-foxes-click.md](.changeset/kind-foxes-click.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [docs/CLI-TOOLS.md](docs/CLI-TOOLS.md)
- [docs/adr/0001-dispatch-policy-module.md](docs/adr/0001-dispatch-policy-module.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/bug-3591-gsdtools-runtime-workstream.test.ts](sdk/src/bug-3591-gsdtools-runtime-workstream.test.ts)
- [sdk/src/gsd-tools.test.ts](sdk/src/gsd-tools.test.ts)
- [sdk/src/gsd-tools.ts](sdk/src/gsd-tools.ts)
- [sdk/src/phase-runner-types.test.ts](sdk/src/phase-runner-types.test.ts)
- [sdk/src/query-execution-policy.ts](sdk/src/query-execution-policy.ts)
- [sdk/src/query-gsd-tools-runtime.ts](sdk/src/query-gsd-tools-runtime.ts)
- [sdk/src/query-runtime-bridge.test.ts](sdk/src/query-runtime-bridge.test.ts)
- [sdk/src/query-runtime-bridge.ts](sdk/src/query-runtime-bridge.ts)
- [sdk/src/query-tools-error-factory.test.ts](sdk/src/query-tools-error-factory.test.ts)
- [sdk/src/query-tools-error-factory.ts](sdk/src/query-tools-error-factory.ts)
- [sdk/src/query/QUERY-HANDLERS.md](sdk/src/query/QUERY-HANDLERS.md)
- [sdk/src/query/commit.test.ts](sdk/src/query/commit.test.ts)
- [sdk/src/query/commit.ts](sdk/src/query/commit.ts)
- [sdk/src/query/state-project-load.ts](sdk/src/query/state-project-load.ts)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



This page explains the internal architecture of `gsd-tools.cjs`, the centralized CLI utility that powers GSD workflow operations. This document covers the router architecture, module organization, command dispatch pattern, and programmatic interfaces including the modern SDK bridge.

For documentation on specific commands, see:
- State operations: [9.2 State Management Commands]()
- Phase operations: [9.3 Phase and Roadmap Commands]()
- Verification operations: [9.4 Verification Commands]()
- Frontmatter operations: [9.5 Frontmatter and Template Commands]()
- Initialization commands: [9.6 Init and Utility Commands]()

---

## Purpose and Design Goals

`gsd-tools.cjs` replaces repetitive inline bash patterns that previously appeared across ~50 GSD command, workflow, and agent files [get-shit-done/bin/gsd-tools.cjs:8-11](). It centralizes common operations including:

- Config parsing and model resolution [get-shit-done/bin/gsd-tools.cjs:10-11]()
- `STATE.md` field extraction and updates [get-shit-done/bin/gsd-tools.cjs:16-20]()
- Phase lookup and directory operations [get-shit-done/bin/gsd-tools.cjs:41-47]()
- Git commit operations [get-shit-done/bin/gsd-tools.cjs:26-27]()
- Summary and plan verification [get-shit-done/bin/gsd-tools.cjs:28-28]()
- Frontmatter manipulation [get-shit-done/bin/gsd-tools.cjs:98-106]()
- Template generation [get-shit-done/bin/gsd-tools.cjs:117-126]()

**Key Design Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Single Responsibility** | Each `lib/` module handles one domain (state, phase, roadmap, etc.) [get-shit-done/bin/gsd-tools.cjs:10-11]() |
| **Programmatic Interface** | All commands return JSON by default [get-shit-done/bin/lib/core.cjs:124-124]() |
| **Stateless Execution** | Each command invocation is independent; no persistent state |
| **Error Tolerance** | Commands exit with structured reason codes via `ERROR_REASON` enum [get-shit-done/bin/lib/core.cjs:154-178]() |
| **CWD Override** | `--cwd` flag allows subagents to operate outside project root [get-shit-done/bin/gsd-tools.cjs:148-166]() |

**Sources:** [get-shit-done/bin/gsd-tools.cjs:1-144](), [get-shit-done/bin/lib/core.cjs:119-178]()

---

## Router Architecture

**Diagram: CLI Router and Module Dispatch**

```mermaid
graph TB
    CLI["gsd-tools.cjs CLI Entry Point"]
    ArgParser["Argument Parser (gsd-tools.cjs:145-176)"]
    Router["Command Router (switch statement gsd-tools.cjs:178-589)"]
    
    CLI --> ArgParser
    ArgParser --> CwdFlag["--cwd flag (line 148)"]
    ArgParser --> RawFlag["--raw flag (line 168)"]
    ArgParser --> Router
    
    Router --> StateModule["state.cjs"]
    Router --> PhaseModule["phase.cjs"]
    Router --> RoadmapModule["roadmap.cjs"]
    Router --> VerifyModule["verify.cjs"]
    Router --> InitModule["init.cjs"]
    Router --> CommandsModule["commands.cjs"]
    
    StateModule --> Output["output() helper (core.cjs:119)"]
    PhaseModule --> Output
    RoadmapModule --> Output
    VerifyModule --> Output
    
    Output --> JSON["JSON format (default)"]
    Output --> Raw["Raw format (--raw flag)"]
```

The router follows a simple dispatch pattern:

1. **Parse global flags** (`--cwd`, `--raw`, `--json-errors`) and strip them from args [get-shit-done/bin/gsd-tools.cjs:145-176]().
2. **Extract command** from `args[0]` [get-shit-done/bin/gsd-tools.cjs:178]().
3. **Route to handler** based on command name [get-shit-done/bin/gsd-tools.cjs:180-589]().
4. **Invoke module function** with parsed arguments and flags extracted via `args.indexOf`.
5. **Module outputs result** via `output()` helper [get-shit-done/bin/lib/core.cjs:119-142]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:145-589](), [get-shit-done/bin/lib/core.cjs:119-142]()

---

## Module Organization

**Diagram: lib/ Module Structure and Code Entities**

```mermaid
graph LR
    subgraph "Core Infrastructure"
        Core["core.cjs: loadConfig(), findProjectRoot(), output()"]
    end
    
    subgraph "State Domain"
        State["state.cjs: cmdStateLoad(), cmdStateUpdate(), cmdStatePatch()"]
    end
    
    subgraph "Artifact Domains"
        Phase["phase.cjs: cmdPhasesList(), cmdPhaseAdd(), cmdPhaseComplete()"]
        Roadmap["roadmap.cjs: cmdRoadmapGetPhase(), cmdRoadmapAnalyze()"]
    end
    
    subgraph "Verification Domain"
        Verify["verify.cjs: cmdVerifySummary(), cmdVerifyPlanStructure()"]
    end
    
    subgraph "Workflow Domain"
        Init["init.cjs: cmdInitExecutePhase(), cmdInitPlanPhase()"]
    end
    
    subgraph "Utilities"
        Commands["commands.cjs: cmdGenerateSlug(), cmdListTodos()"]
    end
    
    State --> Core
    Phase --> Core
    Roadmap --> Core
    Verify --> Core
    Init --> Core
    Commands --> Core
```

**Module Responsibilities:**

| Module | Primary Role | Key Functions |
|--------|-------------|---------------|
| `core.cjs` | Shared utilities | `loadConfig()`, `output()`, `reapStaleTempFiles()` [get-shit-done/bin/lib/core.cjs:35-142]() |
| `state.cjs` | `STATE.md` operations | `cmdStateLoad()`, `cmdStateUpdate()`, `cmdStatePatch()` [get-shit-done/bin/lib/state.cjs:41-179]() |
| `phase.cjs` | Phase directory ops | `cmdPhasesList()`, `cmdPhaseNextDecimal()` [get-shit-done/bin/lib/phase.cjs:66-148]() |
| `roadmap.cjs` | `ROADMAP.md` parsing | `cmdRoadmapGetPhase()`, `searchPhaseInContent()` [get-shit-done/bin/lib/roadmap.cjs:63-130]() |
| `verify.cjs` | Validation suite | `cmdVerifySummary()`, `cmdVerifyPlanStructure()` [get-shit-done/bin/lib/verify.cjs:15-111]() |
| `init.cjs` | Context assembly | `cmdInitExecutePhase()`, `getInitGitState()` [get-shit-done/bin/lib/init.cjs:83-150]() |

**Sources:** [get-shit-done/bin/lib/core.cjs:1-142](), [get-shit-done/bin/lib/state.cjs:1-179](), [get-shit-done/bin/lib/phase.cjs:1-148]()

---

## Command Dispatch Pattern

**Diagram: Example Command Flow (state patch)**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "gsd-tools.cjs main()"
    participant Router as "Command Router"
    participant StateModule as "state.cjs:cmdStatePatch"
    participant RMW as "state.cjs:readModifyWriteStateMd"
    participant Core as "core.cjs:output"
    
    User->>CLI: node gsd-tools.cjs state patch --Status "Done" --raw
    CLI->>Router: Route to "state" -> "patch"
    Router->>StateModule: cmdStatePatch(cwd, patches, raw)
    StateModule->>RMW: Atomic read-modify-write (line 160)
    RMW-->>StateModule: Success
    StateModule->>Core: output({updated:["Status"]}, raw)
    Core->>User: updated:["Status"]
```

**Key Patterns in Command Handling:**

1. **Flag Extraction Pattern**: Commands use `args.indexOf` to locate flags and then process subsequent values [get-shit-done/bin/gsd-tools.cjs:188-244]().
2. **Atomic State Updates**: The `readModifyWriteStateMd` function ensures that concurrent agents do not cause lost updates when modifying `STATE.md` [get-shit-done/bin/lib/state.cjs:160-171]().
3. **Structured Errors**: Failures use `ERROR_REASON` codes to allow callers (and tests) to identify specific failure modes without string matching [get-shit-done/bin/lib/core.cjs:154-178]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:178-589](), [get-shit-done/bin/lib/state.cjs:145-177](), [get-shit-done/bin/lib/core.cjs:154-178]()

---

## Output Format and Large Payloads

`gsd-tools` supports two output formats optimized for different consumers. The `output()` function handles formatting and ensures data is written synchronously [get-shit-done/bin/lib/core.cjs:119-142]().

**JSON Format (default):**
Standard JSON output. If the payload exceeds **50KB**, it is written to a temporary file in `GSD_TEMP_DIR` and the path is returned prefixed with `@file:` [get-shit-done/bin/lib/core.cjs:127-135](). This prevents buffer overflows in AI runtimes like Claude Code.

**Raw Format (`--raw` flag):**
Converts results into a string representation for easy consumption by shell scripts [get-shit-done/bin/lib/core.cjs:121-122]().

**Temporary File Management:**
GSD maintains its own temp directory at `os.tmpdir()/gsd` [get-shit-done/bin/lib/core.cjs:87](). The `reapStaleTempFiles()` function automatically removes files older than 5 minutes to prevent accumulation [get-shit-done/bin/lib/core.cjs:93-117]().

**Sources:** [get-shit-done/bin/lib/core.cjs:87-142]()

---

## Project Root Discovery

The system uses `findProjectRoot` to locate the `.planning/` directory, allowing commands to run from sub-directories or sub-repos.

**Discovery Heuristics [get-shit-done/bin/lib/core.cjs:19-27]():**
1. The function is re-exported from `project-root.generated.cjs` [get-shit-done/bin/lib/core.cjs:70-70]().
2. It recursively scans parent directories until it finds a `.planning/` folder.
3. It integrates with `planning-workspace.cjs` to resolve canonical paths like `planningDir` and `planningRoot` [get-shit-done/bin/lib/core.cjs:19-26]().

**Sources:** [get-shit-done/bin/lib/core.cjs:19-70](), [get-shit-done/bin/lib/planning-workspace.cjs:1-26]()

---

# Page: State Management Commands

# State Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3493-extract-milestone-generic-heading.md](.changeset/3493-extract-milestone-generic-heading.md)
- [.changeset/3600-milestone-phase-filter-project-code.md](.changeset/3600-milestone-phase-filter-project-code.md)
- [.changeset/sharp-badgers-squeak.md](.changeset/sharp-badgers-squeak.md)
- [.changeset/steady-bears-purr.md](.changeset/steady-bears-purr.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/check-decision-coverage.test.ts](sdk/src/query/check-decision-coverage.test.ts)
- [sdk/src/query/check-decision-coverage.ts](sdk/src/query/check-decision-coverage.ts)
- [sdk/src/query/config-gates.ts](sdk/src/query/config-gates.ts)
- [sdk/src/query/index.ts](sdk/src/query/index.ts)
- [sdk/src/query/roadmap.test.ts](sdk/src/query/roadmap.test.ts)
- [sdk/src/query/roadmap.ts](sdk/src/query/roadmap.ts)
- [sdk/src/query/state-mutation.test.ts](sdk/src/query/state-mutation.test.ts)
- [sdk/src/query/state-mutation.ts](sdk/src/query/state-mutation.ts)
- [sdk/src/query/state.test.ts](sdk/src/query/state.test.ts)
- [sdk/src/query/state.ts](sdk/src/query/state.ts)
- [sdk/src/query/verify.ts](sdk/src/query/verify.ts)
- [sdk/src/query/workstream.test.ts](sdk/src/query/workstream.test.ts)
- [sdk/src/query/workstream.ts](sdk/src/query/workstream.ts)
- [tests/bug-3275-fmstr-non-string-scalars.test.cjs](tests/bug-3275-fmstr-non-string-scalars.test.cjs)
- [tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs](tests/bug-3600-milestone-phase-filter-project-code-prefix.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/roadmap-phase-fallback.test.cjs](tests/roadmap-phase-fallback.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



The `state` subcommands of `gsd-tools.cjs` provide centralized operations for reading and modifying `.planning/STATE.md`, which serves as the single source of truth for current project status, progress tracking, decision history, and session continuity [get-shit-done/bin/gsd-tools.cjs:15-139](). These commands ensure atomic updates, automatic frontmatter synchronization, and consistent state transitions across the GSD workflow lifecycle [get-shit-done/bin/lib/state.cjs:1-7]().

For general `gsd-tools` architecture and command routing, see [9.1 Overview and Architecture](). For `STATE.md` file format specification, see [7.7 STATE.md Format](). For workflow-level state transitions during phase execution, see [5.4 Execute Phase Workflow]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:15-139](), [get-shit-done/bin/lib/state.cjs:1-7]()

---

## STATE.md Architecture

`STATE.md` is a markdown file with YAML frontmatter located at `.planning/STATE.md` [get-shit-done/bin/lib/state.cjs:27-29](). It maintains both human-readable markdown sections and machine-readable frontmatter that is automatically synchronized on every write operation [get-shit-done/bin/lib/state.cjs:197-207]().

### File Location and Purpose

| Aspect | Details |
|--------|---------|
| **Path** | `.planning/STATE.md` |
| **Format** | Markdown with YAML frontmatter |
| **Write Strategy** | All writes go through `writeStateMd()` which auto-syncs frontmatter [get-shit-done/bin/lib/state.cjs:197-207]() |
| **Read Strategy** | Workflows read body fields; hooks/scripts read frontmatter via `state json` [get-shit-done/bin/gsd-tools.cjs:17]() |

**Diagram: STATE.md Dual Representation**

```mermaid
graph TB
    subgraph "STATE.md File"
        FM["YAML Frontmatter<br/>---<br/>gsd_state_version: 1.0<br/>current_phase: 03<br/>status: executing<br/>progress:<br/>  total_plans: 12<br/>  completed_plans: 7<br/>---"]
        Body["Markdown Body<br/>**Current Phase:** 03<br/>**Status:** Executing<br/>**Progress:** [███████░░░] 58%<br/>## Decisions<br/>## Blockers<br/>## Session"]
    end
    
    subgraph "Read Operations"
        HumanRead["Human readers<br/>View body sections"]
        MachineRead["Scripts/Hooks<br/>Parse frontmatter via cmdStateJson"]
    end
    
    subgraph "Write Operations"
        StateUpdate["state update/patch<br/>Modify body fields"]
        Sync["syncStateFrontmatter()<br/>Extract body → rebuild frontmatter"]
        Write["writeStateMd()<br/>Write synced content"]
    end
    
    Body --> HumanRead
    FM --> MachineRead
    
    StateUpdate --> Sync
    Sync --> Write
    Write --> FM
    Write --> Body
```

**Sources:** [get-shit-done/bin/lib/state.cjs:27-29](), [get-shit-done/bin/lib/state.cjs:197-207](), [get-shit-done/bin/gsd-tools.cjs:17]()

### Frontmatter Synchronization Engine

Every `STATE.md` write operation triggers synchronization logic that extracts fields from the markdown body and rebuilds the YAML frontmatter [get-shit-done/bin/lib/state.cjs:197-205](). This ensures frontmatter always reflects current body state, preventing drift between human-readable and machine-readable representations.

**Diagram: Frontmatter Sync Flow**

```mermaid
graph LR
    Input["Modified STATE.md content"] --> StripFM["stripFrontmatter()<br/>Remove old frontmatter"]
    StripFM --> Extract["buildStateFrontmatter()<br/>Extract **Field:** patterns"]
    Extract --> Normalize["Normalize status values<br/>Calculate progress metrics<br/>Add milestone info"]
    Normalize --> Reconstruct["reconstructFrontmatter()<br/>Convert to YAML string"]
    Reconstruct --> Prepend["Prepend frontmatter to body"]
    Prepend --> Output["Synced STATE.md"]
    
    Extract --> DiskScan["Scan .planning/phases/<br/>Count plans/summaries"]
    DiskScan --> Normalize
```

**Sources:** [get-shit-done/bin/lib/state.cjs:197-205](), [get-shit-done/bin/lib/state-document.cjs:17-19]()

**Field Extraction Patterns:**

The `stateExtractField()` function supports extraction from the markdown body using regex patterns [get-shit-done/bin/lib/state-document.cjs:17-19](). The `cmdStateGet` command specifically handles several formats [get-shit-done/bin/lib/state.cjs:98-122]():

| Format | Example | Implementation |
|--------|---------|----------------|
| Bold-colon | `**Status:** In progress` | `boldPattern` [get-shit-done/bin/lib/state.cjs:101]() |
| Plain-colon | `Status: In progress` | `plainPattern` [get-shit-done/bin/lib/state.cjs:109]() |
| H2 Section | `## Decisions` | `sectionPattern` [get-shit-done/bin/lib/state.cjs:117]() |

**Sources:** [get-shit-done/bin/lib/state-document.cjs:17-19](), [get-shit-done/bin/lib/state.cjs:98-122]()

---

## Command Reference

### Read Operations

#### `state load`

Loads project configuration and `STATE.md` existence flags. Used by workflows to detect initialization state [get-shit-done/bin/lib/state.cjs:41-81]().

**Syntax:**
```bash
gsd-tools state load [--raw]
```

**Sources:** [get-shit-done/bin/lib/state.cjs:41-81]()

---

#### `state json`

Outputs `STATE.md` frontmatter as JSON. This is the primary way for automated tools to consume project state [get-shit-done/bin/gsd-tools.cjs:17]().

**Syntax:**
```bash
gsd-tools state json [--raw]
```

**Sources:** [get-shit-done/bin/gsd-tools.cjs:17]()

---

#### `state get [section]`

Extracts specific fields or markdown sections from `STATE.md` body [get-shit-done/bin/lib/state.cjs:83-126]().

**Syntax:**
```bash
# Get entire content
gsd-tools state get

# Get specific field
gsd-tools state get "Current Phase"

# Get markdown section
gsd-tools state get "Blockers"
```

**Sources:** [get-shit-done/bin/lib/state.cjs:83-126]()

---

#### `state-snapshot`

Extracts structured snapshot of all `STATE.md` data including decisions table, blockers list, and session info [get-shit-done/bin/gsd-tools.cjs:36](). This command is critical for AI agents to understand the historical context and current blocking issues of a project [tests/state.test.cjs:15-63]().

**Syntax:**
```bash
gsd-tools state-snapshot
```

**Sources:** [get-shit-done/bin/gsd-tools.cjs:36](), [tests/state.test.cjs:15-63]()

---

### Update Operations

#### `state update <field> <value>`

Updates a single `STATE.md` body field [get-shit-done/bin/lib/state.cjs:179-208]().

**Syntax:**
```bash
gsd-tools state update "Status" "Executing Plan 3"
```

**Behavior:**
- Triggers frontmatter sync via `writeStateMd()` [get-shit-done/bin/lib/state.cjs:197-207]().
- Uses `readModifyWriteStateMd` for atomic updates [get-shit-done/bin/lib/state.cjs:197-207]().

**Sources:** [get-shit-done/bin/lib/state.cjs:179-208]()

---

#### `state patch --field val ...`

Batch updates multiple `STATE.md` fields atomically [get-shit-done/bin/lib/state.cjs:145-177](). It includes security validation to prevent regex injection via malformed field names [get-shit-done/bin/lib/state.cjs:147-153]().

**Syntax:**
```bash
gsd-tools state patch \
  --Status "Complete" \
  --"Current Phase" "04"
```

**Sources:** [get-shit-done/bin/lib/state.cjs:145-177]()

---

### Progression Operations

#### `state advance-plan`

Increments the `Current Plan` counter [get-shit-done/bin/gsd-tools.cjs:128]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:128]()

---

#### `state update-progress`

Recalculates the progress bar and percentage by performing a disk scan of `.planning/phases/` to count `PLAN.md` and `SUMMARY.md` files [get-shit-done/bin/gsd-tools.cjs:132]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:132]()

---

### Decision and Blocker Tracking

#### `state add-decision --summary "..." [--phase N] [--rationale "..."]`

Appends a decision entry to the Decisions section [get-shit-done/bin/gsd-tools.cjs:133-135](). Supports file inputs via `readTextArgOrFile()` to handle large rationale blocks [get-shit-done/bin/lib/state.cjs:128-143]().

**Syntax:**
```bash
gsd-tools state add-decision \
  --phase 03 \
  --summary-file decision.txt \
  --rationale-file rationale.txt
```

**Sources:** [get-shit-done/bin/gsd-tools.cjs:133-135](), [get-shit-done/bin/lib/state.cjs:128-143]()

---

#### `state add-blocker --text "..." [--text-file path]`

Appends a new blocker to the Blockers section [get-shit-done/bin/gsd-tools.cjs:136-137]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:136-137]()

---

#### `state resolve-blocker --text "..."`

Removes blocker line(s) matching the provided text [get-shit-done/bin/gsd-tools.cjs:138]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:138]()

---

### Session Continuity

#### `state record-session --stopped-at "..." [--resume-file path]`

Updates session metadata in the Session section [get-shit-done/bin/gsd-tools.cjs:139-141](). This is essential for the `/gsd:resume-work` command to restore context.

**Sources:** [get-shit-done/bin/gsd-tools.cjs:139-141]()

---

## Command Flow Architecture

**Diagram: State Command Router**

```mermaid
graph TB
    CLI["gsd-tools state <subcommand>"]
    
    CLI --> Router["Router<br/>gsd-tools.cjs:182-261"]
    
    Router --> Load["state load<br/>cmdStateLoad()"]
    Router --> Json["state json<br/>cmdStateJson()"]
    Router --> Get["state get<br/>cmdStateGet()"]
    Router --> Update["state update<br/>cmdStateUpdate()"]
    Router --> Patch["state patch<br/>cmdStatePatch()"]
    Router --> Advance["state advance-plan"]
    Router --> Progress["state update-progress"]
    Router --> Decision["state add-decision"]
    Router --> Blocker["state add-blocker"]
    Router --> Resolve["state resolve-blocker"]
    Router --> Session["state record-session"]
    
    subgraph "Read-Only Commands"
        Load
        Json
        Get
    end
    
    subgraph "Write Commands"
        Update --> WriteState["writeStateMd()"]
        Patch --> WriteState
        Advance --> WriteState
        Progress --> WriteState
        Decision --> WriteState
        Blocker --> WriteState
        Resolve --> WriteState
        Session --> WriteState
    end
    
    WriteState --> Sync["syncStateFrontmatter()"]
    Sync --> Disk["Write to<br/>.planning/STATE.md"]
```

**Sources:** [get-shit-done/bin/gsd-tools.cjs:182-261](), [get-shit-done/bin/lib/state.cjs:197-207]()

---

## Implementation Details

### Key Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `stateExtractField(content, fieldName)` | Extract field value from body | [get-shit-done/bin/lib/state-document.cjs:17-19]() |
| `stateReplaceField(content, field, value)` | Replace field value in body | [get-shit-done/bin/lib/state-document.cjs:18-19]() |
| `cmdStateLoad(cwd, raw)` | Load project config and state existence | [get-shit-done/bin/lib/state.cjs:41-81]() |
| `cmdStatePatch(cwd, patches, raw)` | Atomic batch update of fields | [get-shit-done/bin/lib/state.cjs:145-177]() |
| `readModifyWriteStateMd(path, fn, cwd)` | Lock-aware atomic update | [get-shit-done/bin/lib/state.cjs:160-171]() |

**Sources:** [get-shit-done/bin/lib/state.cjs:1-208](), [get-shit-done/bin/lib/state-document.cjs:1-19]()

### Concurrency and Locking

To prevent lost updates from concurrent agents, `STATE.md` modifications use a `readModifyWriteStateMd` pattern [get-shit-done/bin/lib/state.cjs:160-171](). This pattern is coupled with a process-level exit handler that ensures any held state locks are cleaned up if the process terminates unexpectedly [get-shit-done/bin/lib/state.cjs:31-39]().

**Sources:** [get-shit-done/bin/lib/state.cjs:31-39](), [get-shit-done/bin/lib/state.cjs:160-171]()

---

# Page: Phase and Roadmap Commands

# Phase and Roadmap Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3488-decimal-phase-depends-on.md](.changeset/3488-decimal-phase-depends-on.md)
- [.changeset/noble-otters-hop.md](.changeset/noble-otters-hop.md)
- [.changeset/silly-jaguars-sing.md](.changeset/silly-jaguars-sing.md)
- [.changeset/tidy-herons-dance.md](.changeset/tidy-herons-dance.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/phase-filesystem-adapter.ts](sdk/src/query/phase-filesystem-adapter.ts)
- [sdk/src/query/phase-lifecycle-policy.ts](sdk/src/query/phase-lifecycle-policy.ts)
- [sdk/src/query/phase-roadmap-mutation.ts](sdk/src/query/phase-roadmap-mutation.ts)
- [sdk/src/query/phase.test.ts](sdk/src/query/phase.test.ts)
- [sdk/src/query/phase.ts](sdk/src/query/phase.ts)
- [sdk/src/query/roadmap-update-plan-progress.test.ts](sdk/src/query/roadmap-update-plan-progress.test.ts)
- [sdk/src/query/roadmap-update-plan-progress.ts](sdk/src/query/roadmap-update-plan-progress.ts)
- [tests/bug-3430-planner-phase-contract.test.cjs](tests/bug-3430-planner-phase-contract.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/roadmap.test.cjs](tests/roadmap.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



## Purpose and Scope

This page documents the `gsd-tools.cjs` CLI commands for phase and roadmap operations. These commands provide programmatic access to phase directory discovery, roadmap parsing and analysis, and phase lifecycle management. They are used extensively by GSD workflows to query project structure, track progress, and manage the phase/plan hierarchy.

For high-level workflow usage of phases and milestones, see [Phases and Milestones](3.3). For state management commands, see [State Management Commands](3.4). For complete workflow initialization context, see [Init and Utility Commands](9.6).

---

## Command Categories

The phase and roadmap commands fall into functional categories:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Phase Discovery** | `find-phase`, `phases list` | Locate phase directories and inventory plans/summaries |
| **Roadmap Query** | `roadmap get-phase`, `roadmap analyze` | Extract and parse roadmap structure with disk correlation |
| **Phase Lifecycle** | `phase next-decimal`, `phase add`, `phase insert`, `phase remove`, `phase complete` | Manage phase creation, renumbering, and completion |
| **Roadmap Updates** | `roadmap update-plan-progress` | Sync roadmap progress text with execution state |
| **Phase Utilities** | `phase-plan-index` | Index tasks, wave assignments, and plan status |

---

## Phase Discovery and Listing

### `phases list`

Lists phase directories or specific file types across phases. It supports filtering by phase number and including archived phases from prior milestones.

**Syntax:**
```bash
node gsd-tools.cjs phases list [--type plans|summaries] [--phase N] [--includeArchived]
```

**Implementation Detail:**
The command scans the `.planning/phases` directory [get-shit-done/bin/lib/phase.cjs:67-67](). It uses `comparePhaseNum` [get-shit-done/bin/lib/phase.cjs:94-94]() to sort directories numerically, correctly handling integers, decimals, and hybrid labels. 

**Plan Naming Enforcement:**
GSD enforces a canonical naming convention for plans: `{padded_phase}-{NN}-PLAN.md` or `PLAN.md` [get-shit-done/bin/lib/phase.cjs:18-18](). The `describeNonCanonicalPlans` function [get-shit-done/bin/lib/phase.cjs:42-53]() identifies "plan-shaped" files that deviate from this (e.g., `01-PLAN-foundation.md`) and issues a warning [get-shit-done/bin/lib/phase.cjs:120-121]() to prevent silent execution failures.

**Sources:** [get-shit-done/bin/lib/phase.cjs:66-146]()

---

### `find-phase <phase>`

Locates a phase directory by number, handling zero-padding and slug matching.

**Implementation Detail:**
Calls `findPhaseInternal` [get-shit-done/bin/lib/core.cjs:33-33](), which uses `normalizePhaseName` [get-shit-done/bin/lib/core.cjs:25-25]() to standardize inputs (e.g., "3" becomes "03"). It iterates through subdirectories using `phaseTokenMatches` to find the correct folder [get-shit-done/bin/lib/core.cjs:8-8]().

**Search Algorithm:**

Title: "Phase Directory Resolution Flow"
```mermaid
graph TB
    Start["find-phase '03'"] --> Parse["Parse input:<br/>Extract numeric part"]
    Parse --> Pad["normalizePhaseName():<br/>'3' → '03'"]
    Pad --> Scan["Scan .planning/phases/"]
    Scan --> Match{"Match pattern:<br/>03-* or 03.*-*"}
    Match -->|Found| Extract["Extract directory name:<br/>'03-api-layer'"]
    Match -->|Not found| Error["Return found: false"]
    Extract --> Split["Split on '-':<br/>Get phase name"]
    Split --> Return["Return JSON via output()"]
    
    subgraph "lib/phase.cjs"
        findPhaseInternal["findPhaseInternal()"]
    end
    subgraph "lib/core.cjs"
        normalizePhaseName["normalizePhaseName()"]
        phaseTokenMatches["phaseTokenMatches()"]
        output["output()"]
    end
```
**Sources:** [get-shit-done/bin/lib/phase.cjs:7-7](), [get-shit-done/bin/lib/core.cjs:8-8](), [get-shit-done/bin/lib/core.cjs:33-33]()

---

## Roadmap Query Commands

### `roadmap get-phase <phase>`

Extracts a specific phase section from `ROADMAP.md`.

**Implementation Detail:**
Uses `extractCurrentMilestone` [get-shit-done/bin/lib/roadmap.cjs:140-140]() to focus on the active milestone. It searches for headers using `phaseMarkdownRegexSource` [get-shit-done/bin/lib/roadmap.cjs:167-167](). It extracts structured data including `goal` [get-shit-done/bin/lib/roadmap.cjs:105-106]() and `success_criteria` [get-shit-done/bin/lib/roadmap.cjs:114-117]().

**Sources:** [get-shit-done/bin/lib/roadmap.cjs:130-180]()

---

### `roadmap analyze`

Parses the roadmap and correlates it with disk status.

**Disk Status Logic:**
The analyzer determines phase status based on file presence [get-shit-done/bin/lib/roadmap.cjs:41-53](). `countPhasePlansAndSummaries` aggregates `planCount`, `summaryCount`, `hasContext`, and `hasResearch` [get-shit-done/bin/lib/roadmap.cjs:48-51]().

Title: "Roadmap to Disk Synchronization"
```mermaid
graph LR
    RM["ROADMAP.md"] --> Parser["cmdRoadmapAnalyze"]
    PhasesDir[".planning/phases/"] --> Parser
    
    Parser --> Match["Match Phase Heading"]
    Match --> DiskCheck["Check Disk for DIR"]
    DiskCheck --> FileCheck["countPhasePlansAndSummaries()"]
    
    FileCheck --> Result["JSON: disk_status"]
    
    subgraph "lib/roadmap.cjs"
        Parser["cmdRoadmapAnalyze()"]
        searchPhaseInContent["searchPhaseInContent()"]
        countPhasePlansAndSummaries["countPhasePlansAndSummaries()"]
    end
    subgraph "lib/core.cjs"
        extractCurrentMilestone["extractCurrentMilestone()"]
        normalizePhaseName["normalizePhaseName()"]
    end
```
**Sources:** [get-shit-done/bin/lib/roadmap.cjs:41-53](), [get-shit-done/bin/lib/roadmap.cjs:58-128]()

---

## Phase Lifecycle Commands

### `phase next-decimal <phase>`

Calculates the next available decimal number for a base phase (e.g., `06.1` -> `06.2`).

**Implementation Detail:**
Scans both the `phases/` directory [get-shit-done/bin/lib/phase.cjs:157-167]() and `ROADMAP.md` [get-shit-done/bin/lib/phase.cjs:170-176]() to ensure consistency. It finds the highest existing decimal and increments it [get-shit-done/bin/lib/phase.cjs:189-191]().

**Sources:** [get-shit-done/bin/lib/phase.cjs:148-195]()

---

### `phase complete <phase>`

Marks a phase as complete in the roadmap, updating its checkbox status.

**Implementation Detail:**
Uses `replaceInCurrentMilestone` [get-shit-done/bin/lib/phase.cjs:7-7]() to ensure changes are localized to the active milestone section. The logic checks for verification status via `determinePhaseStatus` [get-shit-done/bin/lib/commands.cjs:17-38]() to differentiate between "Executed" (all summaries present) and "Complete" (passed verification).

**Sources:** [get-shit-done/bin/lib/phase.cjs:7-7](), [get-shit-done/bin/lib/commands.cjs:17-38]()

---

## Phase Utilities

### `phase-plan-index <phase>`

Generates an index of plans, wave assignments, and completion status for a specific phase.

**Implementation Detail:**
Iterates through canonical plan files [get-shit-done/bin/lib/phase.cjs:18-18](). It extracts frontmatter using `extractFrontmatter` [get-shit-done/bin/lib/phase.cjs:10-10]() to get `wave`, `type`, and `autonomous` settings. It correlates each plan with its corresponding `SUMMARY.md` [get-shit-done/bin/lib/phase.cjs:123-123]() to determine if the plan is finalized.

**Sources:** [get-shit-done/bin/lib/phase.cjs:9-16](), [get-shit-done/bin/lib/phase.cjs:123-123]()

---

## Roadmap Updates

### `roadmap update-plan-progress <phase>`

Syncs progress text in `ROADMAP.md` with the current plan/summary count on disk.

**Implementation Detail:**
Calculates counts by scanning the phase directory using `countPhasePlansAndSummaries` [get-shit-done/bin/lib/roadmap.cjs:41-53](). It performs a regex replacement in the roadmap content to update the `(X/Y plans complete)` status string based on actual files found in `.planning/phases/`.

**Sources:** [get-shit-done/bin/lib/roadmap.cjs:41-53]()

---

# Page: Verification Commands

# Verification Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/graceful-geese-tumble.md](.changeset/graceful-geese-tumble.md)
- [.changeset/lucky-lynx-wave.md](.changeset/lucky-lynx-wave.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/validate.test.ts](sdk/src/query/validate.test.ts)
- [sdk/src/query/validate.ts](sdk/src/query/validate.ts)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)
- [tests/verify-health.test.cjs](tests/verify-health.test.cjs)

</details>



Verification commands in GSD provide a structured, multi-layered approach to ensuring that built features match the original intent and requirements. These commands bridge the gap between "code execution" and "user satisfaction" by automating technical audits, facilitating conversational User Acceptance Testing (UAT), and performing deep code analysis via specialized agents.

The verification suite consists of several primary entry points:
- `/gsd:verify-work`: Conversational UAT and gap detection.
- `/gsd:audit-milestone`: Cross-phase integration and requirements coverage auditing.
- `/gsd:ui-review`: Visual and UX consistency auditing.
- `/gsd:code-review`: Deep static analysis of phase changes with configurable depth.
- `/gsd:code-review-fix`: Automated application of code review findings.
- `/gsd:secure-phase`: Verification of threat mitigations from the `PLAN.md` threat register.
- `/gsd:audit-uat`: Retroactive audit of UAT coverage and quality.

**Sources:** [get-shit-done/bin/gsd-tools.cjs:74-80](), [get-shit-done/bin/lib/commands.cjs:14-38]()

---

## Verification Architecture

Verification follows a "Goal-Backward" methodology. Instead of checking if tasks were completed, it checks if the "Truths" and "Artifacts" defined in the planning phase exist and behave as expected.

### Data Flow and Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["REQUIREMENTS.md<br/>(REQ-IDs)"]
        Truths["PLAN.md<br/>(must_haves.truths)"]
        Threats["PLAN.md<br/>(threat_register)"]
    end

    subgraph "Code Entity Space"
        UAT_File[".planning/phases/XX-name/N-UAT.md"]
        Review_File[".planning/phases/XX-name/REVIEW.md"]
        Validation_File[".planning/phases/XX-name/VALIDATION.md"]
        Gaps["UAT Gaps<br/>(YAML)"]
    end

    subgraph "Orchestration Logic"
        Verify_WF["verify-work.md"]
        Review_WF["code-review.md"]
        Secure_WF["secure-phase.md"]
        Diagnose_WF["diagnose-issues.md"]
        Verifier["gsd-verifier"]
    end

    REQ --> Verifier
    Truths --> Verify_WF
    Threats --> Secure_WF
    Verify_WF --> UAT_File
    Review_WF --> Review_File
    Verifier --> Validation_File
    UAT_File --> Gaps
    Gaps --> Diagnose_WF
```

**Diagram: Verification Data Flow**

**Sources:** [get-shit-done/bin/gsd-tools.cjs:107-116](), [get-shit-done/bin/lib/verify.cjs:1-13](), [get-shit-done/bin/lib/commands.cjs:17-38]()

---

## Technical Validation Commands

GSD provides low-level tools via `gsd-tools.cjs` to validate the structural integrity of the planning artifacts and the project state.

### verify-summary
Checks if a `SUMMARY.md` is valid by verifying:
1. **File Existence**: Spot-checks files mentioned in the summary [get-shit-done/bin/lib/verify.cjs:42-65]().
2. **Commit Integrity**: Validates that referenced commit hashes exist in the git history using `git cat-file -t` [get-shit-done/bin/lib/verify.cjs:67-79]().
3. **Self-Check Status**: Parses the "Self-Check" or "Verification" section for pass/fail indicators [get-shit-done/bin/lib/verify.cjs:81-93]().

### verify plan-structure
Validates a `PLAN.md` file against the GSD specification:
- **Frontmatter**: Ensures required fields like `phase`, `plan`, `type`, `wave`, and `must_haves` are present [get-shit-done/bin/lib/verify.cjs:121-126]().
- **Task Schema**: Checks for `<task>` elements and ensures they contain `<name>` and `<action>` tags [get-shit-done/bin/lib/verify.cjs:128-147]().
- **Consistency**: Warns if a high-wave plan (Wave > 1) has an empty `depends_on` field [get-shit-done/bin/lib/verify.cjs:151-154]().

### verify phase-completeness
Determines if a phase is ready for closure by checking that every `PLAN.md` has a corresponding `SUMMARY.md` [get-shit-done/bin/lib/verify.cjs:188-193]().

**Sources:** [get-shit-done/bin/lib/verify.cjs:15-109](), [get-shit-done/bin/lib/verify.cjs:111-170](), [get-shit-done/bin/lib/verify.cjs:172-195]()

---

## Consistency and Health Checks

The `validate` namespace in `gsd-tools.cjs` provides health monitoring for the entire `.planning/` directory.

| Command | Function | Code Pointer |
| :--- | :--- | :--- |
| `validate consistency` | Checks phase numbering and roadmap synchronization. | [get-shit-done/bin/gsd-tools.cjs:64]() |
| `validate health` | Inspects `.planning/` integrity and repairs missing directories. | [get-shit-done/bin/gsd-tools.cjs:65]() |
| `validate agents` | Verifies that required GSD sub-agents are installed and accessible. | [get-shit-done/bin/gsd-tools.cjs:66]() |

### Implementation Detail: Health Repair
The `validate health --repair` command uses `inspectWorktreeHealth` to detect structural drift and can automatically regenerate missing templates or fix broken state links [get-shit-done/bin/lib/verify.cjs:8]().

**Sources:** [get-shit-done/bin/gsd-tools.cjs:63-67](), [get-shit-done/bin/lib/verify.cjs:8-12]()

---

## Phase Status Determination

GSD calculates the "Health" of a phase not just by task completion, but by verification state. The `determinePhaseStatus` function categorizes phases into five states:

1. **Planned**: Plans exist but no summaries are found [get-shit-done/bin/lib/commands.cjs:20]().
2. **In Progress**: Some plans have summaries, but not all [get-shit-done/bin/lib/commands.cjs:19]().
3. **Executed**: All plans have summaries, but no `VERIFICATION.md` exists or it indicates `gaps_found` [get-shit-done/bin/lib/commands.cjs:30-37]().
4. **Needs Review**: Verification exists but has a status of `human_needed` [get-shit-done/bin/lib/commands.cjs:29]().
5. **Complete**: `VERIFICATION.md` exists and explicitly contains `status: passed` [get-shit-done/bin/lib/commands.cjs:28]().

```mermaid
graph TD
    Start["Check Phase Dir"]
    HasPlans{"Plans > 0?"}
    AllSums{"Summaries >= Plans?"}
    CheckVerif{"Check VERIFICATION.md"}
    
    Start --> HasPlans
    HasPlans -- No --> Pending["Pending"]
    HasPlans -- Yes --> AllSums
    AllSums -- No --> InProgress["In Progress / Planned"]
    AllSums -- Yes --> CheckVerif
    
    CheckVerif -- "status: passed" --> Complete["Complete"]
    CheckVerif -- "status: human_needed" --> NeedsReview["Needs Review"]
    CheckVerif -- "Missing / gaps_found" --> Executed["Executed"]
```

**Diagram: Phase Status Logic Flow**

**Sources:** [get-shit-done/bin/lib/commands.cjs:17-38]()

---

## Summary Table of Verification Agents

| Agent Type | Responsibility | Command Context |
| :--- | :--- | :--- |
| `gsd-verifier` | Goal-backward truth verification | `/gsd:verify-work` |
| `gsd-code-reviewer` | Static analysis of phase diffs vs specs | `/gsd:code-review` |
| `gsd-code-fixer` | Applies intelligent fixes to code review findings | `/gsd:code-review-fix` |
| `gsd-ui-auditor` | Retroactive 6-pillar visual and interaction audit | `/gsd:ui-review` |
| `gsd-security-auditor` | Verifies threat mitigations in threat register | `/gsd:secure-phase` |
| `gsd-nyquist-auditor` | Fills validation gaps by generating behavioral tests | `/gsd:execute-phase` (post-run) |

**Sources:** [get-shit-done/bin/gsd-tools.cjs:107-116](), [get-shit-done/bin/lib/init.cjs:52-54]()

---

# Page: Frontmatter and Template Commands

# Frontmatter and Template Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/frontmatter.cjs](get-shit-done/bin/lib/frontmatter.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/enh-2447-roadmap-wave-deps.test.cjs](tests/enh-2447-roadmap-wave-deps.test.cjs)
- [tests/frontmatter.test.cjs](tests/frontmatter.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



This page documents the frontmatter manipulation and template generation commands provided by `gsd-tools.cjs` and their programmatic equivalents. These utilities enable reading, writing, and validation of YAML frontmatter in markdown files, as well as generating pre-filled templates for `PLAN.md`, `SUMMARY.md`, and `VERIFICATION.md` files.

---

## Overview of Frontmatter Operations

The GSD system stores structured metadata in YAML frontmatter blocks at the top of markdown files. The `gsd-tools.cjs` utility provides atomic commands for manipulating this frontmatter without manual text parsing.

### Command Categories

| Category | Commands | Purpose |
|----------|----------|---------|
| **Read** | `frontmatter get` | Extract frontmatter as JSON [gsd-tools.cjs:99]() |
| **Write** | `frontmatter set`<br/>`frontmatter merge` | Update single field [gsd-tools.cjs:100]()<br/>Merge multiple fields [gsd-tools.cjs:102]() |
| **Validate** | `frontmatter validate` | Check required fields against schema [gsd-tools.cjs:104]() |
| **Generate** | `template fill` | Create pre-filled templates [gsd-tools.cjs:117]() |

**Sources:** [get-shit-done/bin/gsd-tools.cjs:98-126]()

---

## Frontmatter Extraction

### `frontmatter get` Command

Extracts frontmatter from a markdown file and outputs it as JSON.

**Implementation:** The parsing logic is contained in `extractFrontmatter` [get-shit-done/bin/lib/frontmatter.cjs:43-118](). It specifically targets the YAML block at byte 0 of the file using the regex `/^---\r?\n([\s\S]+?)\r?\n---/` to prevent false positives from horizontal rules or code blocks in the document body [get-shit-done/bin/lib/frontmatter.cjs:47-48]().

**Logic Flow: Natural Language to Code Entity**
```mermaid
graph TD
    Input["frontmatter get<br/>path/to/file.md"]
    Read["platformReadSync()<br/>Read file content"]
    Extract["extractFrontmatter()<br/>Parse YAML block"]
    Stack["stack: [{obj, key, indent}]<br/>Track nesting levels"]
    Regex["content.match(/^---/r?/n([/s/S]+?)/r?/n---/)"]
    Split["splitInlineArray()<br/>Quote-aware CSV parser"]
    Output["output() JSON object"]
    
    Input --> Read
    Read --> Regex
    Regex --> Extract
    Extract --> Stack
    Stack --> Split
    Split --> Output
```

**Key Functions:**
- `extractFrontmatter(content)`: Implements the parsing engine using a stack to track nested objects and indentation [get-shit-done/bin/lib/frontmatter.cjs:43-118]().
- `splitInlineArray(body)`: Handles quote-aware splitting of comma-separated values in inline arrays (e.g., `["a, b", c]`) [get-shit-done/bin/lib/frontmatter.cjs:15-41]().

### YAML Parsing Algorithm

The `extractFrontmatter` function implements a custom YAML parser that handles nested objects and arrays without external dependencies.

**Supported Structures:**
- **Simple key-value pairs:** `key: value` [get-shit-done/bin/lib/frontmatter.cjs:73-76]().
- **Inline arrays:** `key: [a, b, c]` — Uses `splitInlineArray` to respect quoted strings containing commas [get-shit-done/bin/lib/frontmatter.cjs:85-88]().
- **Multi-line arrays:** Items starting with `- ` [get-shit-done/bin/lib/frontmatter.cjs:94-114]().
- **Nested objects:** Indentation-based nesting [get-shit-done/bin/lib/frontmatter.cjs:61-84]().

**Edge Case Handling:**
- **Quoted Commas:** The parser correctly handles quoted commas in inline arrays, preventing strings like `"a, b"` from being split into two items [get-shit-done/bin/lib/frontmatter.cjs:15-41]().
- **Body Protection:** The regex `^---` ensures that horizontal rules (`---`) or YAML examples inside markdown code blocks later in the file are not mistaken for frontmatter [get-shit-done/bin/lib/frontmatter.cjs:47-48]().

**Sources:** [get-shit-done/bin/lib/frontmatter.cjs:11-118]()

---

## Frontmatter Modification

### `frontmatter set` and `merge` Logic

Modification relies on reconstructing the YAML block from a JavaScript object and splicing it back into the markdown file.

**Reconstruction Algorithm:**
The `reconstructFrontmatter(obj)` function converts a JavaScript object back to YAML format with intelligent formatting rules [get-shit-done/bin/lib/frontmatter.cjs:120-182]():
- **Compact Arrays:** Uses inline format `[a, b]` if ≤3 items and total length <60 chars [get-shit-done/bin/lib/frontmatter.cjs:127-128]().
- **Safe Quoting:** Automatically quotes values containing `:` or `#` to prevent YAML syntax errors [get-shit-done/bin/lib/frontmatter.cjs:132-132](), [get-shit-done/bin/lib/frontmatter.cjs:174-175]().
- **Nesting:** Supports up to 3 levels of nesting (e.g., `must_haves` -> `artifacts` -> list) [get-shit-done/bin/lib/frontmatter.cjs:135-171]().

**Splicing Logic:**
The `spliceFrontmatter(content, newObj)` function identifies the existing frontmatter block and replaces it, or prepends a new block if none exists [get-shit-done/bin/lib/frontmatter.cjs:184-191]().

**Sources:** [get-shit-done/bin/lib/frontmatter.cjs:120-191]()

---

## Template Fill Operations

### `template fill` Command

Generates pre-filled markdown templates with frontmatter and placeholder content based on the `templateType` [get-shit-done/bin/lib/template.cjs:57-215]().

**Template Generation Logic**
```mermaid
graph TD
    Fill["cmdTemplateFill(cwd, type, options)"]
    Phase["findPhaseInternal()<br/>Resolve directory & slug"]
    Switch{"templateType?"}
    Summ["Summary Template<br/>(Standardized sections)"]
    Plan["Plan Template<br/>(XML Task structure)"]
    Veri["Verification Template<br/>(Tables for truths/artifacts)"]
    Recon["reconstructFrontmatter(frontmatter)"]
    Write["platformWriteSync()<br/>Safe write to disk"]
    
    Fill --> Phase
    Phase --> Switch
    Switch -->|"summary"| Summ
    Switch -->|"plan"| Plan
    Switch -->|"verification"| Veri
    Summ --> Recon
    Plan --> Recon
    Veri --> Recon
    Recon --> Write
```

**Template Types and Contents:**

| Type | Target File | Key Frontmatter Fields |
|------|-------------|------------------------|
| `summary` | `XX-YY-SUMMARY.md` | `subsystem`, `key-files`, `duration`, `completed` [get-shit-done/bin/lib/template.cjs:74-89]() |
| `plan` | `XX-YY-PLAN.md` | `type`, `wave`, `autonomous`, `must_haves` [get-shit-done/bin/lib/template.cjs:119-133]() |
| `verification` | `XX-VERIFICATION.md` | `verified`, `status`, `score` [get-shit-done/bin/lib/template.cjs:171-178]() |

**Sources:** [get-shit-done/bin/lib/template.cjs:56-207]()

### Summary Template Selection

The `cmdTemplateSelect` function uses heuristics to recommend a specific summary template (`minimal`, `standard`, or `complex`) based on the complexity of the corresponding plan [get-shit-done/bin/lib/template.cjs:11-55]().

**Selection Criteria:**
- **Minimal:** ≤2 tasks, ≤3 file mentions, and no "decision" keywords [get-shit-done/bin/lib/template.cjs:40-42]().
- **Complex:** >5 tasks, >6 file mentions, or contains "decision" keywords [get-shit-done/bin/lib/template.cjs:43-45]().
- **Standard:** Default fallback for intermediate complexity [get-shit-done/bin/lib/template.cjs:37-38]().

**Sources:** [get-shit-done/bin/lib/template.cjs:10-54]()

---

## Specialized Parsing: `must_haves` Block

The `parseMustHavesBlock` function handles the deeply nested `must_haves` structure in `PLAN.md` frontmatter [get-shit-done/bin/lib/frontmatter.cjs:193-196](). This is a 3-level nesting: `must_haves` > `artifacts`/`key_links`/`truths` > list of objects.

**Implementation Details:**
- It extracts specific sub-blocks (e.g., `artifacts`) from the raw frontmatter string [get-shit-done/bin/lib/frontmatter.cjs:193-195]().
- It is used primarily by verification logic (e.g., `cmdVerifyArtifacts`, `cmdVerifyKeyLinks`) to audit plan completeness against implementation reality [get-shit-done/bin/lib/verify.cjs:11-11]().

**Sources:** [get-shit-done/bin/lib/frontmatter.cjs:193-196](), [get-shit-done/bin/lib/verify.cjs:1-13]()

---

## Code Entity Reference

### Key Functions and Their Roles

| Function | File | Purpose |
|----------|------|---------|
| `extractFrontmatter` | [get-shit-done/bin/lib/frontmatter.cjs:43]() | Core parsing engine for YAML blocks at byte 0 |
| `splitInlineArray` | [get-shit-done/bin/lib/frontmatter.cjs:15]() | Quote-aware array splitter for YAML inline syntax |
| `reconstructFrontmatter` | [get-shit-done/bin/lib/frontmatter.cjs:120]() | Serializes JS objects to YAML strings with safe quoting |
| `spliceFrontmatter` | [get-shit-done/bin/lib/frontmatter.cjs:184]() | Updates markdown file content by replacing frontmatter block |
| `cmdTemplateFill` | [get-shit-done/bin/lib/template.cjs:56]() | Orchestrates template creation and file writing |
| `cmdVerifyPlanStructure` | [get-shit-done/bin/lib/verify.cjs:111]() | Validates required frontmatter fields and task XML structure |

**Sources:** [get-shit-done/bin/lib/frontmatter.cjs:1-196](), [get-shit-done/bin/lib/template.cjs:1-215](), [get-shit-done/bin/lib/verify.cjs:111-170]()

---

# Page: Init and Utility Commands

# Init and Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3491-nested-git-detection.md](.changeset/3491-nested-git-detection.md)
- [.changeset/clever-zebras-snooze.md](.changeset/clever-zebras-snooze.md)
- [.changeset/new-project-agent-diagnostics.md](.changeset/new-project-agent-diagnostics.md)
- [.changeset/noble-mice-squeak.md](.changeset/noble-mice-squeak.md)
- [.changeset/sdk-init-phase-flags.md](.changeset/sdk-init-phase-flags.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/init-complex.test.ts](sdk/src/query/init-complex.test.ts)
- [sdk/src/query/init-complex.ts](sdk/src/query/init-complex.ts)
- [sdk/src/query/init.test.ts](sdk/src/query/init.test.ts)
- [sdk/src/query/init.ts](sdk/src/query/init.ts)
- [tests/bug-2399-commit-docs-plan-phase.test.cjs](tests/bug-2399-commit-docs-plan-phase.test.cjs)
- [tests/bug-2418-antigravity-bare-path.test.cjs](tests/bug-2418-antigravity-bare-path.test.cjs)
- [tests/bug-2419-project-researcher-agent.test.cjs](tests/bug-2419-project-researcher-agent.test.cjs)
- [tests/bug-2421-planner-grep-gate-hygiene.test.cjs](tests/bug-2421-planner-grep-gate-hygiene.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



**Purpose:** This page documents the `init` and utility commands provided by `gsd-tools.cjs`. Init commands aggregate workflow context in a single call to minimize orchestrator token usage and provide a single source of truth for workflow flags. Utility commands provide common operations like model resolution, git commits, slug generation, and project root detection.

For other `gsd-tools` command categories, see:
- State management commands: [9.2]()
- Phase and roadmap commands: [9.3]()
- Verification commands: [9.4]()
- Frontmatter and template commands: [9.5]()

---

## Init Commands Overview

Init commands implement the **context aggregation pattern** that enables GSD's thin orchestrator architecture. Instead of workflows making multiple file reads (inflating orchestrator context), they call a single init command that returns all necessary context as JSON.

### Design Pattern: Context Aggregation

The following diagram illustrates how `gsd-tools.cjs` bridges the gap between the filesystem and the AI orchestrator.

Title: "GSD Context Aggregation Flow"
```mermaid
graph LR
    Workflow["Workflow Orchestrator<br/>(e.g., execute-phase.md)"]
    Init["gsd-tools.cjs init command<br/>(cmdInitExecutePhase)"]
    FS["File System<br/>(STATE.md, ROADMAP.md,<br/>config.json, phase dirs)"]
    JSON["JSON Output<br/>(Aggregated Context)"]
    
    Workflow -->|"node gsd-tools.cjs init execute-phase"| Init
    Init -->|"loadConfig() / findPhaseInternal()"| FS
    FS -->|"Data Aggregation"| Init
    Init -->|"output(result, raw)"| JSON
    JSON -->|"Parse via bash/jq"| Workflow
    
    subgraph "Natural Language Space"
    Workflow
    end
    
    subgraph "Code Entity Space"
    Init
    FS
    end
```

**Benefits:**
- **Token Efficiency:** Orchestrator context stays small because it only tracks paths and flags, not full file contents [get-shit-done/bin/lib/init.cjs:166-172]().
- **Fresh Context:** Subagents (planner, executor) spawn with fresh context windows using the provided paths [get-shit-done/bin/lib/init.cjs:150-156]().
- **Agent Status:** All init outputs include `agents_installed` and `missing_agents` fields to detect if specialized agents are available [get-shit-done/bin/lib/init.cjs:52-54]().
- **Localization:** Injects `response_language` into all init outputs to ensure cross-session continuity in the user's preferred language [get-shit-done/bin/lib/init.cjs:55-61]().

Sources: [get-shit-done/bin/lib/init.cjs:1-77](), [get-shit-done/bin/gsd-tools.cjs:15-23]()

---

## Init Command Reference

### `init execute-phase`

Aggregates all context needed for the `execute-phase` workflow, including model resolution, branch naming, and plan inventory.

**Usage:**
```bash
gsd-tools init execute-phase <phase> [--raw]
```

**Key Implementation Details:**
- **Model Resolution:** Resolves `executor_model` and `verifier_model` via `resolveModelInternal` [get-shit-done/bin/lib/init.cjs:195-196]().
- **Branch Naming:** Pre-computes branch names based on `branching_strategy` and templates like `phase_branch_template` or `milestone_branch_template` [get-shit-done/bin/lib/init.cjs:230-239]().
- **Requirement Mapping:** Extracts requirement IDs from the `ROADMAP.md` section corresponding to the phase [get-shit-done/bin/lib/init.cjs:189-191]().
- **Archived Phase Handling:** Detects if a phase number matches an archived phase from a prior milestone to prevent path collisions [get-shit-done/bin/lib/init.cjs:167-169]().

Sources: [get-shit-done/bin/lib/init.cjs:150-241](), [tests/init.test.cjs:22-68]()

### `init plan-phase`

Aggregates context for the `plan-phase` workflow, including researcher/planner models and file paths for phase-specific artifacts.

**Usage:**
```bash
gsd-tools init plan-phase <phase> [--raw]
```

**Key Fields:**
- **Specialized Models:** Returns `researcher_model`, `planner_model`, and `checker_model` [get-shit-done/bin/lib/init.cjs:257-259]().
- **Workflow Toggles:** Exposes `research_enabled`, `plan_checker_enabled`, and `text_mode` [get-shit-done/bin/lib/init.cjs:262-266]().
- **Artifact Paths:** Returns relative POSIX paths for `CONTEXT.md`, `RESEARCH.md`, `VERIFICATION.md`, and `UAT.md` [get-shit-done/bin/lib/init.cjs:316-325]().

Sources: [get-shit-done/bin/lib/init.cjs:243-333](), [tests/init.test.cjs:70-110]()

### `init progress`

Aggregates project-level paths for the progress tracking workflow.

**Usage:**
```bash
gsd-tools init progress [--raw]
```

**Logic:**
- Returns standard paths for `STATE.md`, `ROADMAP.md`, `PROJECT.md`, and `config.json` [get-shit-done/bin/lib/init.cjs:352-358]().
- Injects `project_root` and agent installation status via `withProjectRoot` [get-shit-done/bin/lib/init.cjs:47-77]().

Sources: [get-shit-done/bin/lib/init.cjs:345-360](), [tests/init.test.cjs:112-121]()

---

## Utility Commands Reference

### `phase next-decimal`

Calculates the next available decimal phase number (e.g., if `06` and `06.1` exist, it returns `06.2`).

**Usage:**
```bash
gsd-tools phase next-decimal <base-phase> [--raw]
```

**Logic:**
- Scans both the filesystem directory names and `ROADMAP.md` headers for existing decimal patterns [get-shit-done/bin/lib/phase.cjs:156-175]().
- Increments the highest found decimal by 1 [get-shit-done/bin/lib/phase.cjs:177-182]().
- Prevents "filling gaps" to ensure a linear chronological history [get-shit-done/bin/lib/phase.cjs:177-182]().

Sources: [get-shit-done/bin/lib/phase.cjs:148-189](), [tests/phase.test.cjs:129-172]()

### `resolve-model`

Resolves the specific model ID for an agent type based on the active `model_profile` (quality, balanced, budget) or `model_overrides`.

**Usage:**
```bash
gsd-tools resolve-model <agent-type> [--raw]
```

**Implementation:**
- Checks `model_overrides` in `config.json` first [get-shit-done/bin/lib/core.cjs:100-105]().
- If not overridden, maps the agent type to a model using the profile defined in `config.json` via `resolveModelInternal` [get-shit-done/bin/lib/core.cjs:107-111]().

Sources: [get-shit-done/bin/lib/core.cjs:97-115](), [tests/init.test.cjs:36-68]()

### `find-project-root`

Walks up the directory tree to find the project root that owns the `.planning/` directory.

**Logic:**
- **Sub-repo Awareness:** Detects if the current directory is a sub-repo listed in `.planning/config.json` [get-shit-done/bin/lib/core.cjs:106-112]().
- **Git Heuristic:** If no explicit configuration is found, it uses the presence of a `.git` directory alongside a parent's `.planning/` as a heuristic [get-shit-done/bin/lib/core.cjs:123-125]().

Sources: [get-shit-done/bin/lib/core.cjs:66-130](), [tests/core.test.cjs:34-36]()

---

## Implementation Details

### Model Resolution Logic

Model resolution is handled by `resolveModelInternal` which maps logical agent roles to specific model identifiers.

Title: "Model Resolution Flow"
```mermaid
graph TD
    A["resolveModelInternal(agentType)"] --> B{"model_overrides[agentType]?"}
    B -- "Yes" --> C["Return Override Model"]
    B -- "No" --> D{"config.model_profile"}
    D -- "quality" --> E["Return High-Tier Model"]
    D -- "balanced" --> F["Return Mid-Tier Model"]
    D -- "budget" --> G["Return Low-Tier Model"]
    
    subgraph "Code Entities"
    A
    B
    D
    end
```

Sources: [get-shit-done/bin/lib/core.cjs:97-115](), [tests/init.test.cjs:36-68]()

### Temp File Management

Utility commands that generate large JSON payloads (exceeding 50KB) use a specialized temp file system to bypass shell buffer limits [get-shit-done/bin/lib/core.cjs:126-135]().

**Mechanism:**
- **Isolation:** Temp files are stored in `os.tmpdir()/gsd` to prevent interference with other system processes [get-shit-done/bin/lib/core.cjs:87]().
- **Reaping:** The `reapStaleTempFiles` function runs before each write to remove files older than 5 minutes [get-shit-done/bin/lib/core.cjs:93-117]().
- **Detection:** Callers detect temp files by the `@file:` prefix in the output string [get-shit-done/bin/lib/core.cjs:132]().

Sources: [get-shit-done/bin/lib/core.cjs:74-142]()

---

# Page: GSD SDK (@gsd-build/sdk)

# GSD SDK (@gsd-build/sdk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.changeset/witty-hawks-jump.md](.changeset/witty-hawks-jump.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [get-shit-done/workflows/profile-user.md](get-shit-done/workflows/profile-user.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [sdk/src/context-engine.test.ts](sdk/src/context-engine.test.ts)
- [sdk/src/context-engine.ts](sdk/src/context-engine.ts)
- [sdk/src/context-truncation.test.ts](sdk/src/context-truncation.test.ts)
- [sdk/src/context-truncation.ts](sdk/src/context-truncation.ts)
- [sdk/src/index.ts](sdk/src/index.ts)
- [sdk/src/init-runner.test.ts](sdk/src/init-runner.test.ts)
- [sdk/src/init-runner.ts](sdk/src/init-runner.ts)
- [sdk/src/milestone-runner.test.ts](sdk/src/milestone-runner.test.ts)
- [sdk/src/phase-prompt.test.ts](sdk/src/phase-prompt.test.ts)
- [sdk/src/phase-prompt.ts](sdk/src/phase-prompt.ts)
- [sdk/src/runtime-bridge-options.test.ts](sdk/src/runtime-bridge-options.test.ts)
- [sdk/src/tool-scoping.ts](sdk/src/tool-scoping.ts)
- [sdk/src/types.ts](sdk/src/types.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



The GSD SDK is a TypeScript-based programmatic interface for the "Get Shit Done" framework. It enables developers to integrate GSD's autonomous project execution capabilities into their own applications, CI/CD pipelines, or custom AI runtimes. While the GSD CLI provides an interactive experience within existing AI environments (like Claude Code), the SDK provides a headless engine for executing plans, phases, and full milestones autonomously.

## Core Purpose and Capabilities

The SDK abstracts the complexity of GSD's internal state machine, tool-calling protocols, and prompt engineering into a high-level API.

*   **Programmatic Execution**: Run specific `PLAN.md` files or entire roadmap phases via code.
*   **Headless Operation**: Execute workflows without requiring a human-in-the-loop, using "Auto Mode" for self-discussion and autonomous decision-making. [sdk/src/index.ts:65-65](), [sdk/src/index.ts:165-168]()
*   **Event-Driven Architecture**: Monitor execution progress through a structured event stream (e.g., tool calls, task progress, cost updates). [sdk/src/index.ts:69-69](), [sdk/src/index.ts:113-115]()
*   **State Bridge**: Uses `GSDTools` to ensure that programmatic execution remains perfectly synchronized with the `.planning/` directory structure, supporting both native TypeScript dispatch and synchronous CJS compatibility. [sdk/src/index.ts:128-146](), [CONTEXT.md:22-23]()

### High-Level Architecture

The following diagram illustrates how the SDK bridges the gap between high-level user intent (Natural Language) and the underlying codebase entities.

**Diagram: SDK Intent-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Build a Login Page'"]
        PhaseGoal["'Complete Phase 01'"]
    end

    subgraph "GSD SDK (Code Entity Space)"
        GSDClass["class GSD"]
        PhaseRunner["class PhaseRunner"]
        PlanningRuntime["class PlanningRuntime"]
        GSDTools["class GSDTools"]
        SyncRuntimeBridge["Sync Runtime Bridge Module"]
    end

    subgraph "System Artifacts"
        PLAN["PLAN.md"]
        ROADMAP["ROADMAP.md"]
        STATE["STATE.md"]
    end

    UserIntent -->|bootstraps| PlanningRuntime
    PlanningRuntime -->|manages| STATE
    PhaseGoal -->|orchestrated by| PhaseRunner
    GSDClass -->|instantiates| PhaseRunner
    PhaseRunner -->|executes| PLAN
    PhaseRunner -->|queries state via| GSDTools
    GSDTools -->|routes through| SyncRuntimeBridge
    SyncRuntimeBridge -->|reads/writes| SystemArtifacts
```
Sources: [sdk/src/index.ts:44-66](), [sdk/src/index.ts:158-180](), [sdk/src/index.ts:40-40](), [CONTEXT.md:22-23]()

---

## SDK Overview and GSD Class

The `GSD` class is the primary entry point for the SDK. It manages configuration, event streaming, and orchestration of execution sessions. It utilizes a `GSDTools` instance to decide whether to execute state operations natively or via a bridge.

*   **`executePlan(planPath)`**: Executes a single atomic plan file. It parses the plan, loads project config, and runs a `runPlanSession`. [sdk/src/index.ts:82-108]()
*   **`runPhase(phaseNumber)`**: Orchestrates the full lifecycle of a phase (Discuss to Advance). [sdk/src/index.ts:158-180]()
*   **`run(prompt)`**: The highest-level method; it analyzes the roadmap and executes all incomplete phases in order to achieve a milestone goal. [sdk/src/index.ts:182-185]()
*   **`createTools()`**: Factory for the `GSDTools` bridge, which provides typed access to the underlying project state. [sdk/src/index.ts:128-146]()

For details, see [SDK Overview and GSD Class](#10.1).

---

## Phase Runner and Lifecycle

The `PhaseRunner` is the core state machine that drives a phase through its mandatory steps. It ensures that no phase is executed without proper research and that no work is advanced without verification.

### The Lifecycle State Machine
The runner follows a strict monotonic progression:
`Discuss` → `Research` → `Plan` → `Execute` → `Verify` → `Advance`. [sdk/src/index.ts:149-149]()

**Diagram: SDK Dispatch and Runtime Bridge**
```mermaid
graph TD
    subgraph "Execution Request"
        Req["RuntimeBridgeExecuteInput"]
    end

    subgraph "Routing Logic"
        SyncBridge["Sync Runtime Bridge Module"]
        DispatchPolicy["Dispatch Policy Module"]
    end

    subgraph "Adapters"
        Native["Native Dispatch Adapter Module"]
        Subprocess["Query Subprocess Adapter Module"]
    end

    Req --> SyncBridge
    SyncBridge --> DispatchPolicy
    DispatchPolicy -->|preferNative| Native
    DispatchPolicy -->|fallback| Subprocess
```
Sources: [CONTEXT.md:11-21](), [CONTEXT.md:22-23](), [CONTEXT.md:31-33](), [CONTEXT.md:43-45]()

For details, see [Phase Runner and Lifecycle](#10.2).

---

## SDK Internals and Transports

The SDK relies on several internal engines and a robust bridge layer to handle execution policy and communication.

*   **Sync Runtime Bridge**: Enables CJS dispatchers to invoke SDK query handlers in-process using `synckit` for synchronous-friendly execution. [CONTEXT.md:22-23]()
*   **Project-Root Resolution**: A unified module that applies four heuristics (including `.planning/` guard and `sub_repos` traversal) to find the project root across CJS and SDK runtimes. [CONTEXT.md:67-68](), [.changeset/curious-bears-zip.md:5-5]()
*   **Context Engine**: Resolves the specific set of files and environment needed for a phase. [sdk/src/index.ts:35-35](), [sdk/src/index.ts:161-161]()
*   **Prompt Factory**: Assembles complete prompts for each phase type by reading workflow and agent definition files. [sdk/src/index.ts:36-36](), [sdk/src/index.ts:160-160]()
*   **State Document Module**: Shared pure transform module for parsing and reconstructing `STATE.md` frontmatter. [CONTEXT.md:37-38]()

For details, see [SDK Internals and Transports](#10.3).

---

## Configuration and Defaults

The SDK reads from `.planning/config.json` and merges it with defaults from `config-defaults.manifest.json`. [sdk/src/index.ts:90-90](), [CONTEXT.md:58-59]()

| Config Key | Default | Description |
|:---|:---|:---|
| `maxBudgetUsd` | `5.0` | Maximum cost allowed for an execution session. [sdk/src/index.ts:63-63]() |
| `maxTurns` | `50` | Maximum agentic turns before the session is terminated. [sdk/src/index.ts:64-64]() |
| `autoMode` | `false` | When enabled, sets `auto_advance=true` and `skip_discuss=false`. [sdk/src/index.ts:65-65](), [sdk/src/index.ts:165-168]() |
| `strictSdk` | `undefined` | If true, fail fast when a query command has no native adapter. [sdk/src/index.ts:53-53](), [sdk/src/types.ts:206-207]() |

Sources: [sdk/src/index.ts:57-70](), [sdk/src/types.ts:197-220](), [CONTEXT.md:58-59]()

---

# Page: SDK Overview and GSD Class

# SDK Overview and GSD Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/bold-finches-rally.md](.changeset/bold-finches-rally.md)
- [.changeset/witty-hawks-jump.md](.changeset/witty-hawks-jump.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [docs/skills/discovery-contract.md](docs/skills/discovery-contract.md)
- [get-shit-done/workflows/profile-user.md](get-shit-done/workflows/profile-user.md)
- [sdk/src/cli.ts](sdk/src/cli.ts)
- [sdk/src/context-engine.test.ts](sdk/src/context-engine.test.ts)
- [sdk/src/context-engine.ts](sdk/src/context-engine.ts)
- [sdk/src/context-truncation.test.ts](sdk/src/context-truncation.test.ts)
- [sdk/src/context-truncation.ts](sdk/src/context-truncation.ts)
- [sdk/src/gsd-transport-policy.test.ts](sdk/src/gsd-transport-policy.test.ts)
- [sdk/src/gsd-transport-policy.ts](sdk/src/gsd-transport-policy.ts)
- [sdk/src/gsd-transport.test.ts](sdk/src/gsd-transport.test.ts)
- [sdk/src/gsd-transport.ts](sdk/src/gsd-transport.ts)
- [sdk/src/index.ts](sdk/src/index.ts)
- [sdk/src/init-runner.test.ts](sdk/src/init-runner.test.ts)
- [sdk/src/init-runner.ts](sdk/src/init-runner.ts)
- [sdk/src/milestone-runner.test.ts](sdk/src/milestone-runner.test.ts)
- [sdk/src/phase-prompt.test.ts](sdk/src/phase-prompt.test.ts)
- [sdk/src/phase-prompt.ts](sdk/src/phase-prompt.ts)
- [sdk/src/query-runtime-seam-coverage.test.ts](sdk/src/query-runtime-seam-coverage.test.ts)
- [sdk/src/query/command-family-handlers.ts](sdk/src/query/command-family-handlers.ts)
- [sdk/src/query/command-resolution.test.ts](sdk/src/query/command-resolution.test.ts)
- [sdk/src/query/helpers.test.ts](sdk/src/query/helpers.test.ts)
- [sdk/src/query/helpers.ts](sdk/src/query/helpers.ts)
- [sdk/src/query/skills.test.ts](sdk/src/query/skills.test.ts)
- [sdk/src/query/skills.ts](sdk/src/query/skills.ts)
- [sdk/src/query/sub-repos-root.integration.test.ts](sdk/src/query/sub-repos-root.integration.test.ts)
- [sdk/src/query/utils.ts](sdk/src/query/utils.ts)
- [sdk/src/runtime-bridge-options.test.ts](sdk/src/runtime-bridge-options.test.ts)
- [sdk/src/tool-scoping.ts](sdk/src/tool-scoping.ts)
- [sdk/src/types.ts](sdk/src/types.ts)
- [tests/bug-2791-sdk-workstream-env.test.cjs](tests/bug-2791-sdk-workstream-env.test.cjs)

</details>



The `@gsd-build/sdk` package provides a programmatic interface for executing GSD (Get Shit Done) workflows. It allows developers to integrate AI-driven, spec-first development into their own applications, CI/CD pipelines, or autonomous agents without relying on an interactive CLI session [sdk/src/index.ts:1-5]().

The SDK encapsulates the complex logic of plan parsing, state management via `gsd-tools`, and agentic execution loops into a high-level TypeScript API [sdk/src/index.ts:42-44]().

## Core Architecture

The SDK follows a layered architecture where the `GSD` class acts as the primary entry point, orchestrating specialized components for different stages of the development lifecycle.

### System Architecture and Entity Mapping
The following diagram maps high-level system concepts to their corresponding classes and files in the codebase.

Title: GSD SDK Component Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Run a Milestone'"]
        B["'Execute a Phase'"]
        C["'Run a Single Plan'"]
        D["'Manage State'"]
    end

    subgraph "CodeEntitySpace"
        A --> GSD_RUN["GSD.run() [sdk/src/index.ts]"]
        B --> PHASE_RUNNER["PhaseRunner.run() [sdk/src/phase-runner.ts]"]
        C --> PLAN_SESSION["runPlanSession() [sdk/src/session-runner.ts]"]
        D --> GSD_TOOLS["GSDTools [sdk/src/gsd-tools.ts]"]
        
        PHASE_RUNNER -->|Uses| GSD_TOOLS
        PHASE_RUNNER -->|Uses| PROMPT_FACTORY["PromptFactory [sdk/src/phase-prompt.ts]"]
        PHASE_RUNNER -->|Uses| CONTEXT_ENGINE["ContextEngine [sdk/src/context-engine.ts]"]
        
        GSD_TOOLS -->|NativeQuery| REGISTRY["QueryRegistry [sdk/src/query/registry.ts]"]
        GSD_TOOLS -->|Transport| TRANSPORT["GSDTransport [sdk/src/gsd-transport.ts]"]
    end
```
Sources: [sdk/src/index.ts:44-165](), [sdk/src/gsd-transport.ts:34-38](), [sdk/src/phase-runner.ts:170-179](), [sdk/src/query/registry.ts:1-10]()

## The GSD Class

The `GSD` class is the main coordinator. It manages project configuration, initializes the event stream, and provides methods for various execution granularities. It supports a `workstream` option to route `.planning/` operations to specific workstream subdirectories [sdk/src/index.ts:44-66]().

### Key API Methods

| Method | Purpose | Scope |
| :--- | :--- | :--- |
| `executePlan(path, opts)` | Executes a single `PLAN.md` file by parsing it and starting a session [sdk/src/index.ts:82-108](). | Single Plan |
| `runPhase(number, opts)` | Runs the full lifecycle: Discuss → Research → Plan → Execute → Verify → Advance [sdk/src/index.ts:158-180](). | Single Phase |
| `run(prompt, opts)` | Discovers and executes all incomplete phases in a milestone [sdk/src/index.ts:182-187](). | Full Milestone |
| `addTransport(handler)` | Attaches a listener for real-time execution events [sdk/src/index.ts:121-123](). | Observability |
| `createTools()` | Creates a `GSDTools` instance for state mutations (STATE.md, ROADMAP.md) [sdk/src/index.ts:128-146](). | State Management |

### Data Flow: Milestone Execution
When `GSD.run()` is called, it triggers a discovery and execution loop that interacts with the roadmap via `GSDTools`.

Title: Milestone Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant GSD as "GSD [sdk/src/index.ts]"
    participant Tools as "GSDTools [sdk/src/gsd-tools.ts]"
    participant PR as "PhaseRunner [sdk/src/phase-runner.ts]"

    User->>GSD: run("Build auth system")
    GSD->>Tools: roadmapAnalyze()
    Tools-->>GSD: RoadmapAnalysis (Phases 1, 2, 3)
    
    loop For each incomplete phase
        GSD->>PR: run(phaseNumber)
        PR->>Tools: initPhaseOp()
        PR->>PR: Lifecycle (Discuss -> Research -> Plan -> Execute -> Verify -> Advance)
        PR-->>GSD: PhaseRunnerResult
        GSD->>Tools: roadmapAnalyze() (Re-discover for dynamic phases)
    end
    
    GSD-->>User: MilestoneRunnerResult
```
Sources: [sdk/src/index.ts:158-180](), [sdk/src/index.ts:182-187](), [sdk/src/phase-runner.ts:149-152]()

## Transport and Bridge Architecture

The SDK uses a flexible transport system to handle operations that can be performed either natively (within the SDK process) or via a subprocess fallback (calling the `gsd-tools.cjs` CLI).

### GSDTransport
The `GSDTransport` class decides how to dispatch a request based on the `TransportPolicy` [sdk/src/gsd-transport.ts:34-44]().
- **Native Dispatch**: Uses the `QueryRegistry` to find a registered TypeScript handler [sdk/src/gsd-transport.ts:46-50]().
- **Subprocess Fallback**: If a command is not registered or if native dispatch fails (and policy allows), it executes the legacy CLI command via `execSubprocessJson` or `execSubprocessRaw` [sdk/src/gsd-transport.ts:56-69]().
- **Safety**: It prevents "double-execution" by rethrowing timeout errors rather than falling back [sdk/src/gsd-transport.ts:86-92]().
- **Workstream Handling**: Phase 5.0 updates allow native dispatch to correctly thread `projectDir` and `workstream` per-request [sdk/src/gsd-transport.ts:71-76]().

### Event Stream
The `GSDEventStream` provides a unified interface for observing execution. It supports multiple transports simultaneously, such as `CLITransport` for terminal output and `WSTransport` for WebSocket-based monitoring [sdk/src/index.ts:69-70](), [sdk/src/cli.ts:15-16]().

Sources: [sdk/src/gsd-transport.ts:34-69](), [sdk/src/index.ts:117-123](), [sdk/src/cli.ts:14-17]()

## Agent Skills and Prompt Assembly

The SDK mirrors the legacy `gsd-tools.cjs` behavior for injecting agent-specific skills into system prompts.

### PromptFactory and Agent Skills
The `PromptFactory` assembles complete prompts by reading workflow and agent definition files [sdk/src/phase-prompt.ts:78-84](). It uses `agentSkills` to read `config.agent_skills[agentType]` from `.planning/config.json` and emits the `<agent_skills>` XML block [sdk/src/query/skills.ts:2-10]().

- **Global Skills**: Skills prefixed with `global:` resolve through a runtime-aware global skills directory policy (e.g., `~/.claude/skills/` for Claude, `~/.config/opencode/skills/` for OpenCode) [sdk/src/query/skills.ts:88-105](), [sdk/src/query/helpers.ts:41-84]().
- **Cache Optimization**: Prompts are assembled with a stable prefix (Agent Instructions + Workflow Process) followed by a variable suffix (Context Files) to maximize LLM provider prompt caching [sdk/src/phase-prompt.ts:126-165]().

Title: Skill Resolution and Prompt Assembly
```mermaid
graph TD
    subgraph "QueryHandlers [sdk/src/query/skills.ts]"
        SKILLS["agentSkills()"]
    end

    subgraph "PromptGeneration [sdk/src/phase-prompt.ts]"
        PF["PromptFactory.buildPrompt()"]
    end

    subgraph "Storage"
        CONF[".planning/config.json"]
        G_DIR["Global Skills Dir"]
        P_DIR["Project Skills Dir"]
    end

    PF -->|Calls| SKILLS
    SKILLS -->|Reads| CONF
    SKILLS -->|Resolves| G_DIR
    SKILLS -->|Resolves| P_DIR
    SKILLS -->|Returns| XML["&lt;agent_skills&gt; XML Block"]
    XML --> PF
```
Sources: [sdk/src/query/skills.ts:54-143](), [sdk/src/phase-prompt.ts:109-168](), [sdk/src/query/helpers.ts:117-131]()

## Configuration and Runtime Detection

The SDK dynamically detects the AI runtime to ensure correct path resolution for agents and skills.

- **Runtime Detection**: Precedence follows `GSD_RUNTIME` env var, then `config.runtime` in `.planning/config.json`, falling back to `claude` [sdk/src/query/helpers.ts:95-105]().
- **Config Loading**: The `loadConfig` utility handles merging defaults with project-local settings and supports workstream isolation [sdk/src/index.ts:89-90]().
- **CLI Entry Point**: The `gsd-sdk` CLI supports `run`, `auto`, `init`, and `query` commands, providing a wrapper around the SDK's programmatic capabilities [sdk/src/cli.ts:184-197]().

Sources: [sdk/src/query/helpers.ts:95-105](), [sdk/src/cli.ts:184-197](), [sdk/src/index.ts:57-70]()

---

# Page: Phase Runner and Lifecycle

# Phase Runner and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/fix-3339-human-needed-verification-pending.md](.changeset/fix-3339-human-needed-verification-pending.md)
- [.changeset/proud-sloths-rally.md](.changeset/proud-sloths-rally.md)
- [.changeset/verifier-debt-gate.md](.changeset/verifier-debt-gate.md)
- [.changeset/witty-hawks-jump.md](.changeset/witty-hawks-jump.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [get-shit-done/workflows/profile-user.md](get-shit-done/workflows/profile-user.md)
- [sdk/src/context-engine.test.ts](sdk/src/context-engine.test.ts)
- [sdk/src/context-engine.ts](sdk/src/context-engine.ts)
- [sdk/src/context-truncation.test.ts](sdk/src/context-truncation.test.ts)
- [sdk/src/context-truncation.ts](sdk/src/context-truncation.ts)
- [sdk/src/index.ts](sdk/src/index.ts)
- [sdk/src/init-runner.test.ts](sdk/src/init-runner.test.ts)
- [sdk/src/init-runner.ts](sdk/src/init-runner.ts)
- [sdk/src/milestone-runner.test.ts](sdk/src/milestone-runner.test.ts)
- [sdk/src/phase-prompt.test.ts](sdk/src/phase-prompt.test.ts)
- [sdk/src/phase-prompt.ts](sdk/src/phase-prompt.ts)
- [sdk/src/phase-runner.test.ts](sdk/src/phase-runner.test.ts)
- [sdk/src/phase-runner.ts](sdk/src/phase-runner.ts)
- [sdk/src/prompt-builder.test.ts](sdk/src/prompt-builder.test.ts)
- [sdk/src/prompt-builder.ts](sdk/src/prompt-builder.ts)
- [sdk/src/query/check-ship-ready.test.ts](sdk/src/query/check-ship-ready.test.ts)
- [sdk/src/query/check-ship-ready.ts](sdk/src/query/check-ship-ready.ts)
- [sdk/src/runtime-bridge-options.test.ts](sdk/src/runtime-bridge-options.test.ts)
- [sdk/src/tool-scoping.ts](sdk/src/tool-scoping.ts)
- [sdk/src/types.ts](sdk/src/types.ts)

</details>



The `PhaseRunner` is the core state machine of the GSD SDK, responsible for driving a single phase through its complete development lifecycle. It orchestrates the transition between discussion, research, planning, execution, and verification, ensuring that each step produces the necessary artifacts before proceeding.

## PhaseRunner State Machine

The `PhaseRunner` implements a linear state machine that mirrors the GSD development philosophy. It manages dependencies between steps, such as ensuring `CONTEXT.md` exists before planning or that a `PLAN.md` is validated before execution.

### Lifecycle Flow
The standard flow follows these steps:
1.  **Discuss**: Analyze the phase goal and generate `CONTEXT.md`. In headless mode, the AI "self-discusses" by analyzing existing project artifacts [sdk/src/phase-runner.ts:154-196](), [sdk/src/phase-prompt.ts:25-32]().
2.  **Research**: Perform technical investigation and generate `RESEARCH.md` [sdk/src/phase-runner.ts:199-206]().
3.  **Research Gate**: A validation step that checks `RESEARCH.md` for unresolved open questions before allowing planning to start [sdk/src/phase-runner.ts:208-221](), [sdk/src/research-gate.ts:32-32]().
4.  **Plan**: Break down the phase into atomic, verifiable tasks in `PLAN.md` [sdk/src/phase-runner.ts:225-245]().
5.  **Plan-Check**: (Optional) Use `gsd-plan-checker` to audit the plan against quality dimensions [sdk/src/phase-runner.ts:247-255]().
6.  **Execute**: Run the plan tasks, typically in parallel waves [sdk/src/phase-runner.ts:257-295]().
7.  **Verify**: Audit the completed work against the "Must-Haves" and requirements [sdk/src/phase-runner.ts:297-339]().
8.  **Advance**: Mark the phase as complete in the roadmap and state files [sdk/src/phase-runner.ts:341-349]().

### Data Flow Diagram: Phase Lifecycle
This diagram illustrates how the `PhaseRunner` transitions through `PhaseStepType` and which artifacts are produced at each stage.

```mermaid
graph TD
    subgraph "PhaseRunner Lifecycle [sdk/src/phase-runner.ts]"
        START["PhaseStart Event"] --> DISC["PhaseStepType.Discuss"]
        DISC --> RES["PhaseStepType.Research"]
        RES --> GATE{"checkResearchGate()"}
        GATE -- "pass: true" --> PLAN["PhaseStepType.Plan"]
        GATE -- "pass: false" --> BLOCK["invokeBlockerCallback()"]
        PLAN --> PCHK["PhaseStepType.PlanCheck"]
        PCHK --> EXEC["PhaseStepType.Execute"]
        EXEC --> VER["PhaseStepType.Verify"]
        VER --> ADV["PhaseStepType.Advance"]
        ADV --> END["PhaseComplete Event"]
    end

    subgraph "Artifact Space [.planning/phases/N/]"
        DISC -.-> CON["CONTEXT.md"]
        RES -.-> RMD["RESEARCH.md"]
        PLAN -.-> PMD["PLAN.md"]
        EXEC -.-> SUM["SUMMARY.md"]
        VER -.-> VMD["VERIFICATION.md"]
    end

    CON --> PLAN
    PMD --> PCHK
    PCHK --> EXEC
    SUM --> VER
```
**Sources:** [sdk/src/phase-runner.ts:107-357](), [sdk/src/types.ts:227-234]()

---

## PhaseRunnerDeps and Configuration

The `PhaseRunner` is initialized with a `PhaseRunnerDeps` object, which provides the necessary tools and engines for execution.

| Dependency | Type | Role |
| :--- | :--- | :--- |
| `projectDir` | `string` | The root directory of the project [sdk/src/phase-runner.ts:71-71](). |
| `tools` | `GSDTools` | Bridge to the `gsd-tools.cjs` CLI for state/file operations [sdk/src/phase-runner.ts:72-72](). |
| `promptFactory` | `PromptFactory` | Assembles system prompts for various agents [sdk/src/phase-runner.ts:73-73](). |
| `contextEngine` | `ContextEngine` | Manages file manifests and context window injection [sdk/src/phase-runner.ts:74-74](). |
| `eventStream` | `GSDEventStream` | Emits lifecycle events (e.g., `PhaseStart`) [sdk/src/phase-runner.ts:75-75](). |
| `config` | `GSDConfig` | Loaded from `.planning/config.json` [sdk/src/phase-runner.ts:76-76](). |

**Sources:** [sdk/src/phase-runner.ts:70-79](), [sdk/src/phase-runner.ts:82-99]()

### Step Skipping via Config
The runner respects `GSDConfig.workflow` flags to skip specific steps:
*   `skip_discuss`: Skips the discussion step if set to `true` [sdk/src/phase-runner.ts:156-156]().
*   `research`: If `false`, the research step is bypassed [sdk/src/phase-runner.ts:200-200]().
*   `plan_checker`: Controls whether the `gsd-plan-checker` loop runs [sdk/src/phase-runner.ts:248-248]().
*   `verifier`: If `false`, the runner skips the final verification audit [sdk/src/phase-runner.ts:298-298]().

---

## Human Gates and Verification

In non-autonomous modes, the `PhaseRunner` uses `HumanGateCallbacks` to pause execution for user input. If no callbacks are provided, the runner defaults to "auto-approve" logic.

### VerificationOutcome
The `Verify` step results in a `VerificationOutcome` [sdk/src/phase-runner.ts:51-51]():
1.  **`passed`**: All requirements and must-haves are met.
2.  **`gaps_found`**: Discrepancies were identified; the runner may invoke a gap-closure loop.
3.  **`human_needed`**: The AI cannot verify the outcome (e.g., visual UI changes) and requires manual sign-off.
4.  **`architectural_debt`**: Verification found code patterns that violate architectural constraints [sdk/src/phase-runner.ts:51-51]().

### Blocker Handling
If a step fails to produce its required artifact (e.g., no `PLAN.md` after the Plan step) or fails the **Research Gate**, the runner invokes `invokeBlockerCallback` [sdk/src/phase-runner.ts:526-545](). This allows the system to either `stop` or `retry`.

---

## InitRunner: Project Bootstrapping

The `InitRunner` is a specialized runner used to bootstrap new projects programmatically. It handles the "Phase 0" logic required to go from a natural language prompt to a fully structured `.planning/` directory.

### Init Workflow Steps
The `InitRunner` executes a sequence of specialized steps, some in parallel:
1.  **`setup`**: Basic directory and git initialization [sdk/src/init-runner.ts:122-128]().
2.  **`config`**: Generation of `.planning/config.json` with `auto_advance` enabled [sdk/src/init-runner.ts:136-158]().
3.  **`project`**: Creation of `PROJECT.md` synthesized from user input [sdk/src/init-runner.ts:165-180]().
4.  **`research`**: Parallel investigation of Stack, Features, Architecture, and Pitfalls [sdk/src/init-runner.ts:183-192]().
5.  **`synthesis`**: Merging research into a technical strategy.
6.  **`requirements`**: Generating `REQUIREMENTS.md`.
7.  **`roadmap`**: Creating the initial `ROADMAP.md` with phases.

**Sources:** [sdk/src/init-runner.ts:109-220]()

---

## Code Entity Map: Runner Architecture

This diagram maps the high-level concepts to the specific TypeScript classes and methods in the SDK.

```mermaid
classDiagram
    class GSD {
        +runPhase(phaseNumber, options)
        +runMilestone(options)
    }
    class PhaseRunner {
        +run(phaseNumber, options)
        -runStep(stepType, phaseNumber, sessionOpts)
        -runExecuteStep(phaseNumber, sessionOpts)
        -checkResearchGate(phaseOp)
    }
    class InitRunner {
        +run(prompt)
        -runParallelResearch(input, projectInfo)
    }
    class GSDTools {
        +initPhaseOp(phaseNumber)
        +phaseComplete(phaseNumber)
        +roadmapAnalyze()
        +initNewProject()
    }
    class PromptFactory {
        +buildPrompt(phaseType, plan, context)
        +loadAgentDef(phaseType)
    }
    class ResearchGate {
        +checkResearchGate(phaseOp)
    }

    GSD --> PhaseRunner : instantiates
    GSD --> InitRunner : instantiates
    PhaseRunner --> GSDTools : uses for disk state
    PhaseRunner --> PromptFactory : uses for agent instructions
    PhaseRunner --> ResearchGate : calls checkResearchGate()
    InitRunner --> GSDTools : uses for project init
```
**Sources:** [sdk/src/phase-runner.ts:82-99](), [sdk/src/init-runner.ts:78-101](), [sdk/src/phase-prompt.ts:78-101](), [sdk/src/index.ts:158-180]()

### Summary of Events
The lifecycle is observable via the `GSDEventStream`. Key events include:
*   `GSDEventType.PhaseStart`: Emitted when a phase begins [sdk/src/phase-runner.ts:137-143]().
*   `GSDEventType.PhaseComplete`: Emitted when the runner finishes the `Advance` step [sdk/src/phase-runner.ts:351-357]().

**Sources:** [sdk/src/phase-runner.ts:137-357]()

---

# Page: SDK Internals and Transports

# SDK Internals and Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3591-gsdtools-native-workstream.md](.changeset/3591-gsdtools-native-workstream.md)
- [get-shit-done/bin/lib/state-command-router.cjs](get-shit-done/bin/lib/state-command-router.cjs)
- [sdk/src/bug-3591-gsdtools-runtime-workstream.test.ts](sdk/src/bug-3591-gsdtools-runtime-workstream.test.ts)
- [sdk/src/golden/golden-mutation-covered.ts](sdk/src/golden/golden-mutation-covered.ts)
- [sdk/src/golden/golden.integration.test.ts](sdk/src/golden/golden.integration.test.ts)
- [sdk/src/gsd-tools-error.test.ts](sdk/src/gsd-tools-error.test.ts)
- [sdk/src/gsd-tools-error.ts](sdk/src/gsd-tools-error.ts)
- [sdk/src/gsd-tools.test.ts](sdk/src/gsd-tools.test.ts)
- [sdk/src/gsd-tools.ts](sdk/src/gsd-tools.ts)
- [sdk/src/phase-runner-types.test.ts](sdk/src/phase-runner-types.test.ts)
- [sdk/src/query-execution-policy.test.ts](sdk/src/query-execution-policy.test.ts)
- [sdk/src/query-execution-policy.ts](sdk/src/query-execution-policy.ts)
- [sdk/src/query-failure-classification.test.ts](sdk/src/query-failure-classification.test.ts)
- [sdk/src/query-failure-classification.ts](sdk/src/query-failure-classification.ts)
- [sdk/src/query-gsd-tools-runtime.ts](sdk/src/query-gsd-tools-runtime.ts)
- [sdk/src/query-native-direct-adapter.test.ts](sdk/src/query-native-direct-adapter.test.ts)
- [sdk/src/query-native-direct-adapter.ts](sdk/src/query-native-direct-adapter.ts)
- [sdk/src/query-native-hotpath-adapter.test.ts](sdk/src/query-native-hotpath-adapter.test.ts)
- [sdk/src/query-raw-output-projection.test.ts](sdk/src/query-raw-output-projection.test.ts)
- [sdk/src/query-raw-output-projection.ts](sdk/src/query-raw-output-projection.ts)
- [sdk/src/query-runtime-bridge.test.ts](sdk/src/query-runtime-bridge.test.ts)
- [sdk/src/query-runtime-bridge.ts](sdk/src/query-runtime-bridge.ts)
- [sdk/src/query-subprocess-adapter.test.ts](sdk/src/query-subprocess-adapter.test.ts)
- [sdk/src/query-subprocess-adapter.ts](sdk/src/query-subprocess-adapter.ts)
- [sdk/src/query-tools-error-factory.test.ts](sdk/src/query-tools-error-factory.test.ts)
- [sdk/src/query-tools-error-factory.ts](sdk/src/query-tools-error-factory.ts)
- [sdk/src/query/query-dispatch-error-mapper.test.ts](sdk/src/query/query-dispatch-error-mapper.test.ts)
- [sdk/src/query/query-dispatch-error-mapper.ts](sdk/src/query/query-dispatch-error-mapper.ts)
- [sdk/src/query/query-error-taxonomy.test.ts](sdk/src/query/query-error-taxonomy.test.ts)
- [sdk/src/query/query-error-taxonomy.ts](sdk/src/query/query-error-taxonomy.ts)
- [sdk/src/query/state-project-load.ts](sdk/src/query/state-project-load.ts)
- [sdk/src/runtime-bridge-sync/index.test.ts](sdk/src/runtime-bridge-sync/index.test.ts)
- [sdk/src/runtime-bridge-sync/index.ts](sdk/src/runtime-bridge-sync/index.ts)
- [sdk/src/runtime-bridge-sync/projectdir-regression.test.ts](sdk/src/runtime-bridge-sync/projectdir-regression.test.ts)
- [sdk/src/runtime-bridge-sync/worker.ts](sdk/src/runtime-bridge-sync/worker.ts)
- [tests/phases-command-router.test.cjs](tests/phases-command-router.test.cjs)
- [tests/roadmap-command-router.test.cjs](tests/roadmap-command-router.test.cjs)

</details>



The GSD SDK (`@gsd-build/sdk`) is a TypeScript-based programmatic interface for executing AI-driven development workflows. It abstracts the complexities of state management, context assembly, and agent orchestration into a high-level API, allowing for autonomous project execution without a manual CLI interface.

## Core Internal Modules

The SDK's internal architecture is divided into specialized modules that handle the translation of natural language specifications (like `PLAN.md`) into executable agent sessions.

### Plan Parser and Task Structure
The SDK provides utilities to parse and validate the structure of plans. The `plan-parser` logic (often invoked via the query registry) analyzes `PLAN.md` files to extract task counts, dependencies, and verification criteria.

*   **Task Analysis:** Commands like `plan.task-structure` read a plan file and return a structured representation of its tasks, including wave assignments and `depends_on` relationships.
*   **Data Flow:** `PLAN.md` (Disk) → `plan.task-structure` → `QueryResult` (JSON).

**Sources:** [sdk/src/gsd-tools.ts:181-183]()

### Context Engine and Manifests
The context engine manages the "File Manifest" and context loading logic. It identifies which files are relevant to a specific phase and prepares them for injection into the AI's context window.

*   **Workstream Awareness:** The `createGSDToolsRuntime` function ensures that if a workstream is active, queries are routed to `.planning/workstreams/<name>/` instead of the root `.planning` tree [sdk/src/query-gsd-tools-runtime.ts:44-52]().
*   **Context Resolution:** The `GSDTools` class resolves the path to `gsd-tools.cjs` using `resolveGsdToolsPath` to ensure environmental alignment for context-gathering operations [sdk/src/gsd-tools.ts:64-65]().

**Sources:** [sdk/src/query-gsd-tools-runtime.ts:44-52](), [sdk/src/gsd-tools.ts:64-65]()

### Query Registry and Dispatch Policy
The SDK uses a `QueryRegistry` to route commands to native TypeScript handlers. This registry is governed by a `QueryExecutionPolicy` that handles error mapping, fallbacks, and timeout classification [sdk/src/query-gsd-tools-runtime.ts:68-68]().

*   **Native Dispatch:** The `QueryNativeDirectAdapter` executes commands directly within the process using a `dispatch` function, applying timeout policies via `withTimeout` to ensure the AI runtime does not hang on long-running tasks [sdk/src/query-native-direct-adapter.ts:18-24](), [sdk/src/query-native-direct-adapter.ts:50-69]().
*   **Error Taxonomy:** Errors are mapped into canonical types. The `toToolsErrorFromUnknown` function classifies errors into `timeout` or `failure` signals [sdk/src/query-tools-error-factory.ts:47-58]().
*   **Subprocess Fallback:** If a native handler is missing or if the environment requires it (e.g., CJS alignment), the `QuerySubprocessAdapter` shells out to `gsd-tools.cjs` using `execFile` and handles `@file:` indirection for large JSON payloads [sdk/src/query-subprocess-adapter.ts:21-30](), [sdk/src/query-subprocess-adapter.ts:133-142]().

**Sources:** [sdk/src/query-gsd-tools-runtime.ts:68-68](), [sdk/src/query-native-direct-adapter.ts:18-24](), [sdk/src/query-native-direct-adapter.ts:50-69](), [sdk/src/query-tools-error-factory.ts:47-58](), [sdk/src/query-subprocess-adapter.ts:21-30](), [sdk/src/query-subprocess-adapter.ts:133-142]()

### Tool Scoping and Mutation Safety
To ensure safety and focus, the SDK implements tool restrictions and locking mechanisms through the `QueryRuntimeBridge`.

*   **Strict Mode:** When `strictSdk` is enabled, the bridge will fail fast if a command has no native adapter, preventing accidental fallbacks to subprocesses for sensitive operations [sdk/src/query-runtime-bridge.ts:83-102]().
*   **Hotpath Optimization:** The `QueryHotpathMethods` and `QueryNativeHotpathAdapter` provide direct paths for common operations like `phaseComplete` and `commit`, bypassing heavy registry resolution when possible [sdk/src/gsd-tools.ts:99-102](), [sdk/src/query-native-hotpath-adapter.ts:1-10]().

**Sources:** [sdk/src/query-runtime-bridge.ts:83-102](), [sdk/src/gsd-tools.ts:99-102]()

## Event Stream and Transports

The `GSDEventStream` is the central nervous system of the SDK. Every action—from a state mutation to a dispatch decision—can be emitted as a structured event.

### Dispatch Observability
The `QueryRuntimeBridge` emits structured events (`query_dispatch` or `query_hotpath_dispatch`) that include:
*   **Dispatch Mode:** Whether the command ran as `native`, `subprocess`, or `native_hotpath` [sdk/src/query-runtime-bridge.ts:25-25]().
*   **Outcome Metadata:** `durationMs`, `outcome` (success/error), and `errorKind` (timeout/failure) [sdk/src/query-runtime-bridge.ts:27-29]().

### Transport Adapters
Transports allow external consumers to react to the event stream or provide alternative execution environments.

*   **CLI Sync Bridge:** The `executeForCjs` function provides a synchronous entry point for the legacy `gsd-tools.cjs` to consume SDK logic. It uses a Worker thread to bridge the async SDK to a sync CJS environment [sdk/src/runtime-bridge-sync/index.ts:1-10](), [sdk/src/runtime-bridge-sync/index.test.ts:31-46]().
*   **Native Adapter:** The `QueryNativeDirectAdapter` serves as the focused interface for internal policy modules to consume dispatch logic without closure-wired call sites [sdk/src/query-native-direct-adapter.ts:15-16]().

### Diagram: Query Dispatch Architecture
This diagram illustrates how a command moves from the SDK interface through the policy modules to final execution.

```mermaid
graph TD
    subgraph "Query Entry"
        SDK["GSDTools.exec() [sdk/src/gsd-tools.ts:145]"]
    end

    subgraph "Bridge and Policy [sdk/src/query-runtime-bridge.ts]"
        QRB["QueryRuntimeBridge.execute()"]
        QEP["QueryExecutionPolicy.execute()"]
    end

    subgraph "Adapters"
        NDA["QueryNativeDirectAdapter [sdk/src/query-native-direct-adapter.ts]"]
        SPA["QuerySubprocessAdapter [sdk/src/query-subprocess-adapter.ts]"]
    end

    subgraph "Execution"
        REG["QueryRegistry (Native Handlers)"]
        CJS["gsd-tools.cjs (Subprocess)"]
    end

    SDK --> QRB
    QRB --> QEP
    QEP -- "Native Match" --> NDA
    QEP -- "Fallback/Workstream" --> SPA
    NDA --> REG
    SPA --> CJS
```
**Sources:** [sdk/src/gsd-tools.ts:145-147](), [sdk/src/query-runtime-bridge.ts:81-147](), [sdk/src/query-native-direct-adapter.ts:15-24](), [sdk/src/query-subprocess-adapter.ts:14-41]()

## SDK to Code Entity Mapping

This diagram bridges the Natural Language Space (Workflows) to the Code Entity Space (Classes and Functions).

```mermaid
graph LR
    subgraph "Natural Language Workflow"
        MUT["State Mutation"]
        TIM["Command Timeout"]
        FALL["Subprocess Fallback"]
        SYNC["Sync CLI Execution"]
    end

    subgraph "Code Entity Space (@gsd-build/sdk)"
        direction TB
        GTE["GSDToolsError [sdk/src/gsd-tools-error.ts]"]
        QND["QueryNativeDirectAdapter [sdk/src/query-native-direct-adapter.ts]"]
        QSA["QuerySubprocessAdapter [sdk/src/query-subprocess-adapter.ts]"]
        EFC["executeForCjs [sdk/src/runtime-bridge-sync/index.ts]"]
        QRM["createRegistry [sdk/src/query/index.ts]"]
    end

    MUT --> QRM
    TIM --> GTE
    FALL --> QSA
    SYNC --> EFC

    QND -- "throws" --> GTE
    QSA -- "reads @file" --> QND
    EFC -- "spawns" --> QND
```
**Sources:** [sdk/src/gsd-tools-error.ts:14-14](), [sdk/src/query-native-direct-adapter.ts:15-15](), [sdk/src/query-subprocess-adapter.ts:14-14](), [sdk/src/runtime-bridge-sync/index.ts:21-21](), [sdk/src/query/index.ts:2-2]()

## Implementation Details

### Error Classification and Normalization
The SDK utilizes a unified error classification system to ensure the AI or caller can recover from failures.

*   **Timeout Logic:** The `timeoutMessage` function generates a standardized string which `toFailureSignal` parses to extract the `timeoutMs` value [sdk/src/query-failure-classification.ts:11-12]().
*   **GSDToolsError:** A specialized error class that carries the command name, arguments, exit code, and `classification` (timeout vs failure) [sdk/src/gsd-tools-error.ts:14-26]().

### Subprocess Protocol
When the SDK must shell out to the legacy CJS tools, it uses a robust protocol:
*   **Indirection:** For large data structures, it uses `@file:` indirection where the subprocess writes to a temporary file which the SDK then reads [sdk/src/query-subprocess-adapter.ts:133-142]().
*   **Buffer Management:** Subprocesses are allocated a 10MB buffer to handle large state or roadmap files [sdk/src/query-subprocess-adapter.ts:26-26]().

### Sync Bridge for CJS
The `gsd-tools.cjs` router uses `dispatchViaSdk` to offload work to the SDK. It attempts to load the SDK via `tryLoadSdk` and uses `executeForCjs` for synchronous execution [get-shit-done/bin/lib/state-command-router.cjs:40-62](). This allows the legacy CLI to benefit from the typed SDK handlers while maintaining its synchronous process model.

**Sources:** [sdk/src/query-failure-classification.ts:11-12](), [sdk/src/gsd-tools-error.ts:14-26](), [sdk/src/query-subprocess-adapter.ts:133-142](), [get-shit-done/bin/lib/state-command-router.cjs:40-62]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/gsd/health.md](commands/gsd/health.md)
- [commands/gsd/ns-context.md](commands/gsd/ns-context.md)
- [commands/gsd/ns-ideate.md](commands/gsd/ns-ideate.md)
- [commands/gsd/ns-manage.md](commands/gsd/ns-manage.md)
- [commands/gsd/ns-project.md](commands/gsd/ns-project.md)
- [commands/gsd/ns-review.md](commands/gsd/ns-review.md)
- [commands/gsd/ns-workflow.md](commands/gsd/ns-workflow.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/bin/lib/context-utilization.cjs](get-shit-done/bin/lib/context-utilization.cjs)
- [get-shit-done/workflows/health.md](get-shit-done/workflows/health.md)
- [tests/enh-2446-milestones-drift.test.cjs](tests/enh-2446-milestones-drift.test.cjs)
- [tests/enh-2792-namespace-skills.test.cjs](tests/enh-2792-namespace-skills.test.cjs)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when installing, configuring, and operating GSD across its supported runtimes. The focus is on systematic problem identification and resolution using GSD's diagnostic commands and configuration options.

For details on setup, see [Getting Started](#2). For runtime-specific configuration, see [Multi-Runtime Support](#2.2). For workflow execution patterns, see [Development Lifecycle](#3.2).

---

## Diagnostic Commands Overview

GSD provides dedicated diagnostic workflows accessible via `/gsd:` commands. These tools validate directory integrity, investigate gaps, and report project health.

| Command | Purpose | Output |
|---------|---------|--------|
| `/gsd:health` | Validates `.planning/` directory integrity [get-shit-done/workflows/health.md:1-3]() | Integrity report with `--repair` option [get-shit-done/workflows/health.md:82-134]() |
| `/gsd:verify-work` | Validates built features via goal-backward verification [docs/FEATURES.md:15]() | `VERIFICATION.md` and `UAT.md` tracking results [docs/USER-GUIDE.md:179-181]() |
| `/gsd:debug` | Systematic debugging using scientific method [docs/COMMANDS.md:213-214]() | Debug session via `gsd-debugger` agent [docs/AGENTS.md:27-28]() |
| `/gsd:progress` | Reports current position and session memory [docs/COMMANDS.md:209-211]() | Status report derived from `STATE.md` [docs/USER-GUIDE.md:92]() |

### Health Check Logic
The health command performs primary validation checks (E001-E005, W001-W019) to ensure the planning environment is functional [get-shit-done/workflows/health.md:162-183](). It checks for the existence of core files like `PROJECT.md`, `ROADMAP.md`, and `STATE.md`, and can detect drift in archived milestones [tests/enh-2446-milestones-drift.test.cjs:30-46]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User runs /gsd:health"]
        Status["Status: HEALTHY | DEGRADED | BROKEN"]
        ContextReport["Context utilization: NN% (state)"]
    end

    subgraph "Code Entity Space"
        HealthWorkflow["get-shit-done/workflows/health.md"]
        GsdSdkQuery["gsd-sdk query validate.health"]
        GsdSdkContext["gsd-sdk query validate.context"]
        ConfigJson[".planning/config.json"]
        StateMd[".planning/STATE.md"]
        RoadmapMd[".planning/ROADMAP.md"]
        ProjectMd[".planning/PROJECT.md"]
    end

    User --> HealthWorkflow
    HealthWorkflow -->|"Normal Mode"| GsdSdkQuery
    HealthWorkflow -->|"--context flag"| GsdSdkContext
    GsdSdkQuery -->|"Check E001"| Dir[".planning/ directory"]
    GsdSdkQuery -->|"Check E002"| ProjectMd
    GsdSdkQuery -->|"Check E003"| RoadmapMd
    GsdSdkQuery -->|"Check E004"| StateMd
    GsdSdkQuery -->|"Check E005"| ConfigJson
    GsdSdkContext --> ContextReport
    GsdSdkQuery --> Status
```
**Sources:** [get-shit-done/workflows/health.md:63-77](), [get-shit-done/workflows/health.md:162-183](), [tests/enh-2446-milestones-drift.test.cjs:30-46]()

---

## Installation and Update Issues

### Runtime Detection and Configuration Issues
**Symptom:** Commands are not recognized or agents fail to resolve the correct model.

1.  **Runtime-Aware Profiles:** GSD uses `model_profile` and `model_overrides` to resolve model IDs [docs/CONFIGURATION.md:139-141](). Profiles like `opus`, `sonnet`, and `haiku` resolve to runtime-native model IDs [docs/CONFIGURATION.md:140]().
2.  **Slash Formatting:** v1.42.3 introduced `runtime-slash.cjs` to ensure emitted commands match the runtime's routing shape (e.g., `/gsd-` for Claude, `$` for Codex) [docs/RELEASE-v1.42.3.md:38-46]().
3.  **Installer Migration:** The installer includes a migration framework with baseline scanning and user-owned artifact preservation [docs/RELEASE-v1.42.1.md:37-44]().

**Resolution:** For detailed troubleshooting of installation failures and update conflicts, see [Installation and Update Issues](#11.1).

**Sources:** [docs/CONFIGURATION.md:139-141](), [docs/RELEASE-v1.42.3.md:38-46](), [docs/RELEASE-v1.42.1.md:37-44]()

---

## Execution and Checkpoint Issues

### Executor Failures and State Drift
**Symptom:** The execution phase stalls, or the system reports state inconsistency.

*   **STATE.md Synchronization:** GSD maintains session state in `STATE.md`. v1.42.1 improved idempotency to ensure phase completion doesn't leave stale progress or focus fields [docs/RELEASE-v1.42.1.md:111-115]().
*   **Quota Recovery:** Execution now classifies provider quota failures (e.g., `429`, `RESOURCE_EXHAUSTED`) and guides users through wait-and-resume paths [docs/RELEASE-v1.42.1.md:73-76]().
*   **Worktree Isolation:** Executors are forbidden from using `git stash` to prevent violating worktree isolation during parallel execution [docs/RELEASE-v1.42.3.md:107-110]().

**Resolution:** For detailed troubleshooting of executor failures and checkpoint handling, see [Execution and Checkpoint Issues](#11.2).

**Sources:** [docs/RELEASE-v1.42.1.md:111-115](), [docs/RELEASE-v1.42.1.md:73-76](), [docs/RELEASE-v1.42.3.md:107-110]()

---

## Verification Failures

### Goal-Backward Gaps
**Symptom:** `/gsd:verify-work` identifies discrepancies between implementation and requirements.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Verification["Verifier finds goal-backward gaps"]
    end

    subgraph "Code Entity Space"
        GsdVerifier["gsd-verifier"]
        NyquistAuditor["gsd-nyquist-auditor"]
        VerificationMd["VERIFICATION.md"]
        UatMd["UAT.md"]
        RequirementsMd["REQUIREMENTS.md"]
    end

    Verification --> GsdVerifier
    GsdVerifier -->|"Check against"| RequirementsMd
    GsdVerifier -->|"Generate"| VerificationMd
    GsdVerifier -->|"Trigger"| NyquistAuditor
    NyquistAuditor -->|"Validate Test Coverage"| Codebase["Codebase"]
    Verification --> UatMd
```

GSD uses a goal-backward methodology where the `gsd-verifier` checks implementation against `REQUIREMENTS.md` [docs/AGENTS.md:24](). `Nyquist Validation` ensures that implementation logic is mirrored by corresponding test coverage [docs/FEATURES.md:26]().

**Resolution:** For troubleshooting verification failures and gap closure loops, see [Verification Failures](#11.3).

**Sources:** [docs/AGENTS.md:24](), [docs/FEATURES.md:26](), [docs/USER-GUIDE.md:179-181]()

---

## Context and Performance

### Context Utilization and Bloat
**Symptom:** Performance slows down or reasoning quality degrades as the session progresses.

*   **Namespace Meta-Skills:** v1.40 introduced hierarchical routing to reduce cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens [docs/COMMANDS.md:17-19]().
*   **Context Monitoring:** `/gsd:health --context` provides a dedicated check for session context utilization, recommending `/gsd:thread` if utilization exceeds 60% [commands/gsd/health.md:15-22]().
*   **Skill Surface Budgeting:** Users can toggle skill clusters via `/gsd:surface` to reduce the active toolset and save context [docs/RELEASE-v1.42.1.md:31-35]().

**Resolution:** For details on managing context exhaustion and performance, see [Context and Performance](#11.4).

**Sources:** [docs/COMMANDS.md:17-19](), [commands/gsd/health.md:15-22](), [docs/RELEASE-v1.42.1.md:31-35]()

---

# Page: Installation and Update Issues

# Installation and Update Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3541-installer-migration-prompt-user-resolution.md](.changeset/3541-installer-migration-prompt-user-resolution.md)
- [.changeset/3566-codex-hooks-canonical-feature-key.md](.changeset/3566-codex-hooks-canonical-feature-key.md)
- [.changeset/3608-antigravity-update-runtime.md](.changeset/3608-antigravity-update-runtime.md)
- [.changeset/3610-codex-install-bundled-hooks-blocker.md](.changeset/3610-codex-install-bundled-hooks-blocker.md)
- [.changeset/3628-bundled-hook-whitelist.md](.changeset/3628-bundled-hook-whitelist.md)
- [.changeset/codex-bare-node-fix.md](.changeset/codex-bare-node-fix.md)
- [.changeset/fair-hawks-play.md](.changeset/fair-hawks-play.md)
- [.changeset/fix-3130-update-npx-robust.md](.changeset/fix-3130-update-npx-robust.md)
- [.changeset/fix-3344-gemini-agent-tool.md](.changeset/fix-3344-gemini-agent-tool.md)
- [.changeset/vivid-foxes-romp.md](.changeset/vivid-foxes-romp.md)
- [bin/install.js](bin/install.js)
- [get-shit-done/bin/lib/installer-migration-report.cjs](get-shit-done/bin/lib/installer-migration-report.cjs)
- [get-shit-done/workflows/update.md](get-shit-done/workflows/update.md)
- [tests/bug-2248-local-install-statusline.test.cjs](tests/bug-2248-local-install-statusline.test.cjs)
- [tests/bug-2698-crlf-install.test.cjs](tests/bug-2698-crlf-install.test.cjs)
- [tests/bug-2784-update-cache-clear-path.test.cjs](tests/bug-2784-update-cache-clear-path.test.cjs)
- [tests/bug-2966-cherry-pick-context-missing.test.cjs](tests/bug-2966-cherry-pick-context-missing.test.cjs)
- [tests/bug-2969-verify-reapply-patches.test.cjs](tests/bug-2969-verify-reapply-patches.test.cjs)
- [tests/bug-3017-codex-hook-absolute-node.test.cjs](tests/bug-3017-codex-hook-absolute-node.test.cjs)
- [tests/bug-3050-update-backup-eacces-nonfatal.test.cjs](tests/bug-3050-update-backup-eacces-nonfatal.test.cjs)
- [tests/bug-3130-update-npx-robust-invocation.test.cjs](tests/bug-3130-update-npx-robust-invocation.test.cjs)
- [tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs](tests/bug-3541-installer-migration-prompt-user-resolution.test.cjs)
- [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs](tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs)
- [tests/bug-3608-antigravity-update-runtime-classification.test.cjs](tests/bug-3608-antigravity-update-runtime-classification.test.cjs)
- [tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs](tests/bug-3610-installer-migration-bundled-hooks-classification.test.cjs)
- [tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs](tests/bug-3628-bundled-hook-classifier-whitelist.test.cjs)
- [tests/codex-config.test.cjs](tests/codex-config.test.cjs)
- [tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs](tests/enh-2500-codebase-mapper-arch-rich-format.test.cjs)
- [tests/installer-migration-install-integration.test.cjs](tests/installer-migration-install-integration.test.cjs)
- [tests/installer-migration-report.test.cjs](tests/installer-migration-report.test.cjs)
- [tests/opencode-permissions.test.cjs](tests/opencode-permissions.test.cjs)
- [tests/runtime-converters.test.cjs](tests/runtime-converters.test.cjs)

</details>



This page documents common installation and update failures, their root causes, and resolution procedures. It covers issues across all 15 supported runtimes (Claude Code, OpenCode, Gemini, Codex, Copilot, Antigravity, Cursor, Windsurf, Augment, Trae, Qwen, Hermes, CodeBuddy, Cline, Kilo) and addresses both global and local installation scenarios.

---

## Installation Failure Scenarios

### Platform and Environment Issues

**WSL + Windows Node.js Mismatch**
The installer detects when Windows-native Node.js is running inside WSL and blocks installation. This occurs because Windows Node.js produces backslash paths that don't resolve correctly on the Linux filesystem [bin/install.js:141-155]().

Title: "WSL Detection Logic in bin/install.js"
```mermaid
graph TD
    Start["npx get-shit-done-cc"] --> CheckPlatform["Check process.platform"]
    CheckPlatform --> IsWin32{"platform === 'win32'?"}
    IsWin32 -->|No| ProceedInstall["Proceed with install"]
    IsWin32 -->|Yes| CheckWSL["Check WSL indicators"]
    CheckWSL --> WSLEnv{"WSL_DISTRO_NAME exists?"}
    CheckWSL --> ProcVersion{"Read /proc/version"}
    WSLEnv -->|Yes| DetectedWSL["isWSL = true"]
    ProcVersion --> HasMicrosoft{"Contains 'microsoft' or 'wsl'?"}
    HasMicrosoft -->|Yes| DetectedWSL
    HasMicrosoft -->|No| ProceedInstall
    WSLEnv -->|No| ProcVersion
    DetectedWSL --> ErrorExit["Print error + exit(1)"]
```

**Error Message:**
The installer explicitly instructs the user to install a Linux-native Node.js version manager like `fnm` inside the WSL environment [bin/install.js:157-170]().

**Homebrew Node.js Cellar Paths (#3181)**
On macOS, `brew upgrade node` can change the SOVERSION of shared libraries, breaking Node binaries located in versioned "Cellar" paths. GSD normalizes these to stable symlinks (`/usr/local/bin/node` or `/opt/homebrew/bin/node`) to prevent `dyld: Library not loaded` errors.

Sources: [bin/install.js:141-170](), [get-shit-done/workflows/update.md:88-100]()

---

## Installer Migrations and Non-TTY Updates

### Non-Interactive Resolution (#3541)
When the installer runs without a TTY (typical in `/gsd:update` via Claude Code), it cannot prompt the user for migration decisions (e.g., whether to keep or remove conflicting files). The system now uses a classification-based default resolution strategy [get-shit-done/bin/lib/installer-migration-report.cjs:3-12]().

| File Category | Location Pattern | Default Action | Reason |
| :--- | :--- | :--- | :--- |
| **Stale SDK Artifacts** | `get-shit-done/sdk/{dist,src}/gsd-*` | `remove` | Regenerated on every install; lossless [get-shit-done/bin/lib/installer-migration-report.cjs:131-140]() |
| **User-facing Skills** | `skills/gsd-*/SKILL.md` | `keep` | User-owned content; must be preserved [get-shit-done/bin/lib/installer-migration-report.cjs:141-143]() |
| **Bundled GSD Hooks** | `hooks/gsd-*` (Whitelisted) | `remove` | Fresh versions are about to be written [get-shit-done/bin/lib/installer-migration-report.cjs:144-153]() |

If a file does not match these categories, the installer blocks and requests resolution via the `GSD_INSTALLER_MIGRATION_RESOLVE` environment variable [get-shit-done/bin/lib/installer-migration-report.cjs:15-16]().

### Bundled Hook Whitelist (#3628)
To prevent accidental data loss of user-authored hooks, the installer uses an explicit whitelist of bundled files (`BUNDLED_GSD_HOOK_FILES`) rather than a broad regex. Only files in this set are automatically removed during a baseline scan [get-shit-done/bin/lib/installer-migration-report.cjs:111-125]().

Sources: [get-shit-done/bin/lib/installer-migration-report.cjs:1-160](), [.changeset/3541-installer-migration-prompt-user-resolution.md:1-7]()

---

## Update Conflicts and Failures

### Robust NPX Invocations (#3130)
The update workflow in `update.md` has been hardened to prevent stale cache issues and token routing errors. The system uses the robust form: `npx -y --package=get-shit-done-cc@latest -- get-shit-done-cc` [get-shit-done/workflows/update.md:334-340]().

### Non-Fatal Backup Failures (#3050)
During updates, GSD attempts to backup local files. If a file is unreadable (e.g., due to `EACCES` permissions), the update no longer fails fatally. The process logs the error and continues with the remaining files.

### Patch Preservation and Artifacts
The update process preserves specific user-generated files to prevent configuration loss.
- `USER-PROFILE.md` (in `.planning/`)
- `dev-preferences.md` (in runtime config)

Sources: [get-shit-done/workflows/update.md:330-350](), [get-shit-done/bin/lib/installer-migration-report.cjs:172-177]()

---

## Runtime-Specific Configuration Issues

### Codex Canonical Feature Keys (#3566)
Codex has deprecated the `codex_hooks` feature key in favor of `hooks` [bin/install.js:77-84]().
- **Fresh Install:** Writes canonical `[features].hooks = true` [bin/install.js:84-86]().
- **Migration:** Recognizes legacy `codex_hooks` as equivalent but migrates GSD-owned entries forward to the canonical key [bin/install.js:80-83]().
- **User Protection:** User-authored legacy lines are preserved untouched [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs:106-125]().

### CRLF and Mixed Line Endings (#2698)
The Codex installer has been updated with `\r?\n`-aware regexes to handle mixed line endings in `config.toml`. This prevents stale hook blocks from surviving a reinstall if the file was edited across different platforms (e.g., Windows and Linux) [tests/bug-2698-crlf-install.test.cjs:8-22]().

### Claude Local Install and statusLine (#2248)
Local installs (`--local`) now skip writing the `statusLine` to the repo-level `.claude/settings.json` by default. This prevents clobbering the user's global profile-level `statusLine` configuration in Claude Code [tests/bug-2248-local-install-statusline.test.cjs:1-10]().

Title: "Runtime Configuration Mapping"
```mermaid
graph TD
    "install.js" --> "convertClaudeToOpencodeFrontmatter()"
    "install.js" --> "convertClaudeToKiloFrontmatter()"
    "install.js" --> "convertClaudeToGeminiAgent()"
    "install.js" --> "convertClaudeCommandToCodexSkill()"
    
    subgraph "Frontmatter Transformations"
        "convertClaudeToKiloFrontmatter()" --> "permission: { read: allow, edit: allow }"
        "convertClaudeToOpencodeFrontmatter()" --> "mode: subagent"
        "convertClaudeToGeminiAgent()" --> "tool mapping + body escaping"
    end
```

Sources: [bin/install.js:74-90](), [tests/bug-3566-codex-hooks-feature-canonical-key.test.cjs:1-35](), [tests/bug-2698-crlf-install.test.cjs:1-30](), [tests/runtime-converters.test.cjs:1-22]()

---

## Installation Modes

### Minimal vs. Full Install
GSD supports a `--minimal` flag to reduce context overhead.

| Mode | Included Components | Token Overhead (approx) |
| :--- | :--- | :--- |
| **Full** | All 86+ skills and subagents | ~12k tokens |
| **Minimal** | Core workflows and `MINIMAL_SKILL_ALLOWLIST` | ~700 tokens |

The installer uses `stageSkillsForMode` and `resolveRuntimeArtifactLayout` to filter and place components based on the selected profile [bin/install.js:147-173]().

Sources: [bin/install.js:147-173](), [get-shit-done/bin/lib/install-profiles.cjs:148-160]()

---

## Diagnostic Procedures

### Manual Verification Checklist

1. **Check Version:** `cat .planning/get-shit-done/VERSION` should match the expected release.
2. **Runtime Detection:** Run `/gsd:update` and verify it correctly identifies the `PREFERRED_RUNTIME` and `INSTALL_SCOPE` [get-shit-done/workflows/update.md:11-25]().
3. **Migration Journal:** Check `gsd-migration-journal/` for backups of files removed during updates [get-shit-done/bin/lib/installer-migration-report.cjs:159-160]().

Sources: [get-shit-done/workflows/update.md:11-126](), [get-shit-done/bin/lib/installer-migration-report.cjs:157-177]()

---

# Page: Execution and Checkpoint Issues

# Execution and Checkpoint Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



**Purpose**: This page covers troubleshooting for common failures during plan execution, checkpoint handling, agent continuation, and wave-based parallel execution. It focuses on distinguishing between real failures and false positives, recovering from interruptions, and diagnosing stuck executions.

For general installation and update problems, see [11.1 Installation and Update Issues](). For issues with verification and gap closure, see [11.3 Verification Failures]().

---

## Execution Patterns and Routing

Plans execute in one of three patterns based on their task count and checkpoint structure. The orchestrator parses the `PLAN.md` to determine the routing logic before spawning any subagents.

### Execution Routing Logic

Title: Execution Routing Logic in execute-plan.md
```mermaid
graph TD
    [Start] --> [Parse_PLAN_md]
    [Parse_PLAN_md] --> [CheckTaskCount]
    
    [CheckTaskCount] -->|"< TASK_THRESHOLD"| [PatternC_Inline]
    [CheckTaskCount] -->|"> TASK_THRESHOLD"| [CheckCheckpoints]
    
    [CheckCheckpoints] -->|"No checkpoints"| [PatternA_Autonomous]
    [CheckCheckpoints] -->|"Verify-only"| [PatternB_Segmented]
    [CheckCheckpoints] -->|"Decision/Action"| [PatternC_Main]
    
    [PatternA_Autonomous] --> [Spawn_gsd-executor]
    [PatternB_Segmented] --> [SpawnSegments]
    [PatternC_Main] --> [ExecuteInMainContext]
    [PatternC_Inline] --> [ExecuteInMainContext]

    subgraph "Code Entity Space"
    [Parse_PLAN_md] -.-> [get-shit-done/workflows/execute-plan.md:72-78]
    [PatternA_Autonomous] -.-> [get-shit-done/workflows/execute-plan.md:90-90]
    [PatternB_Segmented] -.-> [get-shit-done/workflows/execute-plan.md:91-91]
    [PatternC_Main] -.-> [get-shit-done/workflows/execute-plan.md:92-92]
    [gsd-executor] -.-> [agents/gsd-executor.md:1-12]
    end
```

**Routing Rules**:
- **Task Threshold**: If `TASK_COUNT <= INLINE_THRESHOLD` (default 2), the plan executes inline in the main context to avoid subagent overhead [get-shit-done/workflows/execute-plan.md:80-82]().
- **Pattern A (Autonomous)**: Single subagent execution for plans with no checkpoints. The agent is responsible for the full plan, creating the `SUMMARY.md`, and committing [get-shit-done/workflows/execute-plan.md:90-90]().
- **Pattern B (Segmented)**: Used for `human-verify` checkpoints. Segments between checkpoints are delegated to subagents, but the main orchestrator handles the checkpoints and final aggregation [get-shit-done/workflows/execute-plan.md:91-91]().
- **Pattern C (Main Context)**: Used for `decision` or `human-action` checkpoints, or small plans. Execution stays entirely in the main orchestrator context [get-shit-done/workflows/execute-plan.md:92-92]().

**Sources**: 
- `get-shit-done/workflows/execute-plan.md:72-92` (routing logic)
- `agents/gsd-executor.md:107-117` (execution pattern determination)

---

## The classifyHandoffIfNeeded Bug (False Failures)

A known issue in the Claude Code runtime occasionally reports a failure even when the work is complete. This is typically accompanied by the error `classifyHandoffIfNeeded is not defined`.

### Symptoms and Fallback
- Orchestrator receives a "failed" signal from a subagent or the connection drops.
- **Fallback Rule**: If an agent completes work (commits visible, `SUMMARY.md` exists) but the signal is lost or errored, the orchestrator verifies the filesystem and git state to determine success [get-shit-done/workflows/execute-phase.md:20-23]().

### Verification Steps for False Failures
1. **Check for SUMMARY**: Verify the existence of the summary file in the phase directory [get-shit-done/workflows/execute-plan.md:43-47]().
2. **Verify Commits**: Check the git log for the specific phase and plan identifier [get-shit-done/workflows/execute-plan.md:136-136]().
3. **Self-Check Marker**: The executor performs a self-check before finishing. Verifiers look for the presence of all artifacts described in the summary [agents/gsd-verifier.md:175-180]().

**Sources**:
- `get-shit-done/workflows/execute-phase.md:20-23` (fallback rule)
- `get-shit-done/workflows/execute-plan.md:134-137` (atomic close-out verification)

---

## Checkpoint Protocol Issues

Checkpoints pause execution for user interaction. Issues arise when the agent fails to stop or the orchestrator fails to resume correctly.

### Checkpoint Types and Routing

| Checkpoint Type | Behavior | Agent Handling |
|:---|:---|:---|
| `human-verify` | Pause for result check | `gsd-executor` stops, returning control for verification [get-shit-done/workflows/execute-plan.md:91-91]() |
| `decision` | Pause for architectural choice | Forces Pattern C (Main Context) to ensure user dialogue [get-shit-done/workflows/execute-plan.md:92-92]() |
| `human-action` | Pause for external task | Forces Pattern C (Main Context) for manual intervention [get-shit-done/workflows/execute-plan.md:92-92]() |

**Common Failure**: An executor in Pattern B reaches a checkpoint. It must stop immediately and return a structured message [agents/gsd-executor.md:136-138](). If the subagent continues past a checkpoint, it may violate the plan's safety constraints.

**Sources**: 
- `get-shit-done/workflows/execute-plan.md:86-93` (checkpoint routing)
- `agents/gsd-executor.md:136-138` (executor checkpoint stop)

---

## Parallel Execution and Wave Failures

GSD executes plans in "waves" based on dependency analysis.

### Wave Execution Flow

Title: Wave Orchestration in execute-phase.md
```mermaid
graph TD
    [AnalyzeDeps] --> [GroupWaves]
    [GroupWaves] --> [ExecuteWave_N]
    
    subgraph "Wave Execution"
    [ExecuteWave_N] --> [CheckParallelFlag]
    [CheckParallelFlag] -->|true| [SpawnParallelTasks]
    [CheckParallelFlag] -->|false| [ExecuteSequentially]
    end
    
    [SpawnParallelTasks] --> [Wait_or_SpotCheck]
    [Wait_or_SpotCheck] --> [VerifyWaveCompletion]
    [VerifyWaveCompletion] --> [AdvanceToNextWave]

    subgraph "Code Entity Space"
    [AnalyzeDeps] -.-> [get-shit-done/workflows/execute-phase.md:6-6]
    [SpawnParallelTasks] -.-> [get-shit-done/workflows/execute-phase.md:11-11]
    [CheckParallelFlag] -.-> [get-shit-done/workflows/execute-phase.md:109-109]
    end
```

**Troubleshooting Waves**:
- **Sequential Fallback**: In runtimes like **Copilot**, parallel spawning is unreliable. The system defaults to sequential inline execution [get-shit-done/workflows/execute-phase.md:11-16]().
- **Worktree Conflicts**: Parallel execution typically uses `isolation="worktree"`. If the project uses git submodules, worktree isolation is disabled **only** for plans that touch submodule paths to prevent commit corruption [get-shit-done/workflows/execute-phase.md:95-107]().
- **Stall Detection**: The orchestrator monitors executors for stalls based on `executor.stall_threshold_minutes` [get-shit-done/workflows/execute-phase.md:85-86]().
- **Partial Wave Runs**: If the `--wave N` flag is used, the system only executes that specific wave [get-shit-done/workflows/execute-phase.md:57-62]().

**Sources**:
- `get-shit-done/workflows/execute-phase.md:9-24` (runtime compatibility)
- `get-shit-done/workflows/execute-phase.md:95-109` (worktree and submodule logic)

---

## Interruption and Recovery

The system tracks active agents to allow recovery from crashes or manual interruptions.

### Tracking and Resume Logic
- **Tracking Protocol**: On spawn, the agent ID is written to `.planning/current-agent-id.txt` and appended to `.planning/agent-history.json` [get-shit-done/workflows/execute-plan.md:103-113]().
- **Recovery**: If `current-agent-id.txt` exists at startup, the orchestrator detects the interrupted session and prompts the user to resume or start fresh [get-shit-done/workflows/execute-plan.md:109-115]().
- **SDK Pre-flight**: Commands like `/gsd:quick` verify the presence of `gsd-sdk` in the PATH before execution [get-shit-done/workflows/quick.md:128-137]().

**Sources**:
- `get-shit-done/workflows/execute-plan.md:103-118` (agent tracking protocol)
- `get-shit-done/workflows/quick.md:128-137` (gsd-sdk pre-flight check)

---

## Common Error Reference

| Symptom | Probable Cause | Source |
|:---|:---|:---|
| Executor runs on `main` instead of branch | `EnterWorktree` branch creation bug; requires `git reset` to expected base | [get-shit-done/workflows/execute-plan.md:94-94]() |
| Quick task crashes immediately | Missing `gsd-sdk` in PATH | [get-shit-done/workflows/quick.md:128-137]() |
| Worktree isolation disabled for all plans | `.gitmodules` present but path intersection check failed | [get-shit-done/workflows/execute-phase.md:95-107]() |
| Subagent spawning fails | Unsupported runtime (e.g. Copilot) or missing `Agent` tool | [get-shit-done/workflows/execute-phase.md:11-18]() |
| Closed-phase replan blocked | Attempting to plan a "Complete" phase without `--force` | [get-shit-done/workflows/plan-phase.md:68-95]() |

**Sources**:
- `get-shit-done/workflows/execute-phase.md:11-18`
- `get-shit-done/workflows/execute-plan.md:94-94`
- `get-shit-done/workflows/quick.md:128-137`
- `get-shit-done/workflows/plan-phase.md:68-95`

---

# Page: Verification Failures

# Verification Failures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/graceful-geese-tumble.md](.changeset/graceful-geese-tumble.md)
- [.changeset/lucky-lynx-wave.md](.changeset/lucky-lynx-wave.md)
- [commands/gsd/debug.md](commands/gsd/debug.md)
- [commands/gsd/verify-work.md](commands/gsd/verify-work.md)
- [get-shit-done/templates/DEBUG.md](get-shit-done/templates/DEBUG.md)
- [get-shit-done/templates/UAT.md](get-shit-done/templates/UAT.md)
- [get-shit-done/templates/debug-subagent-prompt.md](get-shit-done/templates/debug-subagent-prompt.md)
- [get-shit-done/workflows/debug.md](get-shit-done/workflows/debug.md)
- [get-shit-done/workflows/diagnose-issues.md](get-shit-done/workflows/diagnose-issues.md)
- [get-shit-done/workflows/verify-work.md](get-shit-done/workflows/verify-work.md)
- [sdk/src/query/validate.test.ts](sdk/src/query/validate.test.ts)
- [sdk/src/query/validate.ts](sdk/src/query/validate.ts)
- [tests/extract-learnings.test.cjs](tests/extract-learnings.test.cjs)
- [tests/verify-health.test.cjs](tests/verify-health.test.cjs)

</details>



This page covers troubleshooting verification failures in the GSD system—specifically when `/gsd:verify-work` or the automated `gsd-verifier` reports that a phase did not achieve its goal. This includes interpreting failure reports, running gap closure loops, and handling UAT issues.

## Verification Process Architecture

The verification workflow ensures that the "Goal-Backward" methodology is satisfied. It doesn't just check if tasks are done; it validates that the system's observable truths are now real. The `gsd-verifier` agent (and the `/gsd:verify-work` workflow) assumes an adversarial stance, assuming the goal was not achieved until codebase evidence or user confirmation proves otherwise [get-shit-done/workflows/verify-work.md:13-21]().

**Verification and UAT Flow**

```mermaid
graph TD
    subgraph "VerificationInput"
        SUMMARY["SUMMARY.md Deliverables"]
        UAT_TMPL["UAT.md Template"]
        ROADMAP["ROADMAP.md Goal"]
    end

    subgraph "VerificationLogic"
        AUTO_UI["Automated UI Verification<br/>(Playwright/Puppeteer)"]
        MANUAL_UAT["Manual UAT Session<br/>(Conversational)"]
        DIAGNOSE["Parallel Diagnosis<br/>(gsd-debugger)"]
    end

    subgraph "OutputEntities"
        UAT_MD["{phase}-UAT.md<br/>(Persistent State)"]
        DEBUG_MD[".planning/debug/{slug}.md<br/>(Root Cause)"]
    end

    SUMMARY -->|"Extract Tests"| MANUAL_UAT
    ROADMAP -->|"Validate User Story"| MANUAL_UAT
    AUTO_UI -->|"Mark Passed/Needs Review"| UAT_MD
    MANUAL_UAT -->|"Record Gaps"| UAT_MD
    UAT_MD -->|"Spawn Diagnosis"| DIAGNOSE
    DIAGNOSE -->|"Fill Root Cause"| UAT_MD
    DIAGNOSE -->|"Create Session"| DEBUG_MD
```
Sources: [get-shit-done/workflows/verify-work.md:100-134](), [get-shit-done/workflows/verify-work.md:148-170](), [get-shit-done/workflows/diagnose-issues.md:1-7](), [get-shit-done/templates/UAT.md:113-124]()

## Verification Status Types

The system categorizes the result of a verification run into primary states, recorded in the `UAT.md` frontmatter [get-shit-done/templates/UAT.md:10-16]().

| Status | Meaning | System Action |
| :--- | :--- | :--- |
| `testing` | Session is currently active. | Claude presents tests one-by-one. |
| `partial` | Testing paused with pending/blocked items. | Resume via `/gsd:verify-work {phase}`. |
| `complete` | All tests have a final result (pass/issue/skip). | Offer diagnosis if issues exist. |
| `diagnosed` | Root causes found for all failed tests. | Hand off to `/gsd:plan-phase --gaps`. |

Sources: [get-shit-done/templates/UAT.md:83-101](), [get-shit-done/templates/UAT.md:167-183]()

## UAT and Interactive Failures

When automated verification passes but the feature requires user acceptance, GSD enters the UAT (User Acceptance Testing) workflow. Failures here are "Gaps" reported by the user and tracked in the `UAT.md` file [get-shit-done/workflows/verify-work.md:1-5]().

### Automated UI Verification
Before manual testing, the system attempts `automated_ui_verification` if Playwright-MCP or Puppeteer tools are available [get-shit-done/workflows/verify-work.md:100-105]().
- **Process:** Navigates to component URLs, captures screenshots, and compares them against visual requirements in the `UI-SPEC.md` [get-shit-done/workflows/verify-work.md:114-123]().
- **Output:** Items that clearly match are marked **passed**; subjective aesthetics are queued for manual review [get-shit-done/workflows/verify-work.md:120-125]().

### MVP-Mode UAT
If a phase is marked with `**Mode:** mvp` in the `ROADMAP.md`, the UAT framing changes significantly [get-shit-done/workflows/verify-work.md:149-156]():
1. **User-Flow First:** Steps are action-oriented (open, fill, click). Technical details (HTTP codes, JSON shapes) are hidden [get-shit-done/workflows/verify-work.md:151-152]().
2. **Hard Stop:** If a user-flow step fails, the verdict is FAIL and technical checks are aborted [get-shit-done/workflows/verify-work.md:154-155]().
3. **Goal Validation:** The phase goal must follow the canonical regex `/^As a .+, I want to .+, so that .+\.$/` [get-shit-done/workflows/verify-work.md:160-170]().

Sources: [get-shit-done/workflows/verify-work.md:100-134](), [get-shit-done/workflows/verify-work.md:149-170]()

## Gap Diagnosis and Closure

When verification fails (status `issue` in UAT), GSD transitions to the `diagnose-issues` workflow. This orchestrates parallel `gsd-debugger` agents to find root causes [get-shit-done/workflows/diagnose-issues.md:1-7]().

### The Debugger's Scientific Method
The `gsd-debugger` is mandated to use a falsifiable hypothesis testing framework recorded in `.planning/debug/{slug}.md` [get-shit-done/templates/DEBUG.md:17-26]():
1. **Hypothesis:** The current theory being tested [get-shit-done/templates/DEBUG.md:20]().
2. **Experiment:** How the theory is being tested [get-shit-done/templates/DEBUG.md:21]().
3. **Evidence:** Facts discovered (timestamped) to build the case [get-shit-done/templates/DEBUG.md:43-50]().
4. **Eliminated:** Dead ends that were disproved, preventing re-investigation after context resets [get-shit-done/templates/DEBUG.md:36-42]().

### Diagnosis Data Flow

```mermaid
sequenceDiagram
    participant U as "UAT.md"
    participant O as "Orchestrator"
    participant D as "gsd-debugger"
    participant S as "DEBUG-{slug}.md"
    
    U->>O: "Extract Gaps (YAML)"
    O->>D: "Spawn Parallel Agents"
    D->>S: "Create Session File"
    Note over D: "Hypothesis -> Test -> Evidence"
    D->>S: "Update Resolution & Root Cause"
    S->>O: "Return Diagnosis"
    O->>U: "Fill root_cause & missing fields"
```
Sources: [get-shit-done/workflows/diagnose-issues.md:31-55](), [get-shit-done/workflows/diagnose-issues.md:122-155](), [get-shit-done/templates/DEBUG.md:105-144]()

## Programmatic Verification (SDK & CLI)

The GSD SDK provides `verifyKeyLinks` and `validateConsistency` query handlers to programmatically verify structural integrity [sdk/src/query/validate.ts:1-15]().

**Key Logic:**
- **Key-Link Verification:** Checks `must_haves.key_links` in plans to ensure source files correctly reference target files via regex patterns [sdk/src/query/validate.ts:161-190]().
- **ReDoS Mitigation:** Regex patterns are limited to `MAX_KEY_LINK_PATTERN_LEN` (512 chars) and checked for catastrophic backtracking [sdk/src/query/validate.ts:129-145]().
- **Health Checks:** The `validateHealth` command (E001-E008) ensures the `.planning` directory structure is intact and `STATE.md` is synchronized [tests/verify-health.test.cjs:67-195]().

Sources: [sdk/src/query/validate.ts:147-213](), [sdk/src/query/validate.test.ts:31-120](), [tests/verify-health.test.cjs:9-11]()

## Common Verification Failure Patterns

| Symptom | Code Entity / File | Troubleshooting Step |
| :--- | :--- | :--- |
| **Invalid Phase Goal** | `user-story.validate` | Ensure MVP goals follow "As a..., I want..., so that..." format. [get-shit-done/workflows/verify-work.md:160-170]() |
| **UAT State Loss** | `UAT.md` Frontmatter | Check `status` and `Current Test`. If session is `partial`, resume with the exact phase number. [get-shit-done/templates/UAT.md:145-183]() |
| **Broken Key-Link** | `verifyKeyLinks` | Check if `pattern` in PLAN.md matches the actual code. Use `gsd-tools validate consistency` to find mismatches. [sdk/src/query/validate.ts:161-190]() |
| **Inconclusive Diagnosis** | `gsd-debugger` | Check `.planning/debug/{slug}.md` for the `Eliminated` section. If empty, the debugger is likely stuck in a loop. [get-shit-done/templates/DEBUG.md:85-90]() |
| **Missing Root Cause** | `diagnose-issues.md` | Ensure `gsd-debugger` returns the `## ROOT CAUSE FOUND` header so the orchestrator can parse the result. [get-shit-done/workflows/diagnose-issues.md:122-155]() |

Sources: [get-shit-done/workflows/verify-work.md:148-170](), [get-shit-done/templates/DEBUG.md:146-158](), [sdk/src/query/validate.ts:147-160]()

---

# Page: Context and Performance

# Context and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/fix-3153-statusline-percent-next-phases.md](.changeset/fix-3153-statusline-percent-next-phases.md)
- [.changeset/fix-3362-windows-powershell-gemini.md](.changeset/fix-3362-windows-powershell-gemini.md)
- [.changeset/gemini-skip-local-when-global.md](.changeset/gemini-skip-local-when-global.md)
- [commands/gsd/health.md](commands/gsd/health.md)
- [commands/gsd/ns-context.md](commands/gsd/ns-context.md)
- [commands/gsd/ns-ideate.md](commands/gsd/ns-ideate.md)
- [commands/gsd/ns-manage.md](commands/gsd/ns-manage.md)
- [commands/gsd/ns-project.md](commands/gsd/ns-project.md)
- [commands/gsd/ns-review.md](commands/gsd/ns-review.md)
- [commands/gsd/ns-workflow.md](commands/gsd/ns-workflow.md)
- [docs/STATE-MD-LIFECYCLE.md](docs/STATE-MD-LIFECYCLE.md)
- [docs/context-monitor.md](docs/context-monitor.md)
- [get-shit-done/bin/lib/context-utilization.cjs](get-shit-done/bin/lib/context-utilization.cjs)
- [get-shit-done/workflows/health.md](get-shit-done/workflows/health.md)
- [hooks/gsd-check-update.js](hooks/gsd-check-update.js)
- [hooks/gsd-context-monitor.js](hooks/gsd-context-monitor.js)
- [hooks/gsd-statusline.js](hooks/gsd-statusline.js)
- [tests/bug-2451-context-monitor-over-report.test.cjs](tests/bug-2451-context-monitor-over-report.test.cjs)
- [tests/bug-3037-gemini-duplicate-commands.test.cjs](tests/bug-3037-gemini-duplicate-commands.test.cjs)
- [tests/check-update-config-dir.test.cjs](tests/check-update-config-dir.test.cjs)
- [tests/enh-2446-milestones-drift.test.cjs](tests/enh-2446-milestones-drift.test.cjs)
- [tests/enh-2792-namespace-skills.test.cjs](tests/enh-2792-namespace-skills.test.cjs)
- [tests/enh-2833-phase-lifecycle-statusline.test.cjs](tests/enh-2833-phase-lifecycle-statusline.test.cjs)
- [tests/gemini-namespacing.test.cjs](tests/gemini-namespacing.test.cjs)
- [tests/gsd-statusline.test.cjs](tests/gsd-statusline.test.cjs)
- [tests/install-minimal-all-runtimes.test.cjs](tests/install-minimal-all-runtimes.test.cjs)
- [tests/managed-hooks.test.cjs](tests/managed-hooks.test.cjs)
- [tests/orphaned-hooks.test.cjs](tests/orphaned-hooks.test.cjs)
- [tests/semver-compare.test.cjs](tests/semver-compare.test.cjs)

</details>



This page addresses context exhaustion issues, slow performance, and memory optimization strategies within the GSD framework. It details the technical implementation of context management, the "thin orchestrator" pattern, and the hooks used to monitor system health.

## Overview

GSD is architected to maintain high context efficiency by utilizing a thin orchestrator pattern and strict context budget rules. Performance degradation or context "rot" usually indicates a deviation from these architectural principles, such as embedding large file contents directly into agent prompts instead of passing file paths for the agent to read independently.

---

## Context Architecture and Data Flow

### The Thin Orchestrator Pattern

To prevent the main orchestrator (the agent running the workflow) from hitting context limits, GSD uses `gsd-tools.cjs` to provide compact metadata. Instead of the orchestrator reading entire files, it receives JSON objects containing paths and status flags.

#### Implementation Diagram: Context-Efficient Execution

```mermaid
graph TB
    subgraph "Orchestrator Context (Main Session)"
        [Cmd]("/gsd:execute-phase N")
        [InitCall]["node gsd-tools.cjs init execute-phase N"]
        [InitJSON]["JSON: executor_model, phase_dir,<br/>plans[], incomplete_plans[]"]
        [PlanIndexCall]("node gsd-tools.cjs phase-plan-index N")
        [PlanIndexJSON]["JSON: waves{}, plans[],<br/>incomplete[]"]
    end
    
    subgraph "Subagent Spawns (Isolated Context)"
        [Exec1]("Task(subagent_type=gsd-executor)<br/>Prompt: Read .planning/phases/.../01-PLAN.md")
        [Exec2]("Task(subagent_type=gsd-executor)<br/>Prompt: Read .planning/phases/.../02-PLAN.md")
        [Verifier]("Task(subagent_type=gsd-verifier)<br/>Prompt: Read phase_dir/*-SUMMARY.md")
    end
    
    subgraph "File System (Disk)"
        [ReadTool]("Read tool loads:<br/>PLAN.md, STATE.md, config.json")
        [WriteTool]("Write tool creates:<br/>SUMMARY.md, VERIFICATION.md")
    end
    
    [Cmd] -->|"Step 1: Load Metadata"| [InitCall]
    [InitCall] --> [InitJSON]
    [Cmd] -->|"Step 2: Analyze Waves"| [PlanIndexCall]
    [PlanIndexCall] --> [PlanIndexJSON]
    [InitJSON] -->|"Passes Paths Only"| [Exec1]
    [InitJSON] -->|"Passes Paths Only"| [Exec2]
    [Exec1] -->|"Subagent reads disk"| [ReadTool]
    [Exec2] -->|"Subagent reads disk"| [ReadTool]
    [ReadTool] -->|"Generates Artifacts"| [WriteTool]
    [WriteTool] -->|"Return Signal"| [Verifier]
    [Verifier] -->|"Final Status"| [Cmd]
```

**Sources:** `[get-shit-done/workflows/health.md:51-55]()`, `[hooks/gsd-statusline.js:16-33]()`

### Context Budget Rules

GSD enforces strict rules on "read depth" based on the available context window. In non-Claude runtimes (Codex, Gemini, etc.), the `/gsd:health --context` command provides a manual diagnostic fallback.

| Context Window | Read Depth Strategy |
| :--- | :--- |
| **< 60% Used** | Healthy: Context is comfortable. |
| **60% - 70% Used** | Warning: Recommend `/gsd:thread` to start fresh. |
| **>= 70% Used** | Critical: Reasoning quality may degrade past the fracture point. |

**Sources:** `[commands/gsd/health.md:15-21]()`, `[get-shit-done/workflows/health.md:36-50]()`

---

## Context Monitoring and Guardrails

GSD implements active monitoring via runtime hooks to alert agents when they are approaching context limits. This prevents the "wall-hit" scenario where an agent fails mid-task without saving state.

### The Context Monitor Bridge

The system uses a two-part hook architecture to bridge the gap between what the user sees (the status line) and what the agent knows.

1.  **`gsd-statusline.js`**: Calculates used context percentage and writes metrics to `/tmp/claude-ctx-{session_id}.json`. `[hooks/gsd-statusline.js:4-9]()`
2.  **`gsd-context-monitor.js`**: A `PostToolUse` (or `AfterTool` for Gemini) hook that reads the bridge file and injects warnings into the agent's conversation as `additionalContext`. `[hooks/gsd-context-monitor.js:3-13]()`

#### Thresholds and Behavior

| Level | Remaining % | Agent Advisory |
| :--- | :--- | :--- |
| **WARNING** | ≤ 35% | Wrap up current task; avoid starting new complex work. |
| **CRITICAL** | ≤ 25% | Stop immediately; save state via `/gsd:pause-work`. |

**Sources:** `[hooks/gsd-context-monitor.js:26-29]()`, `[docs/context-monitor.md:16-23]()`

### Automatic State Recovery

On reaching **CRITICAL** context levels in an active GSD project, the monitor hook spawns a fire-and-forget subprocess using `gsd-tools.cjs state record-session`. This writes a "Stopped At" breadcrumb to `STATE.md` to facilitate `/gsd:resume-work`.

**Sources:** `[hooks/gsd-context-monitor.js:132-156]()`

#### Implementation Diagram: Monitoring and Auto-Record

```mermaid
graph TD
    subgraph "Statusline Hook"
        [S1]("gsd-statusline.js")
    end
    
    subgraph "PostToolUse Hook"
        [M1]("gsd-context-monitor.js")
        [R1]("gsd-tools.cjs state record-session")
    end
    
    subgraph "Filesystem"
        [B1]("/tmp/claude-ctx-{session_id}.json")
        [ST]("STATE.md")
    end
    
    [S1] -->|"Writes context used %"| [B1]
    [M1] -->|"Reads"| [B1]
    [M1] -- "Usage > 75%" --> [R1]
    [R1] -->|"Updates stopped_at"| [ST]
    [M1] -->|"Injects Warning"| [Agent]("AI Conversation")
```

**Sources:** `[hooks/gsd-context-monitor.js:73-80]()`, `[hooks/gsd-context-monitor.js:143-151]()`, `[docs/context-monitor.md:32-44]()`

---

## Performance Optimization Strategies

### Skill Surface Budgeting

To reduce cold-start overhead, GSD implements a hierarchical routing system and install profiles.
- **Namespace Meta-Skills**: Instead of a flat list of 80+ skills, v1.41 uses six namespace routers (e.g., `gsd:workflow`, `gsd:context`). This reduces cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens.
- **Minimal Profile**: The `--minimal` install mode further reduces overhead to ~700 tokens by suppressing agents and non-essential skills. `[tests/install-minimal-all-runtimes.test.cjs:4-15]()`

### State Rendering Robustness

The `gsd-statusline.js` utility renders the GSD state in the AI runtime's status bar by parsing `STATE.md` frontmatter.

- **`parseStateMd`**: Extracts status, milestone, and phase data. It supports both flow-array and block-list YAML for `next_phases`. `[hooks/gsd-statusline.js:137-176]()`
- **`formatGsdState`**: Constructs the display string, handling missing fields gracefully. It supports 100% progress rendering for completed milestones. `[hooks/gsd-statusline.js:210-240]()`

**Sources:** `[hooks/gsd-statusline.js:137-240]()`, `[docs/STATE-MD-LIFECYCLE.md:22-39]()`

---

## Troubleshooting Common Issues

### Context Exhaustion
- **Symptoms**: Agent becomes vague or skips steps.
- **Fix**: Run `/gsd:health --context` to verify utilization. Use `/gsd:thread` to clear session context. `[commands/gsd/health.md:15-21]()`

### Slow Hook Execution
- **Symptoms**: "Hook error" or hanging during tool use.
- **Fix**: GSD hooks include a 10-second timeout guard to prevent blocking the main runtime if stdin/stdout pipes hang. `[hooks/gsd-context-monitor.js:32-36]()`

### Stale Update Cache
- **Symptoms**: Statusline shows old version after an update.
- **Fix**: GSD uses a shared cache at `~/.cache/gsd/gsd-update-check.json` to ensure consistency across different AI runtimes (Claude, Gemini, etc.). `[hooks/gsd-check-update.js:32-36]()`

### Orphaned Hooks
- **Symptoms**: `gsd-check-update.js` flags removed features as stale.
- **Fix**: The system uses a `MANAGED_HOOKS` allowlist to ensure only currently supported hooks are validated. `[tests/managed-hooks.test.cjs:25-41]()`, `[tests/orphaned-hooks.test.cjs:26-37]()`

**Sources:** `[hooks/gsd-check-update.js:32-36]()`, `[hooks/gsd-context-monitor.js:32-36]()`, `[tests/managed-hooks.test.cjs:25-41]()`

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/3597-test-suite-split-node-matrix.md](.changeset/3597-test-suite-split-node-matrix.md)
- [.changeset/3597-windows-argv-overflow.md](.changeset/3597-windows-argv-overflow.md)
- [.changeset/fix-3126-global-skills-base-runtime.md](.changeset/fix-3126-global-skills-base-runtime.md)
- [.changeset/merry-lynx-wander.md](.changeset/merry-lynx-wander.md)
- [.changeset/steady-zebras-click.md](.changeset/steady-zebras-click.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [.github/PULL_REQUEST_TEMPLATE/feature.md](.github/PULL_REQUEST_TEMPLATE/feature.md)
- [.github/PULL_REQUEST_TEMPLATE/fix.md](.github/PULL_REQUEST_TEMPLATE/fix.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto-branch.yml](.github/workflows/auto-branch.yml)
- [.github/workflows/auto-label-issues.yml](.github/workflows/auto-label-issues.yml)
- [.github/workflows/branch-cleanup.yml](.github/workflows/branch-cleanup.yml)
- [.github/workflows/branch-naming.yml](.github/workflows/branch-naming.yml)
- [.github/workflows/close-draft-prs.yml](.github/workflows/close-draft-prs.yml)
- [.github/workflows/docs-required.yml](.github/workflows/docs-required.yml)
- [.github/workflows/hotfix.yml](.github/workflows/hotfix.yml)
- [.github/workflows/install-smoke.yml](.github/workflows/install-smoke.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-issue-link.yml](.github/workflows/require-issue-link.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TEST-EXAMPLES.md](TEST-EXAMPLES.md)
- [VERSIONING.md](VERSIONING.md)
- [bin/gsd-sdk.js](bin/gsd-sdk.js)
- [docs/TESTING-SUITES.md](docs/TESTING-SUITES.md)
- [scripts/changeset/parse.cjs](scripts/changeset/parse.cjs)
- [scripts/lint-docs-required.cjs](scripts/lint-docs-required.cjs)
- [scripts/run-tests.cjs](scripts/run-tests.cjs)
- [scripts/verify-tarball-sdk-dist.sh](scripts/verify-tarball-sdk-dist.sh)
- [tests/bug-2441-sdk-decouple.test.cjs](tests/bug-2441-sdk-decouple.test.cjs)
- [tests/bug-2647-outer-tarball-sdk-dist.test.cjs](tests/bug-2647-outer-tarball-sdk-dist.test.cjs)
- [tests/bug-3126-global-skills-base-runtime-path.test.cjs](tests/bug-3126-global-skills-base-runtime-path.test.cjs)
- [tests/changeset-new.test.cjs](tests/changeset-new.test.cjs)
- [tests/changeset-parse.test.cjs](tests/changeset-parse.test.cjs)
- [tests/run-tests-harness.test.cjs](tests/run-tests-harness.test.cjs)

</details>



This page provides guidelines for contributing to GSD, including local development setup, testing procedures, and pull request requirements. This guide is intended for developers who want to modify GSD's core functionality, add new commands, or fix bugs.

---

## Overview

GSD is structured as an npm package that installs into multiple AI runtimes (Claude Code, OpenCode, Gemini, Codex, Copilot, Antigravity, Windsurf, Augment, etc.). The codebase is organized into source files that get transformed during installation, a comprehensive test suite using Node's native runner, and build scripts for bundling hooks and validating syntax.

**Key contribution areas:**
- **Commands and workflows**: Markdown files in `commands/gsd/`.
- **Specialized agents**: Markdown files in `agents/`.
- **Runtime hooks**: JavaScript and shell scripts in `hooks/`.
- **Installer transformations**: Logic in `bin/install.js` that adapts source files for different runtimes. [bin/install.js:1-20]()
- **CLI utilities**: The core `gsd-tools` dispatcher (linked via `bin/gsd-sdk.js`) and its supporting library. [bin/gsd-sdk.js:1-10]()
- **SDK**: The TypeScript-based `@gsd-build/sdk` located in the `sdk/` directory. [sdk/package.json:1-16]()

Sources: [CONTRIBUTING.md:19-68](), [bin/install.js:1-20](), [sdk/package.json:1-16]()

---

## Local Development Setup

### Prerequisites

- **Node.js**: Version 22 (LTS) or 24 (Current) is required for development and testing. [.github/workflows/release.yml:29-29]()
- **npm**: Standard Node package manager.
- **Git**: For version control and using GSD's git-integrated features.

### Clone and Install

```bash
# Clone the repo
git clone https://github.com/gsd-build/get-shit-done.git
cd get-shit-done

# Install dependencies
npm install

# Build the SDK (required for the installer and certain tests)
npm run build:sdk

# Run tests
npm test
```
Sources: [CONTRIBUTING.md:5-15](), [.github/workflows/release.yml:180-183](), [.github/workflows/install-smoke.yml:121-123]()

### Repository Structure

**Repository Structure: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Package_Root"
        PKG["package.json"]
        LOCK["package-lock.json"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    subgraph "Installation_Entry_Point"
        INSTALL["bin/install.js"]
        SDK_SHIM["bin/gsd-sdk.js"]
    end
    
    subgraph "Source_Definitions"
        CMD_DIR["commands/gsd/<br/>Slash command .md files"]
        AGENT_DIR["agents/<br/>gsd-planner.md<br/>gsd-executor.md"]
        HOOKS["hooks/"]
    end
    
    subgraph "CLI_Utilities"
        TOOLS["bin/gsd-sdk.js (gsd-tools)"]
        SCRIPTS_DIR["scripts/<br/>run-tests.cjs<br/>verify-tarball-sdk-dist.sh"]
    end
    
    subgraph "SDK_Source"
        SDK_SRC["sdk/src/"]
        SDK_DIST["sdk/dist/cli.js"]
    end
    
    subgraph "Testing"
        TESTS["tests/<br/>*.test.cjs"]
        HARNESS["scripts/run-tests.cjs"]
    end
    
    PKG --> INSTALL
    INSTALL --> CMD_DIR
    INSTALL --> AGENT_DIR
    SDK_SHIM --> SDK_DIST
    
    TESTS -.-> HARNESS
    SCRIPTS_DIR --> SDK_DIST
```
Sources: [bin/install.js:1-20](), [bin/gsd-sdk.js:1-10](), [scripts/run-tests.cjs:1-25](), [sdk/package.json:1-16]()

---

## Contribution Types and Approval Process

GSD enforces a strict **Issue-First Rule**. No code should be written before a maintainer approves the proposal. [CONTRIBUTING.md:94-102]()

| Type | Description | Required Label | Process |
| :--- | :--- | :--- | :--- |
| **Fix** | Corrects broken behavior or crashes. | `confirmed-bug` | Open Bug Report → Confirm → Fix. [CONTRIBUTING.md:23-31]() |
| **Enhancement** | Improves existing features (UX, speed). | `approved-enhancement` | Written proposal → Approval → Code. [CONTRIBUTING.md:37-47]() |
| **Feature** | Adds new commands, workflows, or concepts. | `approved-feature` | Discuss → Full Spec → Approval → Code. [CONTRIBUTING.md:53-64]() |

Sources: [CONTRIBUTING.md:19-68](), [.github/workflows/require-issue-link.yml:11-25]()

---

## Testing Standards

The project uses a custom cross-platform test runner `scripts/run-tests.cjs` which resolves globs and propagates coverage data. [scripts/run-tests.cjs:1-19]()

### Test Suites
Tests are categorized using filename suffix markers to manage execution time and environment needs. [docs/TESTING-SUITES.md:9-16]()

| Suite | Pattern | Description |
| :--- | :--- | :--- |
| `unit` | `*.test.cjs` | Default fast lane. Pure logic, no network. [docs/TESTING-SUITES.md:11-11]() |
| `integration`| `*.integration.test.cjs` | Cross-module flows and multi-tool orchestration. [docs/TESTING-SUITES.md:12-12]() |
| `install` | `*.install.test.cjs` | Real install/uninstall against sandboxes. [docs/TESTING-SUITES.md:13-13]() |
| `security` | `*.security.test.cjs` | Adversarial input and prompt-injection guards. [docs/TESTING-SUITES.md:14-14]() |
| `slow` | `*.slow.test.cjs` | Tests taking >5s or using high memory. [docs/TESTING-SUITES.md:15-15]() |

### Execution Commands
```bash
node scripts/run-tests.cjs --suite unit
node scripts/run-tests.cjs --suite security
```
Sources: [scripts/run-tests.cjs:25-26](), [docs/TESTING-SUITES.md:34-45]()

---

## Build and Release Pipelines

### Release Workflow
The release process (`.github/workflows/release.yml`) manages major and minor updates.
- **Create**: Initializes a `release/X.Y.0` branch and bumps versions. [.github/workflows/release.yml:64-116]()
- **RC**: Publishes pre-release versions to the `next` npm tag after passing smoke tests. [.github/workflows/release.yml:126-167]()
- **Finalize**: Promotes the validated RC to `@latest`.

### Hotfix Workflow
For patch releases (`X.Y.Z`), the `hotfix.yml` workflow auto-cherry-picks `fix:` and `chore:` commits from `main` that are missing from the base tag. [.github/workflows/hotfix.yml:3-15]()

### Release Process: Code Entity Space

```mermaid
graph TD
    subgraph "Workflow_Entry"
        WD["workflow_dispatch<br/>(release.yml)"]
    end

    subgraph "Validation_Gate"
        V_VER["validate-version"]
        V_SMOKE["install-smoke.yml"]
        V_TAR["scripts/verify-tarball-sdk-dist.sh"]
    end

    subgraph "Publishing"
        B_SDK["npm run build:sdk"]
        PACK["npm pack"]
        PUB["npm publish --tag next"]
    end

    WD --> V_VER
    V_VER --> B_SDK
    B_SDK --> V_TAR
    V_TAR --> V_SMOKE
    V_SMOKE --> PACK
    PACK --> PUB
```
Sources: [.github/workflows/release.yml:4-23](), [.github/workflows/release.yml:195-196](), [.github/workflows/install-smoke.yml:3-15]()

---

## Pull Request Guidelines

- **Issue Linking**: Every PR must link to an approved issue. PRs without a valid link (e.g., `Closes #123`) are automatically closed. [.github/workflows/require-issue-link.yml:21-59]()
- **Template Compliance**: PRs must use the correct template ([Fix](.github/PULL_REQUEST_TEMPLATE/fix.md), [Enhancement](.github/PULL_REQUEST_TEMPLATE/enhancement.md), [Feature](.github/PULL_REQUEST_TEMPLATE/feature.md)) and confirm all checklist items.
- **Documentation**: Any user-facing change must include updates to the relevant files in `docs/`. CI enforces this via `lint-docs-required.cjs`. [scripts/lint-docs-required.cjs:1-10]()
- **Changesets**: Use `.changeset/` fragments for versioning and changelog generation. [CONTRIBUTING.md:117-117]()

Sources: [CONTRIBUTING.md:106-120](), [.github/PULL_REQUEST_TEMPLATE/feature.md:89-108](), [.github/workflows/require-issue-link.yml:40-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [commands/gsd/surface.md](commands/gsd/surface.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/adr/3660-runtime-artifact-layout-module.md](docs/adr/3660-runtime-artifact-layout-module.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/runtime-artifact-layout.cjs](get-shit-done/bin/lib/runtime-artifact-layout.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/surface.cjs](get-shit-done/bin/lib/surface.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/runtime-artifact-layout-resolve.test.cjs](tests/runtime-artifact-layout-resolve.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)
- [tests/surface-apply.test.cjs](tests/surface-apply.test.cjs)
- [tests/surface-state.test.cjs](tests/surface-state.test.cjs)

</details>



This glossary defines technical terms, architectural patterns, and jargon specific to the **Get Shit Done (GSD)** codebase. It serves as a reference for onboarding engineers to understand the underlying mechanics of context engineering, agent orchestration, and state management.

## System Architecture Overview

The following diagram bridges the gap between the natural language concepts used in the GSD workflow and the actual code entities (files and functions) that implement them.

### Code Entity Mapping: Orchestration and State
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["/gsd:execute-phase"]
        B["Context Rot Prevention"]
        C["Goal-Backward Verification"]
        D["Model Selection"]
        E["Spike/Sketch Validation"]
    end

    subgraph "Code Entity Space"
        A1["get-shit-done/workflows/execute-phase.md"]
        A2["get-shit-done/bin/lib/init.cjs#cmdInitExecutePhase"]
        B1["get-shit-done/bin/lib/core.cjs#findProjectRoot"]
        B2["get-shit-done/bin/lib/core.cjs#reapStaleTempFiles"]
        C1["agents/gsd-verifier.md"]
        C2["get-shit-done/workflows/verify-phase.md"]
        D1["get-shit-done/bin/lib/model-profiles.cjs"]
        E1["get-shit-done/bin/gsd-tools.cjs"]
    end

    A --> A1
    A1 -- "calls" --> A2
    B --> B1
    B --> B2
    C --> C1
    C1 -- "implements" --> C2
    D --> D1
    E --> E1
```
Sources: [get-shit-done/bin/lib/init.cjs:150-188](), [get-shit-done/bin/lib/core.cjs:27-27](), [get-shit-done/bin/lib/core.cjs:93-117](), [get-shit-done/bin/lib/model-profiles.cjs:1-15](), [get-shit-done/bin/gsd-tools.cjs:1-40]()

---

## Core Definitions

### AI-SPEC.md
The design contract generated during the `/gsd:ai-integration-phase`. It locks framework selection, implementation guidance, and evaluation strategies for AI-specific features.
Sources: [docs/COMMANDS.md:180-185]()

### Advisor Mode
A state where the `gsd-advisor` agent is consulted to provide high-level guidance or skills discovery without directly modifying the codebase.
Sources: [docs/COMMANDS.md:27-28]()

### Analysis Paralysis Guard
A mechanism within `gsd-planner` and `gsd-discuss-phase` to prevent the AI from over-thinking implementation details. It enforces a "Thinking Partner" philosophy.
Sources: [agents/gsd-planner.md:123-128](), [docs/CONFIGURATION.md:118-118]()

### Atomic Commits
The practice of committing changes at the task level. The `gsd-executor` is instructed to perform a commit for every completed task in a `PLAN.md`.
Sources: [agents/gsd-executor.md:15-19](), [agents/gsd-executor.md:125-134]()

### Brownfield Project
An existing codebase that was not started with GSD. The `/gsd-map-codebase` command is used to scan and index the current state.
Sources: [README.md:81-82](), [docs/COMMANDS.md:214-215]()

### Canonical Refs
Standardized `@file` references (e.g., `@~/.claude/get-shit-done/references/mandatory-initial-read.md`) used across all agents to ensure consistent behavior.
Sources: [agents/gsd-planner.md:25-25](), [agents/gsd-executor.md:21-21]()

### Checkpoint Protocol
A structured pause in execution defined in `PLAN.md`. The `gsd-executor` stops at `type="checkpoint:*"` tasks and returns a structured message.
Sources: [agents/gsd-executor.md:107-117](), [agents/gsd-executor.md:136-139]()

### Context Rot
The quality degradation that happens as an AI fills its context window. GSD solves this by using specialized subagents with tiered context budgets.
Sources: [README.md:9-9](), [agents/gsd-planner.md:140-149]()

### Cross-AI Execution
The ability to offload work to different AI runtimes or cloud infrastructure.
Sources: [docs/CONFIGURATION.md:53-55]()

### Deviation Rules
A set of rules governing how a `gsd-executor` handles unexpected issues:
1. **Rule 1: Auto-fix bugs**: Broken behavior or logic errors.
2. **Rule 2: Auto-add missing critical functionality**: Essential security or correctness features.
3. **Rule 3: Auto-fix blocking issues**: Issues preventing task completion.
4. **Rule 4: Ask about architectural changes**: Significant structural modifications.
Sources: [agents/gsd-executor.md:145-178]()

### Disk Status
The ground-truth state of the project as determined by the filesystem (e.g., existence of phase directories) rather than the `STATE.md` file.
Sources: [get-shit-done/bin/lib/phase.cjs:148-167](), [get-shit-done/bin/lib/core.cjs:52-68]()

### Eval Review
A command (`/gsd:eval-review`) used for retroactive audit of AI phase evaluation coverage.
Sources: [docs/COMMANDS.md:187-190]()

### Explore Mode
A Socratic ideation workflow (`/gsd:explore`) for brainstorming and technical discovery.
Sources: [docs/COMMANDS.md:225-227]()

### Fast Mode
A high-speed execution path (`/gsd:fast`) for trivial inline tasks that skips subagent spawning.
Sources: [docs/COMMANDS.md:175-177]()

### Fallow Structural Review
A code quality setting that enables background structural analysis of the codebase during idle periods.
Sources: [docs/CONFIGURATION.md:63-70]()

### Gap Closure
The process of identifying and planning work for missing requirements after a phase execution, typically triggered by `/gsd-plan-phase --gaps`.
Sources: [agents/gsd-planner.md:19-19](), [docs/COMMANDS.md:149-149]()

### Goal-Backward
The verification methodology where the `gsd-verifier` starts from the roadmap goal and works backward to verify truths and artifacts.
Sources: [agents/gsd-planner.md:31-31]()

### Graduation Scan
A lightweight codebase assessment (`/gsd:scan`) used when moving from a spike/sketch phase to a formal project structure.
Sources: [docs/COMMANDS.md:229-231]()

### Gray Areas
Implementation decisions identified during `discuss-phase` to capture user intent for downstream agents.
Sources: [README.md:85-91](), [docs/COMMANDS.md:87-101]()

### Hollow Artifact
A file that exists but lacks substantive implementation (e.g., a stub or placeholder). The verifier specifically checks for these.
Sources: [get-shit-done/bin/gsd-tools.cjs:112-113]()

### Ingest-Docs
A command (`/gsd-ingest-docs`) that bootstraps or merges a `.planning/` setup from existing repository documentation.
Sources: [docs/COMMANDS.md:200-202]()

### Model Profile
A setting (`quality`, `balanced`, `budget`, `adaptive`, `inherit`) in `config.json` that determines model selection for agents.
Sources: [get-shit-done/bin/lib/core.cjs:9-10](), [docs/CONFIGURATION.md:139-142]()

### Namespace Meta-Skills
A hierarchical routing system grouping skills into six namespaces (`gsd:workflow`, `gsd:project`, `gsd:quality`, `gsd:context`, `gsd:manage`, `gsd:ideate`) to reduce token overhead.
Sources: [docs/COMMANDS.md:17-31]()

### Node Repair
A mechanism to restore or fix corrupted GSD metadata or structure.
Sources: [docs/CONFIGURATION.md:36-37]()

### Nyquist Rule (GSD Context)
A validation principle ensuring that verification density is sufficient to catch regressions.
Sources: [docs/CONFIGURATION.md:32-32](), [get-shit-done/bin/lib/core.cjs:71-71]()

### Package Legitimacy Gate
A security check in `gsd-phase-researcher` to verify package provenance and prevent slopsquatting.
Sources: [agents/gsd-phase-researcher.md:33-36]()

### Phase and Milestone
- **Phase**: A decimal-numbered unit of work (e.g., 1.0, 1.1) representing a specific goal.
- **Milestone**: A collection of phases (e.g., v1.0) that are archived together.
Sources: [get-shit-done/bin/lib/phase.cjs:42-53](), [get-shit-done/bin/gsd-tools.cjs:58-62]()

### Plan Bounce
A workflow where a plan is refined through multiple passes or external scripts before execution.
Sources: [docs/CONFIGURATION.md:48-50](), [docs/COMMANDS.md:156-157]()

### PRD Express Path
A workflow option (`/gsd-plan-phase --prd`) that skips interactive discussion by using a pre-written requirements document.
Sources: [docs/COMMANDS.md:151-151]()

### Regression Gate
A check performed during verification to ensure new changes haven't broken existing functionality.
Sources: [get-shit-done/bin/gsd-tools.cjs:114-115]()

### Runtime Artifact Layout
A module that resolves where skills and agents are staged based on the active AI runtime.
Sources: [README.md:147-147]()

### SEEDS and THREADS
- **SEEDS**: Persistent project-level skills or knowledge planted via `/gsd-plant-seed`.
- **THREADS**: Command (`/gsd-thread`) used to manage specific conversation contexts.
Sources: [docs/COMMANDS.md:237-237](), [docs/COMMANDS.md:239-239]()

### Skill Surface
The set of active GSD commands/skills available to the runtime, managed via `/gsd:surface`.
Sources: [README.md:166-166](), [get-shit-done/bin/lib/surface.cjs:1-10]()

### Slopsquatting
The practice of publishing low-quality or malicious packages with names similar to popular libraries; GSD researchers use a `Package Legitimacy Gate` to detect this.
Sources: [agents/gsd-phase-researcher.md:33-36]()

### Spec Phase
A Socratic refinement process (`/gsd-spec-phase`) that clarifies "WHAT" a phase delivers before implementation.
Sources: [docs/COMMANDS.md:117-120]()

### Spike and Sketch
- **Spike**: Rapid feasibility experiments (`/gsd:spike`) to validate technical approaches.
- **Sketch**: UI/UX exploration (`/gsd:sketch`) producing mockup variants.
Sources: [docs/COMMANDS.md:218-223]()

### Thin Orchestrator
The pattern where a primary agent manages the workflow and state while spawning specialized subagents for technical tasks.
Sources: [agents/gsd-planner.md:3-3](), [agents/gsd-executor.md:3-3]()

### UAT (User Acceptance Testing)
A verification step where the AI identifies items that require manual human confirmation.
Sources: [get-shit-done/bin/gsd-tools.cjs:74-77]()

### Vertical Slices
The planning philosophy of decomposing work into parallel-optimized plans that deliver end-to-end functionality.
Sources: [agents/gsd-planner.md:29-30]()

### Waves
A group of plans within a phase that can be executed in parallel because they share the same dependency depth.
Sources: [get-shit-done/bin/gsd-tools.cjs:37-37](), [docs/CONFIGURATION.md:85-92]()

### Workstream
A specific session or thread of work, managed via `planning-workspace.cjs`.
Sources: [get-shit-done/bin/lib/core.cjs:24-26]()

### YOLO Mode
A high-speed execution mode that auto-approves decisions.
Sources: [docs/CONFIGURATION.md:137-137]()

---

## Data Flow: Phase Execution

The following diagram illustrates how terms like **Waves**, **Thin Orchestrator**, and **Atomic Commits** interact during the `execute-phase` workflow.

### Execution Data Flow
```mermaid
sequenceDiagram
    participant O as Thin Orchestrator
    participant S as GSD SDK (gsd-tools.cjs)
    participant E as gsd-executor (Subagent)
    participant G as Git Repository

    O->>S: state load (PHASE_ARG)
    S-->>O: Return JSON (plans, waves, config)
    loop Wave N
        Note over O: Grouping plans by wave assignment
        O->>E: Spawn Task(agent="gsd-executor")
        Note over E: Context: load_project_state
        loop Task M in Plan
            E->>E: Execute (type="auto")
            E->>E: Apply Deviation Rules (1-4)
            E->>G: commit (task_commit_protocol)
        end
        E-->>O: Return SUMMARY.md + Commit Hashes
    end
    O->>S: state update-progress
```
Sources: [get-shit-done/bin/gsd-tools.cjs:15-28](), [agents/gsd-executor.md:70-90](), [agents/gsd-executor.md:119-141](), [agents/gsd-executor.md:145-178]()