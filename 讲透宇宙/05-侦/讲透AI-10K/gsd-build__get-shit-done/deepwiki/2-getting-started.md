<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 2 Getting Started · fetched 2026-11-19 -->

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

