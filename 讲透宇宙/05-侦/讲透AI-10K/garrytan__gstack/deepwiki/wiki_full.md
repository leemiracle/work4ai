# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [VERSION](VERSION)
- [agents-digest/gstack-AGENTS.md](agents-digest/gstack-AGENTS.md)
- [browse/SKILL.md](browse/SKILL.md)
- [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [docs/skills.md](docs/skills.md)
- [package.json](package.json)
- [scripts/resolvers/design.ts](scripts/resolvers/design.ts)
- [setup](setup)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to **gstack**: its purpose, architecture, and design philosophy. It explains how gstack transforms AI agents from generalist assistants into a coordinated team of specialists through a structured skill system, backed by a persistent headless browser infrastructure and a semantic memory layer.

gstack is designed for technical founders, CEOs, and staff engineers who want to ship code at an accelerated scale—leveraging agentic workflows to move faster than a traditional team [README.md:29-33]().

Sources: [README.md:29-33]()

---

## What is gstack

gstack is an "open source software factory" [README.md:23-23](). It provides specialized cognitive modes for different engineering activities, invoked via slash commands. The system consists of three primary layers:

1.  **Specialized Skills**: Markdown-based skills (e.g., `/office-hours`, `/plan-ceo-review`, `/review`, `/ship`) that define persona-driven prompts and workflows [README.md:23-24](). These are generated from templates in `.tmpl` files using a resolution pipeline involving `scripts/gen-skill-docs.ts` [CLAUDE.md:19-22]().
2.  **Browse Infrastructure**: A production-grade headless Chromium subsystem that enables the `/browse` and `/qa` skills to interact with web applications with sub-second latency [ARCHITECTURE.md:7-10]().
3.  **gbrain Integration**: A semantic search and memory layer that provides cross-session continuity and project-specific context. Planning skills use gbrain to load context from digests of prior decisions and project state [CONTRIBUTING.md:27-32]().

### Core Cognitive Modes

| Skill               | Specialist Persona  | Primary Function                                                              |
|---------------------|--------------------|-------------------------------------------------------------------------------|
| `/office-hours`      | **YC Partner**      | Reframes product ideas via forcing questions; pushes back on framing [README.md:37-41](). |
| `/plan-ceo-review`   | **CEO / Founder**   | Rethinks the problem; finds the product vision [README.md:37-41]().     |
| `/plan-eng-review`   | **Eng Manager**     | Locks architecture, data flow, and edge cases [README.md:37-41]().       |
| `/review`            | **Staff Engineer**  | Finds bugs that pass CI but fail in production [README.md:37-41]().      |
| `/qa`                | **QA Lead**         | Tests apps, finds bugs, and verifies via browser [README.md:37-41]().    |
| `/ship`              | **Release Engineer**| Automates PR creation, test runs, and doc syncing [README.md:37-41]().   |
| `/browse`            | **QA Engineer**     | Provides the agent "eyes" via a persistent browser [ARCHITECTURE.md:7-10]().  |
| `/investigate`       | **Debugger**        | Systematic root-cause debugging with verification [CLAUDE.md:1-28](). |

Sources: [README.md:23-41](), [CLAUDE.md:1-28](), [CONTRIBUTING.md:27-32]()

---

## Problem Statement

Standard AI agents often suffer from "blank prompt" syndrome or inconsistent depth. gstack solves several specific bottlenecks:

*   **Literalism**: Agents often take requests literally without questioning underlying value. gstack uses `/office-hours` to push back on premises [README.md:37-41]().
*   **Context Fragmentation**: Agents forget previous decisions. gstack integrates with semantic memory to load context from prior sessions [CONTRIBUTING.md:27-32]().
*   **Latency**: Standard browser tools often cold-start a new instance. gstack's persistent daemon responds in ~100-200ms [ARCHITECTURE.md:36-45]().
*   **State Loss**: Without persistence, agents lose cookies and login sessions. gstack maintains state between commands [ARCHITECTURE.md:36-54]().
*   **Fragile Selectors**: Traditional CSS/XPath selectors break easily; gstack uses an accessibility-tree-based reference system [ARCHITECTURE.md:1-30]().

Sources: [README.md:37-41](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:1-54]()

---

## System Architecture

### High-Level Component Diagram

This diagram bridges the **Natural Language Space** (user commands and agent invocation) to the **Code Entity Space** (implementation files and classes).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["UserCommand: /browse, /review, /ship"]
        ClaudeCode["ClaudeCodeAgent"]
    end
    
    subgraph "SkillLayer"
        SkillTemplates["TemplateFiles: *.tmpl"]
        SkillGenerators["gen-skill-docs.ts: scripts/gen-skill-docs.ts"]
        GeneratedSkills["SKILL.md: Generated Skills"]
        HostConfigs["HostConfigs: hosts/*.ts"]
    end
    
    subgraph "BrowseInfrastructure"
        CLI["BrowseCLI: browse/src/cli.ts"]
        Server["BrowseServer: browse/src/server.ts"]
        BrowserMgr["BrowserManager: browse/src/browser-manager.ts"]
        SnapshotSys["SnapshotSystem: browse/src/snapshot.ts"]
        StateFile["StateFile: .gstack/browse.json"]
    end

    subgraph "MemoryLayer"
        Learnings["LearningsLog: ~/.gstack/projects/*/learnings.jsonl"]
    end
    
    User --> ClaudeCode
    ClaudeCode -->|"Loads" GeneratedSkills
    SkillTemplates -->|"ProcessedBy" SkillGenerators
    SkillGenerators -->|"Outputs" GeneratedSkills
    HostConfigs -->|"Configures" GeneratedSkills
    GeneratedSkills -->|"Executes" CLI
    CLI -->|"Reads" StateFile
    CLI -->|"HTTP POST" Server
    Server --> BrowserMgr
    BrowserMgr --> SnapshotSys
    BrowserMgr --> Chromium["PlaywrightChromium"]
    ClaudeCode --> Learnings
    Learnings --> GeneratedSkills
```

Sources: [CLAUDE.md:19-22](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:31-54]()

---

### Architecture Components Overview

- **Skill Markdown Files:** gstack comprises specialized skills expressed in Markdown (`SKILL.md`) that encode prompt templates and shell preambles. These skills are generated from typed `.tmpl` templates driven by host-specific resolvers (`scripts/resolvers/`) and managed by `scripts/gen-skill-docs.ts` [CLAUDE.md:19-22]().

- **Multi-Host Support:** Skills adapt to various AI hosts (Claude, Codex, Gemini, Cursor, OpenClaw, Hermes, gbrain) through host config files in the `hosts/` directory [CLAUDE.md:101-106]().

- **Browser Daemon:** The `browse` binary supports fast browser automation by acting as a persistent headless Chromium daemon. Commands go through an HTTP server (`browse/src/server.ts`) which schedules them with `BrowserManager` (`browse/src/browser-manager.ts`), which manages Playwright tabs and state [ARCHITECTURE.md:31-54]().

- **Snapshot and Ref System:** Physical page element references are managed by the snapshot system that parses accessibility trees and assigns stable tokens for command targeting [ARCHITECTURE.md:1-54]().

- **State File Management:** The `.gstack/browse.json` file coordinates client-server state sharing and persists session information like cookies, console logs, and network requests across commands [ARCHITECTURE.md:86-90]().

- **Operational Learnings:** Projects accumulate learnings from AI agent sessions in structured logs (`learnings.jsonl`), improving subsequent sessions' context [CONTRIBUTING.md:27-32]().

Sources: [CLAUDE.md:19-22](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:31-90]()

---

## Command Execution Flow

When a user issues a browser skill command:

```mermaid
sequenceDiagram
    participant Agent as ClaudeCodeAgent
    participant CLI as BrowseCLI: browse/src/cli.ts
    participant State as StateFile: .gstack/browse.json
    participant Server as BrowseServer: browse/src/server.ts
    participant BM as BrowserManager: browse/src/browser-manager.ts
    participant Chromium as PlaywrightChromium
    
    Agent->>CLI: ExecuteCommand: $B click @e1
    CLI->>State: Read PID, port, token
    alt No Server running
        CLI->>CLI: LaunchServerDaemon
        Server->>State: Write daemon info
    end
    CLI->>Server: HTTP_POST /command
    Server->>BM: handleCommandInternal()
    BM->>BM: resolveRef("@e1")
    BM->>Chromium: locator.click()
    Chromium-->>BM: Success
    BM-->>Server: ReturnResult
    Server-->>CLI: HTTP_200 OK
    CLI-->>Agent: OutputSuccess
```

Sources: [ARCHITECTURE.md:31-54]()

---

## Multi-Host Support Model

gstack tailors the skill experience for different AI hosts via a host config abstraction:

- Hosts supported: Claude, Codex, Factory, Kiro, OpenCode, Slate, Cursor, OpenClaw, Hermes, gbrain [setup:23-24]()
- Each host config (`hosts/*.ts`) provides prompt preambles, allowed tools, and path/tool rewriting rules [CLAUDE.md:101-106]().
- Skill Markdown files are generated accordingly with host-specific transformations to accommodate model input length limits and reasoning styles [CLAUDE.md:19-22]().

Sources: [setup:23-24](), [CLAUDE.md:19-22]()

---

## Design Philosophy

1. **Specialized Cognitive Modes**
   By giving each slash command skill a distinct persona and purpose, gstack forces AI agents into specialized reasoning modes, avoiding shallow outputs [README.md:23-24]().

2. **Operational Self-Improvement**
   Each session logs errors, missteps, and fixes as operational learnings. These accumulate into project-specific memory files automatically surfaced by `/learn`, allowing gstack to self-improve over time [CONTRIBUTING.md:27-32]().

3. **Latency and Persistence**
   The persistent browser daemon ensures sub-second command liveness and state retention across commands, critical for efficient session continuity [ARCHITECTURE.md:36-54]().

4. **Template-Driven Multi-Host Flexibility**
   Instead of monolithic prompts, gstack uses a template and host config pipeline to generate skill files tailored to specific AI agent models [CLAUDE.md:19-22]().

5. **End-to-End Test Oriented**
   The system integrates static validation, E2E interaction tests, and LLM-based quality scoring for high confidence in correctness [CLAUDE.md:6-15]().

Sources: [README.md:23-24](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:36-54](), [CLAUDE.md:6-22]()

---

## Summary

gstack converts a general-purpose AI into a specialized, persistent, full-stack engineering assistant team by combining markdown skill specifications, a performant browser daemon, semantic memory integration, multi-host adaptability, and rigorous testing.

Sources: [README.md:23-33](), [ARCHITECTURE.md:31-54]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>



This page provides a high-level guide to installing, setting up, and beginning to use gstack. gstack equips AI coding assistants such as Claude Code with specialized cognitive roles and a high-performance browser tier. For detailed instructions, flags, and advanced configurations, see [Installation](#2.1). For initial usage patterns and command walkthroughs, see [Quick Start Guide](#2.2).

## Prerequisites

Before executing the installation script, ensure your environment fulfills the core system requirements defined in the codebase:

| Requirement | Version / Target | Code Entity / Role |
|-------------|------------------|-------------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | Latest | Primary AI host executing `SKILL.md` skill files [README.md:45]() |
| [Git](https://git-scm.com/) | Any | Repository management and cloning [README.md:45]() |
| [Bun](https://bun.sh/) | v1.0.0+ | Runtime executing `setup` and building the `browse` binary [README.md:45](), [setup:52-61]() |
| [Node.js](https://nodejs.org/) | Latest | Required compatibility shim on Windows systems [README.md:45]() |

Sources: [README.md:45](), [setup:52-61]()

---

## Installation Overview

The installation routine is managed by `setup`, a Bash bootstrap script that compiles the headless browser binary (`browse/dist/browse`), provisions Playwright dependencies, and registers skill templates into the agent host configuration [README.md:45](), [setup:1-42]().

```mermaid
%% Title: Installation and Setup Flow
graph TB
    subgraph "Execution Space"
        GitClone["git clone --single-branch --depth 1"]
        SetupScript["setup"]
    end

    subgraph "Compilation & Provisioning"
        BunBuild["bun build --compile browse/src/index.ts"]
        PlaywrightInstall["playwright install chromium"]
    end

    subgraph "Host Registration"
        ClaudeLink["_link_or_copy to ~/.claude/skills/gstack"]
        CodexLink["_link_or_copy to ~/.codex/skills/gstack"]
    end

    GitClone --> SetupScript
    SetupScript --> BunBuild
    SetupScript --> PlaywrightInstall
    BunBuild --> ClaudeLink
    PlaywrightInstall --> ClaudeLink
    SetupScript --> CodexLink
```

For comprehensive details regarding setup flags (`--host`, `--prefix`, `--team`), multi-host paths, dev-setup and dev-teardown routines, ownership gates, and settings hooks, see [Installation](#2.1).

Sources: [README.md:45](), [setup:1-120](), [CONTRIBUTING.md:7-15]()

---

## Quick Start & First-Run Usage

Once installed, gstack exposes its specialized engineering roles as slash commands within your AI agent session [README.md:23](). 

```mermaid
%% Title: Skill Discovery and Invocation
graph LR
    subgraph "Agent Host Runtime"
        ClaudeHost["Claude Code Agent"]
        ClaudeConfig["CLAUDE.md Skill Routing"]
    end

    subgraph "Skill Directory Structure"
        SkillDir["~/.claude/skills/gstack/"]
        ReviewSkill["review/SKILL.md"]
        BrowseSkill["browse/SKILL.md"]
        BrowseBin["browse/dist/browse"]
    end

    ClaudeHost --> ClaudeConfig
    ClaudeConfig --> SkillDir
    SkillDir --> ReviewSkill
    SkillDir --> BrowseSkill
    BrowseSkill --> BrowseBin
```

To verify your installation and perform your first workflow runs, execute the core verification sequence outlined in the quick start specifications:
1. Run `/office-hours` to initiate product reframing and design doc generation [README.md:37](), [docs/skills.md:7]()
2. Run `/plan-ceo-review` on feature concepts [README.md:38](), [docs/skills.md:9]()
3. Run `/review` on modified branches [README.md:39](), [docs/skills.md:13]()
4. Run `/qa` against your target application URL [README.md:40](), [docs/skills.md:18]()

For a complete walkthrough of `/browse`, feature discovery, `CLAUDE.md` skill routing, and the `gstack-config` runtime settings utility, see [Quick Start Guide](#2.2).

Sources: [README.md:34-41](), [docs/skills.md:5-41]()

---

## Development Mode

For contributors modifying gstack source code, development mode establishes direct symlinks from your working checkout to the agent's skill directory, enabling instant live reloading without manual re-installation [CONTRIBUTING.md:7-16]().

- Activate dev mode: `bin/dev-setup` [CONTRIBUTING.md:14]()
- Deactivate dev mode: `bin/dev-teardown` [CONTRIBUTING.md:22]()

Sources: [CONTRIBUTING.md:7-24]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bin/gstack-relink](bin/gstack-relink)
- [bin/gstack-settings-hook](bin/gstack-settings-hook)
- [bin/gstack-telemetry-log](bin/gstack-telemetry-log)
- [bin/gstack-uninstall](bin/gstack-uninstall)
- [docs/skills.md](docs/skills.md)
- [setup](setup)
- [test/gstack-settings-hook-schema-aware.test.ts](test/gstack-settings-hook-schema-aware.test.ts)
- [test/relink.test.ts](test/relink.test.ts)
- [test/setup-hook-canonical-paths.test.ts](test/setup-hook-canonical-paths.test.ts)
- [test/telemetry.test.ts](test/telemetry.test.ts)
- [test/uninstall.test.ts](test/uninstall.test.ts)

</details>



This page provides detailed installation instructions for gstack, covering prerequisites, installation modes, the setup script mechanism, multi-host installation, dev mode for contributors, and post-install configuration. gstack enables specialized cognitive modes (skills) for AI agents like Claude Code using a modular, multi-host design.

---

## Prerequisites

gstack requires the following software components on your system:

| Tool | Minimum Version | Purpose |
|---|---|---|
| **Claude Code** | Latest | Primary runtime discovering skills via `SKILL.md` files |
| **Bun** | 1.0+ | JavaScript runtime for building, running scripts, and the browse daemon |
| **Node.js** | Latest | Required only on Windows for launching Chromium because of Bun limitations |
| **Git** | Latest | For cloning, version management, and updates |
| **Playwright**| Latest | Browser automation engine powering the `/browse` skill |

The `/browse` skill compiles a native browser binary supporting macOS, Linux, and Windows. On Windows, Node.js is required due to Bun's current pipe-handling issue preventing direct Chromium launches [README.md:45]().

**CSO Prerequisites:** The `/cso` skill additionally needs a Bun release with specific build flags and a native toolchain (static-capable C compiler on Linux, Xcode command-line tools on macOS, or Visual Studio 2022 Build Tools on Windows). If these are absent, setup installs everything else, removes stale CSO helpers, and `/cso` reports `not assessed` [README.md:45]().

**Sources:** [README.md:45]()

---

## Installation Modes

gstack supports three primary installation modes to suit different workflows:

### 1. Global Installation (Standard)

Installs gstack as a global skill set for AI hosts in standard user configuration directories:

- Claude: `~/.claude/skills/gstack/`
- Codex: `~/.codex/skills/gstack/`
- Factory: `~/.factory/skills/gstack/`
- OpenCode: `~/.config/opencode/skills/gstack/`
- Cursor: `~/.cursor/skills/gstack/`
- Kiro: `~/.kiro/skills/gstack/`

This approach makes gstack skills available universally on the machine across projects [setup:63-75]().

**Installation Command:**

```bash
git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
cd ~/.claude/skills/gstack
./setup
```
[README.md:51-53]()

### 2. Team Mode

In Team Mode, gstack is installed globally on each developer's machine, but the project repository authoritatively enforces gstack usage to keep teammates synchronized without vendoring code files in the repo. Running setup with `--team` triggers this mode and commits the required configuration:

```bash
(cd ~/.claude/skills/gstack && ./setup --team) && ~/.claude/skills/gstack/bin/gstack-team-init required && git add .claude/ CLAUDE.md && git commit -m "require gstack for AI-assisted work"
```
[README.md:59-61]()

This mode ensures a single source of truth for gstack and automatically reconciles local vendored copies by removing redundancy and updating `.gitignore` [README.md:63-64]().

### 3. Development Mode (Contributors)

Contributors clone the full gstack repo and run `bin/dev-setup` to enter dev mode. This creates symlinks of the working tree inside `.claude/skills/` and `.agents/skills/` so that changes immediately affect Claude Code sessions without reinstalling or copying skill files [CONTRIBUTING.md:14-15]().

**Dev Mode Setup Command:**

```bash
bun install
bin/dev-setup
```
[CONTRIBUTING.md:13-15]()

Dev mode also copies `.env` from a main worktree if applicable to carry API keys seamlessly. To exit dev mode and restore the global install, run `bin/dev-teardown` [CONTRIBUTING.md:20-22]().

**Sources:** [setup:63-75](), [README.md:51-53](), [README.md:59-61](), [README.md:63-64](), [CONTRIBUTING.md:13-15](), [CONTRIBUTING.md:20-22]()

---

## The Setup Script (`./setup`)

The setup script is a comprehensive installer that builds the native browse binary, installs skill files, and registers configuration for Claude Code and other hosts [setup:1-2]().

### Key Features

- **Environment Verification:** Checks for `bun` and aborts with secure install instructions if missing [setup:52-61]().
- **Cross-Platform Symlink or Copy:** Uses `_link_or_copy` helper to create either symlinks (macOS/Linux) or copy files (Windows without Developer Mode) ensuring robust refresh on updates [setup:87-118]().
- **Skill Naming Preference:** Interactive prompt (or saved preference) to choose between short skill names (`/qa`, `/ship`) or prefixed namespaced skills (`/gstack-qa`, `/gstack-ship`) [setup:200-230]().
- **Multi-Host Deployment:** Installs or generates skills for different AI hosts depending on the `--host` flag ([claude, codex, kiro, factory, opencode, openclaw, hermes, gbrain]) [setup:20-25]().
- **Plan-Tune Hooks Installation:** Optionally installs Claude Code plan-tune hooks to capture tool usage and preference enforcement [setup:232-245]().
- **Ownership Gates:** Employs `_gstack_target_is_ours` and related functions to prevent overwriting or deleting foreign skill entries, ensuring only gstack-owned files are modified [setup:120-156](), [bin/gstack-relink:45-100]().

### Symlink-or-Copy Logic

The function `_link_or_copy(src, dst)`:

- On macOS/Linux: creates symbolic links for maximum flexibility.
- On Windows (detected by uname), copies files/directories to avoid stale symlink issues without Developer Mode.
- Logs a one-time note reminding Windows users to re-run `./setup` after pulling updates to refresh copies [setup:87-118]().

**Sources:** [setup:1-2](), [setup:20-25](), [setup:52-61](), [setup:87-118](), [setup:120-156](), [setup:200-230](), [setup:232-245](), [bin/gstack-relink:45-100]()

---

## Multi-Host Installation Paths and Behavior

The setup script allows installing gstack skills targeting different AI hosts with the `--host` flag:

| Host | Install Path / Behavior |
|---|---|
| `claude` | Installs skills at `~/.claude/skills/gstack` |
| `codex` | Installs skills at `~/.codex/skills/gstack` |
| `factory` | Installs skills at `~/.factory/skills/gstack` |
| `opencode`| Installs skills at `~/.config/opencode/skills/gstack` |
| `cursor` | Installs skills at `~/.cursor/skills/gstack` |
| `kiro` | Installs skills at `~/.kiro/skills/gstack` |
| `openclaw`| Prints instructions to generate methodology artifacts with `gen:skill-docs` instead of installing full skills. |
| `hermes` | Same as `openclaw`—methodology artifacts only. |
| `gbrain` | Generates brain-enhanced skill variants with search context loading/saving blocks. |

These installations can be combined with the `--local` flag for project-local installs overriding global defaults or with `--team` flag for enforcing usage in a team environment [setup:20-25]().

### Diagram: Multi-Host Setup Flow

```mermaid
flowchart TD
    SetupCall["./setup --host [host]"]
    HostCheck{"Check --host flag"}

    ClaudeHost["Install skills to ~/.claude/skills/gstack"]
    CodexHost["Install skills to ~/.codex/skills/gstack"]
    FactoryHost["Install skills to ~/.factory/skills/gstack"]
    OpenCodeHost["Install skills to ~/.config/opencode/skills/gstack"]
    CursorHost["Install skills to ~/.cursor/skills/gstack"]
    KiroHost["Install skills to ~/.kiro/skills/gstack"]
    OpenClawHermesHost["Generate methodology artifacts (no full install)"]
    GBrainHost["Generate brain-aware skill variants"]

    SetupCall --> HostCheck
    HostCheck -- "claude" --> ClaudeHost
    HostCheck -- "codex" --> CodexHost
    HostCheck -- "factory" --> FactoryHost
    HostCheck -- "opencode" --> OpenCodeHost
    HostCheck -- "cursor" --> CursorHost
    HostCheck -- "kiro" --> KiroHost
    HostCheck -- "openclaw, hermes" --> OpenClawHermesHost
    HostCheck -- "gbrain" --> GBrainHost
```

**Sources:** [setup:20-25](), [setup:63-75]()

---

## Development Mode: `bin/dev-setup` and `bin/dev-teardown`

gstack dev mode enables contributors to develop and test skills locally within the gstack repository without repeated installs or copies [CONTRIBUTING.md:14-15]().

### `bin/dev-setup`

- Creates `.claude/skills/gstack` as a symlink to the repo root, enabling Claude Code to use the development files directly [CONTRIBUTING.md:68-70]().
- Creates `.agents/skills/gstack` symlink for Codex, Gemini, Cursor, etc.
- Copies `.env` from the main worktree if this is a git worktree to carry environment secrets seamlessly.
- Runs setup non-interactively (with `--plan-tune-hooks=prompt` and closed stdin) to avoid global settings mutation.
- Detects if `gbrain` is installed; if so, renders brain-aware skill variants into `.claude/gstack-rendered/` and repoints local symlinks to these for enhanced AI memory usage [CONTRIBUTING.md:120-128]().

### `bin/dev-teardown`

- Removes `dev-setup` symlinks restoring the global install as default.
- Cleans up brain-aware render directory and associated symlinks.
- Prints a summary of removed symlinks and confirms exit from dev mode.

### Diagram: Dev Mode Symlink Workflow

```mermaid
flowchart LR
    DevSetup["bin/dev-setup"]
    GstackRepo["gstack/ (your working tree)"]
    ClaudeSkillsDir[".claude/skills/ (gitignored)"]
    GstackSymlink["gstack -> ../../ (symlink to repo root)"]
    SkillDir["review/ (real directory)"]
    SkillMDSymlink["SKILL.md -> gstack/review/SKILL.md"]
    GstackRendered[".claude/gstack-rendered/ (gitignored, brain-aware variants)"]

    DevSetup --> GstackRepo
    GstackRepo --> ClaudeSkillsDir
    ClaudeSkillsDir --> GstackSymlink
    ClaudeSkillsDir --> SkillDir
    SkillDir --> SkillMDSymlink
    DevSetup -- "if gbrain installed" --> GstackRendered
    GstackRendered -- "repoints symlinks" --> SkillMDSymlink
```

**Sources:** [CONTRIBUTING.md:14-15](), [CONTRIBUTING.md:20-22](), [CONTRIBUTING.md:68-70](), [CONTRIBUTING.md:120-128]()

---

## Post-Install Configuration

### Skill Naming Preference

The setup script prompts the user for skill naming style unless overridden by flags or saved config:

- Short names (default): skills like `/qa`, `/review`, `/ship`.
- Namespaced prefix: skills like `/gstack-qa`, `/gstack-review`, `/gstack-ship`.

This preference is saved via the `gstack-config` binary [setup:200-230](), [test/relink.test.ts:88-122]().

### Plan-Tune Hooks

The setup script optionally installs plan-tune hooks into Claude Code session settings to track tool usage and enforce invocation policies. This can be controlled with:

- Flags: `--plan-tune-hooks`, `--no-plan-tune-hooks`
- Environment variable: `GSTACK_PLAN_TUNE_HOOKS`
- Saved configuration in `.gstack/config.yaml`

In dev mode, hook installation is suppressed to avoid mutating global user settings [setup:232-245](). The `gstack-settings-hook` utility manages these hooks, ensuring atomic updates, backups, and ownership checks [bin/gstack-settings-hook:1-68]().

### Uninstalling and Relinking

- **`gstack-uninstall`**: Removes gstack skills, state, and stops running browse daemons. It can be run interactively or with `--force` and `--keep-state` flags [bin/gstack-uninstall:1-16](). It also removes gstack-owned hooks from Claude Code settings [bin/gstack-uninstall:135-157]().
- **`gstack-relink`**: Re-creates skill symlinks based on the `skill_prefix` configuration. This is useful after changing the prefix setting or if symlinks become stale [bin/gstack-relink:1-10](). It uses the same ownership gates as `setup` to avoid touching foreign files [bin/gstack-relink:45-100]().

**Sources:** [setup:200-230](), [setup:232-245](), [bin/gstack-settings-hook:1-68](), [bin/gstack-uninstall:1-16](), [bin/gstack-uninstall:135-157](), [bin/gstack-relink:1-10](), [bin/gstack-relink:45-100](), [test/relink.test.ts:88-122]()

---

## Verification

After installation, verify functionality:

1. **Browser Binary**

Check the `browse` binary built under `browse/dist/browse`:

```bash
./browse/dist/browse --help
```

It should show usage info without error [setup:20]().

2. **Skill Discovery**

In Claude Code, type `/` to open autocomplete; skills like `/browse`, `/review`, `/ship` should appear.

3. **Configuration**

Check saved skill naming preference with:

```bash
./bin/gstack-config get skill_prefix
```

True means prefixed names; false means short names.

**Sources:** [setup:20]()

---

## Summary Diagram: Installation Data Flow

```mermaid
flowchart TD
    subgraph UserAction["User Actions"]
      CloneRepo["git clone garrytan/gstack"]
      RunSetup["./setup [--host <H>] [--prefix] [--team]"]
      RunDevSetup["bin/dev-setup"]
      RunDevTeardown["bin/dev-teardown"]
      RunUninstall["bin/gstack-uninstall"]
      RunRelink["bin/gstack-relink"]
    end

    subgraph GstackCore["gstack Core (./setup, bin/*)"]
      A[("Check bun runtime")]
      B[("Build browse binary")]
      C[("Parse flags")]
      D[("Manage skill_prefix config")]
      E[("Ownership Gates (_gstack_target_is_ours)")]
      F[("Symlink/Copy Logic (_link_or_copy)")]
      G[("Install/Update Claude Code hooks (gstack-settings-hook)")]
      H[("Generate skill files (gen:skill-docs)")]
      I[("Handle gbrain-aware rendering")]
      J[("Remove files/symlinks")]
    end

    subgraph SystemState["System State"]
      K["~/.claude/skills/gstack (global install)"]
      L["~/.codex/skills/gstack"]
      M["~/.gstack/config.yaml"]
      N["~/.claude/settings.json (Claude Code hooks)"]
      O["browse/dist/browse (compiled binary)"]
      P[".claude/skills/gstack (dev symlink)"]
      Q[".claude/gstack-rendered/ (gbrain variants)"]
      R["~/.gstack/ (state, analytics)"]
    end

    CloneRepo --> GstackCore
    RunSetup --> GstackCore
    RunDevSetup --> GstackCore
    RunDevTeardown --> GstackCore
    RunUninstall --> GstackCore
    RunRelink --> GstackCore

    GstackCore --> K
    GstackCore --> L
    GstackCore --> M
    GstackCore --> N
    GstackCore --> O
    GstackCore --> P
    GstackCore --> Q
    GstackCore --> R

    A --> B
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I

    E -- "prevents overwrites" --> F
    F -- "creates links/copies" --> K
    F -- "creates links/copies" --> L
    F -- "creates links/copies" --> P
    H -- "generates SKILL.md" --> K
    H -- "generates SKILL.md" --> L
    H -- "generates SKILL.md" --> P
    I -- "renders variants" --> Q
    Q -- "repoints symlinks" --> P

    G -- "modifies" --> N
    D -- "reads/writes" --> M
    J -- "removes" --> K
    J -- "removes" --> L
    J -- "removes" --> P
    J -- "removes" --> Q
    J -- "removes" --> R
```

---

# References

- Setup script (`./setup`): [setup:1-3262]()
- Dev mode setup/teardown: [CONTRIBUTING.md:14-22](), [CONTRIBUTING.md:68-70](), [CONTRIBUTING.md:120-128]()
- Configuration management: [bin/gstack-config]()
- Team mode and upgrade behavior: [README.md:59-64]()
- README usage and getting started: [README.md:45-65]()
- Relink script: [bin/gstack-relink:1-380]()
- Uninstall script: [bin/gstack-uninstall:1-421]()
- Settings hook script: [bin/gstack-settings-hook:1-932]()

**Sources:** [setup:1-3262](), [CONTRIBUTING.md:14-22](), [CONTRIBUTING.md:68-70](), [CONTRIBUTING.md:120-128](), [bin/gstack-config](), [README.md:45-65](), [README.md:59-64](), [bin/gstack-relink:1-380](), [bin/gstack-uninstall:1-421](), [bin/gstack-settings-hook:1-932]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bin/gstack-config](bin/gstack-config)
- [browse/SKILL.md](browse/SKILL.md)
- [browse/test/gstack-config.test.ts](browse/test/gstack-config.test.ts)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)
- [test/user-slug-fallback.test.ts](test/user-slug-fallback.test.ts)

</details>



This guide walks through practical usage examples of gstack's core skills to get you productive quickly. It assumes you have already completed installation as described in **2.1 Installation**. For detailed technical documentation of the browse infrastructure, see **4. Browse Infrastructure**. For comprehensive skill documentation, see **3. Skills**.

---

## Verification: Check Installation Status

Before using any skill, verify that gstack is properly installed. Claude Code discovers skills via symlinks or direct file access in the `.claude/skills` directory. The preamble of every skill checks for updates and configuration before execution.

```bash
# Check project-level installation
test -d .claude/skills/gstack && echo "Project install found"

# Check user-level installation  
test -d ~/.claude/skills/gstack && echo "User install found"

# Verify skill registration
ls -la ~/.claude/skills/gstack/browse/SKILL.md
```

The preamble logic in every `SKILL.md` performs several environment checks, including update availability via `gstack-update-check` and "proactive" mode settings. It initializes session tracking in `~/.gstack/sessions/` using the `$PPID` (Parent Process ID) to manage lifecycle, removing stale sessions older than 120 minutes. It also inspects configuration values such as `skill_prefix` for naming conventions and detects if skill routing via CLAUDE.md is enabled.

Sources: [SKILL.md:27-54](), [browse/SKILL.md:30-54]()

---

## First-Run Experience and Project Detection

gstack includes a project-aware first-run scaffold. On the first ever skill run (detected by absence of `~/.gstack/.activated`), gstack executes the `bin/gstack-first-task-detect` CLI to detect the repository type and generate an initial prompt nudge.

### Project Classification

The detection classifies the repository into buckets such as:

- **Greenfield**: Empty or new repository; prompts suggest starting with `/spec` or `/office-hours`.
- **Language Detected**: Node.js, Python, Rust, Go, Ruby, iOS, etc., with tailored initial usage recommendations.
- **Branch Ahead**: Feature branch with unshipped work, guiding usage towards `/review` or `/qa` skills.
- **Dirty/Clean Main Branch**: Indicates repository state to calibrate workflow suggestions.

This classification guides new users towards effective first usages, helping avoid blank-slate confusion and steering them into structured workflows.

Sources: [SKILL.md:55-75]() (truncated here but implied), related setup and changelog context.

---

## First Browse Command: Automatic Setup

When you invoke the `/browse` skill for the first time, gstack performs a readiness check for the compiled browse binary at `browse/dist/browse`. If the binary is missing, it prompts the user to run the `./setup` script. This setup process:

- Installs dependencies (`bun install`).
- Builds the browse binary (`bun run build`).
- Registers skills by creating symlinks in `~/.claude/skills/`.
- Optionally configures skill name prefixing.

The compiled binary is a Bun-compiled executable that interfaces with a persistent Chromium browser instance through a Bun HTTP server and Playwright, enabling fast interactive browser automation.

### Setup Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code Agent"
    participant Skill as "browse/SKILL.md Preamble"
    participant Setup as "./setup script"
    participant Binary as "browse/dist/browse binary"

    User->>Claude: "Open login page in browser"
    Claude->>Skill: Resolve skill invocation, run preamble

    alt browse binary missing or first use
        Skill->>User: "Please run ./setup to compile browse binary."
        User->>Setup: Executes ./setup
        Setup->>Setup: bun install + bun run build
        Setup->>Binary: Build browse binary executable
        Setup->>Claude: Symlink gstack skills under ~/.claude/skills/
    end

    Claude->>Binary: Run commands (e.g. goto, snapshot)
    Binary->>User: Return responses, snapshots, results
```

Sources: [SKILL.md:31-34](), [browse/SKILL.md:31-34]()

---

## Basic Browse Workflow

The `/browse` skill exposes a headless Chromium interface via the compile-time browse binary. It manages a persistent daemon process to allow low-latency interactions via HTTP commands.

### Example: Test a Login Flow with `/browse`

```bash
# Alias the browse binary for convenience (adjust path as needed)
B=~/.claude/skills/gstack/browse/dist/browse

# Step 1: Navigate to a URL
$B goto https://staging.myapp.com/login

# Step 2: Take a snapshot for accessibility references
$B snapshot -i
```

**Expected snapshot output:**

```
@e1 button "Sign in with Google"
@e2 textbox "Email"
@e3 textbox "Password"
@e4 button "Sign In"
```

```bash
# Step 3: Fill fields with ref tokens
$B fill @e2 "user@example.com"
$B fill @e3 "securepassword"

# Step 4: Click Sign In and verify
$B click @e4
$B snapshot -D  # diff mode to detect changes

# Step 5: Take screenshot for visual QA
$B screenshot /tmp/login-after.png
```

- The snapshot command gathers the Playwright accessibility snapshot, mapping ARIA roles and element properties to short `@ref` tokens stored in session memory.
- Commands like `fill` and `click` use these `@ref` tokens to interact with elements reliably without brittle CSS selectors.
- The diff flag on snapshot outputs the page changes after interactions, supporting verification and validation.

Sources: [browse/SKILL.md:20-35]()

---

## Browse Infrastructure Command Dispatch

The browse CLI (`browse/dist/browse`) sends commands as HTTP POST requests to a persistent Bun HTTP server spawned and managed internally. This server routes commands through handler functions that control the Playwright-managed Chromium browser context.

### Architecture Diagram: CLI to Server to Handlers and BrowserManager

```mermaid
graph TB
    subgraph "Natural Language Space (CLI)"
        UserCmd["User: /browse click @e1"]
        CLI["browse CLI binary\n(browse/dist/browse)"]
    end

    subgraph "Code Entity Space (Server Side)"
        Server["Bun HTTP Server\n(browse/src/server.ts)"]
        CmdRouter["handleCommandInternal()\n(browse/src/commands.ts)"]

        subgraph "Command Handlers"
            ReadCmd["handleReadCommand()"]
            WriteCmd["handleWriteCommand()"]
            MetaCmd["handleMetaCommand()"]
        end

        BrowserMgr["BrowserManager Class\n(browse/src/browser-manager.ts)"]
        Playwright["Playwright + Chromium"]
    end

    UserCmd --> CLI
    CLI -->|"HTTP POST /command"| Server
    Server --> CmdRouter
    CmdRouter --> ReadCmd
    CmdRouter --> WriteCmd
    CmdRouter --> MetaCmd
    ReadCmd & WriteCmd & MetaCmd --> BrowserMgr
    BrowserMgr --> Playwright
```

Key components:

- **browse CLI**: Executed by users; parses commands and sends HTTP requests.
- **Bun HTTP Server**: Persistent server receiving commands; entrypoint is `buildFetchHandler()` which calls `handleCommandInternal()`.
- **Command Handlers**: Separated into Read, Write, and Meta categories to organize different command semantics.
- **BrowserManager**: Manages browser lifecycle, page tabs, session state, and handles Playwright calls.
- **Playwright**: Underlying browser automation Library controlling Chromium.

Sources: [browse/SKILL.md:25-35](), see `bin/gstack-config` for config interactions, and inferred architecture from skill and CLI docs.

---

## Reference-Based Interaction System

gstack's browse skill uses a stable referencing system for page elements. These element references (`@eN`, `@cN`) map natural language labels directly to Playwright locators, enabling robust stable automation commands.

### Snapshot and Ref Mapping Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        InputRef["@e3"] 
        UserAction["User command: click @e3"]
    end

    subgraph "Code Entity Space"
        Snapshot["handleSnapshot() (browse/src/snapshot.ts)"]
        AriaTree["page.accessibility.snapshot()"]
        RefMap["TabSession.refEntries Map<string, RefEntry>"]
        RefResolver["resolveRef(string): Locator"]
        Locator["Playwright Locator"]
        PlaywrightAction["locator.click() / .fill() / etc."]
    end

    AriaTree --> Snapshot
    Snapshot --> RefMap
    InputRef --> RefResolver
    RefResolver --> RefMap
    RefMap --> Locator
    Locator --> PlaywrightAction
```

Explanation:

- On snapshot, Playwright accessibility trees are parsed; elements assigned short references (`@e1`, `@e2`, etc.) in a `refEntries` map stored per tab session.
- Subsequent commands with natural language refs are resolved to Playwright Locators using `resolveRef()`.
- This approach avoids brittle CSS selectors, making test commands stable to DOM structure changes.
- Interaction commands (click, fill, press) invoke Playwright API on the resolved element locator.

Sources: [browse/SKILL.md:22-27](), architecture inferred from server, snapshot, and browser-manager modules.

---

## Common Browse Usage Patterns

### Pattern 1: Visual Audit with Annotated Screenshots

Invoke snapshot with annotation and direct image output for visual QA:

```bash
$B snapshot --annotate --output /tmp/audit.png
```

This generates a PNG image with overlays corresponding to accessibility nodes, useful for debugging UI states and accessibility testing.

### Pattern 2: Multi-Step Command Chaining

Commands can be batched in JSON array and piped to the binary's `chain` mode. This accelerates execution and reduces startup overhead.

```bash
echo '[["goto", "https://example.com"], ["fill", "@e1", "gstack"], ["press", "Enter"]]' | $B chain
```

### Pattern 3: Authentication via Browser Cookies Import

For accessing authenticated pages, use `/setup-browser-cookies` skill to import cookies from your interactive Chromium browser into the headless session:

```bash
/setup-browser-cookies
```

This launches an interactive picker to select cookie domains to import, enabling authenticated flows in `/browse` tests.

Sources: [browse/SKILL.md:20-35](), [setup-browser-cookies/SKILL.md:5-74]()

---

## Other Core Skills: Quick Start

### /office-hours: YC Partner Mode

Use `/office-hours` skill to interrogate product ideas with six forcing questions. It reframes problems, identifies assumptions, and generates alternative approaches. Post-completion, it supports handoff to `/plan-eng-review` to lock architectures.

Sources: [SKILL.md:20-40]() (context from index and changelog)

### /review: Staff Engineer Mode

Invoked to find and fix production-level bugs and architectural gaps. Automates remediation for straightforward issues and surfaces test and completeness shortfalls.

Sources: [SKILL.md:40-55]()

### /qa: QA Lead Mode

Executes comprehensive testing, files bugs with reproducible evidence, applies atomic fixes, and validates regressions. Generates effective regression test suites for long-term quality.

Sources: [SKILL.md]()

---

## Operational Awareness and Learning

gstack continuously logs operational learnings per project for cumulative system improvement.

- Logs go to `~/.gstack/projects/{slug}/learnings.jsonl`.
- Used proactively in subsequent sessions to calibrate workflows.
- Log CLI errors, common pitfalls, and project quirks as durable learnings.
- Telemetry data stored locally in `~/.gstack/analytics/skill-usage.jsonl`.
- Sessions older than 120 minutes are purged to prevent stale state issues.

| Feature           | Description                                          | Source                      |
|-------------------|----------------------------------------------------|-----------------------------|
| Session management | Tracks in ~/.gstack/sessions with cleanup          | [SKILL.md:33-35]()          |
| Telemetry         | Local anonymous logging, optional community mode   | [bin/gstack-config:40-110]()|
| Learnings log     | Operational lessons saved and queried by /learn    | [SKILL.md:114-122]()        |

Sources: [SKILL.md:31-105](), [browse/SKILL.md:20-54](), [bin/gstack-config:1-130]()

---

## Runtime Configuration Using gstack-config CLI

The `gstack-config` CLI located in `bin/gstack-config` manages runtime preferences and behavior settings stored in `~/.gstack/config.yaml`.

### Usage

```bash
# Retrieve a config value (read fallback defaults)
gstack-config get <key>

# Check if a key is literally set (returns 0 if present)
gstack-config has <key>

# Set or update a config key to a value
gstack-config set <key> <value>

# List all config keys and values (including defaults)
gstack-config list

# Show just the defaults table
gstack-config defaults 
```

### Important Config Keys

| Key                  | Description                                             | Default     |
|----------------------|---------------------------------------------------------|-------------|
| `proactive`          | Automatically invoke skills matching user requests      | true        |
| `routing_declined`   | Skip injecting CLAUDE.md routing prompt                  | false       |
| `telemetry`          | Logging mode: off | anonymous | community                | off         |
| `auto_upgrade`       | Silently upgrade gstack on session start                 | false       |
| `skill_prefix`       | Use `/gstack-*` skill names instead of short names        | false       |
| `checkpoint_mode`    | Commit behavior: explicit | continuous                    | explicit    |
| `checkpoint_push`    | Push WIP commits to remote as you go                      | false       |

The CLI safely updates the YAML config file, preserving an annotated header with documentation. It creates directories if missing and validates inputs strictly.

### Example: Disable proactive skill invocation

```bash
gstack-config set proactive false
```

### Example: List all current config

```bash
gstack-config list
```

Sources: [bin/gstack-config:1-130](), [browse/test/gstack-config.test.ts:20-170]()

---

# Diagrams Recap

### 1) Skill Invocation and First-Run Setup Flow

Illustrates the sequence from user command through Claude skill preamble to browse binary readiness check and automatic setup invocation for first-run compilation.

### 2) CLI → Server Command Dispatch & Handler Routing

Shows the architecture of the browse CLI sending commands to the Bun HTTP server, routing to command handlers (read/write/meta), which call BrowserManager to control Playwright.

### 3) Natural Language Reference Mapping to Code Entities

Depicts how user commands with `@ref` tokens are mapped from natural language representation through element snapshots into stable Playwright locators for reliable UI automation.

---

These diagrams and explanations bridge the natural language interface space of commands like `/browse click @e1` to concrete implementation entities such as `BrowserManager`, `handleCommandInternal()`, and the Playwright browser session.

Sources: [SKILL.md](), [browse/SKILL.md](), [bin/gstack-config]()

---

This completes the Quick Start Guide for gstack. Proceed to deeper specialized skill or infrastructure pages for advanced workflows and customization. Keep your setup updated, explore proactive suggestions, and leverage this AI-powered engineering assistant framework for efficient coding and QA automation.

Happy shipping!

---

# Page: Skills

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [SKILL.md.tmpl](SKILL.md.tmpl)
- [browse/SKILL.md](browse/SKILL.md)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)

</details>



This section provides an overview of the gstack skill system, which transforms generic AI agents into specialized engineering experts via explicit cognitive modes [README.md:23-25](). Skills are defined using markdown templates and instantiated through standardized execution wrappers, establishing strict mental frameworks, priorities, and operational constraints [scripts/gen-skill-docs.ts:5-10]().

For technical details on individual skills, refer to the child pages:
- [/browse Skill](#3.1)
- [/review Skill](#3.2)
- [/ship Skill](#3.3)
- [/plan-ceo-review Skill](#3.4)
- [/plan-eng-review Skill](#3.5)
- [/retro Skill](#3.6)
- [Additional Skills](#3.7)

---

## Overview of the Skill System

gstack organizes agent workflows into modular cognitive modes ranging from founder-level product strategy to staff-engineer code reviews and automated QA [README.md:23-25](). Each skill operates within a defined scope and relies on standardized initialization protocols [SKILL.md:27-34]().

The skill generation pipeline processes template files (`SKILL.md.tmpl`) via `scripts/gen-skill-docs.ts` to produce executable skill instructions (`SKILL.md`) for various AI host environments [scripts/gen-skill-docs.ts:5-10]().

### Natural Language to Code Entity Mapping: Skill Generation

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserPrompt["User request / command alias"]
        SkillIntent["Desired cognitive mode"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TmplFile["SKILL.md.tmpl"]
        GenScript["scripts/gen-skill-docs.ts"]
        SkillStart["bin/gstack-skill-start"]
        OutputMarkdown["SKILL.md"]
    end

    UserPrompt --> SkillIntent
    SkillIntent -->|compiles via| GenScript
    TmplFile -->|parsed by| GenScript
    GenScript -->|emits| OutputMarkdown
    OutputMarkdown -->|initialized by| SkillStart
```
Sources: [scripts/gen-skill-docs.ts:5-10](), [SKILL.md.tmpl:1-19](), [SKILL.md:27-34]()

---

## Skill Routing and CLAUDE.md Injection

When a user invokes `gstack` without a specific target, the central router skill (`SKILL.md`) inspects the request and directs it to the appropriate specialized skill [SKILL.md:20-25](). Routing rules are injected into agent configuration files, mapping natural language patterns (e.g., "report a bug", "review code", "deploy") to corresponding skill invocations [SKILL.md.tmpl:23-75]().

The initialization protocol runs `bin/gstack-skill-start` at the beginning of every session to establish telemetry tracking, validate protocol versions, and unpack conditional instruction blocks [SKILL.md:27-54]().

### Natural Language to Code Entity Mapping: Routing and Execution Flow

```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserRequest["User natural language input"]
        RouterMatch["Route matching rules"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        GstackRouter["SKILL.md (Router)"]
        SkillStart["bin/gstack-skill-start"]
        TargetSkill["browse/SKILL.md or review/SKILL.md"]
        TelemetryLog["bin/gstack-telemetry-log"]
    end

    UserRequest --> GstackRouter
    GstackRouter --> RouterMatch
    RouterMatch -->|invokes via tool| TargetSkill
    TargetSkill -->|runs preamble| SkillStart
    TargetSkill -->|logs outcome| TelemetryLog
```
Sources: [SKILL.md:20-34](), [SKILL.md.tmpl:23-42](), [browse/SKILL.md:27-34]()

---

## Proactive Invocation and Configuration

By default, gstack operates in a proactive mode where the agent automatically suggests or invokes specialized skills when a query matches known patterns [SKILL.md.tmpl:44-51](). This behavior is managed persistently via the configuration utility `bin/gstack-config` (`proactive: true` or `false`) [SKILL.md.tmpl:99-100](). When proactive mode is disabled, the agent falls back to direct responses unless a skill is explicitly invoked [SKILL.md.tmpl:44-46]().

Sources: [SKILL.md.tmpl:44-51](), [SKILL.md.tmpl:99-100]()

---

## The AskUserQuestion Interaction Pattern

To handle ambiguities or critical checkpoints, skills leverage the `AskUserQuestion` interaction pattern [SKILL.md:9-13](). This tool prompts the human operator inline to gather decisions, confirm scopes, or select options during execution [browse/SKILL.md:10-13](). In headless or non-interactive environments, the framework gracefully falls back to structured prose outputs or blocks execution safely based on session parameters [SKILL.md:55-62]().

Sources: [SKILL.md:9-13](), [SKILL.md:55-62](), [browse/SKILL.md:10-13]()

---

## Child Pages

For comprehensive technical documentation on specific skills, refer to the following child pages:

*   **[/browse Skill](#3.1)**: Guide to headless browser automation, visual QA, and element interaction using the `@ref` system.
*   **[/review Skill](#3.2)**: Paranoid staff engineer mode for structural audits and critical bug detection.
*   **[/ship Skill](#3.3)**: Release engineer pipeline for sync, testing, version bumping, and PR finalization.
*   **[/plan-ceo-review Skill](#3.4)**: Founder mode for product vision and 10-star thinking.
*   **[/plan-eng-review Skill](#3.5)**: Engineering manager mode for architecture, data flow, and design doc reviews.
*   **[/retro Skill](#3.6)**: Retrospective analysis of git history, shipping velocity, and metrics extraction.
*   **[Additional Skills](#3.7)**: Documentation for remaining specialized skills including QA, design, security, and safety guards.

Sources: [README.md:23-25](), [scripts/gen-skill-docs.ts:5-24](), [SKILL.md:1-114](), [SKILL.md.tmpl:1-100]()

---

# Page: /browse Skill

# /browse Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [browse/SKILL.md](browse/SKILL.md)
- [browse/SKILL.md.tmpl](browse/SKILL.md.tmpl)
- [browse/src/commands.ts](browse/src/commands.ts)
- [browse/src/cookie-picker-routes.ts](browse/src/cookie-picker-routes.ts)
- [browse/src/cookie-picker-ui.ts](browse/src/cookie-picker-ui.ts)
- [browse/test/cookie-picker-routes.test.ts](browse/test/cookie-picker-routes.test.ts)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)
- [test/skill-e2e-bws.test.ts](test/skill-e2e-bws.test.ts)

</details>



The `/browse` skill provides comprehensive QA testing, web automation, and browser verification capabilities for gstack and AI hosts like Claude Code. This wiki page delivers an in-depth technical guide to using `/browse` effectively, including details on the Aside browser tier, the core `$B` fallback binary, command categories, snapshot and ref systems, headed mode, proxy support, cookie import, and user handoff mechanisms.

---

## Purpose and Scope

The `/browse` skill equips AI agents with browser interaction capabilities. As of gstack v2.0.0, the browser interaction model is split into two primary tiers:
- **Aside Browser Tier:** The default primary driver. It drives the user's real browser (`Aside`) with their real cookies and logged-in sessions, eliminating setup friction and authentication dances.
- **`$B` Fallback Binary:** The bundled headless Chromium daemon (managed via Playwright and Bun) used as a robust fallback when Aside is unavailable (such as on Linux, Windows, or when the app is closed).

Designed primarily for:
- **QA Testing:** Navigate complex user flows, verify UI states, test forms, uploads, and dialog handling.
- **Deployment Verification:** Programmatically confirm staging or production deployments and detect regressions.
- **Visual Evidence:** Generate annotated screenshots and PDFs to support bug reports or product reviews.
- **Cookie Management:** Import session cookies from browsers (Chrome, Arc, Brave, Edge) into the fallback session to test authenticated pages.
- **User Handoff:** Facilitate headed browser mode for interactive debugging and live user sessions.

**Sources:**

- [browse/SKILL.md:21-27]()
- [browse/SKILL.md.tmpl:25-36]()
- [setup-browser-cookies/SKILL.md:5-9]()

---

## System Architecture

When running through the fallback binary (`$B`), `/browse` relies on a persistent client-server architecture. The `$B` CLI acts as a thin front-end routing commands to a long-lived `server.ts` daemon managing Chromium through Playwright.

### Core Data Flow and Components

```mermaid
graph TD
    subgraph "AI Host Context"
        Agent["AI Agent / Host"]
        Agent -->|executes bash commands| CLI["cli.ts ($B CLI)"]
    end

    subgraph "Browse Daemon (Bun HTTP Server)"
        CLI -->|HTTP POST / Commands (Bearer Token)| Server["server.ts (Bun.serve)"]
        Server -->|Dispatch to command handlers| BrowserMgr["BrowserManager (browser-manager.ts)"]
        BrowserMgr -->|Controls| Chromium["Playwright + Chromium"]

        subgraph "Internal Server State"
            BrowserMgr -->|Manages tabs & ref maps| TabSessions["TabSession (tab-session.ts)"]
            TabSessions -->|Stores| RefMap["RefEntry Map (@eN/@cN)"]
            Server -->|Console/Network/Dialog buffers| Buffers["buffers.ts (CircularBuffer)"]
            Server -->|Persistent server state file| StateFile["browse.json"]
        end
    end

    Chromium -->|Loads & interacts with| Website["Target Website"]

    CLI -->|Reads config & state| StateFile
    BrowserMgr -->|Keep cookies, localStorage| CookieStore["Cookie persistence & Origin Tracking"]
```

- **`browse/src/cli.ts`** ensures the server daemon is running, reads `browse.json` for daemon connection info (port, token), and dispatches commands as HTTP POST requests secured by bearer tokens.
- **`browse/src/server.ts`** listens on a local random port (or configured via env `BROWSE_PORT`), authenticates requests, and forwards commands to handlers for read, write, or meta actions.
- **`BrowserManager` (`browse/src/browser-manager.ts`)**: Manages Chromium lifecycle, Playwright context, tabs, sessions, and proxy configurations.
- **`TabSession` (`browse/src/tab-session.ts`)** encapsulates per-tab state, including ref maps for stable element references.
- **Buffers** collect console logs, network activity, and dialog alerts persistently.

**Sources:**

- [browse/src/server.ts:1-14]()
- [browse/src/cli.ts:1-10]()
- [browse/src/browser-manager.ts:149-165]()
- [browse/src/tab-session.ts:23-35]()

---

### Ref-Based Element Selection — The Snapshot System

To provide robust element interaction without brittle CSS/XPath selectors, the browse daemon implements a _snapshot_ system that extracts the accessibility tree and annotates elements with stable references (`@e1`, `@e2`, etc.).

**Snapshot Data Flow:**

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant CLI as cli.ts ($B CLI)
    participant Srv as server.ts (Daemon)
    participant BM as BrowserManager
    participant SN as snapshot.ts

    Agent->>CLI: `browse snapshot -i`
    CLI->>Srv: HTTP POST snapshot command
    Srv->>SN: handleSnapshot(args, session)
    SN->>BM: getActivePage()
    BM-->>SN: Playwright Page Object
    SN->>SN: Extract ariaSnapshot (accessibility tree)
    SN->>SN: Assign refs @e1, @e2, ...
    SN->>BM: Update TabSession.refMap (Map<string, Locator>)
    SN-->>Srv: Return compact annotated accessible text with refs
    Srv-->>CLI-->>Agent: Output annotated snapshot text

    Agent->>CLI: `browse click @e1`
    CLI->>Srv: HTTP POST click command with ref
    Srv->>BM: resolveRef("@e1") → Locator via TabSession
    BM->>BM: Locator.click()
    BM-->>Srv: response
```

- The accessibility tree is fetched using Playwright's `ariaSnapshot()` API from a locator scoped to the target selector or full page.
- Snapshot parsing builds a map between human-readable `@eN` references and Playwright locators using role+name+nth notation.
- The daemon stores this ref map per tab session, enabling subsequent commands to reference elements by `@ref`.

**Sources:**

- [browse/src/snapshot.ts:2-40]()
- [browse/src/browser-manager.ts:157-165]()
- [browse/src/server.ts:31-35]()
- [browse/src/tab-session.ts:140-160]()

---

## Command Categories

The `/browse` skill organizes commands into three main categories defined in the command registry [browse/src/commands.ts:1-51]().

| Category | Description | Core Source File |
|:---------|:------------|:-----------------|
| **Read** | Non-mutating commands for inspecting page state (text, html, links, forms, cookies, console logs, accessibility) | [browse/src/commands.ts:13-20]() |
| **Write** | Mutating commands causing side effects (navigation, click, fill, scroll, reload) | [browse/src/commands.ts:22-30]() |
| **Meta** | Tab management, snapshots, screenshots, PDFs, command chaining, diff, handoff, watch mode | [browse/src/commands.ts:32-49]() |

---

### Read Commands (Inspection and Extraction)

Read commands extract page content or metadata without altering page state [browse/src/commands.ts:13-20]():
- `text`: Clean page text extraction.
- `html [selector]`: InnerHTML of a selector or full page HTML.
- `links`: All links as `text → href`.
- `forms`: Form fields extracted as JSON.
- `accessibility`: Full ARIA tree extraction.
- `js`, `eval`: Run inline or file-based JavaScript in the page context.
- `console`, `network`, `cookies`, `storage`, `perf`: Runtime diagnostics.

**Sources:**

- [browse/src/commands.ts:13-20]()

---

### Write Commands (Navigation and Interactions)

Write commands perform actions that mutate page state or browser navigation [browse/src/commands.ts:22-30]():
- Navigation: `goto <url>`, `back`, `forward`, `reload`, `load-html`.
- User Interactions: `click`, `fill`, `select`, `hover`, `type`, `press`, `scroll`, `wait`.
- Configuration: `viewport`, `cookie`, `cookie-import`, `header`, `useragent`.
- Management: `upload`, `dialog-accept`, `dialog-dismiss`, `style`, `cleanup`.

**Sources:**

- [browse/src/commands.ts:22-30]()

---

### Meta Commands (Snapshots, Screenshots, Tabs, Server Control)

Meta commands provide high-level control over tabs, debugging, server state, and extension integration [browse/src/commands.ts:32-49]():
- Tab management: `tabs`, `tab`, `newtab`, `closetab`.
- Daemon control: `status`, `stop`, `restart`.
- Visual outputs: `screenshot`, `pdf`, `responsive`, `diff`, `snapshot`.
- Advanced integration: `handoff`, `resume`, `watch`, `cdp`, `memory`.

**Sources:**

- [browse/src/commands.ts:32-49]()

---

## Cookie Import and Authentication

When operating via the fallback daemon, authenticated sessions can be bootstrapped using the `/setup-browser-cookies` skill and its underlying cookie-picker routes [browse/src/cookie-picker-routes.ts:1-18]().

- **Cookie Picker UI**: A self-contained dark-theme UI (`browse/src/cookie-picker-ui.ts`) provides a two-panel interface to inspect source browser profiles and select domains to import.
- **Security Isolation**: The picker utilizes a dedicated session cookie (`gstack_picker`) separate from the scoped token system to prevent token escalation vulnerabilities [browse/src/cookie-picker-routes.ts:15-18]().

**Sources:**

- [setup-browser-cookies/SKILL.md:1-24]()
- [browse/src/cookie-picker-routes.ts:1-35]()
- [browse/src/cookie-picker-ui.ts:1-15]()

---

## Summary Table of Key Files and Their Roles

| File | Role/Responsibility |
|:-----|:--------------------|
| `browse/src/cli.ts` | CLI wrapper, server lifecycle, process management |
| `browse/src/server.ts` | Browse daemon HTTP server, request dispatch, auth, buffers |
| `browse/src/browser-manager.ts` | Playwright lifecycle, Chromium launch, tabs, proxy, cookies |
| `browse/src/commands.ts` | Central command registry for READ, WRITE, and META categories |
| `browse/src/snapshot.ts` | Accessibility tree parser, snapshot/ref system |
| `browse/src/cookie-picker-routes.ts` | Cookie import HTTP glue and picker authentication handlers |
| `browse/SKILL.md` | Skill markdown definition and agent execution protocol |

**Sources:**

- [browse/SKILL.md:1-27]()
- [browse/src/cli.ts:1-10]()
- [browse/src/server.ts:1-14]()
- [browse/src/browser-manager.ts:149-165]()
- [browse/src/commands.ts:1-52]()
- [browse/src/cookie-picker-routes.ts:1-18]()

---

# Page: /review Skill

# /review Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoplan/SKILL.md](autoplan/SKILL.md)
- [codex/SKILL.md](codex/SKILL.md)
- [plan-ceo-review/SKILL.md](plan-ceo-review/SKILL.md)
- [plan-design-review/SKILL.md](plan-design-review/SKILL.md)
- [plan-eng-review/SKILL.md](plan-eng-review/SKILL.md)
- [review/SKILL.md](review/SKILL.md)
- [review/SKILL.md.tmpl](review/SKILL.md.tmpl)
- [scripts/resolvers/review-army.ts](scripts/resolvers/review-army.ts)
- [scripts/resolvers/review.ts](scripts/resolvers/review.ts)

</details>



**Purpose:** This document covers the `/review` skill, a "paranoid staff engineer mode" designed to perform a deep structural analysis of the current branch's diff before landing. It identifies critical bugs, security vulnerabilities, concurrency issues, and architectural problems that automated tests typically miss.

**Scope:** This page explains the end-to-end `/review` workflow, the two-pass review system distinguishing critical from informational issues, the "Fix-First" heuristic for efficient remediation, the use of specialist subagents (the Review Army), adversarial synthesis techniques, and the Review Readiness Dashboard for summary and gating. It also discusses confidence calibration techniques for trustworthy reviews. For the automated release process, see [/ship Skill (3.3)](3.3).

---

## Overview

The `/review` skill is engaged as a pre-landing gate on feature branches. It analyzes the unmerged diff against the base branch by applying an extensive, declarative checklist that targets subtle code flaws beyond what typical CI tests discover.

Key review categories and examples:

| Category | Example Issues | Severity |
|---|---|---|
| **SQL & Data Safety** | Unsafe SQL string interpolation, TOCTOU races, N+1 queries | **CRITICAL** [review/SKILL.md:28-29]() |
| **Race Conditions** | Unsynchronized status updates, incomplete locks | **CRITICAL** [review/SKILL.md:29-29]() |
| **LLM Trust Boundary** | Unvalidated LLM output influencing security or DB writes | **CRITICAL** [review/SKILL.md:28-29]() |
| **Structural Issues** | Conditional side effects, incomplete enum handling, API breaking | **CRITICAL** [review/SKILL.md:29-30]() |
| **Specialist Reviews** | Security audits, data migration checks, performance bottlenecks | Variable [scripts/resolvers/review-army.ts:60-72]() |

The skill runs as an orchestrated pipeline combining shell commands, local static analysis, AI-driven heuristics, and interactive user queries for ambiguous issues.

Sources:
[review/SKILL.md:1-31](), [scripts/resolvers/review-army.ts:60-72]()

---

## Workflow Execution

The `/review` skill executes a multi-stage pipeline to analyze the diff and classify findings for fixing or user input. It targets the changes in the current HEAD versus the base branch merge base.

### Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Skill as "/review Skill"
    participant Git as "Git CLI"
    participant FS as "File System"
    participant Subagents as "Review Army & Specialists"
    participant UserPrompt as "AskUserQuestion"

    User->>Skill: Invoke /review
    Skill->>Skill: Run Preamble, update checks, telemetry [review/SKILL.md:33-60]()

    Note over Skill: Step 1 — Branch validation and diff detection
    Skill->>Git: git branch --show-current [review/SKILL.md.tmpl:42-42]()
    Skill->>Git: git merge-base origin/<base> HEAD [review/SKILL.md.tmpl:44-44]()
    Skill->>Git: git diff "$DIFF_BASE" [review/SKILL.md.tmpl:44-44]()

    Note over Skill: Step 2 — Load checklist and workspace context
    Skill->>FS: Read checklist file (~/.claude/skills/gstack/review/checklist.md) [review/SKILL.md.tmpl:55-55]()
    Skill->>FS: Load learnings (gstack-learnings-search) [review/SKILL.md.tmpl:127-127]()

    Note over Skill: Step 3 — Core review pass
    Skill->>Skill: Analyze SQL safety, LLM trust boundary, concurrency [review/SKILL.md.tmpl:132-134]()
    Skill->>Git: Grep for enums and completeness outside diff [review/SKILL.md.tmpl:137-138]()

    Note over Skill: Step 4 — Diagnostic scans
    Skill->>Skill: Run slop scan for AI-indicated code quality [review/SKILL.md.tmpl:112-124]()
    Skill->>Skill: Check version queue status [review/SKILL.md.tmpl:91-109]()

    Note over Skill: Step 5 — Review Army dispatch
    Skill->>Subagents: Dispatch specialist subagents for security, migrations, perf [scripts/resolvers/review-army.ts:88-91]()

    Note over Skill: Step 6 — Generate Review Readiness Dashboard & verdict
    Skill->>Skill: Read review logs, calculate gating status [scripts/resolvers/review.ts:24-27]()

    alt Fix-First Heuristic applied
        Skill->>FS: Auto-fix all AUTO-FIX findings, output summaries [review/SKILL.md.tmpl:169-170]()
        Skill->>UserPrompt: Batch ask user for ASK items (complex or critical) [review/SKILL.md.tmpl:176-180]()
    end

    Skill-->>User: Output final review summary & update plan file
```

Sources: [review/SKILL.md:33-60](), [review/SKILL.md.tmpl:41-180](), [scripts/resolvers/review.ts:24-27](), [scripts/resolvers/review-army.ts:88-91]()

---

## Technical Components

### 1. Review Readiness Dashboard

A consolidated dashboard reflects the current status of all review tiers for a PR:

- **Data Source:** The dashboard parses local JSONL log files at `~/.gstack/reviews/review-log.jsonl`, aggregating recent review runs by skill. [scripts/resolvers/review.ts:12-12]()
- **Staleness Detection:** Reviews older than 7 days or not matching the current HEAD commit trigger staleness warnings. The `review_freshness.status` field from `gstack-review-log` helper is used for this. [scripts/resolvers/review.ts:72-74]()
- **Verdict Logic:**
  - `CLEARED`: Requires at least one "clean" Eng Review within 7 days.
  - `NOT CLEARED`: Missing or stale Eng Review or unresolved critical issues.
  - Skips CEO/Design/Adversarial for gating but shows their status for information.
  - Global config can skip Eng Review gating (`skip_eng_review=true`). [scripts/resolvers/review.ts:66-70]()

Sources:
[scripts/resolvers/review.ts:12-12](), [scripts/resolvers/review.ts:24-74]()

---

### 2. Review Tiers

The skill manages multiple review tiers focusing on different aspects and gating:

| Tier | Role | Gating? |
|---|---|---|
| **Eng Review** | Architectural correctness, code quality, tests, performance | **YES** [scripts/resolvers/review.ts:60-60]() |
| **CEO Review** | Product/business implications and scope decisions | No [scripts/resolvers/review.ts:61-61]() |
| **Design Review** | UI visual audit or lightweight code-level design check | No [scripts/resolvers/review.ts:62-62]() |
| **Adversarial** | Dual-model adversarial challenge (Claude + Codex) to break PR | No [scripts/resolvers/review.ts:63-63]() |
| **Outside Voice** | Independent external reviews (Codex or fallback Claude subagent) | No [scripts/resolvers/review.ts:64-64]() |

Sources:
[scripts/resolvers/review.ts:60-64]()

---

### 3. Fix-First Heuristic

To avoid review bottlenecks, the skill applies a prioritized fix-first approach:

- **Classification:** Findings from the checklist are flagged as either `AUTO-FIX` or `ASK`. Critical or unclear issues are ASK items needing user approval; informational or clear fixes are AUTO-FIX. [review/SKILL.md.tmpl:169-170]()
- **Test Stub Override:** Any finding containing a `test_stub` field is forcibly ASK. The user can approve test creation, and the skill writes both fix and test files (supporting RSpec, Jest, Pytest, Go test, etc.) [scripts/resolvers/review-army.ts:119-121]()
- **Batching:** All ASK findings are bundled into a single `AskUserQuestion` interaction to minimize user overhead and token usage. [review/SKILL.md.tmpl:176-180]()

Sources:
[review/SKILL.md.tmpl:169-170](), [review/SKILL.md.tmpl:176-180](), [scripts/resolvers/review-army.ts:119-121]()

---

### 4. Review Army Dispatch System (Specialist Subagents)

The `/review` skill integrates with specialist AI subagents (“Review Army”) that focus on niche areas requiring domain expertise. This system is implemented via the `generateSpecialistSelection` and `generateSpecialistDispatch` functions in `scripts/resolvers/review-army.ts`.

- **Stack and Scope Detection:** The `gstack-diff-scope` binary and `git` commands are used to detect the project's technology stack (e.g., `ruby`, `node`, `python`) and the scope of changes (e.g., `SCOPE_AUTH`, `SCOPE_BACKEND`, `SCOPE_FRONTEND`, `SCOPE_MIGRATIONS`, `SCOPE_API`). This informs which specialists are relevant. [scripts/resolvers/review-army.ts:24-47]()
- **Specialist Selection:** Based on the detected stack and scope, specific specialists are chosen.
  - **Always-on:** `Testing` and `Maintainability` specialists are dispatched for diffs with 50+ changed lines. [scripts/resolvers/review-army.ts:60-61]()
  - **Conditional:** `Security`, `Performance`, `Data Migration`, `API Contract`, `Design`, and `Simplification` specialists are dispatched if their corresponding scope signals are true. [scripts/resolvers/review-army.ts:65-72]()
- **Adaptive Gating:** `gstack-specialist-stats` is used to check specialist hit rates. Specialists tagged `[GATE_CANDIDATE]` with 0 findings in 10+ dispatches are automatically skipped to prevent unnecessary runs. `[NEVER_GATE]` specialists (like Security and Data Migration) always run. [scripts/resolvers/review-army.ts:51-53](), [scripts/resolvers/review-army.ts:75-80]()
- **Parallel Dispatch:** Selected specialists are launched as independent subagents using the `Agent` tool in a single message for parallel execution. Each subagent receives a prompt including its checklist, stack context, and past learnings. [scripts/resolvers/review-army.ts:88-91](), [scripts/resolvers/review-army.ts:93-131]()

This modular design enables deeper analysis by leveraging targeted skill sets. Outputs are merged back into the main review pipeline.

Sources:
[scripts/resolvers/review-army.ts:1-11](), [scripts/resolvers/review-army.ts:24-47](), [scripts/resolvers/review-army.ts:51-53](), [scripts/resolvers/review-army.ts:60-72](), [scripts/resolvers/review-army.ts:75-80](), [scripts/resolvers/review-army.ts:88-91](), [scripts/resolvers/review-army.ts:93-131]()

---

### 5. Adversarial Synthesis

The skill employs adversarial synthesis by cross-model challenging and scenario generation to catch hard-to-spot defects:

- Invokes `/codex` as a brutal second opinion to challenge confidence boundaries. [codex/SKILL.md:24-26]()
- Generates contrarian test cases and speculative attack scenarios automatically.
- Uses differential analysis of model outputs to detect inconsistencies or risky assumptions.

This multi-angled analysis improves review comprehensiveness and developer confidence.

Sources:
[codex/SKILL.md:24-26]()

---

### 6. Confidence Calibration

Confidence calibration adjusts thresholds and output verbosity based on project conventions and risk profile:

- Critical categories (SQL safety, race conditions, trust boundaries) have zero tolerance. [review/SKILL.md.tmpl:132-134]()
- Informational warnings provide suggestions without blocking.
- If web search is available, the skill uses it to verify recommended fixes against latest docs. [review/SKILL.md.tmpl:140-148]()
- Configurable settings allow users to tune aggressive detection vs acceptable slop.

Sources:
[review/SKILL.md.tmpl:132-134](), [review/SKILL.md.tmpl:140-148]()

---

## Plan File Integration

The skill updates the active **plan file** (when in plan mode) with review results, ensuring visible, collaborative status:

- Detects the current plan file via environment or conversation context. This is part of the general "Plan Mode" handling in skills like `/plan-eng-review`, `/plan-ceo-review`, and `/plan-design-review`. [plan-eng-review/SKILL.md:40-43](), [plan-ceo-review/SKILL.md:40-43](), [plan-design-review/SKILL.md:40-43]()
- Parses logged review entries for multiple skills (`plan-ceo-review`, `plan-eng-review`, others). [scripts/resolvers/review.ts:35-35]()
- Writes a structured summary of critical gaps, open issues, and review status for visibility and audit purposes.

Sources:
[plan-eng-review/SKILL.md:40-43](), [plan-ceo-review/SKILL.md:40-43](), [plan-design-review/SKILL.md:40-43](), [scripts/resolvers/review.ts:35-35]()

---

## Code Entity Mapping

This diagram shows how the natural language review concepts map to specific code files, classes, and binaries:

```mermaid
graph TD

    subgraph "Natural Language Space (Review Concepts)"
        Intent["Review Intent (user commands)"]
        CategorySafety["SQL & Race Safety\nLLM Trust Boundary"]
        ReviewDashboard["Review Readiness Dashboard"]
        FixHeuristic["Fix-First Heuristic"]
        SpecialistAgents["Review Army (Specialists)"]
        Adversarial["Adversarial Synthesis"]
        ConfCalib["Confidence Calibration"]
    end

    subgraph "Code Implementation Space (Files/Binaries)"
        SkillMd["review/SKILL.md"]
        SkillTmpl["review/SKILL.md.tmpl"]
        ReviewLog["~/.gstack/reviews/review-log.jsonl"]
        ReviewReadBin["bin/gstack-review-read"]
        ReviewResolver["scripts/resolvers/review.ts"]
        ReviewArmyResolver["scripts/resolvers/review-army.ts"]
        SlopScanBin["bin/gstack-slop-scan"]
        NextVersionBin["bin/gstack-next-version"]
        DiffScopeBin["bin/gstack-diff-scope"]
        SpecialistStatsBin["bin/gstack-specialist-stats"]
        GrepHelper["Grep + Git cmds"]
        AskUserQ["AskUserQuestion Tool"]
        CodexSkill["/codex Skill (second opinion)"]
        AgentTool["Agent Tool (for subagents)"]
    end

    Intent --> SkillMd
    Intent --> SkillTmpl

    CategorySafety --> SkillTmpl
    CategorySafety --> GrepHelper

    ReviewDashboard --> ReviewResolver
    ReviewDashboard --> ReviewReadBin
    ReviewDashboard --> ReviewLog

    FixHeuristic --> SkillTmpl
    FixHeuristic --> AskUserQ

    SpecialistAgents --> ReviewArmyResolver
    SpecialistAgents --> DiffScopeBin
    SpecialistAgents --> SpecialistStatsBin
    SpecialistAgents --> AgentTool

    Adversarial --> CodexSkill

    ConfCalib --> SkillTmpl

    SkillTmpl --> SlopScanBin
    SkillTmpl --> NextVersionBin
```

Sources:
[review/SKILL.md:1-31](), [review/SKILL.md.tmpl:50-180](), [scripts/resolvers/review.ts:10-85](), [scripts/resolvers/review-army.ts:1-11]()

---

# Summary

The `/review` skill is a sophisticated pre-landing code review mode that ensures code quality and safety with paranoid rigor. By combining structured checklist-driven analysis, a disaggregated Review Army of specialist AI subagents, adversarial probing, and a fix-first workflow for developer productivity, it provides comprehensive gating for critical bugs and structural issues. The Review Readiness Dashboard consolidates results for clear ship/no-ship decisions and ongoing confidence calibration makes sure the skill fits evolving project needs.

For deeper understanding of the review codebase, examine the key files `review/SKILL.md`, `review/SKILL.md.tmpl`, `scripts/resolvers/review.ts`, and `scripts/resolvers/review-army.ts` as well as related binaries like `bin/gstack-review-read` and diagnostic tools.

Sources:
[review/SKILL.md](), [review/SKILL.md.tmpl](), [scripts/resolvers/review.ts](), [scripts/resolvers/review-army.ts]()

---

# Page: /ship Skill

# /ship Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOS.md](TODOS.md)
- [bin/gstack-review-log](bin/gstack-review-log)
- [bin/gstack-review-read](bin/gstack-review-read)
- [ship/SKILL.md](ship/SKILL.md)
- [ship/SKILL.md.tmpl](ship/SKILL.md.tmpl)
- [ship/sections/pr-body.md](ship/sections/pr-body.md)
- [ship/sections/pr-body.md.tmpl](ship/sections/pr-body.md.tmpl)
- [test/fixtures/golden/claude-ship-SKILL.md](test/fixtures/golden/claude-ship-SKILL.md)
- [test/fixtures/golden/codex-ship-SKILL.md](test/fixtures/golden/codex-ship-SKILL.md)
- [test/fixtures/golden/factory-ship-SKILL.md](test/fixtures/golden/factory-ship-SKILL.md)
- [test/review-log.test.ts](test/review-log.test.ts)

</details>



**Purpose:** The `/ship` skill provides a "Release Engineer" cognitive mode that automates the end-to-end workflow for landing code. It covers detecting and merging the base branch, running tests, reviewing diffs, bumping the semantic version (`VERSION` file), updating the `CHANGELOG`, committing, pushing, and creating a Pull Request (PR) [ship/SKILL.md:5-10](). This skill is invoked when a user requests to "ship", "deploy", "push to main", or "create a PR" and is designed to run fully automated workflows safely.

**Scope:** This page documents the full technical details of the `/ship` skill implementation, including the 21-step pipeline orchestration, version bumping strategy with a 4-digit versioning scheme, atomic/bisectable commits for history clarity, integration with the pre-landing review and Review Readiness Dashboard, and telemetry aspects.

---

## Overview

The `/ship` skill implements a **fully automated, non-interactive** release engineer workflow that should be triggered when the user indicates code is ready for production or deployment [ship/SKILL.md.tmpl:37-70](). It runs all validation steps every time without skipping checks to prevent regressing on quality.

Key features include:

- **Automated Merge of Base Branch:** Ensures the branch is always up-to-date before tests and PR creation.
- **Distribution Pipeline Checks:** Verifies that added binaries/tools have a CI/CD release workflow configured.
- **Parallel Testing and Failure Triage:** Runs test suites and intelligently handles pre-existing failure triage.
- **Comprehensive Review Coverage:** Runs the `/review` skill automatically for pre-landing review and incorporates AI-assisted fixes where possible.
- **Semantic Version Bumping:** Uses a deterministic 4-digit `MAJOR.MINOR.PATCH.MICRO` version format to decide version increments and queues bump decisions with user feedback on major/minor changes.
- **Bisectable Atomic Commits:** Segments large diffs into logical, bisectable commits (e.g., infrastructure, core logic, UI, metadata).
- **PR Finalization and Updating:** Creates or updates PRs including updated changelogs, commit messages, and version references.
- **Review Readiness Dashboard:** Tracks engineering, CEO, and design reviews status to gate shipping [ship/SKILL.md.tmpl:101-103]().

---

## System Architecture & Data Flow

The following diagram maps the natural language triggers through core pipeline steps ending in concrete git and CI/CD commands.

```mermaid
graph TD
    subgraph "Natural Language Intent Space"
        User["'ship it'"]
        PR["'create a pr'"]
        Deploy["'deploy this'"]
    end

    subgraph "Core Logic (ship/SKILL.md.tmpl)"
        BaseDetect["BASE_BRANCH_DETECT"]
        ReviewGate["Step 1.4: Check review readiness"]
        DistCheck["Step 2: Distribution Pipeline Check"]
        MergeBase["Step 3: Merge Base Branch"]
        TestRunner["Step 5: Run Tests"]
        EvalGate["Step 6: Eval Suites"]
        PlanComplete["Step 8: Plan Completion & Verification"]
        FixFirst["Step 9: Pre-landing Fix-First Review"]
        VersionBump["Step 12: Version Bumping"]
        CommitSeg["Step 15: Atomic Commit Segmentation"]
        PushBranch["Step 17: Push Branch"]
        DocSync["Step 18: Documentation sync"]
        PRCreate["Step 19: Create or Update PR"]
    end

    subgraph "Code Entity Space"
        Git["git commands"]
        TestLane["bin/test-lane"]
        GStackVersionBump["gstack-version-bump CLI"]
        ReviewSkill["/review skill"]
        GH["GitHub CLI (gh) or GitLab CLI (glab)"]
        AskUserQuestion["AskUserQuestion tool"]
        GStackConfig["gstack-config"]
        GStackRepoMode["gstack-repo-mode"]
        DocumentReleaseSkill["/document-release skill (subagent)"]
    end

    User --> BaseDetect
    PR --> BaseDetect
    Deploy --> BaseDetect
    BaseDetect --> ReviewGate
    ReviewGate --> DistCheck
    DistCheck --> MergeBase
    MergeBase --> TestRunner
    TestRunner --> EvalGate
    EvalGate --> PlanComplete
    PlanComplete --> FixFirst
    FixFirst --> VersionBump
    VersionBump --> CommitSeg
    CommitSeg --> PushBranch
    PushBranch --> DocSync
    DocSync --> PRCreate
    
    TestRunner -.-> TestLane
    PRCreate -.-> GH
    VersionBump -.-> GStackVersionBump
    FixFirst -.-> ReviewSkill
    DistCheck -.-> AskUserQuestion
    BaseDetect -.-> GStackConfig
    BaseDetect -.-> GStackRepoMode
    PRCreate -.-> AskUserQuestion
    DocSync -.-> DocumentReleaseSkill
```

**Sources:** [ship/SKILL.md:17-20](), [ship/SKILL.md:28-31](), [ship/SKILL.md.tmpl:31-35](), [ship/SKILL.md.tmpl:101-103](), [ship/SKILL.md.tmpl:109-143](), [ship/SKILL.md.tmpl:146-168](), [ship/SKILL.md.tmpl:171-175](), [ship/SKILL.md.tmpl:178-185](), [ship/SKILL.md.tmpl:200-210](), [ship/SKILL.md.tmpl:217-256](), [ship/sections/pr-body.md:1-7]()

---

## Detailed Implementation

### 1. Platform & Base Branch Detection
The skill begins by detecting the platform (GitHub/GitLab) and target base branch using the `BASE_BRANCH_DETECT` section [ship/SKILL.md.tmpl:31-35](). This includes Git commands to fetch and inspect current branches plus environment detection heuristics (`gstack-repo-mode`) to adapt commands accordingly [ship/SKILL.md.tmpl:93-94]().

### 2. Distribution Pipeline Verification
Step 2 scans the diff for new binaries or command entry points (`cmd/`, `bin/`, `main.go`, `Cargo.toml`, etc.) [ship/SKILL.md.tmpl:123-125](). If a new artifact is detected, the skill searches `.github/workflows/` or `.gitlab-ci.yml` for release jobs [ship/SKILL.md.tmpl:129-131](). If none exists, it prompts the user via `AskUserQuestion` to add a release pipeline or defer with justifications to `TODOS.md` [ship/SKILL.md.tmpl:134-139]().

### 3. Base Branch Merge (Pre-Test)
Before running tests, `/ship` merges the base branch into the feature branch for accurate testing coverage [ship/SKILL.md.tmpl:146-151](). It attempts to auto-resolve simple conflicts in `VERSION`, `CHANGELOG`, or schema files but stops if conflicts require manual intervention [ship/SKILL.md.tmpl:153-155]().

### 4. Parallel Test Execution and Failure Triage
Tests run in parallel using `bin/test-lane` (especially for DB/backend) and other frontend test scripts [ship/SKILL.md.tmpl:160-162](). Instead of a hard fail on errors, it triages failures with `TEST_FAILURE_TRIAGE` logic by checking if errors pre-exist on the base branch, marking them as warnings not blockers [ship/SKILL.md.tmpl:164-168]().

### 5. Review Readiness Checks and Fix-First Review
Step 9 calls the `/review` skill automatically to analyze the diff and identify structural issues, security concerns, and design defects. Known fixable items (dead code, trivial N+1 queries, stale comments) are auto-fixed [ship/SKILL.md.tmpl:181-185](). The progress and review state is summarized in the Review Readiness Dashboard, gating whether to proceed with shipping [ship/SKILL.md.tmpl:101-103]().

### 6. Version Bumping Strategy
Versioning employs a deterministic and configurable 4-digit scheme `MAJOR.MINOR.PATCH.MICRO`:

- **MICRO:** For trivial non-functional changes (typos, docs, metadata).
- **PATCH:** For bug fixes and minor features with less than 50 changed lines.
- **MINOR/MAJOR:** For significant functionality or breaking changes; these require explicit user confirmation via `AskUserQuestion` [ship/SKILL.md.tmpl:45-46]().

The skill uses the `gstack-version-bump` CLI tool for classification, writes, and conflict repair. It recognizes existing bumps and queue conflicts to allow rebump decisions interactively when needed.

### 7. Atomic, Bisectable Commit Segmentation
Large changes are split into logically grouped commits for easier git bisect and history clarity. The segmentation sequence is roughly:

- Infrastructure changes (migrations/config)
- Core logic (models, services)
- UI layer (controllers, views)
- Metadata updates (VERSION, CHANGELOG)

This segmentation is automatically reflected in commit messages and changelog sections [ship/SKILL.md.tmpl:217-256]().

```mermaid
graph LR
    C1["1. Infrastructure (migrations, config)"]
    C2["2. Core Logic (models, services)"]
    C3["3. UI Layer (controllers, views)"]
    C4["4. Metadata (VERSION, CHANGELOG)"]

    C1 --> C2 --> C3 --> C4
```
Sources: [ship/SKILL.md.tmpl:217-256]()

### 8. Documentation Sync
Before PR creation, Step 18 dispatches the `/document-release` skill as a spawned subagent to sync documentation [ship/sections/pr-body.md:1-7](). This subagent runs in a fresh context, ensuring zero rot from previous steps, and executes the full `/document-release` workflow, including `CHANGELOG` clobber protection, doc exclusions, and risky-change gates [ship/sections/pr-body.md:3-5](). The subagent's session is marked as `spawned` (`GSTACK_SESSION_KIND=spawned`) to auto-choose recommended options at interactive gates, preventing `AskUserQuestion` prompts from blocking the parent `/ship` run [ship/sections/pr-body.md:13-17](). The subagent's output, specifically a JSON object on the last line, is parsed by `/ship` to extract the `documentation_section` for the PR body [ship/sections/pr-body.md:20-26]().

Sources: [ship/sections/pr-body.md:1-35]()

### 9. PR Creation & Updates
Finally, the skill handles branch pushes (idempotently skipping if already pushed) and PR creation or updates. It uses either the GitHub CLI (`gh`) or GitLab CLI (`glab`) depending on platform. The PR body is automatically populated with changelog entries and version info, and updated if the PR already exists [ship/SKILL.md.tmpl:260-264]().

### 10. Review Readiness Dashboard Integration
Throughout the workflow, `/ship` references a Review Readiness Dashboard that tracks pre-landing reviews (engineering, CEO, design) status [ship/SKILL.md.tmpl:101-103](). If no prior engineering review exists, the skill informs the user but proceeds with its own automated review. Large diffs are flagged with advice to run deeper architecture reviews like `/plan-eng-review` or `/autoplan` [ship/SKILL.md.tmpl:104-109](). The dashboard is populated by `gstack-review-read` which processes `*-reviews.jsonl` files, calculating `review_freshness` based on the working tree fingerprint (`wtree`) [bin/gstack-review-read:1-11](). `gstack-review-log` is used to atomically log review results, stamping them with `commit_full`, `tree`, `wtree`, and `dirty` status [bin/gstack-review-log:1-10]().

Sources: [ship/SKILL.md.tmpl:101-109](), [bin/gstack-review-read:1-11](), [bin/gstack-review-log:1-10](), [test/review-log.test.ts:93-104]()

---

## Versioning Details

The skill's version bumping mechanism uses a 4-digit semantic version:

```
MAJOR.MINOR.PATCH.MICRO
```

- `MAJOR` and `MINOR` increases require user prompt confirmation because of breaking or significant changes [ship/SKILL.md.tmpl:45-46]().
- `PATCH` increments are automatic for regular bug fixes and features exceeding trivial size.
- `MICRO` increments handle small tweaks that do not affect behavior.

Version classification and writing are delegated to the CLI tool `gstack-version-bump` with commands:

- `classify` determines required bump level without side effects.
- `write` performs the version bump updates.
- `repair` restores consistency if package files diverge from `VERSION`.

This enhances reproducibility and prevents version collisions on concurrent PRs [ship/SKILL.md.tmpl:200-210]().

---

## Telemetry and State Management

The `/ship` skill logs essential lifecycle events and usage data for observability and analytics:

- Active sessions are tracked using files in `~/.gstack/sessions/` by process ID to limit concurrency [test/fixtures/golden/claude-ship-SKILL.md:36-39]().
- Usage telemetry records skill run events (timestamp, repo, branch) appended to `~/.gstack/analytics/skill-usage.jsonl` when enabled in config [test/fixtures/golden/claude-ship-SKILL.md:47-49]().
- Skill start is logged asynchronously to a timeline log to help debugging and historical analysis [test/fixtures/golden/claude-ship-SKILL.md:36-39]().
- Previous project learnings from `~/.gstack/projects/${SLUG}/learnings.jsonl` are loaded and searched on start to guide incremental learning for fixes and review improvement [test/fixtures/golden/claude-ship-SKILL.md:36-39]().

Sources: [test/fixtures/golden/claude-ship-SKILL.md:36-49]()

---

## Summary

The `/ship` skill in gstack is a powerful, fully automated cognitive mode for release engineering, integrating multi-step pipeline execution including base branch synchronization, test running, AI-driven pre-landing review, automated version bumping with deterministic multi-digit semantic versioning, atomic commit segmentation, documentation synchronization, and PR finalization. It uses strict gating rules around tests, plan verification, and reviews, provides proactive prompts for user decisions when needed, and logs telemetry for traceability.

---

# Appendix: Mapping Natural Language Triggers to Code Entities (Detailed)

To bridge conceptual user commands to code execution and components, the following diagram illustrates skill invocation, key script sections, and CLI tools:

```mermaid
graph TD
    UserIntent["User: 'ship it', 'create a pr', 'deploy this'"]
    SKILL["/ship Skill Handler (ship/SKILL.md.tmpl)"]
    PREAMBLE["Preamble: Setup env, load config (lines 29-74)"]
    BASE_DETECT["BASE_BRANCH_DETECT (line 33)"]
    DISTRIBUTION["Distribution Pipeline Check (Step 2)"]
    MERGE_BASE["Merge Base Branch (Step 3)"]
    TESTS["Run Tests (Step 5)"]
    EVALS["Eval Suites (Step 6)"]
    PLAN_CHECK["Plan Completion Check (Step 8)"]
    REVIEW["Fix-First /review Skill (Step 9)"]
    VERSION["gstack-version-bump CLI (Step 12)"]
    COMMITS["Atomic Commit Segmentation (Step 15-17)"]
    DOC_SYNC["Documentation sync (Step 18)"]
    PUSH_PR["Push & PR Create (Step 17, 19)"]
    ASK_QUESTION["AskUserQuestion (prompt user decisions)"]
    
    UserIntent --> SKILL
    SKILL --> PREAMBLE
    PREAMBLE --> BASE_DETECT
    BASE_DETECT --> DISTRIBUTION
    DISTRIBUTION --> MERGE_BASE
    MERGE_BASE --> TESTS
    TESTS --> EVALS
    EVALS --> PLAN_CHECK
    PLAN_CHECK --> REVIEW
    REVIEW --> VERSION
    VERSION --> COMMITS
    COMMITS --> DOC_SYNC
    DOC_SYNC --> PUSH_PR
    DISTRIBUTION -.-> ASK_QUESTION
    VERSION -.-> ASK_QUESTION
    PUSH_PR -.-> ASK_QUESTION
    REVIEW -.-> REVIEW_SKILL["/review Skill"]
    REVIEW_SKILL --> FIX_FIRST_LOGIC["Fix-first review & auto-fix logic"]
    DOC_SYNC -.-> DOCUMENT_RELEASE_SKILL["/document-release Skill (subagent)"]

```

**Sources:** [ship/SKILL.md.tmpl:29-74](), [ship/SKILL.md.tmpl:33](), [ship/SKILL.md.tmpl:120-143](), [ship/SKILL.md.tmpl:146-155](), [ship/SKILL.md.tmpl:158-168](), [ship/SKILL.md.tmpl:171-175](), [ship/SKILL.md.tmpl:178-185](), [ship/SKILL.md.tmpl:200-210](), [ship/SKILL.md.tmpl:217-256](), [ship/SKILL.md.tmpl:260-264](), [ship/sections/pr-body.md:1-7]()

---

# References

- [ship/SKILL.md:5-10](): Skill metadata and purpose description.
- [ship/SKILL.md.tmpl:29-264](): Full workflow definition and pipeline steps.
- [ship/SKILL.md.tmpl:200-210](): Version bumping logic and CLI interactions.
- [ship/SKILL.md.tmpl:217-256](): Commit segmentation and PR creation.
- [ship/SKILL.md:33-111](): Telemetry, session tracking, and preamble setup.
- [ship/SKILL.md.tmpl:120-143](): Distribution pipeline checks.
- [ship/SKILL.md.tmpl:181-185](): Review Fix-First integration and dashboard gating.
- [ship/sections/pr-body.md:1-35](): Documentation sync subagent dispatch and processing.
- [bin/gstack-review-log:1-10](): `gstack-review-log` utility for logging review evidence.
- [bin/gstack-review-read:1-11](): `gstack-review-read` utility for reading review logs and dashboard data.
- [test/review-log.test.ts:93-104](): Test for `gstack-review-log` stamping authoritative binding fields.

---

# End of /ship Skill Documentation

---

# Page: /plan-ceo-review Skill

# /plan-ceo-review Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoplan/SKILL.md](autoplan/SKILL.md)
- [codex/SKILL.md](codex/SKILL.md)
- [plan-ceo-review/SKILL.md](plan-ceo-review/SKILL.md)
- [plan-ceo-review/SKILL.md.tmpl](plan-ceo-review/SKILL.md.tmpl)
- [plan-ceo-review/sections/review-sections.md](plan-ceo-review/sections/review-sections.md)
- [plan-design-review/SKILL.md](plan-design-review/SKILL.md)
- [plan-design-review/SKILL.md.tmpl](plan-design-review/SKILL.md.tmpl)
- [plan-design-review/sections/review-sections.md](plan-design-review/sections/review-sections.md)
- [plan-devex-review/sections/review-sections.md](plan-devex-review/sections/review-sections.md)
- [plan-eng-review/SKILL.md](plan-eng-review/SKILL.md)
- [plan-eng-review/SKILL.md.tmpl](plan-eng-review/SKILL.md.tmpl)
- [plan-eng-review/sections/review-sections.md](plan-eng-review/sections/review-sections.md)
- [review/SKILL.md](review/SKILL.md)

</details>



## Purpose and Scope

The `/plan-ceo-review` skill provides a founder/CEO cognitive mode for Claude Code that challenges product plans before implementation begins. It operates as a structured review process that questions whether the proposed solution is the right product to build, identifies the "10-star version" of the feature, and ensures rigorous technical planning aligned with product vision.

This skill is one of several specialized cognitive modes in gstack. While the [/plan-eng-review Skill](3.5) focuses on architecture and execution locking [plan-eng-review/SKILL.md:7-10](), `/plan-ceo-review` is designed to "rethink the problem," "challenge premises," and "expand scope when it creates a better product" [plan-ceo-review/SKILL.md:51-56]().

**Sources:** [plan-ceo-review/SKILL.md:49-59](), [plan-eng-review/SKILL.md:1-13]()

---

## Skill Implementation and Tools

The skill is defined via a Markdown template that specifies its execution environment and allowed capabilities.

| Property | Value | Purpose |
|---|---|---|
| File path | `plan-ceo-review/SKILL.md` | Skill definition file [plan-ceo-review/SKILL.md:1-2]() |
| Version | `1.0.0` | Skill version [plan-ceo-review/SKILL.md:5-5]() |
| Allowed tools | `Read`, `Grep`, `Glob`, `Bash`, `AskUserQuestion`, `WebSearch` | Context gathering and user interaction [plan-ceo-review/SKILL.md:8-14]() |

The skill intentionally excludes the `Write` tool in its `allowed-tools` list to prevent silent plan modifications. Its purpose is strictly for planning and strategic review without mutating code or plan files [plan-ceo-review/SKILL.md:8-14](). It benefits from integrating insights from the `office-hours` skill [plan-ceo-review/SKILL.md.tmpl:15-15]().

**Sources:** [plan-ceo-review/SKILL.md:1-44](), [plan-ceo-review/SKILL.md.tmpl:15-15]()

---

## Review Philosophy: Four Operating Modes

Unlike standard reviews, `/plan-ceo-review` adopts a specific posture based on the user's goals. These modes dictate how the AI handles scope and ambition to fit different strategic intents [plan-ceo-review/SKILL.md.tmpl:62-68]().

### Mode Characteristics

```mermaid
graph TB
    subgraph "EXPANSION [SCOPE_EXPANSION]"
        E1["Push scope UP"]
        E2["Dream big"]
        E3["10x check mandatory"]
        E4["Platonic ideal thinking"]
        E5["'What would make this 10x better?'"]
    end
    
    subgraph "SELECTIVE [SELECTIVE_EXPANSION]"
        S1["Hold baseline scope"]
        S2["Surface opportunities"]
        S3["Cherry-pick expansions"]
        S4["Neutral recommendation posture"]
    end
    
    subgraph "HOLD [HOLD_SCOPE]"
        H1["Maximum rigor"]
        H2["No silent expansion"]
        H3["Bulletproof the plan"]
    end
    
    subgraph "REDUCTION [SCOPE_REDUCTION]"
        R1["Push scope DOWN"]
        R2["Ruthless cutting"]
        R3["Minimum viable version"]
    end
    
    Plan["Plan to Review"] --> ModeSelect["Mode Selection\n(Step 0)"]
    ModeSelect --> EXPANSION
    ModeSelect --> SELECTIVE
    ModeSelect --> HOLD
    ModeSelect --> REDUCTION
```

### The Completeness Principle (Boil the Lake)

A core tenet of the CEO review is that **completeness is cheap**. Because AI coding compresses implementation time by 10-100x, the skill always prefers a 100% complete implementation (handling every edge case) over shortcuts that save minutes in coding [plan-ceo-review/SKILL.md.tmpl:67-67](). This "Boil the Lake" principle encourages envisioning the most comprehensive and robust solution.

**Sources:** [plan-ceo-review/SKILL.md:51-54](), [plan-ceo-review/SKILL.md.tmpl:60-69]()

---

## Cognitive Patterns: How Founders Think

The skill incorporates a set of cognitive patterns that emulate how visionary founders and CEOs think strategically and make decisions. These patterns guide how the skill analyzes plans and makes recommendations [plan-ceo-review/SKILL.md.tmpl:95-110]().

| Cognitive Pattern | Application in Code Entity Space |
|---|---|
| **Classification Instinct** | Categorize decisions by reversibility x magnitude (Bezos one-way/two-way doors) [plan-ceo-review/SKILL.md.tmpl:99-99]() |
| **Paranoid Scanning** | Continuously scan for strategic inflection points, talent erosion, culture drift [plan-ceo-review/SKILL.md.tmpl:100-100]() |
| **Inversion Reflex** | For every "how do we win?", ask "how could we fail?" to identify risks [plan-ceo-review/SKILL.md.tmpl:101-101]() |
| **Focus as Subtraction** | Prioritize fewer but higher-quality features and scope [plan-ceo-review/SKILL.md.tmpl:102-102]() |
| **Temporal Depth** | Evaluate impacts across 5-10 year horizons with regret minimization focus [plan-ceo-review/SKILL.md.tmpl:103-103]() |

This table is embedded in the skill logic and shapes each review turn according to founder-level mindset heuristics.

**Sources:** [plan-ceo-review/SKILL.md.tmpl:95-110]()

---

## Review Process: Step 0 (Scope Challenge)

Step 0 is a mandatory initial phase where the skill challenges the fundamental premise and planned scope of the project.

```mermaid
sequenceDiagram
    participant Skill as "/plan-ceo-review Skill"
    participant Git as "Git CLI"
    participant User as "User via AskUserQuestion"
    
    Skill->>Git: Execute "git log --oneline -30" for recent commits
    Skill->>Git: Compute "git diff main --stat" to identify code delta
    Note right of Skill: Audit baseline system state and recent changes
    
    Skill->>Skill: Perform Premise Challenge — is this the right problem?
    Skill->>Skill: Check for reuse of existing related codebases or flows
    Skill->>Skill: Map current state to plan and dream 12-month ideal solution
    
    Skill->>User: Present scope/mode options (Expansion, Selective, Hold, Reduction)
    User-->>Skill: Selects and commits to one mode
```

### Step 0 Components:

- **Premise Challenge:** Confirm that the problem statement and assumptions are correct, avoiding false starts [plan-ceo-review/SKILL.md.tmpl:140-142]().
- **Existing Code Leverage:** Identify whether existing code or flows solve subproblems to prevent redundant work [plan-ceo-review/SKILL.md.tmpl:143-143]().
- **Dream State Mapping:** Show an ASCII diagram connecting the current system state, the immediate plan scope, and an aspirational 12-month ideal state [plan-ceo-review/SKILL.md.tmpl:147-149]().

**Sources:** [plan-ceo-review/SKILL.md.tmpl:139-170]()

---

## Detailed Review Sections

Following Step 0, the skill proceeds through 11 structured review sections for a comprehensive plan evaluation. These sections are compulsory and must not be skipped or abbreviated regardless of plan type [plan-ceo-review/sections/review-sections.md:3-75]().

### Overview of Review Sections

| # | Section Name | Focus Area |
|---|---|---|
| 1 | Architecture Review | System design, component boundaries, dependency and data flow diagrams [plan-ceo-review/sections/review-sections.md:39-54]() |
| 2 | Error & Rescue Map | Identify failure modes, exception classes, rescue actions, and user messages [plan-ceo-review/sections/review-sections.md:65-89]() |
| 3 | Security & Threat Model | Attack surfaces, validation, authorization, audit logging [plan-ceo-review/sections/review-sections.md:91-104]() |
| 4 | Observability | Dashboards, logging, metrics, alerts, runbooks [plan-ceo-review/sections/review-sections.md:106-117]() |
| 5 | Performance & Scalability | Bottlenecks, growth projections, caching, load shedding [plan-ceo-review/sections/review-sections.md:119-130]() |
| 6 | UX & Accessibility | User experience edge cases, keyboard/screen reader support [plan-ceo-review/sections/review-sections.md:132-143]() |
| 7 | API & Contracts | Interface consistency, backward compatibility, versioning [plan-ceo-review/sections/review-sections.md:145-156]() |
| 8 | Rollback & Disaster Recovery | Recovery paths, feature flags, DB migration rollback [plan-ceo-review/sections/review-sections.md:158-169]() |
| 9 | Metrics & Goals | Success criteria, OKRs, KPIs [plan-ceo-review/sections/review-sections.md:171-182]() |
| 10 | Team & Process | Coordination, ownership, handoffs, plan for cultural or process impacts [plan-ceo-review/sections/review-sections.md:184-195]() |
| 11 | Outstanding Risks & TODOs | Documented unanswered questions, deferred decisions, and open issues [plan-ceo-review/sections/review-sections.md:197-208]() |

Each section involves interrogation via `AskUserQuestion` calls on identified findings, with recommendations and rationales provided explicitly. Skipping any major section or summarizing findings preemptively without user interaction is disallowed to prevent shallow review outcomes [plan-ceo-review/sections/review-sections.md:3-7]().

**Sources:** [plan-ceo-review/sections/review-sections.md:3-75]()

---

## Dual-Voice Review: Claude and Codex Collaboration

A key architectural detail of `/plan-ceo-review` is its "dual-voice" review model, combining Claude (natural language/product vision) with Codex (technical code expertise).

- **Claude-hosted voice** handles expansive, strategic thinking, scope challenges, and product vision articulation.
- **Codex-hosted voice** focuses on code-level scrutiny, API design, and technical feasibility.

The skill systematically surfaces disagreements or alternative perspectives between these voices to the user for explicit decisions, leveraging `AskUserQuestion` for interactive resolution. This simulates a founder + engineering lead "debate," yielding richer analysis.

**Sources:** [plan-ceo-review/SKILL.md:14-18](), [codex/SKILL.md:24-28]()

---

## CEO Plan Artifact Generation

During the interaction, the skill generates the CEO Plan artifact, a comprehensive document capturing:

- Revised problem statements
- Mode commitments and scope changes
- Detailed architecture diagrams (ASCII art)
- Risk tables and exception mappings
- Observability plans
- Roadmaps for future horizons

This artifact is continuously updated but never mutated silently; all substantive changes require explicit user approval via interactive prompts. Generation and update of the artifact avoid invoking `Write` without consent.

**Sources:** [plan-ceo-review/SKILL.md.tmpl:40-70]()

---

## Cognitive Patterns for Strategic Thinking

The skill embeds strategic cognitive heuristics used by great CEOs to interpret information and form judgments.

| Pattern | Description |
|---|---|
| Classification Instinct | Sort proposals by reversibility and impact to prioritize fast decisions. [plan-ceo-review/SKILL.md.tmpl:99-99]() |
| Paranoid Scanning | Scan for early signs of strategic inflection or risks in team/culture. [plan-ceo-review/SKILL.md.tmpl:100-100]() |
| Inversion Reflex | Ask "how would this fail?" to discover implicit blind spots. [plan-ceo-review/SKILL.md.tmpl:101-101]() |
| Focus as Subtraction | Refine plans by removing non-essential complexity or scope. [plan-ceo-review/SKILL.md.tmpl:102-102]() |
| Temporal Depth | Visualize consequences 5-10 years out to avoid short-sighted design. [plan-ceo-review/SKILL.md.tmpl:103-103]() |

These mental models guide the generation of questions and recommendations during review interactions and scope challenges [plan-ceo-review/SKILL.md.tmpl:95-110]().

**Sources:** [plan-ceo-review/SKILL.md.tmpl:95-110]()

---

## Data Flow and Code Entity Mapping

This diagram bridges the natural language triggers and review goals to the precise code artifacts and utilities involved.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Ambition["'think bigger'"]
        Strategy["'strategy review'"]
        Review["'is this ambitious enough?'"]
    end

    subgraph "Code Entity Space (gstack)"
        SkillFile["plan-ceo-review/SKILL.md"]
        GstackSkillStart["gstack-skill-start (bin/gstack-skill-start)"]
        GstackConfig["gstack-config (bin/gstack-config)"]
        GstackLearningsSearch["gstack-learnings-search (bin/gstack-learnings-search)"]
        GstackReviewRead["gstack-review-read (bin/gstack-review-read)"]
        GstackSlug["gstack-slug (bin/gstack-slug)"]
        AskUserQuestion["AskUserQuestion Tool"]
    end

    Ambition --> SkillFile
    Strategy --> SkillFile
    Review --> SkillFile

    SkillFile --"Invokes"--> GstackSkillStart
    GstackSkillStart --"Reads config"--> GstackConfig
    GstackSkillStart --"Echoes STATUS lines"--> SkillFile
    SkillFile --"Searches learnings"--> GstackLearningsSearch
    SkillFile --"Checks prior reviews"--> GstackReviewRead
    SkillFile --"Gets repo slug"--> GstackSlug
    SkillFile --"Interacts with user"--> AskUserQuestion
```

This reflects how the skill boots, checks environment state, logs telemetry, and monitors user session context.

**Sources:** [plan-ceo-review/SKILL.md:15-19](), [plan-ceo-review/SKILL.md:63-117](), [plan-ceo-review/sections/review-sections.md:13-21](), [plan-devex-review/sections/review-sections.md:52-53](), [plan-eng-review/sections/review-sections.md:14-22]()

---

## AskUserQuestion Discipline

To maintain founder-mode rigor and minimize cognitive overwhelm, the skill enforces a disciplined pattern for all user interactions via `AskUserQuestion`.

### Structure of an Inquiry

Every `AskUserQuestion` call incorporates:

1. **Re-Grounding:** Explicit reference to project name, branch name, and current user task for context ([`_BRANCH` environment variable] [plan-ceo-review/SKILL.md.tmpl:178-178]()).
2. **Simplification:** Present the issue at a 16-year-old readability level, straightforward language, avoiding jargon ([plan-ceo-review/SKILL.md.tmpl:179-179]()).
3. **Recommendation:** Provide a direct recommendation including a "completeness" or quality score (e.g., 10/10) to guide decision making ([plan-ceo-review/SKILL.md.tmpl:180-180]()).
4. **Options:** Enumerate clear, lettered options (A, B, C...) with human effort and AI cost estimates using consistent framing ([plan-ceo-review/SKILL.md.tmpl:181-181]()).

This rigor ensures explicit user agency, prevents silent drift in the review posture, and enforces a transparent decision trail.

**Sources:** [plan-ceo-review/SKILL.md.tmpl:175-185]()

---

# Summary

The `/plan-ceo-review` skill in gstack is a cognitively rich, interactive founder-mode module specializing in aggressive product vision and strategic questioning. It phases review into scope challenge, selects a mode that governs ambition level, executes a disciplined multi-section deep dive, and uses dual AI voices (Claude + Codex) for richer insights. It strictly controls user interaction flow to preserve clarity and user agency, and continuously captures structured CEO plan artifacts for rigorous long-term hold and audit.

This skill is critical for ensuring that plans are not only technically sound but visionary and comprehensive, adhering to best practices for high-stakes leadership decision-making.

**Sources:** [plan-ceo-review/SKILL.md](), [plan-ceo-review/SKILL.md.tmpl](), [plan-ceo-review/sections/review-sections.md](), [codex/SKILL.md]()

---

# Page: /plan-eng-review Skill

# /plan-eng-review Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoplan/SKILL.md](autoplan/SKILL.md)
- [codex/SKILL.md](codex/SKILL.md)
- [devex-review/SKILL.md](devex-review/SKILL.md)
- [plan-ceo-review/SKILL.md](plan-ceo-review/SKILL.md)
- [plan-ceo-review/SKILL.md.tmpl](plan-ceo-review/SKILL.md.tmpl)
- [plan-design-review/SKILL.md](plan-design-review/SKILL.md)
- [plan-design-review/SKILL.md.tmpl](plan-design-review/SKILL.md.tmpl)
- [plan-devex-review/SKILL.md](plan-devex-review/SKILL.md)
- [plan-eng-review/SKILL.md](plan-eng-review/SKILL.md)
- [plan-eng-review/SKILL.md.tmpl](plan-eng-review/SKILL.md.tmpl)
- [review/SKILL.md](review/SKILL.md)

</details>



This page documents the `/plan-eng-review` skill, which provides engineering manager mode for architecture and technical planning. This skill conducts systematic technical reviews of plans before implementation, focusing on architecture, data flow, diagrams, edge cases, test coverage, and performance.

For product-level planning with a founder perspective, see [/plan-ceo-review Skill](3.4). For post-implementation code review focused on production bugs, see [/review Skill](3.2).

**Sources:** [plan-eng-review/SKILL.md:6-13](), [plan-eng-review/SKILL.md.tmpl:5-15]()

---

## Purpose and Scope

The `/plan-eng-review` skill transforms Claude Code into a technical lead that evaluates implementation plans through a structured review process. It examines plans across four dimensions—architecture, code quality, tests, and performance—and provides opinionated recommendations on each issue found.

Unlike `/plan-ceo-review` which focuses on product direction and user value, `/plan-eng-review` assumes the product decision is made and focuses on making the plan technically sound and buildable. It forces explicit decisions on tradeoffs, generates diagrams to expose hidden assumptions, and identifies gaps in test coverage and error handling.

The skill operates interactively: it presents one issue at a time with concrete options, states a recommendation with rationale, and waits for user input before proceeding. This prevents the review from becoming a wall of text and ensures every technical decision is deliberate.

**Sources:** [plan-eng-review/SKILL.md:6-11](), [plan-eng-review/SKILL.md.tmpl:5-11](), [plan-eng-review/SKILL.md.tmpl:37-38]()

---

## Workflow Overview

The review follows a mandatory sequence with explicit decision points, governed by the logic in the skill template. A critical "Scope Gate" exists at the start to ensure the AI does not begin exploration without user confirmation of the target.

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Preamble: "Check updates & telemetry"
    Preamble --> ScopeGate: "AskUserQuestion: What to review?"
    ScopeGate --> DesignDocCheck: "User confirms target (Branch/Doc/Path)"
    DesignDocCheck --> Step0_ScopeChallenge: "Answer 4 forcing questions"
    
    Step0_ScopeChallenge --> AskScopeChoice: "Present 3 options"
    AskScopeChoice --> ScopeReduction: "User chooses SCOPE REDUCTION"
    AskScopeChoice --> BigChange: "User chooses BIG CHANGE"
    AskScopeChoice --> SmallChange: "User chooses SMALL CHANGE"
    
    ScopeReduction --> ProposeMinimalPlan: "Propose minimal version"
    ProposeMinimalPlan --> Step0_ScopeChallenge: "Review minimal plan"
    
    BigChange --> ArchitectureReview: "One section at a time"
    SmallChange --> CompressedReview: "All sections, top issue each"
    
    ArchitectureReview --> AskPerIssue_Arch: "For each issue"
    AskPerIssue_Arch --> CodeQualityReview: "All issues resolved"
    
    CodeQualityReview --> AskPerIssue_Code: "For each issue"
    AskPerIssue_Code --> TestReview: "All issues resolved"
    
    TestReview --> BuildTestDiagram: "Diagram new UX/flows/codepaths"
    BuildTestDiagram --> AskPerIssue_Test: "For each gap"
    AskPerIssue_Test --> PerformanceReview: "All issues resolved"
    
    PerformanceReview --> AskPerIssue_Perf: "For each issue"
    AskPerIssue_Perf --> RequiredOutputs: "All issues resolved"
    
    CompressedReview --> RequiredOutputs: "Single batch question"
    
    RequiredOutputs --> GenerateFinalReport: "NOT in scope, What exists, TODOS"
    GenerateFinalReport --> [*]
```

**Sources:** [plan-eng-review/SKILL.md:32-93](), [plan-eng-review/SKILL.md.tmpl:40-54](), [plan-eng-review/SKILL.md.tmpl:79-88](), [plan-eng-review/SKILL.md.tmpl:92-103]()

---

## Core Concepts

### Step 0: Scope Challenge

Before reviewing anything, the skill must answer four questions that challenge whether the plan is overbuilt or scope creep exists:

| Question | Purpose |
| -------- | ------- |
| What existing code already partially/fully solves each sub-problem? | Identify reuse opportunities to avoid redundant work. |
| What is the minimum set of changes that achieves the stated goal? | Flag scope creep and deferrable work to reduce complexity. |
| Complexity check: Does this touch >8 files or add >2 new classes? | Excessive complexity is a code smell needing justification. |
| Search check: Have best practices and known footguns been accounted for (via WebSearch)? | Verify technical approach and avoid repeating known mistakes. |

After answering these, the skill presents three review paths via an interactive question:

- **SCOPE REDUCTION** — Where the plan is overbuilt and a minimal version is proposed.
- **BIG CHANGE** — An in-depth, interactive review one section at a time (limits to max 8 issues per section).
- **SMALL CHANGE** — A compressed review with a top issue per section queried in a single batch.

**Sources:** [plan-eng-review/SKILL.md.tmpl:92-103]()

---

### Engineering Preferences and Cognitive Patterns

The skill enforces engineering values and mental models to guide all recommendations. This helps maintain consistency and rigor in the review process.

```mermaid
graph TB
    subgraph "Engineering Preferences"
        DRY["DRY is important"]
        Tests["Well-tested code is non-negotiable"]
        Engineered["Engineered enough - not over/under"]
        EdgeCases["Handle more edge cases"]
        Explicit["Bias toward explicit over clever"]
        MinimalDiff["Minimal diff - fewest new abstractions"]
    end
    
    subgraph "Cognitive Patterns (EM Instincts)"
        StateDiagnosis["State diagnosis"]
        BlastRadius["Blast radius instinct"]
        BoringTech["Boring by default"]
        Incremental["Incremental over revolutionary"]
        SystemsNotHeroes["Systems over heroes"]
        Reversibility["Reversibility preference"]
        FailureIsInfo["Failure is information"]
        OrgStructure["Org structure IS architecture"]
        DX["DX is product quality"]
        EssentialVsAccidental["Essential vs accidental complexity"]
        TwoWeekSmell["Two-week smell test"]
        GlueWork["Glue work awareness"]
    end
    
    subgraph "Review Actions"
        ArchRec["Architecture recommendations"]
        CodeRec["Code quality recommendations"]
        TestRec["Test coverage decisions"]
        PerfRec["Performance tradeoffs"]
    end
    
    DRY --> CodeRec
    Tests --> TestRec
    StateDiagnosis --> ArchRec
    BlastRadius --> ArchRec
    BoringTech --> ArchRec
    Incremental --> ArchRec
    SystemsNotHeroes --> CodeRec
    Reversibility --> ArchRec
    FailureIsInfo --> TestRec
    OrgStructure --> ArchRec
    DX --> CodeRec
    EssentialVsAccidental --> ArchRec
    TwoWeekSmell --> CodeRec
    GlueWork --> CodeRec
```

**Sources:** [plan-eng-review/SKILL.md.tmpl:66-74](), [plan-eng-review/SKILL.md.tmpl:76-90]()

---

## Review Sections

The skill evaluates plans across four main sections, executed in sequential order. Each section enforces an "Anti-shortcut clause," requiring explicit user interaction for any non-trivial findings.

**Sources:** [plan-eng-review/SKILL.md.tmpl:112-113]()

### 1. Architecture Review

Focuses on the overall system design, component boundaries, and dependency graphs. It includes analysis of:

- System scaling characteristics and bottlenecks.
- Single points of failure and reliability.
- Security architecture: authentication, authorization, data access boundaries.
- Data flow patterns and state machines with ASCII diagrams.
- Realistic failure scenarios with rollback procedures.
- Distribution architecture: build & deployment approach, CI/CD integration.

Every architectural recommendation is justified with ASCII art diagrams illustrating components and data flows to clarify complexity and assumptions.

This section must call `AskUserQuestion` for each finding, never batching multiple issues into one prompt. Even "obvious fixes" require explicit user confirmation.

**Sources:** [plan-eng-review/SKILL.md.tmpl:114-120]()

---

### 2. Error & Rescue Map

A mandatory section identifying failure modes and how they are handled. It requires:

- A table mapping each method or code path to possible failure modes and the associated exception classes.
- Description of rescue actions: retries, graceful degradation, error reporting.
- Identification of gaps (unrescued errors) requiring fixes.
- Special coverage of LLM/AI service failure modes: malformed responses, refusals, timeouts.
- Discouraging catch-all exception handling as a code smell.

Every gap must be surfaced via `AskUserQuestion` with recommendation and reasoning.

**Sources:** [plan-eng-review/SKILL.md.tmpl:121-127]()

---

### 3. Test Review

This section ensures thorough testing plans by:

- Requiring a **test diagram** covering new UX flows, branching logic, and codepaths.
- Linking flows in the diagram to specific tests.
- Evaluating how new LLM tasks align with the existing eval suite.
- Identifying missing test cases for edge scenarios and failure paths.
- Recommending test strategies to achieve adequate coverage and high confidence.

Each gap triggers an `AskUserQuestion` where the user chooses how to address testing deficiencies.

**Sources:** [plan-eng-review/SKILL.md.tmpl:129-134]()

---

### 4. Performance Review & Confidence Calibration

Final evaluation of:

- Performance considerations and tradeoffs for new code or architecture.
- Scalability bottlenecks and mitigation plans.
- Low confidence or speculative findings are relegated to appendices and annotated accordingly.
- Every finding requires a confidence score (1 to 10).
- A "Pre-emit verification gate" demands quoting the motivating source code lines for each finding. Findings without such evidence are downgraded in confidence and hidden from the main report.

Every serious issue must be surfaced via `AskUserQuestion` for interactive resolution.

**Sources:** [plan-eng-review/SKILL.md.tmpl:136-143]()

---

## Required Outputs and Formatting

### AskUserQuestion Format

Each issue found in the review process triggers a structured `AskUserQuestion` tool call with the following format:

1.  **Re-ground**: State the project name, current git branch, and the task context, grounding the user in state.
2.  **Simplify**: Provide a plain-English explanation aimed at a 16-year-old's understanding, avoiding jargon.
3.  **Recommend**: Offer a clear, directive recommendation with a "Completeness: X/10" score to indicate review thoroughness.
4.  **Options**: Present lettered options (A, B, C) with estimated human and AI effort scales to help the user choose.

If the skill environment disables AskUserQuestion, the options render as plain text for manual user response.

**Sources:** [plan-eng-review/SKILL.md.tmpl:145-157]()

---

## Implementation Details

### Initialization and Context Setup

The skill begins with a shell-based preamble that collects environment and project context, enabling informed review:

```mermaid
graph LR
    subgraph "Initialization Shell"
        gstack_skill_start["gstack-skill-start"]
    end
    
    subgraph "Context Sources"
        GitBranch["git branch --show-current"]
        Learnings["learnings.jsonl"]
        DesignDocs["~/.gstack/projects/.../design-*.md"]
    end
    
    gstack_skill_start -->|"SKILL_START_PROTO: 1"| Claude
    gstack_skill_start -->|"SESSION_KIND: interactive"| Claude
    gstack_skill_start -->|"SESSION_ID"| Claude
    gstack_skill_start -->|"TEL_START"| Claude
    gstack_skill_start -->|"GSTACK_INSTRUCTION_BEGIN"| Claude
    
    Claude -- "Uses" --> GitBranch
    Claude -- "Uses" --> Learnings
    Claude -- "Uses" --> DesignDocs
```

- `gstack-skill-start` (`_SS` in the script) is executed to initialize the skill session, providing `SESSION_KIND`, `SESSION_ID`, and `TEL_START` for telemetry and session management. [plan-eng-review/SKILL.md:67-70]()
- Git branch retrieval sets current working context.
- Project-specific learnings (`learnings.jsonl`) are loaded for applying prior knowledge.
- Recent design documents scoped by slug help build situational awareness.
- User telemetry is recorded asynchronously via `gstack-telemetry-log`.

**Sources:** [plan-eng-review/SKILL.md:67-81](), [plan-eng-review/SKILL.md.tmpl:60]()

---

### Scope Gate Enforcement

Before any code inspection or diff scanning, the skill performs a scope gate through `AskUserQuestion`, presenting three review targets:

- Current branch diff (work in progress)
- A plan or design document (pasted or pointed to)
- A specific file, directory, or path

This gate prevents premature exploration or analysis and is the first tool interaction the skill performs.

If AskUserQuestion is disallowed (`--disallowedTools`), the options render as plain text for manual user response. [plan-eng-review/SKILL.md:53-59]()

**Sources:** [plan-eng-review/SKILL.md:38-60](), [plan-eng-review/SKILL.md.tmpl:36-58]()

---

### GSTACK REVIEW REPORT Format

The skill formats its output as a comprehensive "GSTACK REVIEW REPORT," structured for easy human and tool consumption. Components include:

- Summary of scope and review mode chosen
- A four-section detailed review (Architecture, Error/Rescue, Tests, Performance) with subsections for each finding
- For each finding: severity, confidence score, quote from motivating code lines, recommended fix
- ASCII art diagrams embedded inline with commentary
- TODOs and known open risks explicitly called out
- Clear separation of verified vs speculative findings (confidence calibration)
- Appendices with lower-confidence and cross-project learnings

This format encourages traceability and rigorous accountability for every architectural and technical decision.

---

# Summary

The `/plan-eng-review` skill enforces a rigorous engineering manager's mindset in reviewing implementation plans. It uses a four-stage sectional pipeline (Architecture, Code Quality/Error Mapping, Test Review, Performance) combined with strict scope control, interactive user decisions, and a formal output format (GSTACK REVIEW REPORT).

Its implementation relies on a carefully designed shell preamble for context initialization and a disciplined execution flow that prevents premature analysis or silent assumption making.

By encapsulating engineering best practices, heuristics, and cognitive patterns, the skill ensures that plans are locked down technically before development proceeds, reducing costly rework and increasing overall codebase quality.

---

**Sources:**
[plan-eng-review/SKILL.md:6-13](), [plan-eng-review/SKILL.md.tmpl:5-157]()

---

# Page: /retro Skill

# /retro Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-consultation/SKILL.md](design-consultation/SKILL.md)
- [design-review/SKILL.md](design-review/SKILL.md)
- [office-hours/SKILL.md](office-hours/SKILL.md)
- [qa-only/SKILL.md](qa-only/SKILL.md)
- [qa/SKILL.md](qa/SKILL.md)
- [retro/SKILL.md](retro/SKILL.md)
- [retro/SKILL.md.tmpl](retro/SKILL.md.tmpl)

</details>



## Purpose and Scope

The `/retro` skill automates engineering retrospectives by analyzing Git commit history, developer work patterns, shipping velocity, and code quality metrics over a configurable time window. It also maintains persistent history and trend tracking, with a team-aware narrative that breaks down contributions by person—providing tailored praise and growth opportunities.

This cognitive mode is designed for senior ICs or CTO-level engineers leveraging Claude Code to gain a force-multiplier retrospective view of "what did we ship" and evaluate engineering velocity and team dynamics over recent periods (e.g., weekly or sprintly retros) [retro/SKILL.md:5-10](), [retro/SKILL.md.tmpl:8-10]().

Sources: [retro/SKILL.md:5-10](), [retro/SKILL.md.tmpl:8-10]()

---

## Invocation Syntax

The `/retro` skill accepts optional arguments to specify the retrospective time window, comparison mode, and whether the retro should be scoped to the current git repository or span all projects globally. It defaults to a 7-day retrospective window if not specified [retro/SKILL.md.tmpl:54-57]().

| Invocation | Description |
| :------------------ | :---------------------------------------------------- |
| `/retro` | Default retrospective for last 7 days |
| `/retro 24h` | Retrospective for last 24 hours |
| `/retro 14d` | Retrospective for last 14 days |
| `/retro 30d` | Retrospective for last 30 days |
| `/retro compare` | Compare current window vs prior same-length window |
| `/retro compare 14d` | Compare current window vs prior 14-day window |
| `/retro global` | Cross-project retro across all AI coding tools (7d) |
| `/retro global 14d` | Cross-project retro with explicit 14-day window |

### Argument Parsing and Validation

- For arguments specifying days (`d`) or weeks (`w`), the skill computes **midnight-aligned absolute start dates** based on the user's local timezone, ensuring the retrospective window covers full days starting at local midnight:

  ```
  --since="YYYY-MM-DDT00:00:00"
  ```

- For hours (`h`) units, the skill uses a relative git log flag:

  ```
  --since="N hours ago"
  ```

- If the argument does not fit these units or the keywords `compare` or `global`, the skill displays usage help and halts [retro/SKILL.md.tmpl:69-82]().

- In `global` mode, the skill ignores the current git repository scope and aggregates data across all AI coding tool sessions, supporting the same time window semantics [retro/SKILL.md.tmpl:84]().

Sources: [retro/SKILL.md.tmpl:54-57](), [retro/SKILL.md.tmpl:69-82](), [retro/SKILL.md.tmpl:84]()

---

## System Flow and Data Orchestration

The `/retro` skill orchestrates multiple data sources and steps to generate a rich retrospective report. This diagram maps the user intent to the implemented code components and data sources:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        LI["User intent: 'weekly retro', 'what did we ship', 'engineering retrospective'"]
        RS["/retro Skill (Gbrain + Bash scripts)"]
    end

    subgraph "Code Entity Space"
        PRE["{{PREAMBLE}} - Initial system checks and telemetry"]
        BASEBR["{{BASE_BRANCH_DETECT}} - Default branch detection"]
        GUARD["RETRO_GUARD - Pre-flight freshness checks"]
        DATAG["Step 1: Gather raw data from git, greptile, todos, telemetry"]
        METRICC["Step 2: Compute metrics (velocity, test ratio, per-author stats)"]
        NARRGEN["Step 3: Generate retrospective narrative"]
    end

    subgraph "Data Sources"
        GIT["Git CLI (log, shortlog, fetch)"]
        GREP["~/.gstack/greptile-history.md"]
        TODOS["TODOS.md backlog file"]
        ANALYTICS["~/.gstack/analytics/skill-usage.jsonl"]
        RETROCTX["~/.gstack/retro-context.md (optional user context)"]
        LEARN["~/.gstack/projects/{slug}/learnings.jsonl"]
    end

    LI -->|Invoke| RS
    RS --> PRE
    PRE --> BASEBR
    BASEBR --> GUARD
    GUARD --> DATAG
    DATAG --> GIT
    DATAG --> GREP
    DATAG --> TODOS
    DATAG --> ANALYTICS
    DATAG --> RETROCTX
    DATAG --> LEARN
    GIT --> METRICC
    METRICC --> NARRGEN
```

**Diagram: Mapping Natural Language Intent to `/retro` Skill Code and Data Flow**

Sources: [retro/SKILL.md.tmpl:42-155](), [retro/SKILL.md:47-101](), [retro/SKILL.md.tmpl:98-146]()

---

## Data Collection Logic

The skill fetches and synthesizes information from several parallel git queries and local files to build a comprehensive dataset for analysis [retro/SKILL.md.tmpl:98-153]().

### 1. Pre-flight Safety Guard

Before running the retrospective analysis, the skill performs a **pre-flight guard** to ensure data freshness:

- Verifies existence of an `origin` remote.
- Handles cases for detached HEAD or missing branch.
- Attempts to fetch `origin/<default>` branch quietly.
- Compares the latest remote commit date on `origin/<default>` to the current date (supplied by session context, not system clock).
- If the latest commit is stale beyond the retrospective window, the skill blocks execution to avoid fabricating misleading retrospectives with zero commits [retro/SKILL.md.tmpl:98-146]().

### 2. Parallel Git Operations

The skill runs multiple git commands concurrently to extract different aspects of repository activity within the retrospective window:

| Purpose | Git Command Pattern |
| :----------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Core commit stats | `git log origin/<default> --since=<window> --format="%H|%aN|%ae|%ai|%s" --shortstat` |
| Test code ratio | `git log origin/<default> --since=<window> --format="COMMIT:%H|%aN" --numstat` |
| Activity heatmap and sessions | `git log origin/<default> --since=<window> --format="%at|%aN|%ai|%s" \| sort -n` |
| Hotspot files | `git log origin/<default> --since=<window> --name-only \| grep -v '^$' \| sort \| uniq -c \| sort -rn` |
| Team summary | `git shortlog origin/<default> --since=<window> -sn --no-merges` |

These outputs are processed to derive metrics such as lines of code added/removed, test coverage ratio, per-author commit counts, and file change hotspots [retro/SKILL.md.tmpl:110-153]().

### 3. External Context Inclusion

- **User-authored notes:** If present, `~/.gstack/retro-context.md` is loaded to complement git history with meeting notes, calendar events, or decisions.
- **Triage History:** Reads from `~/.gstack/greptile-history.md` to incorporate issue triage signals into the retrospective narrative.
- **Backlog Health:** Analyzes `TODOS.md` file for outstanding work items.
- **Skill Telemetry:** Includes skill usage statistics read from `~/.gstack/analytics/skill-usage.jsonl`.
- **Learnings:** Loads prior learnings from the current project for continuity, using the custom learnings search mechanism [retro/SKILL.md.tmpl:86]().

Sources: [retro/SKILL.md.tmpl:98-153](), [retro/SKILL.md.tmpl:98-146](), [retro/SKILL.md.tmpl:110-153](), [retro/SKILL.md.tmpl:86]()

---

## Metrics Extraction and Analytics Pipeline

After raw data collection, the retrospective skill computes various productivity and quality metrics from the git commit logs:

```mermaid
flowchart LR
    subgraph "Input"
        RawGitCommits["Raw git log commits/statistics"]
        FileDiffs["File diffs and change paths"]
    end

    subgraph "Analysis Logic (retro/SKILL.md.tmpl)"
        SessionDetection["Identify Work Sessions<br/>(45-minute gap threshold)"]
        TestFiltering["Filter test vs production files<br/>(test/, spec/, __tests__/)"]
        AuthorMapping["Identify authors using git config user info"]
    end

    subgraph "Output Metrics"
        NetLOC["Net Lines of Code Added"]
        TestCoverage["Test LOC Ratio (%)"]
        Leaderboard["Per-author commit leaderboard"]
        Velocity["Avg LOC/session-hour (velocity)"]
    end

    RawGitCommits --> SessionDetection
    FileDiffs --> TestFiltering
    RawGitCommits --> AuthorMapping
    SessionDetection --> Velocity
    TestFiltering --> TestCoverage
    AuthorMapping --> Leaderboard
```

**Diagram: Detailed Analytics Pipeline**

- **Work Sessions:** Commits are grouped into sessions separated by 45-minute gaps, allowing velocity calculation in LOC per session-hour [retro/SKILL.md.tmpl:122-156]().
- **Test Ratio:** Metrics measure proportion of test code changes, filtering by common test directory patterns.
- **Author Identification:** Uses the git config `user.name` and `user.email` of the running user to mark "you" versus team members.
- **Velocity Computations:** Average raw lines of code added per visible work session hour are computed to assess productivity.

Sources: [retro/SKILL.md.tmpl:122-156]()

---

## Team-Aware Narrative Reporting

The skill constructs a retrospective narrative that:

- **Personalization:** Identifies the current user (via `git config user.name` and `email`) and interprets commits as "your" work versus teammates' contributions [retro/SKILL.md.tmpl:104-108]().
- **Praise and Growth:** For every contributor detected in the retrospective window, the AI provides tailored **praise** and **growth opportunities** based on commit volume, test coverage, and other inferred metrics [retro/SKILL.md.tmpl:8]().
- **Comprehensive Insights:** Summarizes overall velocity, code quality, team collaboration patterns, and backlog health to deliver actionable insights for leadership and individual engineers.

Sources: [retro/SKILL.md.tmpl:104-108](), [retro/SKILL.md.tmpl:8]()

---

## Global Retrospective Mode

If the `/retro` skill is invoked with the `global` argument, it foregoes per-repo analysis [retro/SKILL.md.tmpl:84]():

- **Scope:** Aggregates retrospective data across all projects and AI coding tools in the user's environment (e.g., Claude Code, Codex CLI, Gemini CLI).
- **Discovery:** Uses global session logs and deduplicates repositories by resolving working directories to git repositories.
- **Time Windows:** Supports the same aligned window logic for day (`d`) and week (`w`) units.
- **No Git Repo Required:** This mode enables retrospectives even outside a git repository context.

Sources: [retro/SKILL.md.tmpl:84]()

---

## Retrospective Report Format

The final output of the `/retro` skill is a richly structured Markdown report that contains:

1.  **Summary Metrics:** Overall LOC added, test ratio, velocity per session-hour.
2.  **Per-Person Contributions:** Commit and LOC counts, praises, and growth opportunities personalized.
3.  **Hotspot Highlights:** Frequently changed files with potential technical debt.
4.  **Timeline and Sessions:** Charted work sessions and activity heatmaps.
5.  **Backlog and Triage:** Snapshot of remaining TODO items and triage signals.
6.  **Integrated Learnings:** Excerpts from recent learnings and prior retrospectives.
7.  **User Context:** Incorporated notes from user-provided retro context files.

---

## Technical Implementation Details

### Preamble and Environment Setup

Each `/retro` invocation begins with:

- Running `gstack-update-check` to ensure skills and binaries are current.
- Tracking active session files in `~/.gstack/sessions` for concurrency control.
- Logging skill usage in `~/.gstack/analytics/skill-usage.jsonl`.
- Loading project slug and search index for prior learnings using `gstack-slug` and `gstack-learnings-search` [retro/SKILL.md:51-126]().

### Git Branch and Context Resolution

- Uses a base branch detection step (`{{BASE_BRANCH_DETECT}}`) to determine the default branch for git log queries, e.g., `origin/main` or `origin/master`.
- Evaluates safeguards to prevent stale retrospectives, including conditional blocking when remote branches are stale or nonexistent [retro/SKILL.md.tmpl:98-146]().

### Contextual Semantic Memory Integration

- Employs `gbrain` context queries to inject prior retrospectives, recent timeline events, and learnings into the prompt, ensuring continuity and richer analysis [retro/SKILL.md:16-35]().

Sources: [retro/SKILL.md:51-126](), [retro/SKILL.md.tmpl:98-146](), [retro/SKILL.md:16-35]()

---

## Summary

The `/retro` skill is a comprehensive engineering retrospective analysis tool that leverages git history, work session parsing, test coverage identification, and AI-driven narrative synthesis. It supports flexible window arguments, team-aware personalization, and both repo-scoped and global modes to empower engineering leaders in tracking shipping velocity and team health.

---

# Appendix: References to Code and Data Sources

| Description | Source File and Line Range |
| :--------------------------------------- | :----------------------------------------- |
| Skill metadata and description | `retro/SKILL.md:2-35` |
| Preamble, telemetry, session management | `retro/SKILL.md:51-126` |
| Argument parsing and usage instructions | `retro/SKILL.md.tmpl:53-82` |
| Pre-flight freshness guard logic | `retro/SKILL.md.tmpl:98-146` |
| Parallel git commands for data gathering | `retro/SKILL.md.tmpl:110-153` |
| Analytics pipeline and session logic | `retro/SKILL.md.tmpl:154-163` |
| Team-aware narrative instructions | `retro/SKILL.md.tmpl:8-10`, `104-108` |

Sources: [retro/SKILL.md](), [retro/SKILL.md.tmpl]()

---

# Diagrams Key for Codebase Entities

```mermaid
graph TD
    UserInput["User inputs `/retro [args]`"]
    SkillLoader["Skill Loader"]
    RetroSkill["retro/SKILL.md.tmpl"]
    PreFlight["RETRO_GUARD Pre-flight Check"]
    GitCommands["Git CLI Commands"]
    DataCollector["Data Parsing Scripts"]
    MetricsCalc["Metrics Calculator"]
    NarrativeGen["Narrative Generator"]
    Report["Markdown Report Output"]

    UserInput --> SkillLoader
    SkillLoader --> RetroSkill
    RetroSkill --> PreFlight
    PreFlight --> GitCommands
    GitCommands --> DataCollector
    DataCollector --> MetricsCalc
    MetricsCalc --> NarrativeGen
    NarrativeGen --> Report
```

**Diagram: Natural Language Skill Invocation to Code Entities Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Intent"
        RetroNL["'/retro' invocation"]
    end

    subgraph "Core Components"
        RetroSH["retro/SKILL.md.tmpl"]
        GitCLI["git log/shortlog/fetch"]
        GbrainCtx["gbrain Context Queries"]
        UserCtx["~/.gstack/retro-context.md"]
        Learnings["learnings.jsonl"]
    end

    RetroNL --> RetroSH
    RetroSH --> GitCLI
    RetroSH --> GbrainCtx
    RetroSH --> UserCtx
    RetroSH --> Learnings
```

**Diagram: /retro Skill Major Data Dependencies and Semantic Layers**

---

This page fully documents the `/retro` skill's purpose, invocation patterns, data flow, implementation details, and reporting format for technical users aiming to understand or extend this codebase component.

---

# Page: Additional Skills

# Additional Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/SKILL.md](benchmark/SKILL.md)
- [canary/SKILL.md](canary/SKILL.md)
- [careful/SKILL.md](careful/SKILL.md)
- [careful/SKILL.md.tmpl](careful/SKILL.md.tmpl)
- [careful/bin/check-careful.sh](careful/bin/check-careful.sh)
- [careful/bin/hook-extract.sh](careful/bin/hook-extract.sh)
- [context-restore/SKILL.md](context-restore/SKILL.md)
- [context-save/SKILL.md](context-save/SKILL.md)
- [design-consultation/SKILL.md](design-consultation/SKILL.md)
- [design-html/SKILL.md](design-html/SKILL.md)
- [design-review/SKILL.md](design-review/SKILL.md)
- [design-shotgun/SKILL.md](design-shotgun/SKILL.md)
- [document-generate/SKILL.md](document-generate/SKILL.md)
- [document-release/SKILL.md](document-release/SKILL.md)
- [freeze/SKILL.md](freeze/SKILL.md)
- [freeze/SKILL.md.tmpl](freeze/SKILL.md.tmpl)
- [freeze/bin/check-freeze.sh](freeze/bin/check-freeze.sh)
- [gstack-upgrade/SKILL.md](gstack-upgrade/SKILL.md)
- [gstack-upgrade/SKILL.md.tmpl](gstack-upgrade/SKILL.md.tmpl)
- [guard/SKILL.md](guard/SKILL.md)
- [guard/SKILL.md.tmpl](guard/SKILL.md.tmpl)
- [health/SKILL.md](health/SKILL.md)
- [investigate/SKILL.md](investigate/SKILL.md)
- [ios-clean/SKILL.md](ios-clean/SKILL.md)
- [ios-design-review/SKILL.md](ios-design-review/SKILL.md)
- [ios-fix/SKILL.md](ios-fix/SKILL.md)
- [ios-qa/SKILL.md](ios-qa/SKILL.md)
- [ios-sync/SKILL.md](ios-sync/SKILL.md)
- [land-and-deploy/SKILL.md](land-and-deploy/SKILL.md)
- [landing-report/SKILL.md](landing-report/SKILL.md)
- [learn/SKILL.md](learn/SKILL.md)
- [office-hours/SKILL.md](office-hours/SKILL.md)
- [open-gstack-browser/SKILL.md](open-gstack-browser/SKILL.md)
- [pair-agent/SKILL.md](pair-agent/SKILL.md)
- [plan-tune/SKILL.md](plan-tune/SKILL.md)
- [qa-only/SKILL.md](qa-only/SKILL.md)
- [qa/SKILL.md](qa/SKILL.md)
- [retro/SKILL.md](retro/SKILL.md)
- [scrape/SKILL.md](scrape/SKILL.md)
- [setup-deploy/SKILL.md](setup-deploy/SKILL.md)
- [skillify/SKILL.md](skillify/SKILL.md)
- [spec/SKILL.md](spec/SKILL.md)
- [test/hook-scripts.test.ts](test/hook-scripts.test.ts)

</details>



This section documents the auxiliary skills in the `gstack` ecosystem that provide specialized cognitive modes beyond the core skills. These cover areas such as QA, design, planning, investigation, system maintenance, infrastructure deployment, and iOS-specific workflows. Each skill defines its own workflow, invocation triggers, and tool access patterns, extending Claude Code’s capabilities for software engineering support.

---

## QA Skills: /qa and /qa-only

The `/qa` skill offers a comprehensive, closed-loop quality assurance testing mode that not only finds bugs but iteratively fixes them and verifies the fixes with atomic commits. It supports three tiers of intensity:

- **Quick:** Tests critical and high-priority issues only.
- **Standard:** Includes medium-severity issues.
- **Exhaustive:** Adds cosmetic and minor issues for full coverage.

The skill relies on shell commands (`Bash`), file reading/writing, pattern scanning (`Grep`), and web search to test a web application systematically. Each bug fix is committed atomically and the feature is re-verified before moving to the next issue. Health scores and a ship-readiness summary are produced to quantify quality [qa/SKILL.md:26-33]().

In contrast, `/qa-only` strictly generates reports without attempting fixes, useful for bug-reporting-only scenarios [qa-only/SKILL.md:23-26]().

### Data Flow Diagram: /qa Skill Test-Fix-Verify Loop

```mermaid
graph TD
  User["User Request: 'qa test this'"]
  QaSkill[/qa Skill]
  WebApp["Web Application"]
  DebugTools["Bash, Read, Write, Edit, Grep, WebSearch"]
  FixCode["Edit + Write source code"]
  Commit["Atomic Git Commit"]
  Verify["Re-verify bug fix"]
  Report["Health Scores & Ship-Readiness Report"]

  User --> QaSkill
  QaSkill --> DebugTools
  DebugTools --> WebApp
  QaSkill --> FixCode
  FixCode --> Commit
  Commit --> Verify
  Verify --> QaSkill
  QaSkill --> Report
```

Sources: [qa/SKILL.md:1-33](), [qa-only/SKILL.md:1-27]()

---

## Design Skills: /design-review and /design-consultation

The design skill set aids in visual quality assurance, design system generation, and UI prototyping:

- **/design-review:** “Designer’s eye QA” that detects visual inconsistencies, spacing issues, hierarchy problems, AI-generated artifact slop, and slow interactions on a live site. It iteratively applies fixes in source code with screenshot before/after verification [design-review/SKILL.md:5-29]().
- **/design-consultation:** Generates a complete design system for the project including aesthetics, typography, color schemes, layout, spacing, and motion. It creates and updates `DESIGN.md` as a design source of truth [design-consultation/SKILL.md:5-51]().
- **/design-shotgun:** Generates multiple AI-driven design variants for UI elements, opens a comparison board, collects structured multi-round feedback, and iterates rapidly [design-shotgun/SKILL.md:5-49]().
- **/design-html:** Produces production-quality Pretext-native HTML/CSS from approved mockups or plans, with dynamic layouts and minimal overhead [design-html/SKILL.md:5-33]().
- **/plan-design-review:** An interactive pre-implementation design evaluation covering hierarchy, typography, branding, and overall system integrity, with scoring and improvement suggestions.

### Conceptual Diagram: Design Concepts to Code Entities

```mermaid
graph TD
  subgraph NL["Natural Language"]
    A["'Visual inconsistency'"]
    B["'AI Slop Patterns'"]
    C["'Design System'"]
    H["'Design Variants & Feedback'"]
    I["'Interactive HTML Mockup'"]
  end

  subgraph CE["Code Entities"]
    DR[/design-review/]
    DC[/design-consultation/]
    DS["DESIGN.md"]
    DSG[/design-shotgun/]
    DH[/design-html/]
    PDR[/plan-design-review/]
  end

  A --> DR
  B --> DR
  C --> DC
  C --> DS
  H --> DSG
  I --> DH
  DR -- Reads --- DS
  DC -- Generates/Updates --- DS
  PDR -- Reviews --- DS
```

Sources: [design-review/SKILL.md:5-29](), [design-consultation/SKILL.md:5-51](), [design-shotgun/SKILL.md:5-49](), [design-html/SKILL.md:5-33](), [plan-design-review/SKILL.md:25-30]()

---

## Planning and Strategy Skills

### /autoplan

Orders and runs a sequential pipeline of plan reviews: CEO vision, Design, Engineering, and Developer Experience reviews. It implements six core decision principles for auto-deciding steps, deferring ambiguous design taste decisions to a final approval step. This creates a "taste-driven" gated final plan [autoplan/SKILL.md:27-33]().

### /office-hours

Provides two modes for product design and evaluation [office-hours/SKILL.md:54-57]():

- **Startup Mode:** Six forcing questions exposing demand reality, current status, specificity, narrowest wedge, observation, and future-fit.
- **Builder Mode:** Design thinking and brainstorming for new features, side projects, and hackathons. Saves resulting design docs.

### /codex

Wraps the OpenAI Codex CLI, providing a “200 IQ developer” perspective. Supports diff review gating, adversarial challenge mode, and consultative Q&A with session context and memory [codex/SKILL.md:24-26]().

### /plan-devex-review

An interactive developer experience planning tool with persona exploration, competitor benchmark analysis, friction identification, and design of “magical moments.” Operates in DX EXPANSION, DX POLISH, and DX TRIAGE scoring modes [plan-devex-review/SKILL.md:27-33]().

---

## Investigation and Safety Skills

### /investigate

A rigorous debugging skill with a strict "Iron Law": no code changes without root cause analysis. Implements four phases: investigate, analyze, hypothesize, and implement fixes [investigate/SKILL.md:62-68]().

### Session Safety: /guard, /freeze, /careful

- **/guard:** Enforces a set of behavioral guardrails restricting sensitive or risky operations during a session.
- **/freeze:** Protects files or directories against unintentional edits or writes; commonly used as pre-tool hooks during investigation [investigate/SKILL.md:22-32]().
- **/careful:** Paranoid pre-flight checks requiring explicit user confirmation before running certain tools or commands [careful/SKILL.md:1-20]().

### Knowledge Persistence: /learn

Records project-specific technical learnings, pitfalls, and architecture decisions in `learnings.jsonl`. This knowledge base is queried and summarized in preambles across skills, enhancing context and recall [plan-design-review/SKILL.md:100-106]().

---

## Deployment and Infrastructure Skills

### /land-and-deploy

Automates merging a completed PR, waiting for CI/CD pipelines, deploying to production, and verifying production health through canary checks. Takes over from `/ship` after PR creation [land-and-deploy/SKILL.md:23-26]().

### /setup-deploy

Prepares project deployment environments, configuring environment variables, CI secrets, and any necessary setup actions.

### /canary

Performs live monitoring post-deployment by connecting to the browsing daemon. Watches for console errors, regressions, and page failures, taking periodic visual snapshots and comparing against baseline [canary/SKILL.md:23-27]().

### /connect-chrome

Facilitates integration with a fully headed Chrome instance for advanced debugging and live inspection where headless automation is insufficient.

---

## System Maintenance: /gstack-upgrade

Handles the upgrade lifecycle of the `gstack` installation. Triggered manually or automatically upon detecting stale versions during skill preamble checks.

Workflow:

- Runs a `git fetch` followed by a hard reset to the latest remote commit.
- Runs the setup script for fresh install.
- Writes a marker file to record the upgrade event for runtime checks [gstack-upgrade/SKILL.md:1-15]().

### Upgrade Workflow Sequence

```mermaid
sequenceDiagram
    participant Preamble as SkillPreamble
    participant UpdateCheck as gstack-update-check
    participant Upgrade as /gstack-upgrade
    participant GitHub as GitHub/Remote

    Preamble->>UpdateCheck: Run check for updates
    UpdateCheck-->>Preamble: Returns update status
    Preamble->>Upgrade: Trigger upgrade if needed
    Upgrade->>GitHub: git fetch + reset --hard
    Upgrade->>Upgrade: Run setup script
    Upgrade->>Upgrade: Write upgrade marker file
```

Sources: [gstack-upgrade/SKILL.md:1-15](), [plan-design-review/SKILL.md:35-36]()

---

## Specialized Research and Analysis Skills

### /cso (Chief Security Officer Mode)

Runs infrastructure-first security audits. Scans for:

- Secrets and credential leaks.
- Dependency supply chain hygiene.
- CI/CD pipeline security.
- AI/LLM security considerations.
- Skill supply chain scanning.
- OWASP Top 10 vulnerabilities and STRIDE threat modeling.
- Active exploit verification.

Supports low-noise daily scans and monthly comprehensive audits with confidence gates to reduce noise and false positives [cso/SKILL.md:24-32]().

### /benchmark and /benchmark-models

Automates performance benchmarking:

- Runs benchmarks.
- Compares results against baselines.
- Tracks performance regressions or improvements.
- Supports a separate ML model benchmarking pipeline [benchmark/SKILL.md:1-20](), [benchmark-models/SKILL.md]().

### /document-release

Post-ship documentation synchronization skill. Reads project documentation, cross-references code diffs, builds a Diataxis coverage map for reference/tutorial/how-to/explanation docs, updates main docs (`README`, `ARCHITECTURE`, `CONTRIBUTING`, `CLAUDE.md`) to match shipped features, detects diagram drift, polishes changelog voice, cleans TODO lists, and optionally bumps project `VERSION` [document-release/SKILL.md:25-31]().

### /retro

Weekly engineering retrospective skill that analyzes git commit history, work patterns, code quality metrics, and shipping velocity trends. Produces team-aware reports including per-person contribution analysis, highlighting praise and growth areas. Utilizes `gbrain` queries over prior retrospectives, timelines, and recent learnings to enrich findings [retro/SKILL.md:42-46]().

---

## iOS Specific Skills

The iOS skill suite manages device testing, QA, and state synchronization for iOS projects:

- **/ios-qa:** Full QA testing harness operating with real iOS devices through the iOS QA daemon [ios-qa/SKILL.md]().

- **/ios-fix:** Applies bug fixes to iOS projects driven by QA results.

- **/ios-design-review:** Visual and UX design review specialized for iOS UI elements.

- **/ios-clean:** Code cleanup and refactoring workflows targeted for iOS apps.

- **/ios-sync:** Synchronizes state and device status between the iOS QA daemon and the main `gstack` process [ios-fix/SKILL.md](), [ios-design-review/SKILL.md](), [ios-clean/SKILL.md](), [ios-sync/SKILL.md]().

---

# Summary Diagram: Skills Bridging Natural Language to Code Entities

```mermaid
graph TB
  subgraph NL["Natural Language Space"]
    qa_trigger["'test site', 'find bugs', 'QA'"]
    design_trigger["'design audit', 'brand guidelines', 'visual polish'"]
    plan_trigger["'brainstorm', 'DX review', 'auto plan'"]
    investigation_trigger["'debug', 'root cause analysis', 'fix bug'"]
    deploy_trigger["'merge and deploy', 'canary check', 'connect chrome'"]
    maintenance_trigger["'upgrade gstack'"]
    ios_trigger["'iOS QA', 'fix iOS', 'iOS sync'"]
    security_trigger["'security audit', 'OWASP', 'CSO review'"]
  end

  subgraph CE["Code Entity Space"]
    qa[/qa]
    qa_only[/qa-only]
    design_review[/design-review]
    design_consultation[/design-consultation]
    design_shotgun[/design-shotgun]
    design_html[/design-html]
    plan_design_review[/plan-design-review]
    autoplan[/autoplan]
    office_hours[/office-hours]
    codex[/codex]
    plan_devex_review[/plan-devex-review]
    investigate[/investigate]
    guard[/guard]
    freeze[/freeze]
    careful[/careful]
    checkpoint[/checkpoint]
    learn[/learn]
    land_and_deploy[/land-and-deploy]
    canary[/canary]
    connect_chrome[/connect-chrome]
    gstack_upgrade[/gstack-upgrade]
    cso[/cso]
    benchmark[/benchmark]
    benchmark_models[/benchmark-models]
    document_release[/document-release]
    retro[/retro]
    ios_qa[/ios-qa]
    ios_fix[/ios-fix]
    ios_design_review[/ios-design-review]
    ios_clean[/ios-clean]
    ios_sync[/ios-sync]
  end

  qa_trigger --> qa
  qa_trigger -.-> qa_only
  design_trigger --> design_review
  design_trigger --> design_consultation
  design_trigger --> design_shotgun
  design_trigger --> design_html
  design_trigger --> plan_design_review
  plan_trigger --> autoplan
  plan_trigger --> office_hours
  plan_trigger --> codex
  plan_trigger --> plan_devex_review
  investigation_trigger --> investigate
  investigation_trigger --> freeze
  investigation_trigger --> guard
  investigation_trigger --> careful
  plan_trigger --> checkpoint
  plan_trigger --> learn
  deploy_trigger --> land_and_deploy
  deploy_trigger --> canary
  deploy_trigger --> connect_chrome
  maintenance_trigger --> gstack_upgrade
  security_trigger --> cso
  deploy_trigger --> benchmark
  deploy_trigger --> benchmark_models
  design_trigger --> document_release
  plan_trigger --> retro
  ios_trigger --> ios_qa
  ios_trigger --> ios_fix
  ios_trigger --> ios_design_review
  ios_trigger --> ios_clean
  ios_trigger --> ios_sync
```

---

# Conclusion

The additional skills in `gstack` provide comprehensive support across software quality assurance, design discipline, strategic planning, debugging rigor, deployment workflows, maintenance, specialized security analysis, and mobile development. Each skill is finely scoped for its domain, implements structured workflows backed by automation and AI, and integrates tightly with the overall `gstack` architecture for proactive and interactive assistance.

---

**Sources:**  
[qa/SKILL.md:1-33](), [qa-only/SKILL.md:1-27](), [design-review/SKILL.md:1-31](), [design-consultation/SKILL.md:1-53](), [design-shotgun/SKILL.md:1-49](), [design-html/SKILL.md:1-33](), [plan-design-review/SKILL.md:25-30,100-106](), [office-hours/SKILL.md:5-57](), [autoplan/SKILL.md:1-33](), [codex/SKILL.md:24-26](), [plan-devex-review/SKILL.md:27-33](), [investigate/SKILL.md:62-68,22-32](), [careful/SKILL.md:1-20](), [freeze/SKILL.md:1-20](), [guard/SKILL.md:1-20](), [land-and-deploy/SKILL.md:23-26](), [setup-deploy/SKILL.md](), [gstack-upgrade/SKILL.md:1-15](), [cso/SKILL.md:24-32](), [benchmark/SKILL.md:1-20](), [benchmark-models/SKILL.md](), [document-release/SKILL.md:25-31](), [retro/SKILL.md:42-46](), [ios-qa/SKILL.md](), [ios-fix/SKILL.md](), [ios-design-review/SKILL.md](), [ios-clean/SKILL.md](), [ios-sync/SKILL.md]()

---

# Page: Browse Infrastructure

# Browse Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



The browse infrastructure is a persistent daemon system that powers the `/browse` skill. It provides sub-second latency for browser automation by maintaining a long-lived Chromium instance controlled via a high-level command API.

**Scope**: This page provides a technical overview of the system architecture and components. For in-depth documentation, see the child pages: [System Architecture](#4.1), [CLI Component](#4.2), [Server Component](#4.3), [Browser Manager](#4.4), [Command Handlers](#4.5), [Snapshot System](#4.6), [State & Persistence](#4.7), [Design Binary](#4.8), [Chrome Extension](#4.9), [iOS QA Daemon](#4.10), and [Remote Access & Pair Agent](#4.11).

## Architecture Overview

The browse infrastructure uses a **client-server architecture** where the CLI acts as a thin client talking to a persistent Bun HTTP server. The daemon manages a Playwright-controlled headless Chromium instance to execute commands efficiently.

### System Components and Data Flow

This diagram bridges the natural language concepts with their code entity implementations:

```mermaid
graph TB
    subgraph "CLI Component [browse/src/cli.ts]"
        CLI_Bin["browse CLI Binary"] --> readState["readState() from .gstack/browse.json"]
        CLI_Bin --> startServer["startServer (spawn server)"]
        CLI_Bin --> isServerHealthy["isServerHealthy (HTTP health probe)"]
        CLI_Bin --> sendCommand["sendCommand (HTTP POST)"]
    end

    subgraph "Server Component [browse/src/server.ts]"
        BunServe["Bun.serve HTTP Server"] --> buildFetchHandler["buildFetchHandler (token validation, routing)"]
        buildFetchHandler --> handleRead["handleReadCommand"]
        buildFetchHandler --> handleWrite["handleWriteCommand"]
        buildFetchHandler --> handleMeta["handleMetaCommand"]
        buildFetchHandler --> activeShutdown["activeShutdown (lifecycle management)"]
        buildFetchHandler --> initRegistry["initRegistry (token-registry.ts)"]
    end

    subgraph "Browser Manager [browse/src/browser-manager.ts]"
        BrowserManagerClass["BrowserManager Class"] --> BrowserProcess["Chromium Playwright Browser"]
        BrowserManagerClass --> tabSessionsMap["tabSessions (TabSession instances)"]
        BrowserManagerClass --> handleDisconnect["handleChromiumDisconnect (crash handling)"]
    end

    subgraph "State & Persistence"
        StateFile["State File: .gstack/browse.json"] --- DiskStorage["Disk"]
        LogFiles["Log files: .gstack/browse-{console,network,dialog}.log"] --- DiskStorage
    end

    sendCommand --> BunServe
    handleWrite --> BrowserManagerClass
    handleRead --> BrowserManagerClass
    handleMeta --> BrowserManagerClass
    BrowserProcess --> ChromiumProcess["Chromium Process"]
    ChromiumProcess --> Buffers["Console/Network/Dialog Buffers"]
    Buffers --> LogFiles
```

**Sources**:
[browse/src/server.ts:1-14]()
[browse/src/cli.ts:1-10]()
[BROWSER.md:144-162]()
[browse/src/browser-manager.ts:1-16]()
[browse/src/server.ts:101-108]()
[browse/src/server.ts:126-128]()

## Core Design Principles

### 1. Persistent Daemon Model

To eliminate the overhead of launching Chromium per command (3–5 seconds), gstack employs a long-lived Chromium daemon managed by Bun.

- **Sub-second Latency**: Subsequent commands after startup take ~100-200ms on average [BROWSER.md:7-7]().
- **State Persistence**: Cookies, localStorage, and open tabs persist across commands and sessions [browse/src/server.ts:10-14](), [BROWSER.md:62-62]().
- **Lifecycle Management**: The daemon auto-starts when the first command is issued and shuts down after an idle timeout (`BROWSE_IDLE_TIMEOUT`, default 30 minutes) [browse/src/server.ts:8-8](). The CLI component handles the `startServer` logic, including health checks and version mismatch detection [browse/src/cli.ts:2-7]().

This model enables fast, interactive browser automation tightly coupled with Claude Code agents.

For implementation details, see [System Architecture](#4.1).

**Sources**:
[browse/src/server.ts:1-14]()
[browse/src/cli.ts:2-7]()
[BROWSER.md:76-84]()

### 2. Ref-Based Element Selection (Snapshot System)

Rather than relying on brittle CSS selectors, the system uses a robust ref-based approach:

- **Accessibility Tree Parsing**: The `snapshot` command triggers Playwright's `ariaSnapshot()` to extract the accessibility tree from the page [browse/src/snapshot.ts:5-11]().
- **Stable Refs**: Elements receive sequential refs like `@e1`, `@e2`, allowing commands like `click @e3` to precisely identify elements [browse/src/snapshot.ts:6-7]() and [browse/src/browser-manager.ts:23-23]().
- **Locator Mapping**: Each `TabSession` stores a map from refs to Playwright Locators, enabling interaction by ref rather than selectors [browse/src/browser-manager.ts:23-23]().
- **Snapshot Flags**: Various flags support filtering (e.g., `-i` for interactive elements), scoping, and annotated screenshots [browse/src/snapshot.ts:36-72]().

This system makes writing automation robust, reproducible, and auditable.

For details, see [Snapshot System](#4.6).

**Sources**:
[browse/src/snapshot.ts:5-11]()
[browse/src/browser-manager.ts:23-23]()
[browse/src/server.ts:29-29]()
[BROWSER.md:49-50]()

### 3. Security and Isolation

The infrastructure enforces strong sandboxing and scoped access:

- **Bearer Token Authentication**: All client commands require bearer tokens validated via a token registry, initialized by `initRegistry` [browse/src/server.ts:32-37](), [browse/src/server.ts:126-128]().
- **Sanitization**: Outputs pass through `stripLoneSurrogates` to strip lone UTF-16 surrogates that cause JSON parsing errors downstream (notably for Anthropic APIs) [browse/src/server.ts:78-95]().
- **File Path Validation**: File writes and reads are restricted to `SAFE_DIRECTORIES` to prevent unauthorized file system access [browse/src/meta-commands.ts:13-13](), [browse/src/read-commands.ts:16-16](), [browse/src/write-commands.ts:13-13]().
- **Multi-Workspace Isolation**: Projects use distinct state files and ports for daemon instances, enabling concurrent isolated sessions [browse/src/server.ts:11-13]().

These measures protect users from data leakage, unauthorized writes, and injection attacks.

For details, see [State & Persistence](#4.7).

**Sources**:
[browse/src/server.ts:78-95]()
[browse/src/meta-commands.ts:13-13]()
[browse/src/read-commands.ts:16-16]()
[browse/src/write-commands.ts:13-13]()
[browse/src/server.ts:11-13]()
[browse/src/server.ts:32-37]()
[browse/src/server.ts:126-128]()

## Component Overview

| Component | Primary Files | Role |
|---|---|---|
| **CLI Component** | `browse/src/cli.ts` | Thin client; manages daemon lifecycle, dispatches commands over HTTP. |
| **Server Component** | `browse/src/server.ts` | Bun HTTP server; handles auth, routes commands, manages logs & shutdown |
| **Browser Manager** | `browse/src/browser-manager.ts` | Controls Playwright lifecycle, contexts, pages, tabs, and sessions. |
| **Command Handlers** | `browse/src/read-commands.ts`, `write-commands.ts`, `meta-commands.ts` | Implements the logic for all reading, writing, and meta commands (~70+). |
| **Snapshot System** | `browse/src/snapshot.ts` | Accessibility-based ref assignment, returning structured snapshots. |
| **State & Persistence** | `browse/src/buffers.ts`, `browse/src/config.ts` | Manages circular buffers for console, network, and dialog capture; persists state files. |
| **Design Binary** | Handled via `$D` design binary | AI-powered UI mockups and design workflows. |
| **Chrome Extension** | Browser extension enabling headed mode side panel UI | Renders overlays, activity feeds, sidebar integration for headed mode. |
| **iOS QA Daemon** | Mac-side UX and USB tunnel for real device bridge | Connects AI agents to real iOS devices over USB CoreDevice tunnels. |
| **Remote Access & Pair Agent** | `browse/src/server.ts`, `browse/src/cli.ts`, `browse/src/token-registry.ts` | Manages secure remote access via tunnels and the `/pair-agent` workflow. |

**Sources**:
[browse/src/server.ts:15-31]()
[browse/src/commands.ts:22-22]()
[browse/src/browser-manager.ts:1-16]()
[browse/src/server.ts:32-37]()
[browse/src/cli.ts:24-24]()

## Command Execution Flow

This sequence diagram illustrates a typical `/browse` command, e.g., `click @e3`, flowing through the system components:

```mermaid
sequenceDiagram
    participant Claude as "Claude (User / Bash Tool)"
    participant CLI as "browse CLI (browse/src/cli.ts)"
    participant Server as "Bun Server (browse/src/server.ts)"
    participant BM as "BrowserManager (browse/src/browser-manager.ts)"
    participant Chromium as "Playwright / Chromium"

    Claude->>CLI: spawn "browse click @e3"
    CLI->>CLI: readState() (.gstack/browse.json)
    CLI->>CLI: ensureServer() (starts server if needed, health checks)
    CLI->>Server: POST /command (with Auth Token)
    Server->>Server: buildFetchHandler (validates token via validateScopedToken)
    Server->>Server: Dispatches to handleWriteCommand (for 'click')
    Server->>BM: getActiveSession()
    BM-->>Server: TabSession
    Server->>Chromium: execute click via Playwright API
    Chromium-->>Server: success response
    Server-->>CLI: 200 OK "Clicked @e3"
    CLI-->>Claude: stdout "Clicked @e3"
```

This flow reflects the thin client → persistent server model optimized for responsiveness and scalable multi-agent control.

**Sources**:
[browse/src/cli.ts:1-10]()
[browse/src/server.ts:15-22]()
[browse/src/server.ts:101-108]()
[browse/src/server.ts:32-37]()
[browse/src/write-commands.ts:132-137]()
[BROWSER.md:144-162]()

---

### Next Steps

- Understand the daemon internals and lifecycle in the [System Architecture](#4.1).
- Explore command categories in detail via [Command Handlers](#4.5).
- Learn about accessibility-based refs in [Snapshot System](#4.6).
- Delve into long-term state, logs, and persistence in [State & Persistence](#4.7).
- See advanced UI workflows with the [Design Binary](#4.8).
- Integrate headed mode with the [Chrome Extension](#4.9).
- For iOS device automation details, see [iOS QA Daemon](#4.10).
- Discover how remote access and agent pairing work in [Remote Access & Pair Agent](#4.11).

**Sources Summary**:
[browse/src/server.ts]()
[browse/src/browser-manager.ts]()
[browse/src/cli.ts]()
[BROWSER.md]()
[browse/src/snapshot.ts]()
[browse/src/meta-commands.ts]()
[browse/src/commands.ts]()
[browse/src/read-commands.ts]()
[browse/src/write-commands.ts]()
[browse/src/token-registry.ts]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [BROWSER.md](BROWSER.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>





This document explains the architectural design of gstack's browse subsystem, focusing on its **persistent daemon architecture**, client-server model, key design decisions including why Bun was chosen, the command flow from CLI to Chromium, port and state file management, and the dual-listener (local and tunnel) model for security and multi-host support. The browse subsystem forms the core browser automation layer that powers the `/browse` skill and many other cognitive modes.

For detailed implementation of core components, see:
- CLI implementation: [4.2 CLI Component]()
- Server implementation: [4.3 Server Component]()
- Browser lifecycle: [4.4 Browser Manager]()
- Command handlers: [4.5 Command Handlers]()
- Snapshot system: [4.6 Snapshot System]()
- State & persistence: [4.7 State & Persistence]()

---

## Architectural Pattern

gstack's browse subsystem is designed as a **persistent daemon model** featuring a thin CLI client that communicates over HTTP with a long-running server managing Chromium instances via Playwright. This design is explicitly intended to optimize for **performance, state persistence, and developer ergonomics**.

The flow is:

1. CLI binary reads the local state file `.gstack/browse.json` to locate the running server’s port, PID, and auth token.
2. If no server is running or stale, CLI launches the HTTP server as a background process.
3. CLI sends commands as HTTP POST requests with bearer token authentication.
4. Server dispatches these commands to Playwright APIs driving a persistent Chromium browser context.
5. Chromium operates headlessly or with a visible window (headed mode).
6. State is persisted between commands, preserving cookies, localStorage, tabs, and sessions.
7. Server auto-shuts down after a configurable idle timeout (default 30 minutes).

This amortizes the heavy startup cost of launching Chromium (~3-5 seconds cold) over many short commands (~100-200ms each), enabling a fluid AI-powered browser interaction experience.

### System Diagram: Browse Subsystem Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["browse CLI<br/>(compiled binary)"]
        resolveServerScript["resolveServerScript()"]
        ensureServer["ensureServer()"]
        sendCommand["sendCommand()"]
        readState["readState()"]
    end
    
    subgraph "State Coordination"
        StateFile["STATE_FILE (.gstack/browse.json)"]
        isProcessAlive["isProcessAlive(pid)"]
        HealthCheck["GET /health"]
    end
    
    subgraph "Server Layer"
        HTTPServer["Bun.serve()<br/>localhost:port"]
        validateAuth["validateAuth()"]
        handleCommand["handleCommandInternal()"]
        BrowserManager["BrowserManager"]
        flushInterval["setInterval(flushBuffers, 1000ms)"]
        idleTimer["setInterval(idleTimeoutCheck, 60s)"]
    end
    
    subgraph "Execution Layer"
        Playwright["Playwright API"]
        Chromium["Chromium (headless or headed)"]
    end
    
    CLI --> resolveServerScript
    resolveServerScript --> ensureServer
    ensureServer --> readState
    readState --> StateFile
    ensureServer --> isProcessAlive
    ensureServer --> HealthCheck
    ensureServer --> sendCommand
    
    sendCommand --> HTTPServer
    HTTPServer --> validateAuth
    validateAuth --> handleCommand
    handleCommand --> BrowserManager
    BrowserManager --> Playwright
    Playwright --> Chromium
    
    HTTPServer -.writes.-> StateFile
    
    Chromium -.crash.-> BrowserManager
    BrowserManager -.exit.-> StateFile
```
Sources:
- [browse/src/cli.ts:1-10]()
- [browse/src/server.ts:1-14]()
- [BROWSER.md:74-83]()

---

## Design Rationale

| Design Decision        | Description & Rationale                                                                                                                          |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| **Persistent Daemon** | Runs one long-lived Chromium instance, avoiding startup overhead on every command. This preserves state (cookies, tabs, login sessions) and delivers fast (~100-200ms) response times after first launch (~3s). The daemon auto-shutdowns after idle timeout to free resources. |
| **Bun Runtime**       | Bun was chosen because it: <br/>1) Produces a single compiled binary, simplifying installs to `~/.claude/skills/` with no Node.js modules to manage.<br/>2) Has native SQLite support to allow direct reading of Chromium's SQLite cookie store without native addons.<br/>3) Runs TypeScript natively for rapid development and debugging.<br/>4) Provides a built-in lightweight HTTP server (`Bun.serve`) ideal for the small set of routes handled. <br/>The bottleneck is always Chromium, so Bun’s performance edge is a bonus. |
| **Bearer Token Auth** | Each server session generates a random UUID token used as a bearer token. This prevents other local processes from hijacking the browser during localhost HTTP communication. The token is securely managed in `.gstack/browse.json`. |
| **Fail-Fast on Crash**| Chromium crash events cause the server to exit immediately with a nonzero code. The CLI detects the dead server by health-check failure and auto-restarts it on next invocation. This avoids hidden failures and corrupted state. |
| **State File Coordination**| CLI and server synchronize via a JSON state file `.gstack/browse.json` containing `pid`, `port`, `token`, `startTime`, and `binaryVersion`. The use of a random port (10000-60000) and project-local `.gstack` enables multiple parallel workspaces to coexist without conflict. |
| **Windows Fallback**  | On Windows, Bun's handling of Chromium's broken pipes is unreliable. A `server-node.mjs` Node.js fallback binary is bundled and invoked instead to maintain Windows support robustly. |
| **Unicode Sanitization** | Browsed page contents may contain lone UTF-16 surrogates causing downstream JSON parsing failures. All output strings from the server sanitize such lone surrogates to replacement characters, ensuring stable JSON and text encoding compatibility. |
Sources:
- [browse/src/cli.ts:81-88]()
- [browse/src/server.ts:1-14]()
- [browse/src/server.ts:85-98]()
- [browse/src/browser-manager.ts:1-60]()
- [browse/src/config.ts:53-79]()

---

## Component Interaction & Request Flow

The browse workflow involves the interaction of multiple components, orchestrated for security, performance, and state consistency.

### Command Execution Flow (sequence diagram with code entities)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "browse CLI"
    participant resolve as "resolveServerScript()"
    participant ensure as "ensureServer()"
    participant StateFile as ".gstack/browse.json"
    participant SpawnServer as "spawn server process"
    participant Server as "Bun.serve() daemon"
    participant validate as "validateAuth()"
    participant dispatch as "handleCommandInternal()"
    participant Router as "handleReadCommand(), handleWriteCommand(), handleMetaCommand()"
    participant BM as "BrowserManager"
    participant Chromium as "Chromium (headless/headed)"
    
    User->>CLI: runs `$B goto https://example.com`
    CLI->>resolve: Locate `server.ts` file
    resolve-->>CLI: Path to server script
    CLI->>ensure: Start or connect to server
    ensure->>StateFile: readState()
    
    alt No server running or stale PID
        StateFile-->>ensure: null or dead process
        ensure->>SpawnServer: Launch server (`bun run server.ts`)
        SpawnServer->>Server: start Bun HTTP server
        Server->>BM: BrowserManager.launch()
        BM->>Chromium: Launch Chromium instance
        Server->>StateFile: write {pid, port, token} atomically
    end
    
    StateFile-->>ensure: valid server info
    ensure->>Server: GET /health
    Server-->>ensure: 200 OK, status=healthy
    
    ensure-->>CLI: server state info
    
    CLI->>Server: POST /command with Authorization bearer token and JSON {cmd, args}
    Server->>validate: Check token validity
    validate-->>Server: token valid
    Server->>dispatch: Route request by command type
    dispatch->>Router: Run specific command handler
    Router->>BM: Execute browser API calls
    BM->>Chromium: Playwright calls
    Chromium-->>BM: Result
    BM-->>Router: Command result string
    dispatch-->>Server: Command output
    Server-->>CLI: HTTP response body
    
    CLI-->>User: stdout prints command output
```
Sources:
- [browse/src/cli.ts:26-56]()
- [browse/src/cli.ts:124-135]()
- [browse/src/server.ts:16-19]()
- [browse/src/browser-manager.ts:149-180]()

---

## State File Format & Usage

The persistent daemon uses a project-local state file `.gstack/browse.json` to record essential data required for CLI-server coordination and multi-workspace isolation.

### Structure of `.gstack/browse.json`

| Field          | Type     | Description                                                   |
|----------------|----------|---------------------------------------------------------------|
| `pid`          | number   | Process ID of the server for liveness checks                  |
| `port`         | number   | TCP port on localhost where server accepts HTTP requests      |
| `token`        | string   | Random UUID bearer token for request authentication           |
| `startedAt`    | string   | Server start timestamp (ISO 8601 format)                      |
| `binaryVersion`| string   | Git commit SHA of the running binary for auto-restart control |
| `mode`         | string   | 'launched' or 'headed' indicating browser launch mode         |
| `configHash`   | string   | Hash of (proxyUrl + headed flag) for daemon-mismatch check    |
| `xvfbPid`      | number   | Xvfb child PID for cleanup on disconnect                      |
| `xvfbStartTime`| number   | Xvfb process start time                                       |
| `xvfbDisplay`  | string   | Xvfb display string (e.g., ':99')                             |
| `chromiumPid`  | number   | Launched-Chromium identity for post-stop reaping              |
| `chromiumStartTime`| string   | Chromium process start time                                   |

### State File Coordination and Liveness Checks

The CLI uses:

- `isProcessAlive(pid)` OS signal check to test process existence
- HTTP GET `/health` endpoint check to confirm server responsiveness
- Version checksum mismatch detection to kill stale server versions and spawn fresh servers

### Diagram: State Coordination Mapping

```mermaid
graph LR
    subgraph "State File Content"
        pid["pid: number"]
        port["port: number"]
        token["token: string"]
        startedAt["startedAt: ISO timestamp"]
        binaryVersion["binaryVersion: string"]
        mode["mode: 'launched' | 'headed'"]
        configHash["configHash: string"]
        xvfbPid["xvfbPid: number"]
        xvfbStartTime["xvfbStartTime: number"]
        xvfbDisplay["xvfbDisplay: string"]
        chromiumPid["chromiumPid: number"]
        chromiumStartTime["chromiumStartTime: string"]
    end
    
    subgraph "CLI Logic"
        isProcessAlive["isProcessAlive(pid)"]
        HealthCheck["GET /health"]
        AuthHeader["Authorization: Bearer token"]
        VersionCheck["Compare binaryVersion → restart if mismatch"]
    end
    
    subgraph "Server Lifecycle"
        WriteState["writeFileSync() mode 0o600"]
        RemoveState["unlinkSync() on shutdown"]
        CrashExit["process.exit(1) on crash"]
    end

    pid --> isProcessAlive
    port --> HealthCheck
    port --> AuthHeader
    token --> AuthHeader
    binaryVersion --> VersionCheck

    WriteState -.-> pid
    WriteState -.-> port
    WriteState -.-> token
    WriteState -.-> mode
    WriteState -.-> configHash
    WriteState -.-> xvfbPid
    WriteState -.-> xvfbStartTime
    WriteState -.-> xvfbDisplay
    WriteState -.-> chromiumPid
    WriteState -.-> chromiumStartTime

    RemoveState -.-> pid
    CrashExit -.-> pid
```
Sources:
- [browse/src/cli.ts:92-106]()
- [browse/src/cli.ts:124-138]()
- [browse/src/config.ts:53-79]()

---

## Authentication Model: Bearer Token Flow

To secure the local HTTP interface, gstack uses a **bearer token authentication** scheme with tokens rotated on each server start.

- Upon server launch, a random 16+ character token is generated (`crypto.randomUUID()` sanitized).
- The token is saved in `.gstack/browse.json`.
- Incoming requests must provide an `Authorization: Bearer <token>` header.
- Token validation supports both **root tokens** and **scoped tokens** (e.g., for pair-agent tunnels).
- Scoped tokens are limited in command scope and lifespan for security.
- Unauthorized or missing tokens receive HTTP 401 responses.

### Diagram: Authentication Flow

```mermaid
graph TB
    subgraph "Server Startup"
        GenToken["crypto.randomUUID()"]
        SanitizedToken["sanitizeAuthToken()"]
        InitRegistry["initRegistry(cfg.authToken)"]
    end
    
    subgraph "CLI Request"
        ReadState["readState()"]
        AuthHeader["Authorization: Bearer {token}"]
    end
    
    subgraph "Server Validation"
        ValidateAuth["validateAuth(req)"]
        CheckRoot["isRootToken(token)"]
        CheckScoped["validateScopedToken(token)"]
    end
    
    subgraph "Response"
        Pass["200 OK"]
        Fail["401 Unauthorized"]
    end
    
    GenToken --> SanitizedToken
    SanitizedToken --> InitRegistry
    AuthHeader --> ValidateAuth
    ValidateAuth --> CheckRoot
    CheckRoot -->|"valid"| Pass
    CheckRoot -->|"invalid"| CheckScoped
    CheckScoped -->|"valid"| Pass
    CheckScoped -->|"invalid"| Fail
```
Sources:
- [browse/src/server.ts:131-136]()
- [browse/src/server.ts:33-37]()
- [browse/src/server.ts:119-123]()

---

## Multi-Workspace & Port Management

The daemon spawns its HTTP server on a **random port between 10000 and 60000** selected at startup. This range:

- Minimizes port conflicts for multiple simultaneous gstack workspaces or conductors running on the same machine.
- Enables zero-configuration multi-workspace isolation.

Users may override this port with the environment variable `BROWSE_PORT` mainly for debugging or advanced orchestration needs.

The server writes the port value to the state file so the CLI can target it on subsequent requests.

### Diagram: Port Selection

```mermaid
graph TB
    subgraph "Environment"
        EnvBROWSEPORT["BROWSE_PORT env var"]
    end
    subgraph "Port Selection"
        CheckEnv["Is BROWSE_PORT set?"]
        UseEnvPort["Use BROWSE_PORT"]
        GenerateRandomPort["Random port 10000-60000"]
    end
    subgraph "State File"
        StateFilePort["port saved in .gstack/browse.json"]
    end
    
    EnvBROWSEPORT --> CheckEnv
    CheckEnv -->|Yes| UseEnvPort
    CheckEnv -->|No| GenerateRandomPort
    
    UseEnvPort --> StateFilePort
    GenerateRandomPort --> StateFilePort
```
Sources:
- [browse/src/server.ts:13]()
- [browse/src/config.ts:53-79]()
- [browse/src/server.ts:109-111]()

---

## CLI → HTTP → Chromium Flow

The user interacts primarily with the `browse` **CLI binary** wrapped as `$B`. The CLI responsibility includes:

- Reading `.gstack/browse.json` to determine server location and token.
- Starting the server if missing or unhealthy.
- Sending commands over HTTP POST `/command`.
- Printing plain text results to stdout.

The server:

- Validates the bearer token.
- Dispatches requests via `handleCommandInternal()` to one of the three command handler categories (`read-commands.ts`, `write-commands.ts`, `meta-commands.ts`).
- Forwards instructions to the `BrowserManager` which drives Chromium via Playwright.
- Sanitizes output (e.g., strips lone UTF-16 surrogates).
- Returns plaintext responses for consumption by `$B`.

This layered approach isolates network requests, authentication, command parsing, and browser automation neatly.

---

## Dual-Listener Architecture for Tunnel Security

Starting from version v1.6.0.0, gstack supports exposing the daemon to remote agents (pair-agents) over an ngrok tunnel. For security, the daemon binds **two distinct HTTP listeners**:

| Listener            | Binding                     | Purpose                                                                        |
|---------------------|-----------------------------|--------------------------------------------------------------------------------|
| **Local Listener**   | Always on `127.0.0.1:LOCAL_PORT` | Serves `/health`, `/cookie-picker`, `/refs`, and the full unlimited command set. Only accessible locally. |
| **Tunnel Listener**  | Lazy bind on `127.0.0.1:TUNNEL_PORT` | Activated on `/tunnel/start` with ngrok forwarding. Serves a restricted allowlist (`/connect`, `/command` limited), no root tokens allowed. Isolated from local listener routes by port separation. |

This **physical port separation** ensures tunnel callers cannot access sensitive debugging or authentication endpoints, preventing root token leaks or attack surfaces present in prior versions where all listeners shared a socket.

### Endpoint Access Matrix

| Endpoint           | Local Listener       | Tunnel Listener               | Notes                                         |
|--------------------|---------------------|------------------------------|-----------------------------------------------|
| GET `/health`        | Public (local only)   | 404                          | Used for bootstrap & CLI health checking     |
| POST `/command`      | Bearer (root or scoped) | Scoped tokens only (allowlist) | Tunnel commands restricted for security      |
| POST `/connect`      | Public (rate-limited) | Public (rate-limited)          | Setup-key exchange for pairing                |
| `/cookie-picker`    | Public (local only)   | 404                          | Security sensitive information                |
| POST `/tunnel/start`| Root only            | 404                          | Control tunnel lifecycle                       |

This port model provides guaranteed isolation beyond header heuristics, which are unreliable with ngrok or proxies.
Sources:
- [browse/src/server.ts:85-135]()
- [ARCHITECTURE.md:20-110]()

---

## Summary

The system architecture of gstack's browse subsystem emphasizes a tightly integrated, persistent headless Chromium daemon controlled via a lightweight CLI over localhost HTTP. Key features include:

- Use of Bun for native SQLite and compiled binaries for deployment ease.
- Persistent browser state in a long-running server process with coordinated lifecycle.
- Secure communication via secret bearer tokens saved in a project-local state file.
- Automatic server restarts on crash or binary update.
- Random port selection for seamless multi-workspace use.
- Dual-listener HTTP server architecture for local and remote agent separation.
- Command handler routing enabling clear separation of read, write, and meta commands.
- Unicode sanitization to ensure robust downstream LLM compatibility.

Together, these design choices enable sub-second browser command latency and seamless integration with Claude Code, making the `/browse` skill highly responsive, secure, and reliable.

---

# Appendix: Key Class and Function References

| Component              | Code Entity                     | Role                                                   |
|------------------------|--------------------------------|--------------------------------------------------------|
| CLI                    | `resolveServerScript()`<br/>`ensureServer()`<br/>`sendCommand()` | Determines server path, starts server if needed, sends commands. |
| Server HTTP dispatcher | `Bun.serve()`, `handleCommandInternal()` | Routes incoming HTTP commands to appropriate handlers. |
| Browser lifecycle      | `BrowserManager` class         | Manages Chromium lifecycle, context recreation, tab sessions. Handles Chromium crash detection and exit. |
| Command handlers       | `handleReadCommand()`<br/>`handleWriteCommand()`<br/>`handleMetaCommand()` | Process read/write/meta category commands respectively. |
| State management       | `resolveConfig()`, `readState()`, state file writes | Manage project-specific state file and directory coordination. |
| Token management       | `validateAuth()`, `initRegistry()`, `sanitizeAuthToken()` | Bearer token generation, validation, scoped token management. |
Sources:
- [browse/src/cli.ts:1-90]()
- [browse/src/server.ts:1-14]()
- [browse/src/server.ts:119-136]()
- [browse/src/browser-manager.ts:1-180]()
- [browse/src/read-commands.ts]()
- [browse/src/write-commands.ts]()
- [browse/src/meta-commands.ts]()

---

# End of System Architecture (4.1)

---

# Page: CLI Component

# CLI Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/bin/remote-slug](browse/bin/remote-slug)
- [browse/src/audit.ts](browse/src/audit.ts)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/config.ts](browse/src/config.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/url-validation.ts](browse/src/url-validation.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/browser-manager-custom-chromium.test.ts](browse/test/browser-manager-custom-chromium.test.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/config.test.ts](browse/test/config.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [browse/test/server-no-import-side-effects.test.ts](browse/test/server-no-import-side-effects.test.ts)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the `browse` CLI component of gstack. The CLI acts as a thin client interface to the persistent browser daemon, performing server lifecycle management, command dispatch, and robust error handling. It covers vital functions such as `ensureServer`, `sendCommand`, process locking to avoid concurrency conflicts, health probing for server responsiveness, proxy/headed flags, and the pair-agent remote agent pairing ceremony for secured tunneling.

The intention is to fully detail the CLI's architecture, implementation, core functions, data flow, and its interactions with other components such as the server daemon, providing a solid foundation for developers integrating or extending the browse subsystem.

**Sources:** [browse/src/cli.ts:1-90](), [browse/src/cli.ts:92-170](), [browse/src/cli.ts:215-403]()



---

## Overview

The `browse` CLI is a minimal, stateless binary designed for speed and simplicity. It functions as the sole gateway to the persistent Chromium daemon, forwarding user commands as HTTP POST requests authenticated with a bearer token. Its primary responsibility is ensuring the server process is up, healthy, and version-consistent before sending commands. The CLI reads a project-specific state file `.gstack/browse.json` to obtain the server's PID, port, and authentication token.

### Key Features

- **Server Discovery and Startup:** Automatically detects if the server is running by examining the state file and live process status; if not found or unhealthy, it spawns a new background server process.
- **Version Consistency:** Checks if the server's binary version matches the CLI's own version and restarts the server if mismatched.
- **Health Probing:** Uses the HTTP `/health` endpoint to confirm server responsiveness.
- **Authentication:** Uses a UUID token stored in the state file for Bearer Token HTTP authentication.
- **Error Handling:** Retries on authentication failure, cleans up legacy state files, handles race conditions, and uses process locks to serialize Chromium profile access.
- **Platform Compatibility:** Has Windows-specific logic involving a Node.js server bundle (`server-node.mjs`) because Bun's spawn has issues on Windows.
- **Proxy and Headed Mode:** Supports launching the server with proxy and headed Chromium flags, tracking a config hash for daemon consistency.
- **Pair-Agent Pairing Ceremony:** Supports the secure remote pairing workflow for controlling the daemon over an ngrok tunnel.

### Natural Language to Code Mapping

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        CLI["browse CLI Command"]
        StateFile[".gstack/browse.json (State File)"]
        Server["Persistent browse Server"]
        HTTP["HTTP POST / Command Delivery"]
        Token["Bearer Token Authentication"]
        HealthCheck["Health Check /health endpoint"]
        VersionCheck["Binary Version Matching"]
        ProcessLock["Chromium Profile Process Locking"]
        PairAgent["Pair-Agent Remote Tunnel"]
    end

    subgraph "Code Entity Space"
        RS["resolveServerScript() \n(browse/src/cli.ts:26-56)"]
        ENSURE["ensureServer()\n(browse/src/cli.ts:215-346)"]
        SEND["sendCommand()\n(browse/src/cli.ts:347-403)"]
        STATE["readState() + ServerState interface\n(browse/src/cli.ts:92-106)"]
        HEALTH["isServerHealthy()\n(browse/src/cli.ts:124-135)"]
        ALIVE["isProcessAlive()\n(browse/src/error-handling.ts)"]
        KILL["killServer()\n(browse/src/cli.ts:138-170)"]
        CLEANUP["cleanupLegacyState()\n(browse/src/cli.ts:176-212)"]
        CONFIG["resolveConfig()\n(browse/src/config.ts)"]
        SPAWN["spawnServerProcess()\n(browse/src/cli.ts:251-273)"]
        TOKEN["Token Handling Fields\n(browse/src/cli.ts)"]
        LOCK["chromiumProfileLock(), withChromiumProfileLock()\n(browse/src/cli.ts)"]
        XTUNNEL["pairAgentTunnel()\n(browse/src/terminal-agent-control.ts)"]
    end

    CLI --> RS
    CLI --> ENSURE
    ENSURE --> STATE
    ENSURE --> ALIVE
    ENSURE --> HEALTH
    ENSURE --> VersionCheck
    ENSURE --> SPAWN
    ENSURE --> KILL
    ENSURE --> CLEANUP
    ENSURE --> LOCK
    SEND --> TOKEN
    SEND --> HTTP
    SEND --> ENSURE
    PAIRAGENT --> XTUNNEL
```

**Sources:** [browse/src/cli.ts:1-90](), [browse/src/cli.ts:92-170](), [browse/src/cli.ts:215-403](), [browse/src/error-handling.ts]() , [browse/src/config.ts:53-79](), [browse/src/terminal-agent-control.ts]()



---

## Server Discovery and Path Resolution

The CLI must locate the executable server script or bundle to start the background daemon if it is not running or stale.

### Resolution Logic

The function `resolveServerScript()` determines the path to the server entry point depending on environment and runtime context:

| Priority | Method | Explanation |
|---------|-----------------|--------------------------------------------------------|
| 1 | `BROWSE_SERVER_SCRIPT` environment variable | If set, returns this environment-configured server script path to allow embedding or overrides. [browse/src/cli.ts:30-34]() |
| 2 | Development mode source path | Detects if running from `browse/src` (via `import.meta.dir`), then returns adjacent `server.ts` path. Useful for direct source runs. [browse/src/cli.ts:38-70]() |
| 3 | Compiled binary layout | Attempts to find `../src/server.ts` relative to executable (commonly `browse/dist/browse`). If missing, throws. [browse/src/cli.ts:74-80]() |

### Windows-Specific Handling

On Windows, Bun spawn has known process issues with subprocesses, so the CLI attempts to find an alternate Node.js server bundle `server-node.mjs` with `resolveNodeServerScript()`. This fallback is mandatory on Windows and an exception is raised during startup if the bundle is missing. This enables running the server under Node.js on Windows reliably. [browse/src/cli.ts:90-111]()

---

## Server Lifecycle Management (`ensureServer`)

The centerpiece of the CLI's management logic is the asynchronous function `ensureServer()`. It guarantees a ready, healthy, and correctly-versioned server process to handle user commands.

### Lifecycle Flow Summary

```mermaid
flowchart TD
  Start["Call ensureServer()"]
  Start --> ReadState["Read .gstack/browse.json"]
  ReadState --> HasState{"State exists?"}
  
  HasState -- No --> StartSrv["startServer()"]
  HasState -- Yes --> CheckPidAlive["isProcessAlive(state.pid)"]
  
  CheckPidAlive -- False --> StartSrv
  CheckPidAlive -- True --> VersionMatch["state.binaryVersion, config.versionHash match?"]
  
  VersionMatch -- No --> KillOld["killServer(state.pid)"]
  KillOld --> StartSrv
  VersionMatch -- Yes --> HealthCheck["isServerHealthy(state.port)"]
  
  HealthCheck -- True --> ReturnState["Return current ServerState"]
  HealthCheck -- False --> StartSrv

  subgraph StartServer
    StartSrv --> SpawnServer["Spawn detached Bun or Node.js server process"]
    SpawnServer --> PollReady["Poll for ready state file"]
    PollReady --> Ready{"State file ready?"}
    Ready -- No --> ErrorTimeout["Throw: server start timeout"]
    Ready -- Yes --> ReturnState
  end
```

### Detailed Operation

- The CLI reads the project `.gstack/browse.json` state file to obtain the last known server PID, port, token, and version hash.
- If no state exists or the recorded server process is not alive (using `isProcessAlive(pid)`), a new server process is started and awaited.
- If the server binary version stored in the state differs from the CLI's current version hash, the old server is killed before spawning a new one. This prevents stale-server inconsistencies.
- After validating the process and version, a health probe is performed against HTTP `http://127.0.0.1:<port>/health`. Only a healthy server is accepted.
- Server spawning happens detached, passing all relevant environment variables, including `BROWSE_STATE_FILE`.
- The CLI polls for the presence and non-empty contents of the state file to confirm server readiness, bounded by a platform-specific timeout (e.g., 15 sec windows, 8 sec Linux/macOS, 30 sec on CI).
- On all stages, legacy state files from older installs in `/tmp` are cleaned to avoid conflicts.
- For headed Chromium launches, a Chromium profile lock serializes server startups to prevent concurrent access.

**Sources:** [browse/src/cli.ts:109-346]()

---

## State File Structure and Configuration

The server and CLI communicate via a JSON-formatted state file located typically at `.gstack/browse.json` inside the project directory. This file ensures proper handshake and persistence of connection info.

### ServerState Interface Fields

| Field | Type | Description |
|-------|------|-------------|
| `pid` | number | OS PID of the running browse daemon, used for liveness checks. |
| `port` | number | TCP port the server listens on for incoming HTTP commands. |
| `token` | string | UUID authentication token for Bearer header used in CLI-server communications. |
| `startedAt` | string (ISO timestamp) | Server process start time for diagnostics. |
| `serverPath` | string | Absolute path of the resolved server script (for version verification). |
| `binaryVersion` | string (optional) | SHA or hash identifying the server binary version for consistency checks. |
| `mode` | 'launched' \| 'headed' (optional) | Indicates server launch mode - headless or headed Chrome. |
| `configHash` | string (optional) | Hash of proxy URL + headed flags to detect daemon config mismatches. |
| `xvfbPid` | number (optional) | PID for Xvfb virtual framebuffer (Linux headed mode). |
| `xvfbStartTime` | number (optional) | Timestamp for Xvfb start. |
| `xvfbDisplay` | string (optional) | DISPLAY environment string for Xvfb usage. |
| `chromiumPid` | number (optional) | Launched Chromium browser process PID for cleanup. |
| `chromiumStartTime` | string (optional) | Chromium start timestamp. |

### Configuration Resolution

The CLI calls `resolveConfig()` (from `config.ts`) to:

- Detect the project directory (usually via `git rev-parse --show-toplevel` or fallback to `process.cwd()`).
- Compose the `.gstack` state directory inside the project.
- Determine the absolute path to the state file `.gstack/browse.json`, logs, and audit files.

This ensures multi-workspace isolation, preventing port collisions and token clobbering across projects.

**Sources:** [browse/src/cli.ts:92-106](), [browse/src/config.ts:53-79]()


---

## Command Dispatch via HTTP (`sendCommand`)

Once `ensureServer()` confirms the server is healthy and ready, the CLI dispatches user commands via authenticated HTTP POST requests.

### Dispatch Details

- Commands are sent to `http://127.0.0.1:<state.port>/` as POST with body:

  ```
  <command> <arg1> <arg2> … (space-separated)
  ```

- Authorization uses the Bearer Token header with the token from the state file.

- The HTTP request headers include:

  ```
  Authorization: Bearer <token>
  Content-Type: text/plain
  ```

### Authentication Retry Logic

- On receiving `401 Unauthorized`, the CLI re-reads the state file in case the server rotated tokens and retries the exact command once with the updated token.
- If the second attempt fails or a failure occurs again, an error is emitted.

### Connection Failure and Recovery

- Socket connection failures (e.g., connection refused) trigger the CLI to restart the server via `ensureServer()` and retry the command once.
- This automatic recovery ensures smooth CLI usability, even if the server process crashes or a stale state file is present.

### Timeout Management

Timeouts for health checks and command dispatch are adapted for platform and environment:

| Environment | Timeout Duration |
|-------------|------------------|
| Windows | 15 seconds |
| CI (Linux/macOS) | 30 seconds |
| Default (Linux/macOS) | 8 seconds |

This adjustment caters to Windows startup slowness and CI variability.

### Error Reporting

- Errors are emitted cleanly to `stderr`.
- The CLI exits non-zero on fatal failures to enable script-based failure detection.

**Sources:** [browse/src/cli.ts:347-403](), [browse/src/cli.ts:42-52]()



---

## Process Locking and Chromium Profile Management

When launching headed Chromium (headed mode), multiple concurrent CLI invocations risk clashing on the same Chromium profile directory, causing unstable browser states or crashes.

### Locking Mechanism

- The CLI uses file-based locks on the Chromium profile directory.
- Two main lock abstractions exist: `chromiumProfileLock()` that acquires a lock, and `withChromiumProfileLock()` which wraps a function to run under the lock.
- If a running process holds the lock, new CLI calls serialize behind it or fail fast depending on the situation.
- This guard prevents multiple simultaneous headed launches sharing the same profile.

### Coordination

- This process locking is used in the CLI's `ensureServer()` function when spawning a headed server.
- It prevents race conditions in process startup.
- On shutdown or crashes, locks get cleaned up to avoid deadlock on next start.

**Sources:** [browse/src/cli.ts:215-346]() (partially mentions locks), [browse/src/config.ts:140-170]() hints at locking mechanisms (some implementation partially concealed)



---

## Proxy and Headed Flags Handling

The CLI supports two important modes that affect the server launch environment:

1. **Proxy Mode (`--proxy` flag or env var):** Routes all Chromium network traffic through HTTP or SOCKS5 proxies, optionally with authentication.

2. **Headed Mode (`--headed` flag):** Launches Chromium in a visible, interactive window rather than headless mode.

### Configuration Hash

- The CLI computes a `configHash` combining the proxy URL and headed flag to detect if the running daemon's config matches the CLI's requested config.
- If there is a mismatch, the existing server is killed and restarted with the new config.

### Server Spawn Environment

- The proxy settings and headed flag are injected as environment variables when spawning the server process.
- The server then configures Chromium with appropriate launch arguments.
- This layering enables seamless switching of proxy and headed modes across CLI invocations.

**Sources:** [browse/src/cli.ts:220-270]()



---

## Pair-Agent Pairing Ceremony

The CLI supports an advanced remote control mode through the `/pair-agent` command:

- When using the `browse connect --tunnel` command, the server binds a secondary listener accessible via an ngrok tunnel.
- A scoped read/write token with limited command permissions is minted for the tunnel.
- The CLI manages a pairing ceremony involving spawning a `terminal-agent` subprocess which authorizes and connects through this secure tunnel.
- The pairing state is persisted locally and can be reused.
- This protocol enables remote cloud-hosted agents (Codex, OpenClaw, Hermes) to securely drive the local browser daemon, enabling advanced remote debugging or AI-enriched interactions.
  
**Sources:** [browse/src/cli.ts:215-346](), [browse/src/terminal-agent-control.ts]()



---

## Summary Table of Key Functions and Responsibilities

| Function / Symbol | Responsibility | Source Reference |
|-------------------|----------------|------------------|
| `resolveServerScript()` | Locate the server entry script in source or binary layouts | [browse/src/cli.ts:26-56]() |
| `readState()` | Read and parse `.gstack/browse.json` state file | [browse/src/cli.ts:92-106]() |
| `isProcessAlive(pid)` | Check OS process liveness | [browse/src/error-handling.ts]() |
| `isServerHealthy(port)` | Check server's HTTP `/health` endpoint | [browse/src/cli.ts:124-135]() |
| `killServer(pid)` | Gracefully terminate background server process | [browse/src/cli.ts:138-170]() |
| `cleanupLegacyState()` | Clean up old stray server state files from `/tmp` | [browse/src/cli.ts:176-212]() |
| `ensureServer()` | Core lifetime management and health check flow | [browse/src/cli.ts:215-346]() |
| `sendCommand()` | Send browse command via authenticated HTTP POST | [browse/src/cli.ts:347-403]() |
| `chromiumProfileLock()/withChromiumProfileLock()` | Locking for safe Chromium headed launches | [browse/src/cli.ts:215-346]() (partial) |
| `spawnTerminalAgent()` | Start remote pair-agent subprocess and tunnel | [browse/src/terminal-agent-control.ts]() |

---

## Summary

The `browse` CLI component is a stateless front door to gstack's persistent Chromium browsing daemon. It is responsible for:

- Ensuring the background daemon is alive, healthy, and up-to-date.
- Managing the handshake with the daemon via a persistent state file.
- Dispatching commands over a secure, authenticated HTTP interface.
- Implementing necessary process and concurrency locks to maintain Chromium profile integrity.
- Supporting users in setting proxy or headed Chromium modes seamlessly.
- Facilitating secure remote access via the pair-agent pairing ceremony.

This design prioritizes reliability, security, and flexible integration for all gstack browsing use-cases.

---

## Appendix: Selected Snippet from `ensureServer`

```ts
async function ensureServer(
  config: Config, 
  handleOutput?: (chunk: string) => void, 
  mode = 'launched'
): Promise<ServerState> {
  cleanupLegacyState();
  let state = readState();

  if (state && isProcessAlive(state.pid)) {
    if (state.binaryVersion !== config.versionHash || state.configHash !== config.configHash) {
      await killServer(state.pid);
      state = null;
    } else {
      const healthy = await isServerHealthy(state.port);
      if (healthy) return state;
    }
  }

  if (!state || !isProcessAlive(state.pid)) {
    await startServer(config, mode, handleOutput);
  }

  state = readState();
  if (!state) throw new Error('Server state file unavailable after startup');
  return state;
}
```

---

**References:**

- browse/src/cli.ts:1-90,92-170,215-403  
- browse/src/error-handling.ts  
- browse/src/config.ts  
- browse/src/terminal-agent-control.ts

---

# Page: Server Component

# Server Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/skill-token.ts](browse/src/skill-token.ts)
- [browse/src/token-registry.ts](browse/src/token-registry.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/pair-agent-e2e.test.ts](browse/test/pair-agent-e2e.test.ts)
- [browse/test/server-auth.test.ts](browse/test/server-auth.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [browse/test/token-registry.test.ts](browse/test/token-registry.test.ts)
- [browse/test/tunnel-revoke-cli.test.ts](browse/test/tunnel-revoke-cli.test.ts)
- [docs/REMOTE_BROWSER_ACCESS.md](docs/REMOTE_BROWSER_ACCESS.md)
- [pair-agent/SKILL.md.tmpl](pair-agent/SKILL.md.tmpl)

</details>



The server component is a persistent Bun HTTP daemon implementing a headless Chromium browser provider for gstack. It manages Chromium via Playwright, exposes an authenticated HTTP command API, enforces scoped token permissions, and handles lifecycle events including auto-shutdown and crash detection.

This page covers core server implementation details, request handling, authentication, security surfaces, idle shutdown, parent-process watchdog, SSE endpoints, and how buffer flushing and Unicode sanitization work.

For upstream consumer details, see the CLI Component (4.2). For downstream browser instrumentation and command handlers, see Browser Manager (4.4) and Command Handlers (4.5).

---

## Purpose and Architecture

The server runs as a long-lived `Bun.serve` HTTP process bound to localhost on a dynamic port. It exposes multiple HTTP endpoints including `/command` to accept CLI and remote agent instructions, `/health` to report liveness, `/activity/stream` for Server-Sent Events (SSE) notifications, and others for tunneling and pairing.

It manages a Playwright-controlled Chromium instance supporting headless or headed modes. It maintains in-memory buffers (console, network, dialogs), persistent state files, a token registry for multi-agent scoped access, and process lifecycle watchdogs.

Key design goals include:

- Fast command execution (~100ms per call)
- Security via scoped tokens and domain/tab restrictions
- State persistence between sessions via `.gstack/browse.json`
- Crash detection and fail-fast server exit on Chromium crash
- Auto-shutdown after configurable idle timeout (default 30 min)
- Dual-listener model for localhost vs tunneled remote access

---

## Server Architecture and Request Flow

The server is created by `buildFetchHandler(config, browserManager)`, which returns a fetch handler function passed to `Bun.serve()`. This handler routes incoming HTTP requests by pathname, enforces authentication and scope, dispatches to command handlers, and wraps certain content outputs for security.

### Request Flow Diagram

```mermaid
graph TD
  CLI["browse CLI / Remote Agent"] -->|"HTTP POST /command"| FetchHandler["buildFetchHandler()"]
  FetchHandler --> Auth["validateAuth() / getTokenInfo()"]
  Auth --> ScopeCheck["checkScope() / checkDomain() / tab ownership"]
  ScopeCheck --> Router["handleCommandInternal()"]
  
  subgraph CommandDispatch
    Router --> Read["handleReadCommand()"]
    Router --> Write["handleWriteCommand()"]
    Router --> Meta["handleMetaCommand()"]
  end
  
  CommandDispatch --> Browser["BrowserManager (Playwright)"]
  Browser --> Chromium["Chromium (headless or headed)"]
  
  Browser -.-> Buffers["Console / Network / Dialog Buffers"]
  Buffers -.-> Read
  TokenRegistry["TokenRegistry (root + scoped tokens)"] -.-> Auth
```
Sources: [browse/src/server.ts:1068-1121]()

- **FetchHandler:** Main HTTP router implemented in `buildFetchHandler` [browse/src/server.ts:1067-1121]()
- **Auth Layer:** OAuth-like scoped token validation with root token fallback [browse/src/server.ts:113-139]()
- **Scope Check:** Limits commands by token permissions, including domain and tab ownership checks [browse/src/server.ts:812-857]()
- **Command Router:** Dispatches commands to read/write/meta command handlers from `commands.ts` [browse/src/server.ts:1084-1110]()

---

## Authentication and Token Validation

### Token Types

- **Root Token:** Full admin privileges, created at server startup or from env `AUTH_TOKEN`. Used internally for managing setup keys, tokens, tunnels, and pairing [browse/src/server.ts:113-136]().

- **Scoped Tokens:** Created by the root token for delegated access. Scopes include restricted command sets (e.g., read-only, write), domain limitations, and "own tab only" rules [browse/src/token-registry.ts:33-36]().

### Token Validation

On each incoming request (except a few public endpoints), the server extracts a Bearer token from headers, cookies, or SSE cookies as appropriate. It validates the token against the in-memory `TokenRegistry` using `getTokenInfo(token)` which returns permission metadata or null if invalid [browse/src/server.ts:605-675]().

The server enforces:

- Matching token scopes per requested command [browse/src/token-registry.ts:109-117]()
- Non-root tokens limited to commands in `SCOPE_READ`, `SCOPE_WRITE`, `SCOPE_ADMIN`, `SCOPE_META` sets [browse/src/token-registry.ts:44-78]()
- Domain checks on navigation commands to restrict access to allowed sites (`checkDomain()`) [browse/src/token-registry.ts:400-419]()
- Tab ownership enforcement for some scoped tokens, blocking access to tabs owned by other tokens [browse/src/token-registry.ts:421-430]()

Tokens are managed and persisted by `token-registry.ts` [browse/src/token-registry.ts:30-150]().

Sources: [browse/src/server.ts:113-139](), [browse/src/token-registry.ts:30-150](), [browse/test/server-auth.test.ts:73-81]()

---

## Dual-Surface Architecture (Local vs Tunnel)

To safely enable remote access via tunneled connections (such as ngrok), the server binds two HTTP listeners:

1. **Local Surface:** Full endpoint set including `/health`, `/pair`, `/token`, `/tunnel/start`, and unrestricted commands. This listener runs on 127.0.0.1 only and is expected to be trusted by the local user.

2. **Tunnel Surface:** Limited endpoint set, restricted command list (`TUNNEL_COMMANDS`), no administrative endpoints. This surface authorizes only scoped tokens with restricted permissions and disallows dangerous writes.

This design isolates sensitive control requests from the remote surface, mitigating attack surface exposure.

Commands accepted over the tunnel are strictly filtered to prevent operations that require write scope or disk writes (e.g., commands with `--out` flag are denied) [browse/src/server.ts:1010-1110]().

Sources: [browse/src/server.ts:1010-1110](), [docs/REMOTE_BROWSER_ACCESS.md](), [browse/test/server-factory.test.ts:138-151]()

---

## Server Initialization and Lifecycle

### Initialization Steps

- `resolveConfig()` reads config from environment variables (e.g., `AUTH_TOKEN`, `BROWSE_PORT`, `BROWSE_IDLE_TIMEOUT`) and sets state file paths [browse/src/server.ts:97-98]().

- `initRegistry(cfg.authToken)` initializes the Root token and token registry [browse/src/server.ts:138-140](). The initial token is randomized if none is provided by environment [browse/test/server-factory.test.ts:37-103]().

- `BrowserManager.launch()` starts Playwright Chromium with necessary parameters for sandboxing, profile path, and proxy settings [browse/src/browser-manager.ts:149-160]().

- The server listens on an explicit or random port and writes `.gstack/browse.json` to enable CLI discovery [browse/src/cli.ts:109-115]().

### Auto-Shutdown

The server tracks the timestamp of the last received command. If no commands are processed for `BROWSE_IDLE_TIMEOUT` milliseconds (default 30 minutes), `activeShutdown()` is invoked to gracefully close Chromium and exit the server [browse/src/server.ts:1152-1160]().

This auto-shutdown prevents idle resource wasting and detects stale daemon processes.

### Parent Process Watchdog

The server periodically checks if its parent process (the CLI or launcher) is alive using `isProcessAlive()`. If the parent is gone (e.g., user closed terminal), it triggers shutdown. This stops orphaned servers from persisting indefinitely [browse/src/server.ts:1157-1360]().

### Crash Handling

Chromium is instrumented for disconnect events (`browser.on('disconnected')`). On unexpected crashes or signals, the server logs details, flushes buffers to disk logs, and exits with status code 1. The CLI detects the exit and auto-restarts the server on next command [browse/src/browser-manager.ts:112-121]().

This fail-fast approach avoids silent or inconsistent browser states.

Sources: [browse/src/server.ts:1-14](), [browse/src/server.ts:97-98](), [browse/src/server.ts:138-140](), [browse/src/server.ts:1152-1160](), [browse/src/server.ts:1157-1360](), [browse/src/browser-manager.ts:112-121](), [browse/src/cli.ts:109-115](), [browse/test/server-factory.test.ts:37-103]()

---

## Command Handling and Dispatch

The `/command` endpoint accepts POST requests with a JSON payload containing the command string and arguments. The server:

1. Validates token and permissions
2. Checks domain/tab scoping if relevant
3. Dispatches to one of three handlers based on command category:
   - **Read Commands:** Non-mutating accesses like `text`, `html`, `console` [browse/src/read-commands.ts]()
   - **Write Commands:** Mutating browser actions like `goto`, `click`, `fill` [browse/src/write-commands.ts]()
   - **Meta Commands:** Shell controls, tabs, screenshots, etc. [browse/src/meta-commands.ts]()

Each handler receives the active `TabSession` and `BrowserManager` references and returns a string or error.

The dispatch logic verifies that commands sent over the tunnel are in the allowlist and tokens have appropriate scope before execution [browse/src/server.ts:1078-1110]().

Sources: [browse/src/server.ts:1078-1110](), [browse/src/read-commands.ts](), [browse/src/write-commands.ts](), [browse/src/meta-commands.ts]()

---

## Unicode Sanitization

Page DOM text and other sources may include unpaired UTF-16 surrogate halves, which break JSON parsing in downstream APIs (notably Anthropic). To prevent this:

- A function `stripLoneSurrogates()` replaces lone surrogate halves with Unicode Replacement Character (U+FFFD) [browse/src/server.ts:85-98]().

- All server egress paths that send page content run this sanitizer, either before `JSON.stringify` or wrapped in SSE.

This ensures JSON payloads are valid, preventing otherwise silent errors or injection vectors in the language model's input.

Sources: [browse/src/server.ts:78-94](), [browse/src/read-commands.ts:17-18]()

---

## Server-Sent Events (SSE) and Activity Endpoints

The server exposes streaming event endpoints like `/activity/stream` using SSE. These endpoints authenticate via session tokens minted specifically for SSE viewers. SSE connections use cookies or authorization headers to validate on each event.

- `createSseEndpoint()` creates an SSE response stream, piping activity events from the server's internal event emitter [browse/src/server.ts:40-42]().

- SSE clients receive a sanitized JSON message of commands, console, or browser activity.

These real-time feeds enable live monitoring and UI components like the Side Panel extension.

Sources: [browse/src/server.ts:40-42](), [browse/src/server.ts:1490-1530](), [browse/src/sse-helpers.ts](), [browse/src/sse-session-cookie.ts](), [browse/test/server-auth.test.ts:107-117]()

---

## Buffer Flushing and Log Persistence

The server maintains in-memory circular buffers (`consoleBuffer`, `networkBuffer`, `dialogBuffer`) for transient browser state.

- Buffer contents are periodically flushed asynchronously to disk in the `.gstack` directory, supporting post-mortem analysis or offline inspection [browse/src/server.ts:6-7](), [browse/src/buffers.ts]().

- On controlled shutdown or crash exits, buffers are flushed synchronously before process exit.

Sources: [browse/src/server.ts:6-7](), [browse/src/buffers.ts]()

---

## Summary Table: Major Functions and Classes

| Function / Class           | Role / Responsibility                                    | Location (lines)             |
|---------------------------|----------------------------------------------------------|------------------------------|
| `buildFetchHandler(cfg, bm)` | Constructs Bun HTTP request handler with authentication and command routing | [browse/src/server.ts:1067-1121]() |
| `validateAuth(token)`      | Validates a Bearer token string and returns token info object | [browse/src/server.ts:605-675]() |
| `checkScope(tokenInfo, command, args...)` | Checks token permissions and domain scoping per command | [browse/src/token-registry.ts:360-430]() |
| `BrowserManager`           | Controls Playwright Chromium lifecycle and tab management | [browse/src/browser-manager.ts:16-2059]() |
| `handleReadCommand()`      | Processes read-only browser commands                       | [browse/src/read-commands.ts:1-756]() |
| `handleWriteCommand()`     | Processes mutating browser commands                        | [browse/src/write-commands.ts:1-1443]() |
| `handleMetaCommand()`      | Processes meta and server control commands                 | [browse/src/meta-commands.ts:1-1149]() |
| `stripLoneSurrogates()` | Sanitizes strings for unicode correctness                  | [browse/src/sanitize.ts:1-49]() |
| `createSseEndpoint()`      | Helper to create Server-Sent Events streaming endpoint    | [browse/src/sse-helpers.ts:1-100]() |

---

## Server Component: Natural Language to Code Entity Bridging

```mermaid
graph TD
    A["Server Requests (HTTP POST /command)"] -->|Auth + Permissions| B[buildFetchHandler()]
    B --> C{Command Category}
    C --> R[handleReadCommand()]
    C --> W[handleWriteCommand()]
    C --> M[handleMetaCommand()]
    
    R --> BM[BrowserManager]
    W --> BM
    M --> BM
    
    BM --> Chromium["Chromium (Playwright)"]
    BM --> Buffers["Buffers (consoleBuffer, networkBuffer, dialogBuffer)"]
    
    B --> TR[TokenRegistry]
    TR -.-> Auth["validateAuth(), checkScope()"]
```
Sources: [browse/src/server.ts:1067-1121](), [browse/src/server.ts:605-675](), [browse/src/token-registry.ts:360-430](), [browse/src/read-commands.ts](), [browse/src/write-commands.ts](), [browse/src/meta-commands.ts](), [browse/src/browser-manager.ts](), [browse/src/buffers.ts]()

This diagram shows how incoming server requests are authenticated and scoped before dispatching to command handlers backed by browser manager and Playwright.

---

## Dual Listener Surface Explanation via Code Entities

```mermaid
graph TD
  A["localhost Listener"] -->|All Endpoints| S[buildFetchHandler('local')]
  B["tunnel Listener"] -->|Restricted Endpoints| T[buildFetchHandler('tunnel')]
  
  S --> Auth1[validateAuth() (root+scoped)]
  S --> CmdLocal[Full Command Set Allowed]
  
  T --> Auth2[validateAuth() (scoped only)]
  T --> CmdTunnel[Restricted Command Subset (TUNNEL_COMMANDS)]
  
  CmdLocal & CmdTunnel --> BrowserManager
```
Sources: [browse/src/server.ts:1010-1110](), [browse/src/server.ts:605-675](), [browse/src/browser-manager.ts]()

- The local listener binds to 127.0.0.1 and allows the full API including admin commands.
- The tunnel listener filters commands and allows only a narrow set for security.
- Both share the `BrowserManager` but with distinct auth and surface restrictions.

---

# Conclusion

The Bun HTTP server component of gstack provides a secure, performant, and resilient headless Chromium daemon to execute browser automation and QA commands. Through scoped tokens, domain restrictions, and dual listener surfaces, it supports multi-agent scenarios without compromising local control.

Its lifecycle management ensures crash visibility, idle cleanup, and process watchdogging, while buffer flushing and unicode sanitization maintain robustness for language model consumption.

---

**Sources:**  
- [browse/src/server.ts:1-160]()  
- [browse/src/server.ts:600-1121]()  
- [browse/src/server.ts:1490-1530]()  
- [browse/src/browser-manager.ts:16-2059]()  
- [browse/src/token-registry.ts:30-150]()  
- [browse/src/token-registry.ts:360-430]()  
- [browse/src/cli.ts:100-115]()  
- [browse/src/read-commands.ts:1-756]()  
- [browse/src/read-commands.ts:17-18]()  
- [browse/src/write-commands.ts:1-1443]()  
- [browse/src/meta-commands.ts:1-1149]()  
- [browse/src/sanitize.ts:1-49]()  
- [browse/src/sse-helpers.ts:1-100]()  
- [browse/src/sse-session-cookie.ts]()  
- [browse/src/buffers.ts]()  
- [browse/test/server-auth.test.ts:20-160]()  
- [browse/test/server-auth.test.ts:73-81]()  
- [browse/test/server-auth.test.ts:107-117]()  
- [browse/test/server-factory.test.ts:37-103]()  
- [browse/test/server-factory.test.ts:138-151]()  
- [docs/REMOTE_BROWSER_ACCESS.md]()

---

# Page: Browser Manager

# Browser Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/stealth.ts](browse/src/stealth.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/browser-manager-unit.test.ts](browse/test/browser-manager-unit.test.ts)
- [browse/test/chromium-profile-isolation.test.ts](browse/test/chromium-profile-isolation.test.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [browse/test/stealth-extended.test.ts](browse/test/stealth-extended.test.ts)
- [browse/test/stealth-layer-c.test.ts](browse/test/stealth-layer-c.test.ts)
- [browse/test/stealth-webdriver.test.ts](browse/test/stealth-webdriver.test.ts)
- [test/cso-windows-launcher.test.ts](test/cso-windows-launcher.test.ts)

</details>



The `BrowserManager` class is the central lifecycle and state controller for the `browse` subsystem. It manages the Playwright Chromium instance, handles tab orchestration, and coordinates session persistence. Following a refactoring to support parallel execution, tab-specific state (like element references and frame context) is encapsulated within the `TabSession` class [browse/src/browser-manager.ts:23]().

---

## Architecture and Lifecycle

The `BrowserManager` implements a fail-fast strategy for browser stability. Rather than attempting complex self-healing during a browser crash, it exits the process to allow the CLI component to perform a clean restart [browse/src/browser-manager.ts:4-7]().

### Initialization and Crash Handling

When the server starts, it instantiates a single `BrowserManager` [browse/src/server.ts:471](). The `launch()` method initializes the Chromium process and sets up the initial `BrowserContext` [browse/src/browser-manager.ts:177-206]().

Title: Browser Lifecycle Initialization
```mermaid
sequenceDiagram
    participant S as "server.ts"
    participant BM as "BrowserManager"
    participant PW as "Playwright"
    participant C as "Chromium"

    S->>BM: "launch()" [browse/test/commands.test.ts:154]()
    BM->>PW: "chromium.launch({ headless: true })" [browse/src/browser-manager.ts:189]()
    PW->>C: "Spawn Process"
    C-->>PW: "Browser Object"
    BM->>BM: "browser.on('disconnected', exit)" [browse/src/browser-manager.ts:200]()
    Note right of BM: "Fatal crash handler [browse/src/browser-manager.ts:201-204]()"
    BM->>PW: "browser.newContext()" [browse/src/browser-manager.ts:211]()
    BM->>BM: "newTab()" [browse/src/browser-manager.ts:224]()
    Note right of BM: "Creates initial page"
```

**Key Implementation Details:**
- **Crash Strategy**: If Chromium disconnects, the manager logs a fatal error and calls `process.exit(1)` [browse/src/browser-manager.ts:200-204](). The `resolveDisconnectCause` helper distinguishes between user-initiated quits (exit 0) and crashes (exit 1) [browse/test/browser-manager-unit.test.ts:153-163]().
- **Sandbox Policy**: The `shouldEnableChromiumSandbox()` function determines if `--no-sandbox` is required based on the OS (Windows), user privileges (root), or environment (CI/Container) [browse/src/browser-manager.ts:78-99]().
- **Health Checks**: The `isHealthy()` method verifies both that the browser is connected and that the active page is responsive to JavaScript evaluation [browse/src/browser-manager.ts:237-250]().
- **Custom Chromium Detection**: `isCustomChromium()` detects if `GSTACK_CHROMIUM_PATH` points to a build like GBrowser that already has the gstack extension baked in, preventing double-loading conflicts [browse/src/browser-manager.ts:65-69]().
- **Stealth Integration**: The manager resolves host hardware values (concurrency, memory) via `readHostProfile()` to bake into the `buildStealthScript()` which is injected into the page-world to mask headless tells [browse/src/stealth.ts:58-82]().

**Sources:** [browse/src/browser-manager.ts:1-16](), [browse/src/browser-manager.ts:65-99](), [browse/src/browser-manager.ts:177-250](), [browse/src/server.ts:471-474](), [browse/src/stealth.ts:58-82](), [browse/test/browser-manager-unit.test.ts:153-163](), [browse/test/commands.test.ts:154]()

---

## Tab and Session Management

The manager maintains an internal map of tab IDs to Playwright `Page` objects and their corresponding `TabSession` state.

| Property | Description |
| :--- | :--- |
| `pages` | `Map<number, Page>` storing all open Playwright page instances [browse/src/browser-manager.ts:157](). |
| `tabSessions` | `Map<number, TabSession>` storing state like ref maps and frames [browse/src/browser-manager.ts:158](). |
| `activeTabId` | The ID of the tab currently receiving commands [browse/src/browser-manager.ts:159](). |
| `tabOwnership` | `Map<number, string>` mapping tab IDs to client IDs for multi-agent isolation [browse/src/browser-manager.ts:161]().

### Tab Operations

- **`newTab(url?)`**: Allocates a new `Page`, creates a new `TabSession`, wires event listeners, and sets it as active [browse/src/browser-manager.ts:253-274]().
- **`closeTab(id?)`**: Closes the specified tab. If the active tab is closed, it switches to the next available tab or creates a blank one to ensure at least one tab always exists [browse/src/browser-manager.ts:276-294]().
- **`getActiveSession()`**: Returns the `TabSession` associated with the `activeTabId` [browse/src/browser-manager.ts:324-328]().

**Sources:** [browse/src/browser-manager.ts:157-161](), [browse/src/browser-manager.ts:253-328](), [browse/src/tab-session.ts:1-17]()

---

## TabSession and Selector Resolution

To allow AI agents to interact with elements using short identifiers (like `@e1` or `@c1`), the `TabSession` class stores a `refMap` generated during snapshots. This map is scoped to the individual tab to allow parallel execution [browse/src/tab-session.ts:8-12]().

### Data Structures

Title: Tab Session Reference Mapping
```mermaid
classDiagram
    class BrowserManager {
        -Map~number, TabSession~ tabSessions [browse/src/browser-manager.ts:158]()
        +getActiveSession() TabSession [browse/src/browser-manager.ts:324]()
    }
    class TabSession {
        -Map~string, RefEntry~ refMap [browse/src/tab-session.ts:33]()
        -Frame activeFrame [browse/src/tab-session.ts:40]()
        +resolveRef(selector) [browse/src/tab-session.ts:88]()
        +getActiveFrameOrPage() [browse/src/tab-session.ts:151]()
    }
    class RefEntry {
        +Locator locator [browse/src/tab-session.ts:22]()
        +string role [browse/src/tab-session.ts:23]()
        +string name [browse/src/tab-session.ts:24]()
    }
    BrowserManager --> TabSession : "manages"
    TabSession --> RefEntry : "stores mapping for @e/@c refs"
```

### Resolution Logic

When a command like `click @e3` is received, the `TabSession` resolves the reference using `resolveRef(selector)` [browse/src/tab-session.ts:88-107]().

1.  **Reference Check**: If the string starts with `@e` (element) or `@c` (cursor), it looks up the `RefEntry` in the session's `refMap` [browse/src/tab-session.ts:89-91]().
2.  **Stale Check**: If the reference exists but the element is no longer in the DOM (count is 0), it throws a "stale" error prompting a fresh `snapshot` [browse/src/tab-session.ts:97-103]().
3.  **Pass-through**: If the string is not a reference, it is returned as a standard CSS selector [browse/src/tab-session.ts:106]().
4.  **Frame Awareness**: `getActiveFrameOrPage()` ensures that interactions happen within the currently selected iframe if one is active, while automatically recovering from detached frames [browse/src/tab-session.ts:151-157]().

**Sources:** [browse/src/tab-session.ts:21-40](), [browse/src/tab-session.ts:88-107](), [browse/src/tab-session.ts:151-157]()

---

## State Persistence (Handoff & Resume)

The `BrowserManager` supports capturing and restoring browser state. This is used for `recreateContext()` when switching between headless and headed modes or updating user agents [browse/src/browser-manager.ts:13-16]().

### State Capture and Restoration

The `saveState()` method captures the entire browser context into a `BrowserState` object [browse/src/browser-manager.ts:128-147]():
- **Cookies**: All browser cookies [browse/src/browser-manager.ts:391]().
- **Pages**: URLs, active status, and owner IDs [browse/src/browser-manager.ts:393-397]().
- **Storage**: `localStorage` and `sessionStorage` extracted via `page.evaluate` [browse/src/browser-manager.ts:399-407]().
- **HTML Replay**: Captures `loadedHtml` for tabs populated via `load-html` to ensure content survives context recreation [browse/src/browser-manager.ts:408-409]().

When `recreateContext()` is called, the manager saves the state, closes the existing context, creates a new one with preserved viewport and device scale settings, and restores the cookies and tab URLs [browse/src/browser-manager.ts:449-481]().

**Sources:** [browse/src/browser-manager.ts:128-147](), [browse/src/browser-manager.ts:387-481]()

---

## Event Wiring and Buffering

Every time a new tab is created, `wirePageEvents(page)` is called to attach observers for observability [browse/src/browser-manager.ts:485-544]().

-   **Console**: Captures logs, warnings, and errors into the `consoleBuffer` via `addConsoleEntry` [browse/src/browser-manager.ts:493-499]().
-   **Network**: Tracks request methods, URLs, status codes, and response sizes in the `networkBuffer` via `addNetworkEntry` [browse/src/browser-manager.ts:501-539]().
-   **Dialogs**: Automatically accepts or dismisses alerts/prompts based on `dialogAutoAccept` state and logs them to the `dialogBuffer` via `addDialogEntry` [browse/src/browser-manager.ts:541-543]().

**Sources:** [browse/src/browser-manager.ts:20](), [browse/src/browser-manager.ts:485-544](), [browse/src/buffers.ts:1-20]()

---

## Headless vs. Headed Launch

The `BrowserManager` supports both headless and headed Chromium launches, with specific configurations for each.

### Headless Mode

By default, Chromium is launched in headless mode [browse/src/browser-manager.ts:189](). This is the standard for automated browsing tasks.
-   **GPU Flags**: On macOS, specific flags (`--disable-gpu`, `--disable-software-rasterizer`, etc.) are applied to prevent high CPU usage by the headless GPU process, unless explicitly opted out via `GSTACK_DISABLE_GPU=off` [browse/src/browser-manager.ts:42-50]().
-   **Xvfb Integration**: On Linux, if `shouldSpawnXvfb()` returns true, an Xvfb virtual display server is launched to provide a display environment for Chromium, ensuring compatibility with systems that require a display [browse/src/server.ts:60-62]().

### Headed Mode ("GStack Browser")

Headed mode launches a visible Chromium window, often referred to as "GStack Browser" [BROWSER.md:16](). This is useful for debugging, interactive sessions, or when visual verification is required.
-   **Launch Arguments**: The `buildGStackLaunchArgs()` function constructs the appropriate command-line arguments for Chromium, including user data directory, remote debugging port, and extension loading [browse/src/browser-manager.ts:1000-1040]().
-   **Extension Loading**: The gstack Chrome extension is loaded into the headed browser, providing a side panel for interaction [browse/src/browser-manager.ts:1020-1024]().
-   **XProtect Healing**: On macOS, `launchWithXProtectHeal()` is used to work around issues where macOS XProtect might quarantine the Chromium binary, preventing it from launching [browse/src/browser-manager.ts:25]().

**Sources:** [BROWSER.md:16](), [browse/src/browser-manager.ts:25](), [browse/src/browser-manager.ts:42-50](), [browse/src/browser-manager.ts:189](), [browse/src/browser-manager.ts:1000-1040](), [browse/src/server.ts:60-62]()

---

## Profile Isolation and Cleanup

The `BrowserManager` ensures that each `browse` daemon instance uses an isolated Chromium user profile. This prevents conflicts and ensures clean state between different projects or sessions.

### Chromium Profile Management

-   **`resolveChromiumProfile()`**: Determines the path for the Chromium user data directory. This path is typically within the project's `.gstack` directory, ensuring project-specific isolation [browse/src/config.ts:18]().
-   **`cleanSingletonLocks()`**: Before launching Chromium, the manager attempts to clean up stale `SingletonLock`, `SingletonSocket`, and `SingletonCookie` files within the profile directory. These files can prevent Chromium from launching if a previous instance crashed or was not shut down cleanly [browse/src/config.ts:19](). This is crucial for robust daemon restarts [browse/test/chromium-profile-isolation.test.ts:9-10]().
-   **Orphaned Process Reaping**: The `reapOrphanedChromium()` function identifies and terminates Chromium processes that were launched by a previous daemon instance but are no longer associated with a running `browse` server. This prevents resource leaks and ensures that only the active daemon controls its Chromium instance [browse/src/browser-manager.ts:1042-1080]().

Title: Chromium Profile Isolation and Cleanup
```mermaid
graph TD
    subgraph "Browse Daemon Startup"
        A[CLI Command] --> B{Is Daemon Running?};
        B -- No --> C[Launch Server];
        C --> D[BrowserManager.launch()];
        D --> E[resolveChromiumProfile()];
        E --> F[cleanSingletonLocks()];
        F --> G[reapOrphanedChromium()];
        G --> H[Playwright chromium.launch()];
    end

    subgraph "Chromium Profile Directory"
        P[~/.gstack/<project>/chromium-profile]
        P --> P1[SingletonLock]
        P --> P2[SingletonSocket]
        P --> P3[SingletonCookie]
        P --> P4[Default/...]
    end

    F -- Deletes --> P1;
    F -- Deletes --> P2;
    F -- Deletes --> P3;
    G -- Kills --> O[Orphaned Chromium Process];
```

**Sources:** [browse/src/browser-manager.ts:1042-1080](), [browse/src/config.ts:18-19](), [browse/test/chromium-profile-isolation.test.ts:9-10]()

---

## Proxy Configuration

The `BrowserManager` supports routing browser traffic through a SOCKS5 proxy. This is configured via environment variables and managed by a SOCKS bridge.

### Proxy Setup

-   **`parseProxyConfig()`**: Parses proxy configuration from environment variables like `BROWSE_PROXY` or `ALL_PROXY` [browse/src/proxy-config.ts:1-2]().
-   **`startSocksBridge()`**: If a proxy is configured, a local SOCKS bridge is started. This bridge acts as an intermediary, forwarding traffic from Chromium to the upstream proxy [browse/src/server.ts:56]().
-   **Chromium Arguments**: The `buildGStackLaunchArgs()` function includes `--proxy-server` arguments to direct Chromium to use the local SOCKS bridge [browse/src/browser-manager.ts:1010-1011]().
-   **Redaction**: Proxy URLs are redacted in logs and state files to prevent sensitive information leakage [browse/src/proxy-redact.ts:1-2]().

**Sources:** [browse/src/browser-manager.ts:1010-1011](), [browse/src/proxy-config.ts:1-2](), [browse/src/proxy-redact.ts:1-2](), [browse/src/server.ts:56]()

---

## Watch Mode

The `BrowserManager` can operate in a "watch mode" where it continuously monitors for changes or events. This is primarily used for the `watch` meta-command.

### `watch` Meta-Command

The `watch` command allows the agent to monitor a page for changes and execute subsequent commands when a specified condition is met.
-   **Polling**: The `watch` command typically involves polling the page for changes in content, element visibility, or network activity.
-   **Condition-based Execution**: When the watch condition is satisfied, the specified commands are executed. This enables reactive automation workflows.

**Sources:** [browse/src/meta-commands.ts:1-4]() (Implicitly, as `watch` is a meta-command handled by `handleMetaCommand` which interacts with `BrowserManager`)

---

# Page: Command Handlers

# Command Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/SKILL.md.tmpl](browse/SKILL.md.tmpl)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/commands.ts](browse/src/commands.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



## Purpose and Scope

This document describes the command handling system in the `gstack` browse infrastructure. Command handlers are the core business logic layer that processes user commands by translating them into Playwright browser operations. The system categorizes commands into three groups: **read commands** (non-mutating data extraction), **write commands** (mutating browser interactions), and **meta commands** (tab management, screenshots, and server control).

For information about how commands are routed from the CLI to handlers, see [Server Component](#4.3). For details on individual command syntax and usage, see [Command Reference](#6.1). For information about the `@ref` system used in many commands, see [Snapshot System](#4.6).

---

## Command Handler Architecture

The command handling system is organized into three separate modules, each exporting a primary handler function. The server routes incoming commands to the appropriate handler based on the classification defined in the command registry [browse/src/commands.ts:13-49]().

**Command Routing Flow**

```mermaid
graph TB
    Server["Bun HTTP Server<br/>[browse/src/server.ts]"]
    Router["Command Router<br/>[browse/src/server.ts]"]
    ReadSet["READ_COMMANDS Set<br/>[browse/src/commands.ts:13-20]"]
    WriteSet["WRITE_COMMANDS Set<br/>[browse/src/commands.ts:22-30]"]
    MetaSet["META_COMMANDS Set<br/>[browse/src/commands.ts:32-49]"]

    ReadHandler["handleReadCommand()<br/>[browse/src/read-commands.ts]"]
    WriteHandler["handleWriteCommand()<br/>[browse/src/write-commands.ts:132]"]
    MetaHandler["handleMetaCommand()<br/>[browse/src/meta-commands.ts]"]

    TS["TabSession<br/>[browse/src/tab-session.ts]"]
    BM["BrowserManager<br/>[browse/src/browser-manager.ts]"]
    Result["Return string result"]

    Server --> Router
    Router --> ReadSet
    Router --> WriteSet
    Router --> MetaSet

    ReadSet --> ReadHandler
    WriteSet --> WriteHandler
    MetaSet --> MetaHandler

    ReadHandler --> TS
    WriteHandler --> TS
    MetaHandler --> BM

    ReadHandler --> Result
    WriteHandler --> Result
    MetaHandler --> Result
```

**Sources:**
- [browse/src/commands.ts:13-49]()
- [browse/src/server.ts:17-19]()
- [browse/src/write-commands.ts:132-137]()

---

## Command Categories

The three command categories are distinguished by their side effects and intended use cases. This separation enables clear mental models and predictable behavior for the AI agent.

| Category | Module | Side Effects | Primary Use Cases | Details |
|----------|--------|--------------|-------------------|---------|
| **Read** | `read-commands.ts` | None | Data extraction, inspection, debugging | [Read Commands](#4.5.1) |
| **Write** | `write-commands.ts` | Mutates browser state | Navigation, form interaction, automation | [Write Commands](#4.5.2) |
| **Meta** | `meta-commands.ts` | Control server/tabs | Tab management, screenshots, handoff | [Meta Commands](#4.5.3) |

**Sources:**
- [browse/src/read-commands.ts:1-6]()
- [browse/src/write-commands.ts:1-6]()
- [browse/src/commands.ts:13-49]()

---

## Handler Function Signatures

Each handler module exports a primary function with a consistent interface. These handlers utilize the `TabSession` object to manage frame-aware operations and element references [browse/src/read-commands.ts:8-9]().

**Read Command Handler** [browse/src/read-commands.ts:12-17]() (Usage in server logic)

```typescript
export async function handleReadCommand(
  command: string,
  args: string[],
  session: TabSession,
  bm: BrowserManager
): Promise<string>
```

- **Parameters:** command name, argument array, `TabSession` for the active tab, and `BrowserManager`.
- **Returns:** String result (often JSON for structured data like `forms` [browse/src/commands.ts:104]() or `cookies` [browse/src/commands.ts:16]()).

**Write Command Handler** [browse/src/write-commands.ts:132-137]()

```typescript
export async function handleWriteCommand(
  command: string,
  args: string[],
  session: TabSession,
  bm: BrowserManager
): Promise<string>
```

- **Parameters:** command, args, `TabSession`, and `BrowserManager`.
- **Returns:** Confirmation message describing action taken (e.g., "Navigated to..." [browse/src/write-commands.ts:150]()).
- **Side Effects:** Modifies page state (navigation, DOM interaction, scrolling).

**Meta Command Handler** [browse/src/meta-commands.ts:1149]()

```typescript
export async function handleMetaCommand(
  command: string,
  args: string[],
  bm: BrowserManager,
  shutdown: () => Promise<void>,
  tokenInfo: TokenInfo | null = null,
  chainExecute?: { executeCommand: (body: { command: string; args?: string[] }) => Promise<{ status: number; result: string }> }
): Promise<string>
```

- **Parameters:** command, args, `BrowserManager`, a `shutdown` function, optional `TokenInfo`, and an optional `chainExecute` object for command chaining.
- **Returns:** String result, often status information or paths to generated artifacts.
- **Side Effects:** Manages browser lifecycle, tab state, and file system operations (e.g., screenshots, PDFs).

**Sources:**
- [browse/src/read-commands.ts:8-17]()
- [browse/src/write-commands.ts:132-137]()
- [browse/src/write-commands.ts:150]()
- [browse/src/meta-commands.ts:1149]()
- [browse/src/commands.ts:16]()
- [browse/src/commands.ts:104]()

---

## Browser and Session Integration

Command handlers interact with the browser through two primary abstractions: `BrowserManager` for global lifecycle and `TabSession` for tab-specific state.

1.  **Frame Awareness:** Handlers use `session.getActiveFrameOrPage()` to return the current target (either the main page or a specific iframe) for operations [browse/src/write-commands.ts:140]().
2.  **Ref Resolution:** Handlers utilize the session to translate `@ref` identifiers (from snapshots) or CSS selectors into Playwright `Locator` objects [browse/src/tab-session.ts:23]().
3.  **Buffer Management:** Handlers access `consoleBuffer`, `networkBuffer`, and `dialogBuffer` to retrieve historical browser events [browse/src/read-commands.ts:10]().

**Ref Resolution Pattern**

```mermaid
graph LR
    Cmd["Command with selector arg<br/>(e.g., 'click @e3')"]
    ResolveRef["session.resolveRef(selector)<br/>[browse/src/tab-session.ts]"]
    Check{Is @ref?}
    RefMap["TabSession Ref Map lookup"]
    CSSPath["Return selector string"]
    Locator["Return Playwright Locator"]
    Execute["Execute Playwright operation"]

    Cmd --> ResolveRef
    ResolveRef --> Check
    Check -->|Yes| RefMap
    Check -->|No| CSSPath
    RefMap --> Locator
    CSSPath --> Execute
    Locator --> Execute
```

**Sources:**
- [browse/src/read-commands.ts:10]()
- [browse/src/write-commands.ts:138-141]()
- [browse/src/tab-session.ts:23]()

---

## Command Implementation Patterns

### Read Commands: Data Extraction
Read commands focus on non-destructive inspection. For example, `text` uses `getCleanText` to strip `script`, `style`, `noscript`, and `svg` tags to return readable content [browse/src/read-commands.ts:164-175]().
For details, see [Read Commands](#4.5.1).

**Sources:**
- [browse/src/read-commands.ts:164-175]()

### Write Commands: Interaction and Navigation
Write commands include safety checks and automation helpers. For example, `goto` validates the URL before navigating [browse/src/write-commands.ts:144-152](). The `cleanup` command uses a massive list of `CLEANUP_SELECTORS` to remove ads, cookies, and overlays [browse/src/write-commands.ts:28-130]().
For details, see [Write Commands](#4.5.2).

**Sources:**
- [browse/src/write-commands.ts:28-130]()
- [browse/src/write-commands.ts:144-152]()

### Meta Commands: Orchestration
Meta commands handle browser-level operations such as tab management (`tabs`, `newtab`, `closetab`) and visual output (`screenshot`, `pdf`). They also manage server lifecycle state and advanced features like `diff` and `snapshot` [browse/src/commands.ts:32-49]().
For details, see [Meta Commands](#4.5.3).

**Sources:**
- [browse/src/commands.ts:32-49]()
- [browse/src/meta-commands.ts:1-10]()

---

## Error Handling and Security

Handlers implement consistent validation to ensure reliability and security:
-   **Path Security:** `validateReadPath` [browse/src/read-commands.ts:16]() and `validateOutputPath` [browse/src/write-commands.ts:13]() prevent unauthorized file system access.
-   **Unicode Sanitization:** Every server egress path that ships page-content strings routes through `stripLoneSurrogates` to remove unpaired UTF-16 surrogate halves that cause downstream API failures [browse/src/server.ts:71-98]().
-   **Untrusted Content:** `wrapUntrustedContent` wraps output from commands that return third-party page content (like `text`, `html`, or `snapshot`) with boundary markers to prevent prompt injection attacks [browse/src/commands.ts:83-89]().

**Sources:**
- [browse/src/read-commands.ts:16]()
- [browse/src/write-commands.ts:13]()
- [browse/src/server.ts:71-98]()
- [browse/src/commands.ts:83-89]()

---

# Page: Read Commands

# Read Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



Read commands are non-mutating operations that extract data from web pages without changing browser state. They cover content extraction, JavaScript execution, element inspection, observability, state access, and performance metrics. All read commands are implemented in `handleReadCommand()` and return text or JSON to stdout.

For mutating operations like navigation and interaction, see [4.5.2 Write Commands](). For server management and screenshots, see [4.5.3 Meta Commands]().

---

## Command Dispatch Architecture

The `handleReadCommand` function serves as the central dispatcher for all non-mutating browser operations. It receives the command name and arguments from the server's HTTP handler and interacts with the `TabSession` to access the current Playwright `Page` or `Frame` object.

### Code Entity Mapping: Read Command Flow
This diagram maps the natural language request to the specific code entities responsible for processing read operations.

```mermaid
graph TB
    subgraph "Request Flow"
    Server["server.ts<br/>buildFetchHandler()"]
    Router["Command Router<br/>(READ_COMMANDS Set)"]
    Handler["handleReadCommand()<br/>read-commands.ts"]
    Session["TabSession<br/>tab-session.ts"]
    Target["Active Frame or Page<br/>session.getActiveFrameOrPage()"]
    end

    Server -->|"command: 'text'<br/>args: []"| Router
    Router -->|"matches READ_COMMANDS"| Handler
    Handler -->|"session.getPage()"| Session
    Handler -->|"session.getActiveFrameOrPage()"| Target

    Handler -->|"target.evaluate()"| Target
    Handler -->|"target.locator().innerHTML()"| Target
    Handler -->|"target.locator().ariaSnapshot()"| Target

    Target -->|"extracted data"| Handler
    Handler -->|"string or JSON"| Server
    Server -->|"HTTP 200 Response"| CLI["CLI stdout"]
```

**Sources:** [browse/src/server.ts:17-17](), [browse/src/read-commands.ts:1-165](), [browse/src/commands.ts:21-21](), [browse/src/server.ts:138-142]()

---

## Command Categories

| Category | Commands | Return Format | Primary Use Case |
|----------|----------|---------------|------------------|
| **Content Extraction** | `text`, `html`, `links`, `forms`, `accessibility`, `media`, `data` | Plain text or JSON | Extract structured content from pages |
| **JavaScript Execution** | `js`, `eval` | String or JSON | Execute arbitrary JavaScript in page context |
| **Element Inspection** | `css`, `attrs`, `is`, `inspect` | String or JSON | Query computed styles, attributes, and state |
| **Observability** | `console`, `network`, `dialog` | Timestamped logs | Debug page behavior and track events |
| **Browser State** | `cookies`, `storage` | JSON | Inspect client-side state |
| **Performance** | `perf` | Key-value timing metrics | Measure page load performance |

**Sources:** [browse/src/read-commands.ts:1-6](), [browse/src/commands.ts:21-21](), [browse/src/commands.ts:100-118]()

---

## Content Extraction & Security

### Security Envelope & Filters
Read commands that return untrusted third-party content (e.g., `text`, `html`, `links`) are wrapped in a security envelope to prevent prompt injection. The system also runs content filters to detect exfiltration attempts (e.g., to Webhook.site or RequestBin).

**Implementation:** [browse/src/commands.ts:83-89](), [browse/src/content-security.ts:202-218]()

```mermaid
graph LR
    subgraph "Extraction Pipeline"
    CMD["Read Command"]
    MARK["markHiddenElements()<br/>Injection Detection"]
    EVAL["target.evaluate()<br/>DOM traversal"]
    FILTER["runContentFilters()<br/>Exfiltration Check"]
    WRAP["wrapUntrustedContent()<br/>Security Envelope"]
    end

    CMD --> MARK
    MARK --> EVAL
    EVAL --> FILTER
    FILTER --> WRAP
    WRAP --> STDOUT["CLI Output"]
```

**Sources:** [browse/src/commands.ts:54-64](), [browse/src/content-security.ts:88-164](), [browse/src/content-security.ts:202-218]()

### `text` - Clean Page Text
Extracts visible text from the page body. It uses `getCleanTextWithStripping` to remove `script`, `style`, `noscript`, and `svg` tags, as well as elements marked as hidden (e.g., zero-pixel fonts or same-color text used for injection).

**Implementation:** [browse/src/read-commands.ts:161-177](), [browse/src/content-security.ts:170-186]()

**Sources:** [browse/src/read-commands.ts:161-177](), [browse/src/content-security.ts:170-186]()

---

### `html` - Raw HTML Content
Returns full page HTML or innerHTML of a specific element.
- `browse html` - Full page HTML.
- `browse html <selector|@ref>` - Element innerHTML.

**Sources:** [browse/src/commands.ts:102-102](), [browse/src/read-commands.ts:4-5]()

---

### `links` - Extract All Hyperlinks
Finds all `<a href>` elements and returns their text and URLs in the format `Text → URL`.

**Sources:** [browse/src/commands.ts:103-103](), [browse/test/commands.test.ts:161-167]()

---

### `forms` - Form Field Discovery
Extracts structured form metadata including actions, methods, and field types (input, select, textarea).

**Sources:** [browse/src/commands.ts:104-104](), [browse/test/commands.test.ts:169-181]()

---

## JavaScript Execution Commands

### Security and Wrapping
The `js` and `eval` commands include a wrapping mechanism to support `await` keywords in top-level code by injecting an async IIFE.

- `hasAwait(code)`: Detects `await` keywords [browse/src/read-commands.ts:26-29]().
- `needsBlockWrapper(code)`: Checks if code contains multi-line logic or declarations like `const` [browse/src/read-commands.ts:117-126]().
- `wrapForEvaluate(code)`: Wraps code in `(async()=>{ ... })()` if needed [browse/src/read-commands.ts:129-136]().

### Output Redirection (`--out`)
Allows writing execution results (e.g., a PNG data URL from a canvas) directly to disk, avoiding large stdout transfers.
- `parseOutArgs(args)`: Extracts `--out` and `--raw` flags [browse/src/read-commands.ts:154-175]().
- `writeEvalResult(outPath, str, opts)`: Handles the file write and base64 decoding [browse/src/read-commands.ts:180-205]().

**Sources:** [browse/src/read-commands.ts:26-205](), [browse/src/commands.ts:109-110]()

---

## Element Inspection Commands

### `is` - State Check
Checks element states: `visible`, `hidden`, `enabled`, `disabled`, `checked`, `editable`, and `focused`.

**Sources:** [browse/src/commands.ts:113-113](), [browse/src/read-commands.ts:4-5]()

---

### `inspect` - CDP Inspector
Uses the Chrome DevTools Protocol to retrieve deep element metadata, including the accessibility tree, box model, and computed styles.

**Implementation:** [browse/src/cdp-inspector.ts:1-43](), [browse/src/read-commands.ts:15-15]()

**Sources:** [browse/src/read-commands.ts:15-15](), [browse/src/commands.ts:18-18]()

---

## Observability Commands

### Buffer Architecture
Events are captured by Playwright listeners in `BrowserManager` and stored in circular memory buffers.

```mermaid
graph TB
    subgraph "Chromium Events"
        ConsoleEv["page.on('console')"]
        NetworkEv["page.on('response')"]
        DialogEv["page.on('dialog')"]
    end

    subgraph "In-Memory Buffers (buffers.ts)"
        ConsoleBuf["consoleBuffer<br/>CircularBuffer"]
        NetworkBuf["networkBuffer<br/>CircularBuffer"]
        DialogBuf["dialogBuffer<br/>CircularBuffer"]
    end

    subgraph "Read Command Handlers"
        ConsoleCmd["browse console"]
        NetworkCmd["browse network"]
        DialogCmd["browse dialog"]
    end

    ConsoleEv --> ConsoleBuf
    NetworkEv --> NetworkBuf
    DialogEv --> DialogBuf

    ConsoleCmd --> ConsoleBuf
    NetworkCmd --> NetworkBuf
    DialogCmd --> DialogBuf
```

**Sources:** [browse/src/browser-manager.ts:20-20](), [browse/src/read-commands.ts:10-10](), [browse/src/commands.ts:114-116]()

---

## Browser State & Performance

### `cookies` - Cookie Inspection
Returns cookies in JSON. Sensitive values are redacted using `SENSITIVE_COOKIE_NAME` and `SENSITIVE_COOKIE_VALUE` regex patterns.

**Implementation:** [browse/src/read-commands.ts:22-23](), [browse/src/commands.ts:117-117]()

**Sources:** [browse/src/read-commands.ts:22-23](), [browse/src/commands.ts:117-117]()

---

### `perf` - Navigation Timing
Returns page load performance metrics using the browser's `performance.getEntriesByType('navigation')` API.

**Sources:** [browse/src/commands.ts:119-119](), [browse/src/read-commands.ts:5-5]()

---

# Page: Write Commands

# Write Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



This document covers write commands in the browse infrastructure: commands that mutate browser state through navigation, element interaction, form manipulation, and configuration changes. These commands modify the page or browser context and return plain text status messages.

For non-mutating content extraction commands, see [Read Commands](4.5.1). For server control and multi-command operations, see [Meta Commands](4.5.3).

## Overview

Write commands are side-effecting operations handled by the `handleWriteCommand()` function [browse/src/write-commands.ts:132-137](). They differ from read commands in three key ways:

1.  **Mutation**: They change browser state (navigate, click, fill forms, set cookies, or modify styles).
2.  **Navigation Awareness**: Many commands wait for `domcontentloaded` after execution to ensure the page is ready for the next instruction [browse/src/write-commands.ts:150,165,170,175,234]().
3.  **Timeout Defaults**: Most operations use a 5-second timeout for element interaction [browse/src/write-commands.ts:205,234,246,258,270,282,315](), while navigation-heavy operations use 15 seconds [browse/src/write-commands.ts:150,165,170,175]().

The function signature accepts the command name, arguments, the current `TabSession`, and the `BrowserManager` instance:

```typescript
export async function handleWriteCommand(
  command: string,
  args: string[],
  session: TabSession,
  bm: BrowserManager
): Promise<string>
```

**Sources:** [browse/src/write-commands.ts:132-137](), [browse/src/write-commands.ts:143-315]()

## Command Dispatch Architecture

The following diagram bridges the Natural Language space (CLI commands) to the Code Entity space (functions and classes).

### Write Command Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace(CLI)"
        CLI_CMD["'browse click @e1'"]
    end
    
    subgraph "CodeEntitySpace(Server/Logic)"
        ServerHandler["server.ts: handleRequest()"]
        WRITE_SET["WRITE_COMMANDS Set"]
        WriteHandler["handleWriteCommand()<br/>write-commands.ts:132"]
        BM["BrowserManager<br/>browser-manager.ts:149"]
        TS["TabSession<br/>tab-session.ts:14"]
        PageObj["Playwright Page"]
    end

    CLI_CMD -->|"HTTP POST /command"| ServerHandler
    ServerHandler -->|"Check membership"| WRITE_SET
    WRITE_SET -->|"Dispatch"| WriteHandler
    WriteHandler -->|"Get session page"| TS
    TS -->|"Return Page"| PageObj
    WriteHandler -->|"Execute mutation"| PageObj
    PageObj -->|"Return status"| WriteHandler
    WriteHandler -->|"Return text"| CLI_CMD
```

Write commands are routed through the server's command dispatcher. The server checks if the command exists in the `WRITE_COMMANDS` set defined in `commands.ts` [browse/src/commands.ts:22-30](), then delegates to `handleWriteCommand()` [browse/src/write-commands.ts:132](). After execution, a plain text status message is returned to the CLI.

**Sources:** [browse/src/write-commands.ts:132-137](), [browse/src/commands.ts:22-30](), [browse/src/browser-manager.ts:149]()

## Navigation Commands

| Command | Syntax | Description | Wait Behavior |
| :--- | :--- | :--- | :--- |
| `goto` | `browse goto <url>` | Navigate to URL | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:150]() |
| `back` | `browse back` | Navigate backward in history | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:165]() |
| `forward` | `browse forward` | Navigate forward in history | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:170]() |
| `reload` | `browse reload` | Reload current page | Waits for `domcontentloaded`, 15s timeout [browse/src/write-commands.ts:175]() |
| `load-html` | `browse load-html <file>` | Load HTML via setContent | Optional `--wait-until` [browse/src/write-commands.ts:451-460]() |

### goto
The `goto` command validates the URL before navigating to prevent restricted access or protocol violations [browse/src/write-commands.ts:149](). It returns the HTTP status code of the response [browse/src/write-commands.ts:151-152](). It is blocked when the browser is currently focused on an `iframe` [browse/src/write-commands.ts:145](). Before navigation starts, it clears any cached HTML in the session to prevent stale content resurrection [browse/src/write-commands.ts:150]().

**Sources:** [browse/src/write-commands.ts:144-153](), [browse/src/url-validation.ts:1-22]()

### load-html
The `load-html` command uses Playwright's `setContent` to render HTML. It accepts a file path or a `--from-file` JSON payload for large content to avoid Windows command-line length limits [browse/src/write-commands.ts:446-465](). Loaded HTML is stored in the `TabSession` to survive context recreations (e.g., during viewport scaling) [browse/src/write-commands.ts:488-490]().

**Sources:** [browse/src/write-commands.ts:443-492]()

## Element Interaction Commands

Interaction commands rely on the `TabSession` to resolve selectors, specifically handling the mapping between `@ref` identifiers and Playwright `Locator` objects.

### Interaction Execution Logic
```mermaid
graph TD
    subgraph "InteractionLogic"
        Resolve["session.resolveRef(selector)<br/>tab-session.ts"]
        CheckRef{"Is @ref?"}
        GetLocator["Get from refMap"]
        NormalCSS["Use CSS string"]
    end

    subgraph "PlaywrightActions"
        Action["locator.click()<br/>OR<br/>page.click()"]
        WaitNav["page.waitForLoadState<br/>('domcontentloaded')"]
    end

    Resolve --> CheckRef
    CheckRef -->|"Yes"| GetLocator
    CheckRef -->|"No"| NormalCSS
    GetLocator --> Action
    NormalCSS --> Action
    Action --> WaitNav
```

### click
The `click` command includes specialized logic for `<option>` elements. If a user tries to click an `@ref` that points to a real HTML `option`, the system automatically routes this to a `selectOption` call on the parent `select` element [browse/src/write-commands.ts:188-202](). If a standard click fails on an `option` tag, an enhanced error message is thrown to guide the AI agent [browse/src/write-commands.ts:215-227]().

**Sources:** [browse/src/write-commands.ts:183-232]()

### fill, select, and hover
*   **fill**: Sets the value of an input field. It joins all remaining arguments into a single string to support multi-word input [browse/src/write-commands.ts:235-236]().
*   **select**: Selects an option in a dropdown by value, label, or visible text [browse/src/write-commands.ts:247-258]().
*   **hover**: Moves the mouse over an element [browse/src/write-commands.ts:260-270]().

**Sources:** [browse/src/write-commands.ts:234-270]()

### wait
The `wait` command supports both element visibility and page load states:
*   `--networkidle`: Waits until there are no network connections for at least 500ms [browse/src/write-commands.ts:304-307]().
*   `--load`: Waits for the full `load` event [browse/src/write-commands.ts:309-312]().
*   **Selector**: Waits for a specific element (or `@ref`) to be visible [browse/src/write-commands.ts:317-324]().

**Sources:** [browse/src/write-commands.ts:301-324]()

### scroll
If a selector is provided, it scrolls that element into view [browse/src/write-commands.ts:288-295](). If no selector is provided, it scrolls to the bottom of the page using `window.scrollTo` via `page.evaluate` [browse/src/write-commands.ts:297-298]().

**Sources:** [browse/src/write-commands.ts:286-299]()

## Keyboard and File Commands

| Command | Syntax | Description |
| :--- | :--- | :--- |
| `type` | `browse type <text>` | Types text into the currently focused element [browse/src/write-commands.ts:272-277]() |
| `press` | `browse press <key>` | Presses a single key or modifier combo (e.g., `Enter`, `Shift+Tab`) [browse/src/write-commands.ts:279-284]() |
| `upload` | `browse upload <sel> <file>` | Sets files for an `<input type="file">` [browse/src/write-commands.ts:338-347]()

**Sources:** [browse/src/write-commands.ts:272-284](), [browse/src/write-commands.ts:338-347]()

## Page Modification and Styling

The `browse` tool includes advanced commands for modifying the visual state of the page, often used for live CSS editing or cleaning up noise before screenshots.

### style
Modifies the CSS of an element using the Chrome DevTools Protocol (CDP) via the `cdp-inspector`. It supports `style <selector> <property> <value>`, `style --undo` to revert the last change, and `style --reset` to clear all modifications [browse/src/write-commands.ts:369-389]().

### cleanup
Aggressively removes common page clutter (ads, cookie banners, overlays, social widgets) using a predefined list of `CLEANUP_SELECTORS` [browse/src/write-commands.ts:28-130](). This is primarily used to prepare a page for a "clean" screenshot or readability [browse/src/write-commands.ts:391-422](). The categories include:
*   **ads**: Google Ads, DoubleClick, and generic banner patterns [browse/src/write-commands.ts:29-54]().
*   **cookies**: Consent frameworks like OneTrust, Cookiebot, and TrustArc [browse/src/write-commands.ts:55-75]().
*   **overlays**: Paywalls, newsletter popups, and app download banners [browse/src/write-commands.ts:76-100]().
*   **social**: Share buttons and follow prompts [browse/src/write-commands.ts:121-129]().
*   **clutter**: Audio players, sidebar games, and recirculation widgets [browse/src/write-commands.ts:101-117]().

**Sources:** [browse/src/write-commands.ts:369-422](), [browse/src/write-commands.ts:28-130]()

## Configuration and Auth Commands

### cookie and cookie-import
*   **cookie**: Sets a single cookie on the current domain [browse/src/write-commands.ts:326-336]().
*   **cookie-import**: Imports a batch of cookies from a JSON file [browse/src/write-commands.ts:349-355]().
*   **cookie-import-browser**: Interactive command that allows importing cookies from local installations of Chrome, Brave, or Edge [browse/src/write-commands.ts:357-363]().

### header and useragent
*   **header**: Sets custom request headers (e.g., `Authorization`) for the session [browse/src/write-commands.ts:365-367]().
*   **useragent**: Overrides the browser's User-Agent string [browse/src/write-commands.ts:429-431]().

**Sources:** [browse/src/write-commands.ts:326-367](), [browse/src/write-commands.ts:429-431]()

## Dialog Management

Write commands include pre-emptive handlers for browser dialogs (alerts, prompts, confirms):

*   **dialog-accept**: Configures the browser to auto-accept the next dialog. If text is provided, it is sent as the response for prompts [browse/src/write-commands.ts:433-436]().
*   **dialog-dismiss**: Configures the browser to auto-dismiss the next dialog [browse/src/write-commands.ts:438-441]().

**Sources:** [browse/src/write-commands.ts:433-441]()

## Error Handling

Write commands are wrapped in try-catch blocks within the server. If an interaction fails (e.g., a timeout while clicking), the error is propagated back to the user.

*   **Ref Staleness**: Before any interaction, `session.resolveRef()` verifies that the element still exists in the DOM. If the element is gone, it throws an error prompting the agent to re-run `snapshot` [browse/src/tab-session.ts:135-142]().
*   **Click Failures**: Specifically detects if a user tried to click an `<option>` and provides a helpful hint to use `browse select` instead [browse/src/write-commands.ts:215-227]().

**Sources:** [browse/src/write-commands.ts:215-227](), [browse/src/tab-session.ts:135-142]()

---

# Page: Meta Commands

# Meta Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



## Purpose and Scope

This document covers meta commands in the `browse` subsystem. Meta commands are specialized operations that control the server lifecycle, manage browser tabs, generate visual artifacts (screenshots/PDFs), orchestrate command sequences, or handle transitions between headless and headed modes.

Unlike read commands [browse/src/read-commands.ts:1-6]() which extract page data, or write commands [browse/src/write-commands.ts:1-6]() which interact with elements, meta commands operate at the system level. They frequently involve filesystem interaction, state persistence, or complex argument parsing for external rendering engines like `make-pdf`.

**Sources:** [browse/src/meta-commands.ts:1-3](), [browse/src/commands.ts:32-49]()

---

## Command Categories

Meta commands are implemented in `handleMetaCommand()` [browse/src/meta-commands.ts:430]() and are categorized by their impact on the system state:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Tabs** | `tabs`, `tab`, `tab-each`, `newtab`, `closetab` | Multi-page orchestration and parallel navigation. |
| **Server Control** | `status`, `stop`, `restart`, `memory` | Server health, heap snapshots, and lifecycle management. |
| **Visual Output** | `screenshot`, `pdf`, `responsive` | Capture visual state for verification or publication. |
| **Batch Execution** | `chain` | Execute multiple commands in a single HTTP request. |
| **Comparison** | `diff` | Text-level comparison between two URLs. |
| **Handoff** | `handoff`, `resume`, `connect`, `disconnect`, `focus` | Transitions between headless and headed (visible) modes. |
| **State/Monitoring**| `watch`, `state`, `snapshot`, `ux-audit` | Performance watching, state inspection, and ref generation. |
| **Skills** | `skill`, `domain-skill` | Execute predefined browser or domain-specific skill sequences. |
| **CDP** | `cdp` | Raw Chrome DevTools Protocol calls. |

**Sources:** [browse/src/meta-commands.ts:430-580](), [browse/src/commands.ts:32-51]()

---

## Command Routing Architecture

The `browse` server routes incoming HTTP POST requests to specific handlers. Meta commands are unique because they receive an `activeShutdown` callback, allowing them to terminate the persistent daemon (e.g., via the `stop` command).

```mermaid
graph TB
    HTTPRequest["HTTP POST /command<br/>{command, args}"]
    CommandRouter["Command Router<br/>browse/src/server.ts::buildFetchHandler"]
    
    ReadSet["READ_COMMANDS Set<br/>browse/src/commands.ts"]
    WriteSet["WRITE_COMMANDS Set<br/>browse/src/commands.ts"]
    MetaSet["META_COMMANDS Set<br/>browse/src/commands.ts"]
    
    HandleRead["handleReadCommand()<br/>browse/src/read-commands.ts"]
    HandleWrite["handleWriteCommand()<br/>browse/src/write-commands.ts"]
    HandleMeta["handleMetaCommand()<br/>browse/src/meta-commands.ts"]
    
    BrowserManager["BrowserManager<br/>browse/src/browser-manager.ts"]
    ShutdownFn["activeShutdown() callback<br/>graceful server exit"]
    
    Response["HTTP 200 OK<br/>plain text response"]
    
    HTTPRequest --> CommandRouter
    CommandRouter --> ReadSet
    CommandRouter --> WriteSet
    CommandRouter --> MetaSet
    
    ReadSet --> HandleRead
    WriteSet --> HandleWrite
    MetaSet --> HandleMeta
    
    HandleRead --> BrowserManager
    HandleWrite --> BrowserManager
    HandleMeta --> BrowserManager
    HandleMeta --> ShutdownFn
    
    HandleRead --> Response
    HandleWrite --> Response
    HandleMeta --> Response
```

**Diagram: Command dispatch flow showing meta command routing**

**Sources:** [browse/src/meta-commands.ts:430-440](), [browse/src/commands.ts:13-51](), [browse/src/server.ts:15-30](), [browse/src/server.ts:106-108](), [browse/src/server.ts:126-128]()

---

## Tab Management Commands

### Tab State Model

The `BrowserManager` maintains a list of `Page` objects and an `activeTabId`. Tab IDs are integers used to reference specific browser contexts. Each tab's state is encapsulated in a `TabSession` [browse/src/browser-manager.ts:23]().

```mermaid
graph TB
    PagesMap["BrowserManager.pages Map<br/>browse/src/browser-manager.ts::pages"]
    ActiveTabId["BrowserManager.activeTabId<br/>browse/src/browser-manager.ts::activeTabId"]
    
    TabsCmd["browse tabs"]
    TabCmd["browse tab <id>"]
    NewTabCmd["browse newtab [url]"]
    CloseTabCmd["browse closetab [id]"]
    
    GetTabList["bm.getTabListWithTitles()"]
    SwitchTab["bm.switchTab(id)"]
    NewTab["bm.newTab(url)"]
    CloseTab["bm.closeTab(id)"]
    
    TabsCmd --> GetTabList
    TabCmd --> SwitchTab
    NewTabCmd --> NewTab
    CloseTabCmd --> CloseTab
    
    GetTabList --> PagesMap
    SwitchTab --> ActiveTabId
    NewTab --> ActiveTabId
    CloseTab --> ActiveTabId
```

**Diagram: Tab management command flow and state mutations**

**Sources:** [browse/src/meta-commands.ts:442-466](), [browse/src/browser-manager.ts:157-159](), [browse/src/browser-manager.ts:310-350]()

### Command Details

*   **`tabs`**: Lists all open tabs. The active tab is marked for the user. [browse/src/meta-commands.ts:442-447]()
*   **`tab <id>`**: Switches the active session to the specified tab ID. [browse/src/meta-commands.ts:449-454]()
*   **`newtab [url]`**: Spawns a new tab and optionally navigates to a URL. [browse/src/meta-commands.ts:456-460]()
*   **`closetab [id]`**: Closes the specified tab (defaults to current). [browse/src/meta-commands.ts:462-466]()

---

## Visual Output Commands

### screenshot

Captures the current page or a specific element.
- **Flags**: Supports `--viewport` (visible area only), `--clip x,y,w,h`, and `--base64` (data URI output). [browse/src/meta-commands.ts:503-515]()
- **Ref Selection**: Accepts `@ref` tokens (e.g., `@e1`) from a prior snapshot. These are resolved via `session.resolveRef` to a Playwright `Locator`. [browse/src/meta-commands.ts:526-535]()
- **Security**: Output paths must pass `validateOutputPath` to prevent writing outside the project or `/tmp`. [browse/src/meta-commands.ts:517-523]()

**Sources:** [browse/src/meta-commands.ts:499-573](), [browse/src/path-security.ts:13-30]()

### pdf

Generates publication-quality PDFs. This command serves as the frontend for the `make-pdf` engine.
- **Complex Args**: Supports `--format` (e.g., A4, Letter), `--margins`, `--header-template`, and `--page-numbers`. [browse/src/meta-commands.ts:81-137]()
- **Mutex Rules**: Enforces that `--format` is mutex with `--width/--height`, and `--page-numbers` is mutex with `--footer-template`. [browse/src/meta-commands.ts:130-135]()
- **Large Payloads**: Supports `--from-file <path>` to ingest JSON options, bypassing OS command-line length limits. [browse/src/meta-commands.ts:140-165]()

**Sources:** [browse/src/meta-commands.ts:43-171](), [browse/src/meta-commands.ts:490-497]()

---

## Snapshot System

The `snapshot` command generates a YAML-like accessibility tree. It is the primary way agents perceive the page structure and interactive elements.

*   **Implementation**: Uses `page.ariaSnapshot()` to retrieve the tree without DOM mutation. [browse/src/snapshot.ts:159]()
*   **Ref Assignment**: Parses the tree and assigns `@eN` (interactive) or structural refs. [browse/src/snapshot.ts:167-175]()
*   **Interactive Mode (`-i`)**: Filters the tree to roles like `button`, `link`, and `textbox`. [browse/src/snapshot.ts:28-34](), [browse/src/snapshot.ts:63]()
*   **Diff Mode (`-D`)**: Compares the current snapshot against a baseline stored in the `TabSession`. [browse/src/snapshot.ts:67](), [browse/src/meta-commands.ts:592-602]()

**Sources:** [browse/src/snapshot.ts:1-18](), [browse/src/snapshot.ts:138-175](), [browse/src/commands.ts:60-64]()

---

## Batch Execution and Chaining

### chain

Executes multiple commands in a single request. It tokenizes pipe-delimited segments using `tokenizePipeSegment` [browse/src/meta-commands.ts:27-41]() to respect double-quoted strings.

```mermaid
graph TD
    Input["'goto google.com | screenshot'"]
    Tokenizer["tokenizePipeSegment()<br/>browse/src/meta-commands.ts::tokenizePipeSegment"]
    Loop["For each command segment"]
    Executor["executeCommand() callback<br/>browse/test/commands.test.ts::makeChainExecute"]
    Registry["ALL_COMMANDS check<br/>browse/src/commands.ts"]
    
    Input --> Tokenizer
    Tokenizer --> Loop
    Loop --> Executor
    Executor --> Registry
    Registry --> Loop
    Loop --> FinalResult["Join results with \\n\\n"]
```

**Diagram: Chain command logic flow**

**Sources:** [browse/src/meta-commands.ts:25-41](), [browse/src/meta-commands.ts:640-687](), [browse/test/commands.test.ts:58-81]()

---

## Comparison and Monitoring

*   **`diff <url1> <url2>`**: Fetches clean text from two URLs using `getCleanText` [browse/src/read-commands.ts:164]() and produces a unified diff using the `diff` library. [browse/src/meta-commands.ts:689-729]()
*   **`memory [--json]`**: Snapshots the Bun heap, per-tab JS heaps, and Chromium process tree using `bm.getMemorySnapshot()` [browse/src/browser-manager.ts:1990-2058](). [browse/src/meta-commands.ts:756-760]()
*   **`url`**: Prints the current URL of the active tab. [browse/src/meta-commands.ts:468-472]()
*   **`status`**: Returns the server's health status and metadata (PID, port, version). [browse/src/meta-commands.ts:474-478]()

**Sources:** [browse/src/meta-commands.ts:689-760](), [browse/src/read-commands.ts:164-180](), [browse/src/browser-manager.ts:1990-2058]()

---

## Handoff and Resume

The `browse` daemon supports transitioning between headless and headed (visible) browser modes, and even handing off control to an external browser like GBrowser.

*   **`handoff`**: Launches a headed browser instance, transfers the current session state (cookies, local storage, current URL), and then stops the headless daemon. This allows a user to take over browsing from where the agent left off. [browse/src/meta-commands.ts:762-800]()
*   **`resume`**: Connects to an existing headed browser instance (e.g., GBrowser) and takes control of a specific tab. This is the inverse of `handoff`. [browse/src/meta-commands.ts:802-830]()
*   **`connect`**: Connects to an existing headed browser instance without transferring state. [browse/src/meta-commands.ts:832-840]()
*   **`disconnect`**: Disconnects from a headed browser instance, returning control to the user. [browse/src/meta-commands.ts:842-846]()
*   **`focus`**: Brings the headed browser window to the foreground. [browse/src/meta-commands.ts:848-852]()

**Sources:** [browse/src/meta-commands.ts:762-852](), [browse/src/browser-manager.ts:1010-1060]()

---

## Browser Skills and Domain Skills

These commands allow the execution of predefined sequences of browser actions, often tailored for specific tasks or domains.

*   **`skill <skill_name> [args...]`**: Executes a browser-specific skill. These skills are typically defined within the `browse` codebase and provide higher-level abstractions over raw browser commands. The `handleSkillCommand` function [browse/src/browser-skill-commands.ts:10-12]() is responsible for dispatching these. [browse/src/meta-commands.ts:854-860]()
*   **`domain-skill <domain> <skill_name> [args...]`**: Executes a skill specific to a particular domain. This allows for specialized interactions with known websites or web applications. The `handleDomainSkillCommand` function [browse/src/domain-skill-commands.ts:10-12]() handles these requests. [browse/src/meta-commands.ts:862-868]()

**Sources:** [browse/src/meta-commands.ts:854-868](), [browse/src/browser-skill-commands.ts:10-12](), [browse/src/domain-skill-commands.ts:10-12]()

---

## Raw CDP Calls

*   **`cdp <method> [params_json]`**: Allows direct interaction with the Chrome DevTools Protocol (CDP). This is a powerful, low-level command for advanced use cases or debugging. The `withCdpSession` utility [browse/src/cdp-bridge.ts:10-12]() is used to establish a CDP session and send commands. [browse/src/meta-commands.ts:870-876]()

**Sources:** [browse/src/meta-commands.ts:870-876](), [browse/src/cdp-bridge.ts:10-12]()

---

## Server Control

*   **`stop`**: Shuts down the `browse` daemon. This command uses the `activeShutdown` callback provided to `handleMetaCommand` [browse/src/meta-commands.ts:430]() to gracefully terminate the server process. [browse/src/meta-commands.ts:480-484]()
*   **`restart`**: Restarts the `browse` daemon. This is typically handled by the CLI client, which detects a stopped server and relaunches it. [browse/src/meta-commands.ts:486-488]()

**Sources:** [browse/src/meta-commands.ts:480-488](), [browse/src/server.ts:106-108]()

---

# Page: Snapshot System

# Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/PLAN-snapshot-dropdown-interactive.md](browse/PLAN-snapshot-dropdown-interactive.md)
- [browse/src/snapshot.ts](browse/src/snapshot.ts)
- [browse/test/fixtures/dropdown.html](browse/test/fixtures/dropdown.html)
- [browse/test/snapshot.test.ts](browse/test/snapshot.test.ts)

</details>



## Purpose and Scope

The snapshot system is a core infrastructure component of `gstack` that provides a stable, accessibility-based selection layer for browser interaction. It replaces fragile CSS selectors with human-readable `@ref` identifiers (e.g., `@e1`, `@c2`). By parsing the browser's accessibility tree and augmenting it with heuristic-based interaction scans, the system allows AI agents to interact with web elements using the same semantic context available to screen readers.

**Sources:** [browse/src/snapshot.ts:1-18]()

## System Overview

The snapshot system bridges "Natural Language Space" (how a user or AI describes an element) to "Code Entity Space" (Playwright Locators). It leverages `ariaSnapshot` for semantic elements and a custom scanner for non-semantic interactive elements.

```mermaid
graph TB
    subgraph "CLI Entry"
        SnapshotCmd["'browse snapshot -i'"]
        HandleSnapshot["'handleSnapshot() (snapshot.ts)'"]
    end
    
    subgraph "Natural Language Space"
        AriaTree["'YAML Accessibility Tree'"]
        RefID["'@eN / @cN References'"]
    end

    subgraph "Code Entity Space"
        PlaywrightAPI["'Playwright ariaSnapshot()'"]
        TabSession["'TabSession (tab-session.ts)'"]
        RefMap["'Map<string, RefEntry>'"]
        Locator["'Playwright Locator'"]
    end
    
    SnapshotCmd --> HandleSnapshot
    HandleSnapshot --> PlaywrightAPI
    PlaywrightAPI --> AriaTree
    HandleSnapshot --> RefMap
    RefMap --> TabSession
    RefID -.-> Locator
    Locator -.-> TabSession
```

**Diagram: Bridging Natural Language to Code Entities**

**Sources:** [browse/src/snapshot.ts:138-168](), [browse/src/tab-session.ts:23-23](), [browse/src/browser-manager.ts:158-159]()

## The Ref-Based Selection System

### @eN vs @cN Reference Scheme
The system distinguishes between elements found via the standard accessibility tree and those found via interaction heuristics:
*   **`@eN` (Element Refs):** Derived from `ariaSnapshot`. These represent semantic elements like buttons, links, and headings [browse/src/snapshot.ts:6-9]().
*   **`@cN` (Cursor Refs):** Derived from the "cursor-interactive" scan. These represent `div`, `span`, or `li` elements that have `cursor: pointer`, `onclick` handlers, or `tabindex` but lack proper ARIA roles [browse/src/snapshot.ts:70-70](), [browse/src/snapshot.ts:44-44]().

### Two-Pass Disambiguation
To ensure `@ref` stability, `handleSnapshot` performs two passes:
1.  **Counting Pass:** Iterates through the tree to count occurrences of `role:name` pairs in a `roleNameCounts` map [browse/src/snapshot.ts:172-182]().
2.  **Assignment Pass:** Assigns IDs. If a `role:name` pair is not unique, the system appends `.nth(index)` to the Playwright Locator to ensure the correct element is targeted [browse/src/snapshot.ts:184-212]().

**Sources:** [browse/src/snapshot.ts:6-9](), [browse/src/snapshot.ts:172-212]()

## Data Flow: From Snapshot to Interaction

The lifecycle of a reference starts with a `snapshot` call and ends with a mutating command like `click` or `fill`.

```mermaid
sequenceDiagram
    participant CLI as browse CLI
    participant Server as Server (server.ts)
    participant Snap as Snapshot Handler (snapshot.ts)
    participant Session as TabSession
    participant Write as Write Handler (write-commands.ts)

    CLI->>Server: POST /command (snapshot -i)
    Server->>Snap: handleSnapshot(args, session)
    Snap->>Snap: ariaSnapshot() + cursorScan()
    Snap->>Session: setRefMap(newMap)
    Snap-->>CLI: Return formatted text with @e1, @c1...
    
    Note over CLI, Write: Subsequent interaction
    
    CLI->>Server: POST /command (click @e1)
    Server->>Write: handleWriteCommand('click', ['@e1'], session)
    Write->>Session: getRefMap().get('@e1')
    Session-->>Write: Return Locator
    Write->>Write: locator.click()
    Write-->>CLI: Success/Error
```

**Diagram: Reference Lifecycle and Resolution**

**Sources:** [browse/src/server.ts:31-31](), [browse/src/snapshot.ts:211-212](), [browse/src/write-commands.ts:132-140](), [browse/src/tab-session.ts:23-23]()

## Advanced Snapshot Features

### Diff Mode (`-D` / `--diff`)
When the `--diff` flag is used, the system compares the current accessibility tree against the one stored in the previous snapshot for that tab. It returns a unified diff, allowing the agent to see exactly how the UI changed after an action (e.g., a modal appearing or a loading state resolving) [browse/src/snapshot.ts:67-67](), [browse/src/meta-commands.ts:36-36]().

### Annotated Screenshots (`-a` / `--annotate`)
This generates a screenshot where every assigned `@ref` is highlighted with a red bounding box and a text label. This is primarily used for visual debugging and for providing the AI agent with a visual map of the interactive surface [browse/src/snapshot.ts:68-68]().
*   **Heatmaps (`-H`):** Allows passing a JSON map of refs to colors (e.g., `{"@e1": "green"}`) to highlight specific elements based on external logic [browse/src/snapshot.ts:71-71]().

### Cursor-Interactive Scan (`-C`)
This scan is essential for modern SPAs. It injects a script into the page to find elements that "look" clickable to a user but are invisible to the accessibility tree. It prioritizes "floating containers" (portals/popovers) to ensure dropdown menus are captured [browse/PLAN-snapshot-dropdown-interactive.md:33-54](). The `-C` flag is automatically enabled when the `-i` (interactive) flag is used [browse/PLAN-snapshot-dropdown-interactive.md:33-35]().

**Sources:** [browse/src/snapshot.ts:67-71](), [browse/PLAN-snapshot-dropdown-interactive.md:33-54](), [browse/src/meta-commands.ts:36-36]()

## Implementation Details

### Snapshot Flags Reference
Flags are defined in a central metadata array `SNAPSHOT_FLAGS` which drives both the CLI parser and the skill documentation generator.

| Flag | Option Key | Description |
| :--- | :--- | :--- |
| `-i` | `interactive` | Only interactive elements. Auto-enables `-C` [browse/src/snapshot.ts:63-63](). |
| `-c` | `compact` | Removes empty structural nodes from output [browse/src/snapshot.ts:64-64](). |
| `-d <N>` | `depth` | Limits tree depth (0 = root only) [browse/src/snapshot.ts:65-65](). |
| `-s <sel>` | `selector` | Scopes the snapshot to a specific CSS selector [browse/src/snapshot.ts:66-66](). |
| `-D` | `diff` | Unified diff against previous baseline [browse/src/snapshot.ts:67-67](). |
| `-a` | `annotate` | Annotated screenshot with ref labels [browse/src/snapshot.ts:68-68](). |
| `-o <path>`| `outputPath` | Custom path for the annotated screenshot [browse/src/snapshot.ts:69-69](). |
| `-C` | `cursorInteractive`| Scan for divs with `cursor:pointer` or `onclick` [browse/src/snapshot.ts:70-70](). |

### Staleness and Invalidation
Refs are stored per-tab in the `TabSession`. They are invalidated under the following conditions:
1.  **Navigation:** Any `goto`, `back`, `forward`, or `reload` clears the ref map [browse/src/write-commands.ts:148-150]().
2.  **Re-Snapshot:** Calling `snapshot` again overwrites the existing map with fresh Locators [browse/src/snapshot.ts:211-212]().
3.  **Context Recreation:** Viewport scaling (`--scale`) recreates the browser context, requiring a fresh snapshot [browse/SKILL.md.tmpl:121]().

**Sources:** [browse/src/snapshot.ts:55-72](), [browse/src/write-commands.ts:148-150](), [browse/SKILL.md.tmpl:121]()

---

# Page: State & Persistence

# State & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/bin/remote-slug](browse/bin/remote-slug)
- [browse/src/audit.ts](browse/src/audit.ts)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/config.ts](browse/src/config.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/url-validation.ts](browse/src/url-validation.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/browser-manager-custom-chromium.test.ts](browse/test/browser-manager-custom-chromium.test.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/config.test.ts](browse/test/config.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [browse/test/server-no-import-side-effects.test.ts](browse/test/server-no-import-side-effects.test.ts)

</details>



This page provides a detailed technical overview of state management and persistence in the `gstack` browse subsystem. It covers the coordination between the CLI and the persistent server daemon via state files, buffers and log flushing behavior for console, network, and dialog events, authentication via token registry, multi-workspace isolation, and cookie/session persistence.

---

## State File System

The browse subsystem relies heavily on a JSON state file as the core artifact coordinating the lifecycle and connectivity of the browse server daemon and CLI client. This state file acts as the single source of truth for anyone wishing to connect to or manage the persistent browse daemon.

### State File Structure

The state file (by default `<project-root>/.gstack/browse.json`) stores metadata about the browsing daemon instance, including its identifying process info and configuration:

| Field         | Type    | Description                                                                                                         |
|---------------|---------|---------------------------------------------------------------------------------------------------------------------|
| `pid`         | number  | Process ID of the running server, used for liveness checks                                                         |
| `port`        | number  | HTTP port number the server listens on (randomly selected or specified via `BROWSE_PORT` environment variable)       |
| `token`       | string  | UUID bearer token used for authentication between CLI and server                                                   |
| `startedAt`   | string  | ISO timestamp indicating server start time                                                                         |
| `serverPath`  | string  | Absolute filesystem path to the server script or binary (main entry file)                                           |
| `binaryVersion` | string | Git SHA hash or similar representing the $B binary build version                                                   |
| `mode`        | string  | Launch mode, either `"launched"` (headless) or `"headed"` (visible browser)                                          |
| `configHash`  | string  | Hash derived from proxy config and headed flag to detect daemon config mismatches                                  |
| `xvfbPid`     | number  | Process ID of the virtual frame buffer server (Xvfb) if launched on Linux/Unix platforms                             |
| `xvfbStartTime`| number | Timestamp of Xvfb server start (optional)                                                                           |
| `chromiumPid` | number  | PID of the Chromium process launched by Playwright for the daemon                                                   |
| `chromiumStartTime` | string | Chromium launch timestamp                                                                                        |

This state file is read by the CLI on each invocation to determine if it can connect to an existing server or needs to spawn a new one. If the daemon is not alive, or the version has changed, or ports mismatch, the CLI restarts the daemon.

> **Note:** The CLI expects this JSON file in a fixed location under `.gstack` within the project root, ensuring project isolation.

**Sources:** [browse/src/cli.ts:121-138](), [browse/src/server.ts:10-14](), [browse/src/config.ts:59-85]()

---

### State File Location Resolution

The resolution of the state file and associated logs follows this logic:

1. If the `BROWSE_STATE_FILE` environment variable is set, it is used verbatim as the state file path.

2. Otherwise, the system attempts to detect the Git root directory (`git rev-parse --show-toplevel`). If found, the `.gstack` directory is placed there.

3. If Git root detection fails, `process.cwd()` is used as the project directory.

The browse state directory is then `<projectDir>/.gstack/`, and the state file is `<stateDir>/browse.json`. Log files are located alongside it (e.g., `browse-console.log`).

This design enables workspace isolation and multi-project concurrency without conflicts.

```mermaid
graph TB
  start("Start resolveConfig()")
  envCheck{"Is BROWSE_STATE_FILE\nset in env?"}
  useEnv["Use BROWSE_STATE_FILE\nas stateFile"]
  deriveProject["Derive projectDir\nas parent of .gstack/"]
  gitCheck{"Can getGitRoot() find repo root?"}
  useGit["Use gitRoot as\nprojectDir"]
  useCwd["Use process.cwd() as\nprojectDir"]
  finalize["Finalize paths:\nstateDir = projectDir/.gstack\nstateFile = stateDir/browse.json"]
  end("Return BrowseConfig")

  start --> envCheck
  envCheck -- "Yes" --> useEnv --> deriveProject --> finalize
  envCheck -- "No" --> gitCheck
  gitCheck -- "Yes" --> useGit --> finalize
  gitCheck -- "No" --> useCwd --> finalize
  finalize --> end
```

**Sources:** [browse/src/config.ts:32-79]()

---

### State File Lifecycle & CLI-Server Coordination

The CLI orchestrates server lifecycle and command dispatch through this state file:

- **Startup:** On CLI invocation, it attempts to read the `.gstack/browse.json` file. If missing or stale (no live process, wrong version), it spawns the server process in the background, passing the state file path as `BROWSE_STATE_FILE` environment.

- **Health Checks:** After spawn, the CLI polls the `/health` HTTP endpoint on the reported port to confirm readiness (up to a configurable timeout, default ~15s).

- **Command Dispatch:** Subsequent CLI commands use the `port` and `token` from the state file to POST commands to the browse server.

- **Idle Shutdown:** The server runs with a configurable idle timeout (default 30 minutes), after which it safely shuts down and deletes the state file to prevent stale connection attempts.

**Sequence Diagram**

```mermaid
sequenceDiagram
  participant CLI as "browse CLI (cli.ts)"
  participant StateFile as ".gstack/browse.json"
  participant Server as "Bun HTTP Server (server.ts)"
  
  Note over CLI,StateFile: CLI startup checks state file
  CLI->>StateFile: readState()
  StateFile-->>CLI: null or data

  alt State file missing or dead server
    CLI->>CLI: startServer() via nodeSpawn, passing BROWSE_STATE_FILE
    Server->>Server: initRegistry(cfg.authToken)
    Server->>Server: BrowserManager.launch()
    Server->>StateFile: writeSecureFile(config.stateFile, server info)
  end

  Note over CLI,Server: CLI polls health endpoint
  CLI->>Server: GET /health
  Server-->>CLI: {status: "healthy"}

  Note over CLI,Server: CLI sends command POSTs
  CLI->>Server: POST /command with Bearer token

  Note over Server: Server detects idle timeout
  Server->>StateFile: safeUnlink(config.stateFile)
  Server->>Server: process.exit(0)
```

**Sources:** [browse/src/cli.ts:141-179](), [browse/src/server.ts:3-15]()

---

## Authentication & Token Registry

The browse server uses a token-based registry system to authenticate incoming HTTP commands. The bearer token in the state file authenticates CLI-issued requests.

- **Token Sanitization:** Tokens must be at least 16 characters after stripping all Unicode whitespace (including BOM, zero-width spaces, etc.) to avoid weak keys [browse/src/server.ts:120-125]().

- **Scoped Tokens:** While the CLI usually uses a root token, the token registry supports scoped tokens restricted by command types or domain scopes. This is managed in the `token-registry.ts` module.

- **Validation & Rate Limiting:** Incoming requests are validated against the token registry. Rate limits prevent abuse.

- **Registry Initialization:** The server initializes the token registry with the configured token on startup.

> The token passed via `BROWSE_AUTH_TOKEN` environment or generated randomly on server startup is the source of truth for authentication.

**Sources:** [browse/src/server.ts:31-37](), [browse/src/server.ts:120-125]()

---

## Buffer System & Log Flushing

To maintain an efficient memory footprint and provide relevant data to the AI agents, `gstack` uses circular in-memory buffers for console logs, network request logs, and browser dialog events.

### Circular Buffers

- **Console Buffer:** Captures `console.log()`, `warn`, and `error` entries from the page through the `addConsoleEntry` interface.

- **Network Buffer:** Records metadata for requests and responses, including URLs, timings, statuses, and response sizes.

- **Dialog Buffer:** Stores all encountered browser dialogs (alerts, confirms, prompts), including user interaction results.

These buffers are implemented as rolling circular buffers that discard oldest entries beyond their fixed capacity, preventing unbounded growth in long-lived browsing sessions.

### Flushing to Disk

- Each buffer supports asynchronous flushing to its corresponding log file in `<stateDir>`:

  - Console buffer → `browse-console.log`

  - Network buffer → `browse-network.log`

  - Dialog buffer → `browse-dialog.log`

- The server periodically flushes buffers to disk to persist data for audit trails.

- Additionally, a structured audit log `browse-audit.jsonl` records all commands issued to the server for security and traceability.

### Interaction Flow

- The browser manager intercepts runtime events (console, network, dialogs).

- These events are funneled to their respective in-memory buffers.

- Buffers append new entries and periodically flush diffed data to the disk log files.

```mermaid
graph TD
  subgraph "Buffers & Logs"
    ConsoleBuffer["CircularBuffer(console)"]
    NetworkBuffer["CircularBuffer(network)"]
    DialogBuffer["CircularBuffer(dialog)"]
    ConsoleLogFile["browse-console.log"]
    NetworkLogFile["browse-network.log"]
    DialogLogFile["browse-dialog.log"]
    AuditLogFile["browse-audit.jsonl"]
  end

  BrowserManager-- "console events" -->ConsoleBuffer
  BrowserManager-- "network events" -->NetworkBuffer
  BrowserManager-- "dialog events" -->DialogBuffer

  ConsoleBuffer-- "async flush" -->ConsoleLogFile
  NetworkBuffer-- "async flush" -->NetworkLogFile
  DialogBuffer-- "async flush" -->DialogLogFile
  
  Server-- "commands executed" -->AuditLogFile
```

**Sources:** [browse/src/server.ts:6-14](), [browse/src/browser-manager.ts:20](), [browse/src/config.ts:74-84]()

---

## Multi-Workspace Isolation

`gstack` isolates browsing state and daemons on a per-project basis to enable concurrent work in multiple repositories without port or state conflicts.

### Project-Local State and Logs

- All persistent files (`browse.json`, logs) reside under the `.gstack` directory inside the project root detected by Git.

- This isolates state files across workspaces naturally.

### Port Randomization & Health Checking

- The server defaults to allocating a random port between 10000-60000 unless overridden by `BROWSE_PORT`.

- The CLI reads `browse.json` to get the port and uses HTTP health probes to confirm the correct server is active.

- The CLI also uses `isProcessAlive` on the PID for additional liveness checks, preventing cross-project contamination.

### Remote Slug Derivation

- The function `getRemoteSlug()` derives a slug like `owner-repo` from the Git remote `origin` URL.

- This slug can be used for organizing project-level telemetry or ephemeral contexts globally without collision.

### Security Invariants & Path Safety

- `validateOutputPath` and `validateReadPath` enforce that all accessed files (screenshots, PDFs, input files) reside in safe directories (`TEMP_DIR` or project workspace).

- The server enforces `validateTempPath` for temporary files to prevent path escapes.

- These security measures prevent the browser or server from leaking or accessing files outside the intended workspace, maintaining information isolation.

### Data Sanitization

- All page content strings passing from browse server to CLI or AI are sanitized to strip lone UTF-16 surrogate halves.

- This prevents JSON and downstream API consumers (notably Anthropic's) from crashing on malformed surrogate pairs.

### Cookies and Session Persistence

- The `BrowserManager` serializes cookies and storage state on context recreation.

- On `recreateContext()`, current session cookies and storage are saved and restored to the new context.

- This preserves logged-in sessions, stateful browsing, and persistence across crashes or viewport changes.

```mermaid
graph LR
  CLI["browse CLI"] -- reads/writes --> StateFile[".gstack/browse.json"]
  CLI -- health check --> Server["Bun HTTP browsing daemon"]
  Server -- reads/writes --> Logs[".gstack/*.log"]
  Server -- manages --> BrowserManager["BrowserManager instance"]
  BrowserManager -- buffers events --> Buffers["console/network/dialog CircularBuffers"]
  BrowserManager -- session sync --> Cookies["cookies + localStorage/sessionStorage"]
  
  StateFile -. isolates per-project .gstack/ .-> CLI
  Logs -. per-project storage .-> Server
  
  subgraph "Multi Workspace"
    StateFile
    Logs
  end
  
  subgraph "In-Memory Buffers"
    Buffers
  end
```

**Sources:** [browse/src/config.ts:32-79](), [browse/src/cli.ts:150-175](), [browse/src/server.ts:11-13](), [browse/src/meta-commands.ts:13-21](), [browse/src/meta-commands.ts:140-151](), [browse/src/browser-manager.ts:13-16]()

---

# Summary

The state and persistence layer of `gstack` consists of:

- A project-local JSON state file (`browse.json`) acting as the canonical daemon locator and authentication artifact.

- Circular memory buffers for capturing console, network, and dialog events, with asynchronous flushing into secure log files for audit and AI context.

- A robust token registry validating command permissions.

- Per-project isolation of state and daemon processes, enabled by automatic Git root discovery, random port assignment, and health checks.

- Sanitization and secure path enforcement for all content and file access.

- Cookie and session persistence to maintain browser state seamlessly after context recreations or crashes.

This design ensures reliable, secure, and isolated browser state management enabling the powerful multi-host, multi-workspace operation of `gstack`.

---

# References for Further Reading

- [browse/src/server.ts](browse/src/server.ts:1-128) - overview of server lifecycle, buffer flushing, state file details

- [browse/src/cli.ts](browse/src/cli.ts:120-179) - detailed CLI state file reading, server startup/health checks

- [browse/src/config.ts](browse/src/config.ts:30-85) - config resolution, stateDir and browse.json path derivation

- [browse/src/browser-manager.ts](browse/src/browser-manager.ts:10-40) - buffers and session persistence inside the browser manager

- [browse/src/meta-commands.ts](browse/src/meta-commands.ts:10-30) - command handling and path validation

- [browse/src/token-registry.ts](browse/src/token-registry.ts) - not shown but relevant for token auth system

---

# Page: Design Binary

# Design Binary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents-digest/gstack-AGENTS.md](agents-digest/gstack-AGENTS.md)
- [design-html/SKILL.md](design-html/SKILL.md)
- [design-shotgun/SKILL.md](design-shotgun/SKILL.md)
- [design/src/check.ts](design/src/check.ts)
- [design/src/evolve.ts](design/src/evolve.ts)
- [design/src/generate.ts](design/src/generate.ts)
- [design/src/iterate.ts](design/src/iterate.ts)
- [design/src/serve.ts](design/src/serve.ts)
- [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [scripts/resolvers/design.ts](scripts/resolvers/design.ts)

</details>



The Design Binary (invoked as `$D`) is a specialized command-line utility within the `gstack` system tailored for AI-powered UI mockup generation, exploration of design variants, comparison boards, and design-to-code workflows. It enables an AI-assisted visual design process that converts natural language briefs into high-fidelity mockups, supports iterative refinements via multi-turn feedback, and facilitates collaboration through local HTTP comparison boards and feedback capture.

---

## Overview

The `$D` binary implements key design-oriented capabilities that underpin multiple `gstack` skills such as `/plan-design-review`, `/design-shotgun`, `/design-html`, and `/codex`. It allows AI agents to generate, iterate, evolve, compare, check, and serve designs in a stateful, feedback-driven pipeline. The binary is the visual expression layer for design thinking inside `gstack`, ensuring UI decisions are demonstrated with concrete artifacts and not just prose.

### Core Capabilities

- **AI Mockup Generation** — Transforms text design briefs into pixel-perfect UI mockups using the OpenAI Responses API with the `image_generation` tool [design/src/generate.ts:2-38]().
- **Variant Creation** — Supports multi-variant generation workflows to suggest distinct creative directions (e.g., minimal, bold, corporate) as facilitated in `/design-shotgun` [design-shotgun/SKILL.md:5-9]().
- **Multi-Turn Iteration** — Maintains conversational threading of design feedback, supporting incremental refinement of UI mockups based on user comments or AI critique [design/src/iterate.ts:1-78]().
- **Visual Evolution** — Starts from a live site screenshot and generates evolved mockups that reflect requested design improvements, leveraging GPT-4o’s vision and image generation [design/src/evolve.ts:1-106]().
- **Quality Gate (Vision Check)** — Uses GPT-4o vision to validate text readability, layout completeness, and visual coherence of generated mockups as an automated QA step [design/src/check.ts:2-89]().
- **Design Comparison Boards** — Runs a local HTTP server presenting design variants and collecting structured user feedback in real time, enabling stateful design review and iteration [design/src/serve.ts:1-195]().

---

## System Architecture

The `$D` binary orchestrates a pipeline bridging **Natural Language Design Briefs** with **Visual Mockups** stored as image files or HTML/CSS artifacts. It works in conjunction with external AI services (OpenAI APIs) and local state stores for persistence and comparison.

### Design Workflow Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["Design Brief (Textual Context)"]
        Feedback["User Feedback (Text/JSON)"]
    end

    subgraph "Design Binary ($D)"
        D_Generate["generate() — design/src/generate.ts"]
        D_Iterate["iterate() — design/src/iterate.ts"]
        D_Evolve["evolve() — design/src/evolve.ts"]
        D_Check["checkMockup() — design/src/check.ts"]
        D_Serve["serve() — design/src/serve.ts"]
    end

    subgraph "External AI Services"
        OpenAI_Img["OpenAI Responses API - image_generation"]
        GPT4o_Vision["OpenAI GPT-4o Vision API"]
    end

    subgraph "State & Storage"
        Session["Session files (readSession/updateSession)"]
        Filesystem["~/.gstack/projects/{repo_slug}/designs/"]
    end

    Brief --> D_Generate
    D_Generate --> OpenAI_Img
    OpenAI_Img --> D_Generate
    D_Generate --> D_Check
    D_Check --> D_Generate

    Feedback --> D_Iterate
    D_Iterate --> Session
    Session --> D_Iterate
    D_Iterate --> OpenAI_Img
    OpenAI_Img --> D_Iterate

    D_Evolve --> GPT4o_Vision
    GPT4o_Vision --> D_Evolve
    D_Evolve --> OpenAI_Img
    OpenAI_Img --> D_Evolve

    D_Generate --> Filesystem
    D_Evolve --> Filesystem
    D_Iterate --> Filesystem

    Filesystem --> D_Serve
    Feedback --> D_Serve
    D_Serve --> Feedback
```

This flow depicts how design briefs move into generation and iteration steps supported by OpenAI image and vision models, with stateful session persistence and comparison serving.

**Sources:**  
[design/src/generate.ts:1-161](), [design/src/iterate.ts:1-78](), [design/src/evolve.ts:1-106](), [design/src/check.ts:2-89](), [design/src/serve.ts:1-195]()  
[design-shotgun/SKILL.md:5-9](), [design-html/SKILL.md:26-31]()

---

## Key Components and Implementation Detail

### 1. AI Mockup Generation (`generate()`)

- Entry point for generating a visual mockup from a design brief.
- Calls OpenAI Responses API with `image_generation` tool, sending a parsed prompt from brief text or file.
- Supports options for output file path, retry counts, image size, and quality.
- On success, saves the output PNG and a session JSON recording prompt and response identifiers.
- Optionally runs a vision-based quality check (`checkMockup`) to ensure the mockup meets text readability and layout standards.
- Uses `callImageGeneration(apiKey, prompt, size, quality)` internally for API requests.

**Typical usage:** from CLI `$D generate --brief "Clean, minimalist login screen" --output ./out/login.png --check`.

**Sources:** [design/src/generate.ts:30-161]()

---

### 2. Stateful Multi-Turn Iteration (`iterate()`)

- Enables refining designs through iterative feedback cycles.
- Loads previous session metadata, including original brief, last response ID, and feedback history.
- Attempts conversational threading using OpenAI’s `previous_response_id` to preserve visual context in conversations.
- On failure of threading (e.g., visual context not retained), falls back to re-generating a new mockup incorporating accumulated feedback concatenated up to the last 5 iterations.
- Persistently updates session data with new response IDs and feedback entries.
- Produces a new mockup PNG reflecting the iteration.

**Sources:** [design/src/iterate.ts:1-78]()

---

### 3. Visual Evolution (`evolve()`)

- Leverages GPT-4o vision to analyze an existing live screenshot of a UI.
- Produces a textual detailed description of the current UI’s layout, color, typography, and content.
- Combines this "analysis" with a design brief describing requested changes.
- Calls OpenAI Responses API with `image_generation` for an "improved" matched mockup that retains existing structure but applies requested alterations.
- Saves the evolved mockup PNG and outputs summary JSON metadata with source and brief.

This mode ensures iterative upgrades start from “reality” and transition towards ideal design guided by text.

**Sources:** [design/src/evolve.ts:2-106]()

---

### 4. Vision-Based Quality Gate / Check (`checkMockup()`)

- Performs a vision AI evaluation of a generated mockup PNG versus the original design brief.
- Validates three critical aspects: text readability (legibility and spelling), layout completeness (presence of requested UI elements), and visual coherence (real UI vs AI artifact).
- Uses OpenAI GPT-4o chat API with vision input to return a single-line result: `PASS` or `FAIL: [issue list]`.
- Non-blocking: any failures in API calls or org verification fallback to `PASS` with warning logged to stderr.
- When integrated into generation workflows, allows retrying on failed quality gate.

**Sources:** [design/src/check.ts:2-89](), [design/src/generate.ts:140-152]()

---

### 5. Comparison Boards and Feedback Handling (`serve()`)

- Runs a local HTTP server serving a comparison board HTML UI, typically for showing multiple design variants side-by-side.
- Supports JSON POSTs:
  - `/api/feedback` — receives user feedback, either final submission or regenerate requests.
  - `/api/reload` — reloads new board HTML after variant regeneration.
  - `/api/progress` — allows the client to poll on regeneration state.
- Automatically opens the board URL in the user's default browser.
- Maintains an internal state machine with `SERVING`, `REGENERATING`, and `DONE` states controlling lifecycle and timeout.
- Writes feedback JSON to disk to support background polling agents.
- Structured telemetry logging is output on stderr for agent consumption.

**Sources:** [design/src/serve.ts:1-195]()

---

## Data Flow & State Management

### Session Files

Design sessions hold conversation context and feedback histories essential for multi-turn iteration:

- Session JSONs include fields such as:
  - `id` (unique session ID)
  - `originalBrief` (text prompt)
  - `lastResponseId` (last OpenAI response ID)
  - `feedbackHistory` (array of incremental user feedback strings)
- Utility functions `readSession()` and `updateSession()` read and mutate these session files on disk [design/src/iterate.ts:13-70]().

### File Organization

Typical project-level data paths for designs:

| Description                   | Path/glob pattern                                 |
|------------------------------|--------------------------------------------------|
| Approved design variants      | `~/.gstack/projects/{repo_slug}/designs/*/approved.json`     |
| Recent project design docs    | `~/.gstack/projects/{repo_slug}/*-design-*.md`               |
| Project Design System File    | `DESIGN.md` in repo root                                         |

These files are consumed by `/design-shotgun` and other skills to keep design states consistent and discoverable [design-shotgun/SKILL.md:20-37]().

---

## Design-to-Code Workflow Integration

- The `$D` binary output PNGs and session metadata serve as input artifacts for the `/design-html` skill.
- `/design-html` generates production-quality Pretext-native HTML/CSS from approved mockups or plans, effectively turning design images and briefs into functional frontend code that supports layout reflow and dynamic content [design-html/SKILL.md:26-31]().
- Skills enforce design consistency through scanning and checklist validation, leveraging `DESIGN.md` and design review methodology encoded as resolvers [scripts/resolvers/design.ts:5-88]().

This pipeline ensures the design vision realized by AI mockups is tightly linked to implementation artifacts, maintaining traceability and fidelity.

---

## Summary Table of Key Files and Commands

| File or Skill              | Role                                                            | Location/Reference                           |
|---------------------------|-----------------------------------------------------------------|----------------------------------------------|
| `generate.ts`             | Single-shot design mockup generation                            | `design/src/generate.ts:1-161`                |
| `iterate.ts`              | Multi-turn AI design refinement workflow                        | `design/src/iterate.ts:1-78`                   |
| `evolve.ts`               | Screenshot-based UI evolution                                   | `design/src/evolve.ts:1-106`                    |
| `check.ts`                | Vision-based mockup quality checking                           | `design/src/check.ts:1-89`                      |
| `serve.ts`                | Local HTTP server for design comparison boards and feedback   | `design/src/serve.ts:1-195`                     |
| `/design-shotgun` skill   | Multi-variant design generation, exploration, and feedback    | `design-shotgun/SKILL.md:5-105`                 |
| `/design-html` skill       | Converts approved mockups/plans to real HTML/CSS              | `design-html/SKILL.md:1-93`                      |
| `design.ts` resolver       | Design checklist and methodology formatting                    | `scripts/resolvers/design.ts:1-88`              |

---

This documentation provides comprehensive technical insight into the `$D` Design Binary in gstack, detailing its implementation, data flow, integration with AI services, and its vital role within broader AI-assisted design workflows.

# END

---

**Sources:**  
[design/src/generate.ts:1-161](), [design/src/iterate.ts:1-78](), [design/src/evolve.ts:1-106](), [design/src/check.ts:1-89](), [design/src/serve.ts:1-195]()  
[design-shotgun/SKILL.md:5-105](), [design-html/SKILL.md:1-93](), [scripts/resolvers/design.ts:1-88]()

---

# Page: Chrome Extension

# Chrome Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



The gstack Chrome extension enables an interactive headed browser experience for the `/browse` skill, enriching the headless Playwright infrastructure with a live user interface within Chromium-based browsers. It provides a side panel UI that visualizes AI-driven browser actions, an element referencing overlay system (@ref), a real-time activity feed, and a specialized Sidebar Agent terminal integration for interactive natural language control.

## Overview

The extension acts as a seamless interface layer, injecting UI components (side panel, overlays) and content scripts into Chromium instances running the gstack headless browsing backend. It is auto-loaded when running the `/connect-chrome` skill or the `$B connect` command [BROWSER.md:38-39](). Transforming a standard Chromium into the "GStack Browser," it adds intelligence and transparency to AI-driven browser workflows.

**Core features include:**
- **Side Panel UI:** A docked sidebar displaying a live **Activity Feed** of commands executed by Claude Code, categorized by type (navigation, interaction, observation).
- **@ref Overlays:** Visual element badges and a floating reference panel rendered as overlays on page elements to indicate element references used by the AI [BROWSER.md:49-50]().
- **Interactive REPL Terminal:** An embedded live Claude PTY in the sidebar for direct agent interaction [BROWSER.md:53]().
- **Element Inspector:** Interactive hover and click element picker with CSS/CDP metadata access, including box model and matched CSS rules [browse/src/cdp-inspector.ts:43-44]().
- **Security UI:** Status indicators spotlighting prompt injection defense layers and security events to the user [browse/src/server.ts:28-29]().

The extension operates as a standard Manifest v3 Chrome extension and communicates continuously with the local gstack browse server via HTTP/SSE.

**High-level Data Flow:**

```mermaid
graph TD
    subgraph "Chrome_Extension"
        SP["Side_Panel_UI"]
        XT["xterm_Terminal"]
        BG["Background_Service_Worker"]
    end

    subgraph "Local_Server_Bun"
        BS["browse_server (server.ts)"]
        TA["terminal_agent_control.ts (spawnTerminalAgent)"]
        BM["BrowserManager (browser-manager.ts)"]
        PTY["pty_session_cookie.ts"]
    end

    XT -- "SSE_Stream" --> BS
    BS -- "spawnTerminalAgent" --> TA
    TA -- "Execute_$B_Command" --> BS
    BS -- "Playwright_API" --> BM
    BM -- "CDP" --> CH["Chromium_Instance"]
    BS -- "SSE /activity/stream" --> SP
    SP -- "POST /command" --> BG
    BG -- "POST /command" --> BS
```
_Sources:_ [browse/src/server.ts:40-41](), [browse/src/terminal-agent-control.ts:47-50](), [browse/src/browser-manager.ts:149-160](), [browse/src/pty-session-cookie.ts:62-64]()

---

## Side Panel UI & Activity Feed

The Side Panel is the primary user interface within the extension, providing detailed visibility into the agent’s browser activities.

### Key UI Features

- **Activity Feed:** Streams commands and associated results in real-time, including execution durations, status codes, and categorized icons for fast visual parsing.
- **Debug Tabs:** Multiple tabs for viewing the activity feed, active set of @ref references on the page, and the Inspector to select and analyze elements.
- **Quick Actions:** Buttons to trigger page cleanup (removing ads/popups), capture screenshots, and open cookie management views.
- **Element Reference Visualization:** Shows badges next to elements currently tracked by the AI agent, enabling direct inspection and feedback on what the AI is “looking at”.

### Activity Feed Command Groups

Commands are visually categorized to help users follow agent intent:

| Category       | Example Commands                               |
| -------------- | ---------------------------------------------- |
| **Navigation** | `goto`, `back`, `forward`, `reload`           |
| **Interaction**| `click`, `fill`, `select`, `hover`, `type`    |
| **Observation**| `snapshot`, `screenshot`, `diff`, `console`   |

These categories are defined in `browse/src/commands.ts` and used throughout the server and extension UI [browse/src/commands.ts:13-51]().

---

## @ref Element Overlays

The extension uses the powerful @ref reference system from the `/browse` skill to map AI agent references to DOM elements.

### Overlay Rendering

- The server emits a map of ref IDs to element selectors and positions during snapshots.
- The extension content script renders numeric badges positioned absolutely on page elements based on this ref map.
- A floating panel lists all elements with active references, providing hover highlighting and navigation.

This visualization allows developers and power users to trace exactly which page components the AI is interacting with or referencing in explanations and commands.

---

## Sidebar Agent & Terminal Integration

The extension embeds an interactive Terminal Agent inside the side panel, realized as an xterm.js terminal viewport.

### Architecture

- The terminal operates as a PTY session managed by the server.
- Sessions require secure tokens issued by the server’s session and lease layer (`pty-session-cookie.ts`, `pty-session-lease.ts`).
- The terminal agent runs Claude subprocesses and relays input/output bidirectionally over SSE streams.
- This full-duplex channel created via background service worker enables synchronous back-and-forth conversational control in the browser.

This tight integration supports real-time user-agent interactions from inside the browser context.

---

## Technical Breakdown of Core Components

### manifest.json

- Specifies extension permissions, background scripts, content scripts, side panel HTML/JS, and Web Accessible Resources.
- Configured to inject `content.js` into all pages, which handles status pills and overlay injection.

### Sidepanel.js (Side Panel UI Entry)

- Manages rendering of the activity feed and controls.
- Maintains SSE connection to server `/activity/stream` endpoint to receive live command logs.
- Sends commands from UI to the background service worker, which proxies them to the server.

### content.js (Content Script)

- Injected into all pages to display:
  - A floating status pill indicating GStack Browser control.
  - The @ref overlays (badges over page elements).
  - Inspector picker for element selection, with hover and click handlers.
- Listens for messages from the background worker to synchronize ref maps and inspection state.

### background Service Worker

- Persistent service worker mediating communication between:
  - The extension UI side panel
  - The content script in tabs
  - The local gstack browse server
- Maintains SSE connections to the server:
  - To keep the command stream active
  - To listen for ref map updates and activity logs
- Proxies POST `/command` requests from the extension UI to the server.
- Forwards overlay and inspector messages to content scripts.

### SSE Event Streaming

- The server exposes several SSE endpoints (Server-Sent Events) for live event streaming, including `/activity/stream`.
- The extension’s background service worker subscribes to these streams and dispatches events to the side panel and content scripts for live UI updates.
- This event-driven architecture supports near real-time visualization of AI browser commands and page interactions.

---

## Security & Prompt Injection Defense

The extension helps visualize and enforce the strict security controls implemented in the backend server.

- **Security Shield UI:** Side panel badges indicate overall security status derived from inspection results.
- **Prompt Injection Detection:** The server’s content security system scans for hidden or suspicious page elements and overlays.
- **Sanitization of Unicode Strings:** Special sanitizers prevent malformed UTF surrogate pairs from crashing downstream AI consumers [browse/src/server.ts:79-91]().
- These protections are surfaced to the user as banners or badges inside the side panel and overlay.

---

## Persistent State & Configuration

- The extension reads from the state file `.gstack/browse.json` written by the server to discover the server’s port and auth token [browse/src/server.ts:11-13, 140-148]().
- Buffer logs (console, network, dialog) are kept by the server and flushed asynchronously for access by extension UI [browse/src/server.ts:6-8]().
- The extension caches these to maintain seamless, persistent user experience and can request command history on load.

---

## Summary Diagram: Natural Language Space to Code Entity Space

```mermaid
graph LR
  subgraph "Natural Language Space"
    CLI["$B CLI"]
    EXT["Chrome Extension UI"]
    USER["User Interaction"]
    SIDE["Side Panel Terminal & Activity Feed"]
    OVER["@ref Overlays & Inspector"]
  end

  subgraph "Code Entity Space"
    SERVER["browse/src/server.ts"]
    BM["BrowserManager (browser-manager.ts)"]
    TA["Terminal Agent (terminal-agent-control.ts)"]
    PTY["PTY Session (pty-session-cookie.ts, lease.ts)"]
    CONTENT["content.js (content script)"]
    BG["background service worker"]
    SIDEJS["sidepanel.js"]
  end

  USER --> EXT
  EXT --> BG
  BG --> SERVER
  SERVER --> BM
  SERVER --> TA
  TA --> PTY
  SERVER -->|SSE /activity/stream| BG
  BG -->|dispatch| SIDEJS
  BG -->|dispatch| CONTENT
  CONTENT --> OVER
  SIDEJS --> SIDE
```

_Sources:_ [browse/src/server.ts:40-41](), [browse/src/browser-manager.ts:18-30](), [browse/src/terminal-agent-control.ts:45-55](), [browse/src/pty-session-cookie.ts:60-64](), [browse/src/snapshot.ts:30-33](), [browse/src/cli.ts:120-170]()

---

## Additional Developer Notes

- The Chrome Extension is triggered and configured by running `/connect-chrome` or `$B connect`, which launches the headless Chromium with the extension preloaded. This is the bridge enabling the transition from invisible automation to visible interactive sessions.
- The server’s token registry validates all incoming commands, ensuring only authorized extension instances interact with the browser.
- The extension system supports diagnostic modes, enabling debugging of reference overlays, command pipelines, and security defenses.
- Further extension source code resides in the `extension/` directory (not shown here), and interact seamlessly with the core gstack browser backend.

---

## References for Further Exploration

- The core browse server implementation running in Bun: [browse/src/server.ts]() and supporting browser manager: [browse/src/browser-manager.ts]().
- CLI for launching and connecting: [browse/src/cli.ts]() outlines how the extension finds and connects to the local daemon.
- Command classification and filtering: [browse/src/commands.ts]() details command categories used in activity feed UI.
- Session PTY management and terminal agent lifecycle: [browse/src/pty-session-cookie.ts](), [browse/src/pty-session-lease.ts](), and [browse/src/terminal-agent-control.ts]().

---

# Sources

- [browse/src/server.ts:1-128](), [browse/src/cli.ts:26-179](), [browse/src/browser-manager.ts:1-142](), [browse/src/commands.ts:1-51](), [browse/src/terminal-agent-control.ts:40-55](), [browse/src/pty-session-cookie.ts:60-64](), [browse/src/cdp-inspector.ts:40-50](), [browse/src/read-commands.ts:20-30]()

---

# Page: iOS QA Daemon

# iOS QA Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios-qa/daemon/src/auth-mint.ts](ios-qa/daemon/src/auth-mint.ts)
- [ios-qa/daemon/src/devicectl.ts](ios-qa/daemon/src/devicectl.ts)
- [ios-qa/daemon/src/index.ts](ios-qa/daemon/src/index.ts)
- [ios-qa/daemon/src/tunnel-bootstrap.ts](ios-qa/daemon/src/tunnel-bootstrap.ts)
- [ios-qa/daemon/test/daemon-integration.test.ts](ios-qa/daemon/test/daemon-integration.test.ts)
- [ios-qa/daemon/test/tunnel-bootstrap.test.ts](ios-qa/daemon/test/tunnel-bootstrap.test.ts)
- [ios-qa/scripts/gen-accessors-tool/Package.swift](ios-qa/scripts/gen-accessors-tool/Package.swift)
- [ios-qa/scripts/gen-accessors-tool/Sources/GenAccessors/main.swift](ios-qa/scripts/gen-accessors-tool/Sources/GenAccessors/main.swift)
- [ios-qa/scripts/gen-accessors.test.ts](ios-qa/scripts/gen-accessors.test.ts)
- [ios-qa/scripts/gen-accessors.ts](ios-qa/scripts/gen-accessors.ts)
- [ios-qa/templates/Bridges.swift.template](ios-qa/templates/Bridges.swift.template)
- [ios-qa/templates/DebugBridgeManager.swift.template](ios-qa/templates/DebugBridgeManager.swift.template)
- [ios-qa/templates/DebugBridgeTouch.h.template](ios-qa/templates/DebugBridgeTouch.h.template)
- [ios-qa/templates/DebugBridgeTouch.m.template](ios-qa/templates/DebugBridgeTouch.m.template)
- [ios-qa/templates/DebugBridgeWiring.swift.template](ios-qa/templates/DebugBridgeWiring.swift.template)
- [ios-qa/templates/Package.swift.template](ios-qa/templates/Package.swift.template)
- [ios-qa/templates/StateAccessor.swift.template](ios-qa/templates/StateAccessor.swift.template)
- [ios-qa/templates/StateServer.swift.template](ios-qa/templates/StateServer.swift.template)
- [test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeCore/DebugBridgeManager.swift](test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeCore/DebugBridgeManager.swift)
- [test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeCore/StateServer.swift](test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeCore/StateServer.swift)
- [test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeUI/Bridges.swift](test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeUI/Bridges.swift)
- [test/fixtures/ios-qa/FixtureApp/Sources/FixtureApp/FixtureAppApp.swift](test/fixtures/ios-qa/FixtureApp/Sources/FixtureApp/FixtureAppApp.swift)
- [test/fixtures/ios-qa/FixtureApp/Sources/FixtureApp/FixtureAppState.swift](test/fixtures/ios-qa/FixtureApp/Sources/FixtureApp/FixtureAppState.swift)
- [test/fixtures/ios-qa/FixtureApp/project.yml](test/fixtures/ios-qa/FixtureApp/project.yml)
- [test/skill-e2e-ios-device.test.ts](test/skill-e2e-ios-device.test.ts)
- [test/skill-e2e-ios-swift-build.test.ts](test/skill-e2e-ios-swift-build.test.ts)
- [test/skill-e2e-ios.test.ts](test/skill-e2e-ios.test.ts)

</details>



The `gstack-ios-qa-daemon` is a Mac-side Bun/TypeScript background process providing a secure bridge between gstack agents (e.g., Claude Code) and real iOS devices connected over USB via Apple’s CoreDevice tunnels. It handles device discovery, bootstrapping a CoreDevice IPv6 tunnel, session token authentication, and HTTP proxying to an embedded Swift `StateServer` inside the iOS app under test. This daemon supports multi-agent collaboration over Tailnet (Tailscale mesh) with role-based capability tiers enforced by token allowlists.

---

## System Architecture

The daemon supports two parallel HTTP listeners with distinct security models:

- **Loopback Listener:** Binds to `127.0.0.1` and `::1` (localhost), exposing the full API surface to the spawning local agent without additional authentication.

- **Tailnet Listener:** Binds to a Tailscale IP, enabled via CLI flag `--tailnet`. Incoming requests are authenticated using bearer tokens minted per Tailnet identity and capability tiers, validated against a session token store and Tailscale's WhoIs endpoint.

The daemon maintains a singleton instance, enforcing single-run via a claiming mechanism ensuring only one daemon runs per configured port. It uses a token store for session tokens and lazily bootstraps and caches a device tunnel representing the link to a connected iOS device.

### Data Flow

```mermaid
graph TD
    subgraph "Request Entry"
        "HTTP_Request" --> "handleLoopback[ios-qa/daemon/src/index.ts:108]"
        "HTTP_Request" --> "handleTailnet[ios-qa/daemon/src/index.ts:135]"
    end

    subgraph "Auth & Security"
        "handleTailnet" --> "SessionTokenStore[ios-qa/daemon/src/session-tokens.ts]"
        "handleTailnet" --> "whoIs[ios-qa/daemon/src/tailscale-localapi.ts]"
        "SessionTokenStore" --> "mintForCaller[ios-qa/daemon/src/auth-mint.ts]"
    end

    subgraph "Device Connectivity"
        "handleLoopback" --> "getTunnel[ios-qa/daemon/src/index.ts:67]"
        "getTunnel" --> "bootstrapTunnel[ios-qa/daemon/src/tunnel-bootstrap.ts]"
        "bootstrapTunnel" --> "listDevices[ios-qa/daemon/src/devicectl.ts]"
        "bootstrapTunnel" --> "launchApp[ios-qa/daemon/src/devicectl.ts]"
    end

    subgraph "Execution"
        "getTunnel" --> "proxyToDevice[ios-qa/daemon/src/proxy.ts]"
        "proxyToDevice" --> "iOS_Device_IPv6"
    end
```

1. Incoming HTTP requests arrive at either the **loopback** or **tailnet** server.

2. Tailnet requests are authenticated by mapping Tailscale IP addresses to identities (`whoIs`) and verifying bearer tokens against allowed capabilities stored in `SessionTokenStore`.

3. The daemon lazily establishes a device tunnel to a real connected iPhone using `bootstrapTunnel()`, which uses Apple’s CoreDevice tooling (`devicectl`) to find the device, launch the app if necessary, retrieve and rotate the boot token.

4. Valid requests are proxied via the established IPv6 CoreDevice tunnel to the embedded `StateServer` hosted by the instrumented app.

Sources: [ios-qa/daemon/src/index.ts:3-153](), [ios-qa/daemon/src/tunnel-bootstrap.ts:1-160](), [ios-qa/daemon/src/proxy.ts:15-50]()

---

## Dual-Listener Architecture

| Listener    | Binding             | Security                 | Purpose                                                     |
|-------------|---------------------|--------------------------|-------------------------------------------------------------|
| Loopback    | `127.0.0.1` / `::1` | Implicit (Local Only)    | Allows the local spawning agent full control without auth   |
| Tailnet     | Tailscale IP         | Session token + Identity | Allows remote agents in a Tailnet mesh role-based access    |

- The **loopback listener** opens first and binds to the loopback interface on a configurable port, accepting trust from localhost clients.

- The **tailnet listener** is enabled only if the `--tailnet` flag is specified on startup *and* a probe of the local `tailscaled` daemon’s LocalAPI succeeds. It enforces capability-tier allowlists per identity.

- The Tailnet listener uses the Tailscale `WhoIs` endpoint to verify incoming IPs and map them to identities. Auth tokens issued by `gstack-ios-qa-mint` carry capability claims enforced here.

- Both servers share common request handlers but differ in access control policies.

Sources: [ios-qa/daemon/src/index.ts:3-153](), [ios-qa/daemon/src/index.ts:97-130]()

---

## Tunnel Bootstrap & Token Rotation

The daemon's *bootstrapTunnel* function orchestrates establishing a secure tunneled HTTP link to the real device.

### Bootstrap Steps:

1. **Device Discovery:** Uses `xcrun devicectl list devices --json-output` to find connected devices. It filters for paired, available iPhones prioritizing USB-wired and connected states [ios-qa/daemon/src/tunnel-bootstrap.ts:72-112]().

2. **App Launch:** Checks if the app is running on the device. If not, launches it via `devicectl device process launch --terminate-existing` [ios-qa/daemon/src/tunnel-bootstrap.ts:119-137]().

3. **StateServer Readiness:** Waits briefly for the embedded iOS app’s Swift `StateServer` HTTP server to start.

4. **Boot Token Retrieval:** Copies the ephemeral "boot token" file from the app’s container sandbox via `devicectl device copy from` [ios-qa/daemon/src/tunnel-bootstrap.ts:140-170]().

5. **Token Rotation:** Sends a `POST /auth/rotate` request to the device’s server with the boot token to exchange the static disk token for a volatile in-memory token. This rotated token is the only proof-of-possession held by the daemon [ios-qa/daemon/src/tunnel-bootstrap.ts:14-17]().

6. **Tunnel Establishment:** Resolves the CoreDevice tunnel’s IPv6 address from `devicectl device info details` output [ios-qa/daemon/src/devicectl.ts:116-139]().

7. **Token Caching:** The rotated token and device UDP address are cached for the daemon’s lifetime. Failed tunnels are invalidated and retried on-demand.

### Security Implications

- The original boot token is one-shot and erased after exchange, preventing token scraping or reuse.

- The in-memory rotated token cannot be read off device storage or logs.

- All subsequent authenticated requests use rotated tokens scoped per Tailnet session for fine-grained access control.

Sources: [ios-qa/daemon/src/tunnel-bootstrap.ts:1-182](), [ios-qa/daemon/src/devicectl.ts:50-165](), [ios-qa/daemon/src/index.ts:65-90]()

---

## Session Token Authentication & Capability Tiers

The daemon enforces capability tiers for remote agents using bearer tokens minted and tracked by `SessionTokenStore` [ios-qa/daemon/src/session-tokens.ts](). These tokens are ephemeral and scoped by:

- **Identity:** Mapped from the caller IP using Tailscale's `WhoIs` endpoint.

- **Capability:** Defines allowed operations (e.g., "interact" vs "observe").

- **Device UDID:** Tokens are specific to a device tunnel for safety.

On Tailnet requests, the daemon verifies:

1. Presence and validity of bearer token.

2. Token capability covers requested operation.

3. Identity matches the allowlist.

Additionally, the daemon logs audit trails to disk for security analysis.

Sources: [ios-qa/daemon/src/index.ts:11-25](), [ios-qa/daemon/src/auth-mint.ts](), [ios-qa/daemon/src/audit.ts]()

---

## Integration with Apple’s CoreDevice via Devicectl

The daemon depends on Apple’s `devicectl` CLI tool to interact with connected iOS devices. This includes:

- Listing connected devices and extracting metadata.

- Resolving the IPv6 tunnel address via `device info details`.

- Launching and relaunching the target app to refresh the embedded `StateServer`.

- Copying ephemeral files (boot tokens) from the device sandbox.

- Continuous keep-alive polling (`device info details`) to maintain the tunnel while the daemon runs [ios-qa/daemon/src/devicectl.ts:1-165]().

The polling interval defaults to 5 seconds to reliably keep the CoreDevice tunnel active despite iOS 17+ teardown behavior.

Sources: [ios-qa/daemon/src/devicectl.ts:1-165](), [ios-qa/daemon/src/tunnel-bootstrap.ts:50-160]()

---

## Swift DebugBridge Templates

The daemon ecosystem requires an iOS app instrumented with a set of Swift packages collectively called **DebugBridge** that define the embedded `StateServer` and UI interaction bridges.

### Template Overview

- Templates live in `ios-qa/templates/` and are compiled into the app only in DEBUG builds due to `.when(configuration: .debug)` flags.

- Core targets:
  - **DebugBridgeCore:** Implements core networking and server state types.
  - **DebugBridgeTouch:** Objective-C touch input synthesis tailored for iOS accessibility automation.
  - **DebugBridgeUI:** Bridges for screenshot capture, accessibility tree extraction, and UI mutation via accessibility actions.

- SwiftPM package templates use `Package.swift.template` to ensure correct target dependencies and debug configuration [ios-qa/templates/Package.swift.template:1-82]().

- The `DebugBridge` API includes:
  - `StateServer.swift.template`: Primary HTTP server using `NWListener` serving app state.
  - `DebugBridgeManager.swift.template`: Lifecycle manager.
  - `DebugOverlay.swift.template`: SwiftUI overlay showing on-screen DebugBridge state.
  - `Bridges.swift.template`: Concrete implementations for screenshot, elements, mutation [test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeUI/Bridges.swift:1-155]().

### Accessor Code Generation

- The `gen-accessors-tool` Swift package (in `ios-qa/scripts/gen-accessors-tool/`) uses `swift-syntax` to statically parse the app's `@Observable` Swift data models annotated with `// @Snapshotable` fields.

- It generates `StateAccessor.swift` with type-safe accessors allowing the daemon's AI backends to read/write app state via JSON, enabling semantically typed interactions [ios-qa/scripts/gen-accessors-tool/Package.swift:1-35]().

- Generated accessors are baked into the `DebugBridgeManager` and consumed by the embedded `StateServer` for state introspection and mutation.

### Build & Release Safety

- CI validates that DebugBridge symbols are stripped from release builds by enforcing `.when(configuration: .debug)` guards that exclude DebugBridge targets from release [test/skill-e2e-ios-swift-build.test.ts:1-152]().

- This prevents accidental leakage of private APIs or sensitive internal server code in production releases.

---

### Swift DebugBridge Templates: Code Entity Mapping

```mermaid
graph LR
    subgraph "App Process (iOS)"
        "AppState[@Observable]" -- "Tracked by" --> "GenAccessors[SwiftPM gen-accessors output]"
        "GenAccessors" -- "Encodes/Decodes JSON state" --> "StateServer[Swift NWListener]"
        "StateServer" -- "Visual feedback" --> "DebugOverlay[SwiftUI]"
        "DebugBridgeManager" -- "Manages lifecycle" --> "StateServer"
    end

    subgraph "Mac Daemon"
        "ProxyHandler[proxy.ts]" -- "IPv6 Tunnel" --> "StateServer"
    end

    subgraph "Build System"
        "ios-sync Skill" -- "Injects templates" --> "DebugBridge templates [.template files]"
        "Templates" -- "Compile if DEBUG" --> "DebugBridge Targets"
    end
```

Sources: [test/skill-e2e-ios-swift-build.test.ts:1-152](), [ios-qa/scripts/gen-accessors-tool/Package.swift:1-35](), [ios-sync/SKILL.md:23-29]()

---

## High-Level API and Agent Operations

The Mac daemon exposes an HTTP command surface consumed primarily by the `/ios-qa` skill:

- The skill drives end-to-end vision QA tests, orchestrating state snapshot, UI element inspection, and simulated taps/swipes through proxied commands [ios-qa/SKILL.md:25-35]().

- Other iOS-related skills operate atop this daemon for autonomous fixes (`/ios-fix`), design reviews (`/ios-design-review`), syncing Swift instrumentation (`/ios-sync`), or instrumentation cleanup (`/ios-clean`).

- The daemon's HTTP interface includes:
  - `/auth/mint` — Mint new session tokens scoped by caller identity and capability.
  - `/auth/sessions` — List live sessions without leaking raw tokens.
  - Various `/state/*`, `/tap`, `/screenshot` endpoints proxied to the device.

Sources: [ios-qa/SKILL.md:25-35](), [ios-fix/SKILL.md:23-32](), [ios-design-review/SKILL.md:21-31](), [ios-sync/SKILL.md:23-29](), [ios-clean/SKILL.md:22-29]()

---

# Summary

The `gstack-ios-qa-daemon` is a sophisticated Mac-side Bun daemon that:

- Bridges local and networked AI agents to real iOS hardware via modern CoreDevice tunnels over IPv6.

- Enforces security with dual listeners, session token authentication, and tailnet identity verification.

- Robustly bootstraps tunnel connectivity using Apple-internal device management commands (`devicectl`).

- Leverages Swift DebugBridge templates embedded in the iOS app for state introspection and UI automation.

- Supports an expandible skill ecosystem for QA testing, continuous diagnostics, repair, and design validation.

This daemon forms a key part of gstack's iOS automation infrastructure enabling powerful AI-driven device control for testing and continuous validation.

---

# Sources

- [ios-qa/daemon/src/index.ts:1-164]()
- [ios-qa/daemon/src/tunnel-bootstrap.ts:1-182]()
- [ios-qa/daemon/src/devicectl.ts:1-165]()
- [ios-qa/daemon/src/proxy.ts:15-50]()
- [ios-qa/daemon/src/session-tokens.ts]()
- [ios-qa/daemon/src/auth-mint.ts]()
- [ios-qa/daemon/src/audit.ts]()
- [ios-qa/templates/Package.swift.template:1-82]()
- [test/skill-e2e-ios-swift-build.test.ts:1-152]()
- [ios-qa/scripts/gen-accessors-tool/Package.swift:1-35]()
- [test/fixtures/ios-qa/FixtureApp/Sources/DebugBridgeUI/Bridges.swift:1-155]()
- [ios-qa/SKILL.md:25-35]()
- [ios-fix/SKILL.md:23-32]()
- [ios-design-review/SKILL.md:21-31]()
- [ios-sync/SKILL.md:23-29]()
- [ios-clean/SKILL.md:22-29]()

---

# Page: Remote Access & Pair Agent

# Remote Access & Pair Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/src/token-registry.ts](browse/src/token-registry.ts)
- [browse/test/pair-agent-e2e.test.ts](browse/test/pair-agent-e2e.test.ts)
- [browse/test/token-registry.test.ts](browse/test/token-registry.test.ts)
- [browse/test/tunnel-revoke-cli.test.ts](browse/test/tunnel-revoke-cli.test.ts)
- [docs/REMOTE_BROWSER_ACCESS.md](docs/REMOTE_BROWSER_ACCESS.md)
- [pair-agent/SKILL.md](pair-agent/SKILL.md)
- [pair-agent/SKILL.md.tmpl](pair-agent/SKILL.md.tmpl)

</details>



This page documents the remote browser access mechanism in the gstack codebase, including the use of ngrok tunnels for connection forwarding, the token registry and its lifecycle for scoped access, the derivation and handling of the `REMOTE_SLUG` identifier, the architecture for scoped tunnel command dispatch, and the detailed workflow for the `/pair-agent` skill that enables browser sharing with remote AI agents.

---

## Purpose & Scope

gstack embeds a Chromium browser engine that local or remote AI agents can drive via a REST API. To enable remote access, the system uses a dual-listener architecture combined with scoped authentication tokens and optional ngrok tunnels. The `/pair-agent` skill orchestrates pairing and credential exchange with remote agents, managing trust boundaries and consent.

This coverage is scoped to the "browse" daemon's remote access subsystems and the `/pair-agent` skill workflow—the core enabler of browser sharing with external AI agents.

---

## Architecture Overview

### Dual-Listener Model

The browser daemon binds two HTTP sockets:

- **Local Listener:** Binds to `127.0.0.1:LOCAL_PORT`, serving the full command API with root tokens. It is accessible only from the local machine and handles commands, health checks, extension token bootstrap, and admin operations.

- **Tunnel Listener:** Binds lazily to `127.0.0.1:TUNNEL_PORT` on-demand when a tunnel is active (`/tunnel/start`) and is tear-down on `/tunnel/stop`. It exposes only a restricted set of endpoints (`/connect` and `/command` with a locked 26-command browser-driving allowlist). This listener is used with an ngrok tunnel to expose the browser commands securely to remote agents.

This architecture ensures that the root token never travels over the tunnel, and only scoped session tokens with limited scopes and command allowlists are accepted on the tunnel listener.

```
mermaid
  graph TD
    A["Your Machine"]
    B["GStack Browser Server"]
    C["Remote Agent (OpenClaw, Hermes, Codex, Cursor, etc.)"]

    A -->|Local listener (full access)| B
    B -->|Tunnel listener (restricted)| C
    B -->|ngrok tunnel| C

    subgraph GStack Browser Server
      BL["Local Listener 127.0.0.1:LOCAL"]
      TL["Tunnel Listener 127.0.0.1:TUNNEL"]
      Chromium["Chromium (Playwright)"]
      Tokens["Token Registry"]
      BL -.-> Chromium
      TL -.-> Chromium
      BL --> Tokens
      TL --> Tokens
    end
```

Sources: `docs/REMOTE_BROWSER_ACCESS.md:1-40`(), `browse/src/token-registry.ts:1-130`()

---

## Token Registry & Authentication

The **Token Registry** manages scoped tokens for multi-agent browser access.

### Token Lifecycle

- **Root token:** Created at server startup, omnipotent, never sent to remote clients or tunneled.
- **Setup keys:** One-time use tokens valid for 5 minutes. Created by `createSetupKey()`, exchanged by `exchangeSetupKey()` for a session token.
- **Session tokens:** Scoped tokens valid by default for 24 hours, used by remote agents to authenticate commands.
- **Revocation and rotation:** Tokens can be revoked immediately (`revokeToken()`), and root token rotation invalidates all scoped tokens.

### Scopes

Tokens grant scoped access, categorized as:

- **read:** Non-mutating commands such as `snapshot`, `text`, `html`, `console`, `network`.
- **write:** Mutating commands such as `goto`, `click`, `fill`, `scroll`.
- **admin:** Powerful commands like `eval`, `js`, `cookies`, `storage`.
- **control:** Browser-wide destructive commands like `stop`, `restart`, `connect`, `disconnect` (opt-in only).
- **meta:** Supplemental commands such as `tab`, `diff`, `watch`.

The default pairing scopes include `read`, `write`, `admin`, and `meta`, but exclude `control` unless explicitly requested.

### Security Invariants

1. Only the root token can mint sub-tokens via `/token` and `/connect`.
2. Control scope is opt-in and never included silently.
3. Commands in a chain validate scope individually.
4. Root token is never included in instructions sent over tunnels.

### Data Types (partial)

```typescript
export interface TokenInfo {
  token: string;
  clientId: string;
  type: 'session' | 'setup';
  scopes: ScopeCategory[];
  domains?: string[];
  tabPolicy: 'own-only' | 'shared';
  rateLimit: number;   // requests per second (0 = unlimited)
  expiresAt: string | null;
  createdAt: string;
  usesRemaining?: number;      // for setup keys only
  issuedSessionToken?: string; // for setup keys
  commandCount: number;
}

export interface CreateTokenOptions {
  clientId: string;
  scopes?: ScopeCategory[];
  domains?: string[];
  tabPolicy?: 'own-only' | 'shared';
  rateLimit?: number;
  expiresSeconds?: number | null;
}
```

### Key Functions

- `createSetupKey(opts)`: Creates a short-lived, one-time setup token.
- `exchangeSetupKey(setupToken)`: Exchanges a setup token for a long-lived session token.
- `createToken(opts)`: Creates a session or scoped token for CLI/local use.
- `revokeToken(token)`: Immediately invalidates a token.
- `rotateRoot()`: Creates a new root invalidating all legacy tokens.

These functions enforce strict clientId validation (rejecting 'root' as a clientId), and scope validation through `assertValidTokenOptions` and `assertValidClientId`.

Sources: `browse/src/token-registry.ts:1-165`(), `browse/test/token-registry.test.ts:1-123`()

---

## REMOTE_SLUG Derivation

`REMOTE_SLUG` is a stable client identifier derived from the environment or token context to scope requests originating through the tunnel interface.

- It is usually set to a normalized, unique clientId corresponding to the remote agent or token issuer.
- It is used to lookup permissions and restrict access.
- Used extensively in the token registry and command scopes to enforce cross-agent isolation.

This ID plays a critical role in the scoped dispatch of commands over the tunnel listener, ensuring that tokens restrict tab access and rate limits to the appropriate connected client.

(Specific function location for REMOTE_SLUG derivation is not shown in excerpts but is implied by the token registry usage patterns.)

Sources: inferred from `browse/src/token-registry.ts` and tunnel dispatch code.

---

## Scoped Tunnel Command Dispatch

When a remote agent issues commands via the tunnel listener under the paired session token:

- The request includes the Bearer token issued at exchange of the setup key.
- The server validates the token and its scopes for the requested command.
- Commands allowed on the tunnel listener are filtered to a locked allowlist of 26 sensitive browser-driving commands.
- Requests are scoped to the clientId (REMOTE_SLUG) embedded in the token.
- Tab access and rate limiting are enforced per token; agents cannot access tabs created by others.
- The tunnel listener deliberately excludes sensitive endpoints (`/health`, `/cookie-picker`, `/inspector`, `/welcome`) to reduce attack surface.

This ensures multi-agent isolation and security over the exposed tunnel interface.

```
mermaid
  graph LR
    TA[Remote Agent]
    NGROK["ngrok\n(forwards tunnel port)"]
    TUNNEL[Browse Tunnel Listener (127.0.0.1:TUNNEL)]
    TOKEN_REG[Token Registry]
    BROWSE_DAEMON[Browse Daemon\nChromium + CLI server]

    TA -->|HTTPS POST /connect + setup key| NGROK
    NGROK --> TUNNEL
    TUNNEL --> TOKEN_REG
    TUNNEL --> BROWSE_DAEMON
    TOKEN_REG --> TUNNEL
```

Sources: `docs/REMOTE_BROWSER_ACCESS.md:30-76`(), `browse/src/token-registry.ts:1-130`()

---

## The `/pair-agent` Skill Workflow

The `/pair-agent` skill is the user-facing tool that enables a user to share their browser with a remote AI agent.

### Overview

- Runs locally within Claude Code or gstack CLI.
- Generates a one-time setup key (valid 5 minutes) for a single remote agent.
- Prints an instruction block with a setup key and remote host-specific connection instructions.
- Remote agent connects by POSTing the setup key to `/connect` on the tunnel interface.
- The server returns a session token scoped to the requested scopes.
- Remote agent uses session token with `POST /command` to open its own tab (`newtab`) and browse.
- Each agent's tab is isolated; they cannot interfere with others.
- Setup key and session tokens operate as trust boundaries.

### User Steps

1. **Prerequisite:** Ensure the browse server daemon is running (`$B status`).
2. **AskUserQuestion:** Select the target remote agent host (OpenClaw, Codex, Cursor, Claude, or generic).
3. **AskUserQuestion:** Determine if the remote agent is on the same machine or different machine.
   - If same machine: credentials are written directly to the target agent's config, no tunnel needed.
   - If different machine: generates the setup key and, if ngrok is installed and authenticated, auto-starts the tunnel.
4. **Consent Gate:** User consent is required before enabling remote pairing and tunneling (one-way door).
5. **Instruction Output:** Skill prints the setup instructions block, including the ngrok URL if applicable.
6. **Remote Agent Connection:** The remote agent performs the `/connect` exchange, obtains a session token, creates a tab, and uses the browser.

### Flags & Scope Controls

- `--control` flag to grant browser-wide control scopes (stop, restart, disconnect).
- `--restrict` flag to narrow granted scopes below default (read+write+admin+meta).
- `--local` for same-machine pairing that writes credentials directly.

### Live Daemon Handling

- If a browser daemon is already running, pairing may ask the user whether to restart the daemon (a destructive action) or pair against the existing daemon.

### Instruction Blocks

- Output includes `GSTACK_INSTRUCTION_BEGIN` ... `GSTACK_INSTRUCTION_END` blocks with the full pairing instructions for the remote agent.
- These must be copied and pasted into the remote agent's interface for connection.

### Example CLI commands

```bash
# local pairing for OpenClaw
$B pair-agent --local openclaw

# remote pairing with tunnel and default scopes
$B pair-agent --client openclaw

# remote pairing granting full control
$B pair-agent --control --client openclaw
```

Sources: `pair-agent/SKILL.md`(), `pair-agent/SKILL.md.tmpl`(), `docs/REMOTE_BROWSER_ACCESS.md:42-200`()

---

## Pair Agent Workflow Diagram (Natural Language → Code Entities)

```
mermaid
  graph TD
    User["User runs $B pair-agent or /pair-agent skill"]
    Skill["pair-agent Skill Handler"]
    TokenRegistry["Token Registry (createSetupKey)"]
    Tunnel["Tunnel Listener (bind on /tunnel/start)"]
    Ngrok["ngrok Tunnel (optional)"]
    RemoteAgent["Remote AI Agent (OpenClaw, Codex, Hermes, etc.)"]
    Server["Browse Daemon Server"]
    Chromium["Chromium Playback Engine"]
    
    User --> Skill
    Skill --> TokenRegistry
    TokenRegistry --> Skill
    Skill --> Server
    Skill --> Ngrok
    Ngrok --> Tunnel
    Tunnel --> Server
    RemoteAgent --> Ngrok
    RemoteAgent --> Tunnel
    Tunnel --> TokenRegistry
    Tunnel --> Chromium
    Server --> Chromium
```

Sources: `pair-agent/SKILL.md:1-90`(), `docs/REMOTE_BROWSER_ACCESS.md:15-31,33-39`()

---

## Session & Command Flow

### Setup Key Exchange

1. User runs `$B pair-agent`.
2. The skill requests token registry to issue a **setup key** (`createSetupKey()`).
3. The skill outputs instructions containing the setup key.
4. Remote agent calls `POST /connect` on the tunnel URL with the setup key.
5. Server validates the setup key and issues a **session token** (`exchangeSetupKey()`).
6. Remote agent uses `POST /command` with the session token and a tabId to drive the browser.

### Scoped Command Dispatch

For each `POST /command` request:

- The server extracts the Bearer token.
- Validates it against the token registry (`validateToken()`).
- Checks if the requested command is within the token's scopes.
- Verifies tab ownership (`tabPolicy`) and rate limits.
- Forwards the command to Chromium playback.
- Returns the command output.

### Security Notes

- Root token cannot be passed over tunnel requests.
- Setup keys cannot be reused or survive expiration.
- Tokens use rate limiting and domain patterns if specified.
- Tab isolation ensures agents cannot access or modify each other's tabs.

Sources: `browse/src/token-registry.ts:8-114`(), `browse/test/pair-agent-e2e.test.ts:1-174`()

---

## CLI Subcommands: Tunnel & Token Revocation

gstack includes CLI support to manage tunnels and tokens:

- `browse tunnel revoke <token>`: Revoke a token, removing access immediately.
- `browse tunnel agents`: List active agents connected via tunnels.
- These commands operate gracefully even if no daemon is running, avoiding side effects.

Token revocation is essential for security, used for immediate invalidation if a key leaks or needs retirement.

Sources: `browse/test/tunnel-revoke-cli.test.ts`()

---

## Summary Table: Scopes & Command Allowance

| Scope     | Description                                    | Commands Allowed                                | Notes                          |
|-----------|-----------------------------------------------|------------------------------------------------|--------------------------------|
| read      | Snapshot, text, html, console, links           | `snapshot`, `text`, `html`, `console`, etc.    | Default for read-only agents    |
| write     | Navigation and page modifications               | `goto`, `click`, `fill`, `scroll`, `newtab`   |                                |
| admin     | Powerful page-level operations                  | `eval`, `js`, `cookies`, `storage`, `useragent`| Requires explicit consent       |
| control   | Browser-wide destructive ops                    | `stop`, `restart`, `disconnect`, `state`       | Opt-in, never included by default |
| meta      | Supplemental commands                           | `tab`, `diff`, `frame`, `watch`                |                                |

Sources: `browse/src/token-registry.ts:44-78`(), `docs/REMOTE_BROWSER_ACCESS.md:143-152`()

---

# References

- [pair-agent/SKILL.md:1-90]()
- [pair-agent/SKILL.md.tmpl:1-195]()
- [browse/src/token-registry.ts:1-165]()
- [browse/test/token-registry.test.ts:1-123]()
- [docs/REMOTE_BROWSER_ACCESS.md:1-200]()
- [browse/test/pair-agent-e2e.test.ts:1-174]()
- [browse/test/tunnel-revoke-cli.test.ts:1-161]()

---

This concludes the full technical documentation for Remote Access & Pair Agent in gstack.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>



This section provides guidance for developers who want to contribute to, modify, or extend gstack. It covers the development environment setup, build processes, testing strategies, and codebase organization. gstack is designed for rapid iteration, featuring a symlink-based dev mode that allows skill changes to take effect instantly within AI agents like Claude Code [CONTRIBUTING.md:7-15]().

For installation and usage instructions, see [Getting Started](#2). For technical details of the browse infrastructure, see [Browse Infrastructure](#4).

## Prerequisites

gstack requires **Bun >=1.0.0** as both the runtime and package manager [package.json:11-63](). The project uses Bun for dependency management, test execution, development mode execution, and binary compilation [package.json:11-50]().

```bash
# Install Bun if not already installed
curl -fsSL https://bun.sh/install | bash

# Verify Bun version
bun --version  # Should be >= 1.0.0
```

**Sources:** [package.json:11-63](), [CLAUDE.md:6]()

## Development Environment Overview

The development environment centers around TypeScript source files under `browse/src/` for the fallback browser CLI, a Bun-based build system handling incremental builds and binary compilation, and a multi-tiered testing suite for rapid and thorough validation. It supports interpreted execution via `bun run dev` for fast iteration alongside compiled binaries for production deployment [package.json:12-21]().

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        SKILL_PROMPT["Skill_Definitions (.tmpl files)"]
        DOC_SPEC["Documentation & Skill Specs"]
    end

    subgraph "Code_Entity_Space"
        CLI_TS["browse/src/cli.ts"]
        SERVER_TS["browse/src/server.ts"]
        SKILL_GEN["scripts/gen-skill-docs.ts"]
        COMMANDS_REG["browse/src/commands.ts"]
    end
    
    subgraph "Development_Commands"
        BUN_INSTALL["bun install"]
        BUN_DEV["bun run dev"]
        BUN_TEST["bun test"]
        BUN_EVAL["bun run test:evals"]
        BUN_BUILD["bun run build"]
    end
    
    subgraph "Build_Artifacts"
        DIST_BIN["browse/dist/browse (binary)"]
        GEN_SKILLS["**/SKILL.md (generated skills)"]
        VERSION_FILE["browse/dist/.version"]
    end
    
    SKILL_PROMPT --> SKILL_GEN
    SKILL_GEN --> GEN_SKILLS
    
    CLI_TS --> BUN_DEV
    CLI_TS --> BUN_BUILD
    
    BUN_BUILD --> DIST_BIN
    BUN_BUILD --> VERSION_FILE
    
    BUN_TEST --> COMMANDS_REG
    BUN_EVAL --> SERVER_TS
```

This architecture illustrates the flow from human-readable skill templates and docs through automated code generation to the compiled browser binary and test runners that verify code quality and functionality.

**Sources:** [package.json:11-50](), [CLAUDE.md:3-25](), [CLAUDE.md:84-114]()

## Common Development Tasks

| Command              | Purpose                              | Execution Time | Description                                  |
|----------------------|------------------------------------|----------------|----------------------------------------------|
| `bun install`        | Install dependencies                | ~2-5s          | Initial setup of Bun packages and deps [CLAUDE.md:6]() |
| `bun run dev`         | Run CLI in development mode         | ~1-2s          | Hot reload of the browser CLI for quick iteration [package.json:19]() |
| `bun test`            | Run free test suite                 | <2s            | Lightweight static and integration tests before commits [CLAUDE.md:76]() |
| `bun run test:e2e`    | Execute E2E tests                   | ~5-10 minutes  | Full functional tests via agent SDK, using Claude prompts [CLAUDE.md:12]() |
| `bun run test:evals`  | Run paid eval suite (LLM judge + E2E) | ~10 minutes | Quality audits with LLM feedback; cost-associated tests [CLAUDE.md:8]() |
| `bun run build`       | Build docs and compile binaries    | ~10s           | Generates SKILL.md docs, compiles the browse binary [package.json:12]() |
| `bun run gen:skill-docs` | Generate skill docs from templates | ~2s            | Regenerates `SKILL.md` files after `.tmpl` edits [package.json:17]() |
| `bun run skill:check` | Show skill health dashboard        | <5s            | Verifies all skills are valid and consistent [package.json:34]() |

These commands encapsulate typical workflows during development, testing, and deployment preparation.

**Sources:** [package.json:11-50](), [CLAUDE.md:3-25](), [CLAUDE.md:73-82]()

## Developer Workflow Overview

gstack development revolves around editing Markdown skill templates (`.tmpl` files), generating host-specific skills from them, and validating changes through a tiered test system. Modifications to templates propagate immediately in dev mode through symlinks, allowing seamless real-time testing inside AI agent sessions like Claude Code [CONTRIBUTING.md:7-15]().

### Code Change to Pull Request Flow

```mermaid
graph TB
    subgraph "Setup Phase"
        FORK["Fork & Clone gstack Repo"]
        INSTALL["Install dependencies (`bun install`)"]
        DEV_SETUP["Activate dev mode (`bin/dev-setup`)"]
    end

    subgraph "Iteration Phase"
        EDIT_TMPL["Edit `.tmpl` files"]
        GEN_DOCS["Run `bun run gen:skill-docs` to regen SKILL.md"]
        DEV_SKILL["Run `bun run dev:skill` (watch mode)"]
    end

    subgraph "Verification Phase"
        FREE_TEST["Run `bun test` (free tests)"]
        EVAL_SELECT["Run `bun run eval:select` (select tests based on diff)"]
        PAID_EVAL["Run `bun run test:evals` (paid evals & LLM judging)"]
    end

    subgraph "Supporting Entities"
        RESOLVERS["Template resolver modules (`scripts/resolvers/*.ts`)"]
        TOUCHFILES["Touchfile dependencies (`test/helpers/touchfiles.ts`)"]
    end

    FORK --> INSTALL --> DEV_SETUP --> EDIT_TMPL --> GEN_DOCS --> DEV_SKILL
    DEV_SKILL --> FREE_TEST --> EVAL_SELECT --> PAID_EVAL

    RESOLVERS -.-> GEN_DOCS
    TOUCHFILES -.-> EVAL_SELECT
```

This workflow highlights the tight integration between templates, code generation, and automated test selection via touchfiles, enabling efficient changes and confidence in upgrades.

**Sources:** [CLAUDE.md:3-25](), [CONTRIBUTING.md:7-15](), [package.json:11-50]()

## Testing Tiers Overview

gstack employs a layered testing strategy balancing speed, cost, and coverage. Tests are classified by tiers and gated in CI accordingly [CLAUDE.md:73-82](), [CONTRIBUTING.md:125-153]().

| Tier        | Description                                 | Invocation Example         | Cost & Speed                     |
|-------------|---------------------------------------------|---------------------------|---------------------------------|
| Tier 1: Free Validation | Runs frequently on every commit; static checks and lightweight integration tests | `bun test`                 | Fast (<2s), no cost              |
| Tier 2: E2E Agent SDK  | End-to-end tests using agent processes (claude -p), validating runtime workflows | `bun run test:e2e`         | ~5-10m per run, costs approx $3.85 |
| Tier 3: Paid Eval + LLM Judge | In-depth evals scored by LLM judges, diff-based selection, full quality audits | `bun run test:evals`       | ~10m or more; costs approx $4.35 |

Tests are classified as either `gate` (blocking on PRs, run in CI) or `periodic` (executed weekly, manual) to optimize cost and coverage. Diff-based test selection uses `test/helpers/touchfiles.ts` to run only the necessary tests per code change.

**Sources:** [package.json:21-33](), [CLAUDE.md:27-72](), [CONTRIBUTING.md:125-153](), [test/helpers/touchfiles.ts:1-43]()

## Key Development Files and Directories

| File/Directory                | Purpose                                                             | Relevant Code/Function/Entity           |
|------------------------------|---------------------------------------------------------------------|-----------------------------------------|
| `browse/src/commands.ts`      | Central registry of all CLI commands and their implementations     | `COMMAND_REGISTRY` [CLAUDE.md:90]()    |
| `scripts/gen-skill-docs.ts`  | Generates skill Markdown files (`SKILL.md`) from `.tmpl` templates   | CLI command `gen:skill-docs`            |
| `browse/src/server.ts`        | Server process for browse fallback daemon interacting with Chromium | `Bun.serve()` HTTP server [package.json:20]() |
| `test/helpers/touchfiles.ts` | Touchfile definitions controlling test selection based on code diff | `E2E_TOUCHFILES` sets test dependencies |
| `scripts/resolvers/`          | Template resolvers for handling placeholders, preambles, and host transforms | Skills rendering core                  |

These files form the backbone of the development environment and build/test processes.

**Sources:** [package.json:1-50](), [CLAUDE.md:84-132](), [CONTRIBUTING.md:125-153](), [test/helpers/touchfiles.ts:1-43]()

## Relationship Between Natural Language Concepts and Code Components

### Diagram: System Mapping from Skill Concepts to Code Entities

```mermaid
graph LR
    NL_SkillTemplates["Skill Templates (.tmpl)"]
    NL_Docs["SKILL.md Documentation"]
    NL_Commands["Skill Commands (/browse, /review, /ship, etc.)"]

    CE_SkillGen["scripts/gen-skill-docs.ts"]
    CE_SkillDocs["Generated SKILL.md files"]
    CE_BrowseCLI["browse/src/cli.ts"]
    CE_CommandsReg["browse/src/commands.ts"]
    CE_Server["browse/src/server.ts"]

    NL_SkillTemplates --> CE_SkillGen
    CE_SkillGen --> CE_SkillDocs
    NL_Commands --> CE_BrowseCLI
    CE_BrowseCLI --> CE_CommandsReg
    CE_BrowseCLI --> CE_Server
```

This visualization clarifies how human-friendly skill descriptions (templates and docs) correspond to generated Markdown docs and executable CLI code, providing a direct trace from concept to implementation.

**Sources:** [scripts/gen-skill-docs.ts:1-17](), [browse/src/cli.ts:1-100](), [browse/src/commands.ts:1-50](), [browse/src/server.ts:1-100]()

### Diagram: Development Workflow Connecting Editing to Test Execution

```mermaid
graph LR
    Edit["Edit .tmpl files & source code"]
    GenDocs["Generate SKILL.md docs (`gen-skill-docs.ts`)"]
    DevRun["Run with `bun run dev` for hot reload"]
    FreeTests["Run `bun test` (static + integration)"]
    PaidEvals["Run `bun run test:evals` (LLM judge + E2E)"]
    CI["CI Workflow (runs gate tests)"]

    Edit --> GenDocs --> DevRun
    DevRun --> FreeTests --> PaidEvals
    PaidEvals --> CI
```

This end-to-end flow connects code editing and doc generation with local and CI test executions, highlighting the feedback loops for fast iteration and high confidence.

**Sources:** [CONTRIBUTING.md:7-15](), [CLAUDE.md:73-82](), [package.json:11-50]()

## Next Steps

To dive deeper into development topics, consult these child pages:

- **[Development Workflow](#5.1)** — Environment setup, dev mode activation (`bin/dev-setup`), live skill reloading, and developer manuals [bin/dev-setup:1-128](), [CONTRIBUTING.md:7-15]().

- **[Build System](#5.2)** — Build processes: shell scripts like `scripts/build.sh`, `build-cso.sh`, compiled browse/design/pdf/diagram binaries, Playwright installation, and font management [package.json:11-50]().

- **[Testing](#5.3)** — Testing strategy details: four-tier test system, sharded runners, diff-based selection, skill validation, and CI integration [test/helpers/touchfiles.ts:1-43]().

- **[Project Structure](#5.4)** — Codebase layout including skill directories, browse CLI, libraries, scripts, hosts, tests, and Chrome extension [CLAUDE.md:84-132]().

- **[Skill Template System](#5.5)** — Template pipeline, RESOLVERS logic, host-specific rendering, carved skill generation, and integrity guards [scripts/gen-skill-docs.ts:1-17]().

- **[Shared Libraries (lib/)](#5.6)** — Description of reusable TypeScript helper modules (jsonl-store, context-bill, claude-code integration, etc.).

By exploring these pages, developers gain a complete understanding of how to effectively contribute to and extend gstack.

---

**Sources:**  
[CONTRIBUTING.md:7-15](), [CLAUDE.md:3-132](), [package.json:1-63](), [scripts/gen-skill-docs.ts:1-17](), [test/helpers/touchfiles.ts:1-43](), [browse/src/cli.ts:1-100](), [browse/src/commands.ts:1-50](), [browse/src/server.ts:1-100]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>



This page provides a comprehensive technical guide on setting up the development environment for gstack, running tests, and utilizing development mode features for rapid iteration. It covers the details and implementation considerations behind the key development utilities including `bin/dev-setup` and `bin/dev-teardown`, live skill reloading via symlinks, the developer manual embedded in `CLAUDE.md`, and common Bun commands used in the workflow.

---

## Purpose and Scope

The development workflow is designed to accelerate contributions to gstack by enabling developers to:
- Develop skills and browser-related code with instant update visibility.
- Safely run multiple test tiers that balance speed, paid evaluation, and CI gate requirements.
- Leverage a rich CLI interface for code gen, skill validation, and continuous build.
- Seamlessly switch between global install and local dev mode environments.

This page serves as a leaf node for direct contribution developers and covers the implementation, data flows, and commands essential for productive iteration.

---

## Prerequisites

- **Bun JS runtime (v1.0+)**: Used for dependency management, running tests, dev commands, and for compiling production binaries.
- **Git**: For source control and tooling.
- **Node.js** (Windows only): To support build tooling on some platforms.

Bun's native TypeScript support, native SQLite bindings, and native HTTP server capabilities enable gstack's fast feedback cycle without complex dependencies.

**Sources:** [setup:40-60](), [package.json:52-60](), [CLAUDE.md:5-28]()

---

## Initial Setup and Installation

After cloning the repository with full history (recommended for contributors), run:

```bash
bun install
```

This installs all runtime dependencies including Playwright (browser automation) and Anthropic SDK (LLM evals).

To initialize gstack skills in your environment, `./setup` builds the browse binary, creates necessary symlinks, and registers skills for your chosen host (default: claude).

`./setup` enforces ownership gates preventing overwrite of foreign skill entries by verifying symlink targets and file hashes. It handles platform differences for creating symlinks or copies, notably using copies on Windows to avoid stale symlink issues.

**Sources:** [setup:1-155](), [README.md:51-71](), [CONTRIBUTING.md:34-50]()

---

## Development Mode

Development Mode enables editing skills and browsing code with immediate effect in your Claude Code or local workspace without reinstalling. This is essential for a rapid iterative loop.

### 1. Dev Mode Overview

- Symlinks are created in `.claude/skills/` (gitignored) pointing back to your working copy of gstack.
- Skill directories (e.g. `review/`, `ship/`) become real directories with `SKILL.md` files symlinked from your repo.
- Brain-aware skill variants (with `gbrain` context) optionally render into `.claude/gstack-rendered/`.

### 2. `bin/dev-setup`

`bin/dev-setup` is the automation script that wires the dev mode:

- Copies a `.env` file into `.claude/skills/gstack` if working in a Conductor workspace, to capture environment variables.
- Creates symlinks for `.claude/skills/gstack` and `.agents/skills/gstack` pointing to the repo root.
- Invokes `./setup` in non-interactive mode with `--plan-tune-hooks=prompt` to avoid persistent global changes.
- Detects if `gbrain` is installed (`bin/gstack-gbrain-detect --is-ok`) and renders specialized skill variants with brain blocks injected into `.claude/gstack-rendered/`.
- Switches local workspaces' skill symlinks to point to the brain-aware rendered variants for a richer dev experience.
- All symlink management enforces ownership and platform-specific handling.

Sample invocation:

```bash
bin/dev-setup
```

This step enables live editing and immediate usage of skills like `/review` in your dev environment.

### 3. `bin/dev-teardown`

To revert development mode and return to using the global installed skills:

```bash
bin/dev-teardown
```

This script removes all development symlinks from `.claude/skills/` and `.agents/skills/`, as well as removing the brain-rendered `.claude/gstack-rendered/` folder if it exists.

### 4. Live Skill Reloading via Symlinks

The dev mode relies heavily on a system of symlinks to:
- Point `.claude/skills/gstack` back to the root of your working tree.
- Create per-skill directories that contain a `SKILL.md` symlink back into the repo, enabling Claude Code to load the exact skill content you are editing.
- Optionally switch those `SKILL.md` symlinks to brain-aware rendered variants if `gbrain` is present.

This symlink infrastructure allows hot edits without copying, publishing, or otherwise disrupting teammate workflows.

---

## The Developer Manual: CLAUDE.md

The `CLAUDE.md` file located at the repo root is not just a manual but a rich command surface that documents all core development commands and scripts, including:

- Dependency installation (`bun install`)
- Running free tests (`bun run test`)
- Running paid evaluation tests (`bun run test:evals`)
- Gate and periodic test filtering
- Sharded paid test runners for CI and local use
- Diff-based test selection (`bun run eval:select`)
- Development mode invocation (`bun run dev <cmd>`)
- Batch skill doc regeneration (`bun run gen:skill-docs`)
- Skill validation dashboards (`bun run skill:check`)
- Skill watch and auto-validation (`bun run dev:skill`)

The CLI commands usually wrap Bun scripts that invoke the relevant TypeScript entrypoints.

### Example snippet from CLAUDE.md

```bash
bun run dev <cmd>             # run browser CLI in dev mode, e.g. bun run dev goto https://example.com
bun run test                  # run free test suite (~90-100s)
bun run test:evals            # run expensive LLM evals (diff-based)
bun run gen:skill-docs        # regenerate skill markdown docs from .tmpl
bun run dev:skill             # watch mode: auto-regenerate and validate skills on file changes
bun run skill:check           # health dashboard for all skills
```

**Sources:** [CLAUDE.md:3-43]() , [package.json:10-30]()

---

## Common Bun Run Commands for Development

The workflow spans several Bun scripts primarily invoked via `bun run`:

| Command                 | Purpose                                   | Description                                                |
|-------------------------|-------------------------------------------|------------------------------------------------------------|
| `bun install`           | Install dependencies                      | Setup runtime deps including Playwright, Anthropic SDK    |
| `bun run build`          | Compile binaries and regenerate docs     | Full build: compile browse/design tools + gen skill docs   |
| `bun run dev <cmd>`      | Run browse CLI commands in dev mode       | Runs the browse CLI on source, no build needed            |
| `bun run dev:skill`      | Watch mode for skill markdown             | Auto-regen skill docs from templates; validate and report  |
| `bun run skill:check`    | Skill health dashboard                    | Checks all skills for correctness and references           |
| `bun run test`           | Run free test suite                       | Unit and integration tests (fast, no API keys required)   |
| `bun run test:evals`     | Run AI eval tests (paid tier)             | LLM judge scoring and E2E against skills                   |
| `bun run test:gate`      | Run gate tier tests for CI                 | Critical safety and integration tests                      |
| `bun run eval:select`    | Show tests selected by diff                | Preview which tests will run based on changed files       |

---

## Workflow Summary

```mermaid
flowchart TD
    A["Clone gstack repo (full clone preferred)"] --> B["Install dependencies: `bun install`"]
    B --> C["Activate dev mode: `bin/dev-setup`"]
    C --> D["Edit `.tmpl` skill templates"]
    D --> E["Regenerate skills: `bun run gen:skill-docs` or watch with `bun run dev:skill`"]
    E --> F["Test changes locally with `bun run test` or `bun run dev <cmd>` for browser CLI"]
    F --> G{"Change to production?"}
    G -- Yes --> H["Run full build: `bun run build`"]
    G -- No --> D
    H --> I["Deactivate dev mode: `bin/dev-teardown`"]
```

---

## Technical Details of `bin/dev-setup`

`bin/dev-setup` is a Bash script implemented under strict `set -e` and file mode umask restrictions (0o600 files, 0o700 directories) ensuring secure file permissions.

- It first copies a `.env` environment file if inside a Conductor workspace, to replicate environment variables.
- It then uses a helper `_link_or_copy` that either symlinks (Linux/macOS) or copies (Windows) skill directories and files into `.claude/skills` and `.agents/skills`.
- Ownership gates prevent overwriting directories not owned by gstack via robust targeting checks against symlink paths and file headers.
- Runs `./setup` with `--plan-tune-hooks=prompt --no-team --no-prefix` to bootstrap the skills for development without prefix or team mode mutations.
- Detects `gbrain` via `bin/gstack-gbrain-detect --is-ok`; if available, it generates brain-aware skill variants using `gen:skill-docs --user --out-dir .claude/gstack-rendered`.
- Redirects `.claude/skills/<skill>/SKILL.md` symlinks to point to the brain-aware rendered documents under `.claude/gstack-rendered` for enhanced context during dev.
- Writes a `.claude/dev-setup` marker with a timestamp for safety.

On teardown, the inverse process removes these symlinks and render directories cleanly.

**Sources:** [CONTRIBUTING.md:60-134](), [bin/dev-setup:1-128](), [bin/dev-teardown:1-63]()

---

## Natural Language Space to Code Entity Space: Developer Workflow Overview

```mermaid
graph LR
    subgraph "Source_Code"
        DEV_SETUP["bin/dev-setup"]
        DEV_TEARDOWN["bin/dev-teardown"]
        SETUP_SCRIPT["./setup (bash)"]
        SKILL_TMPL["*.tmpl skill templates"]
        SKILL_MD["SKILL.md files"]
        BROWSE_SRC["browse/src/cli.ts"]
        GEN_SKILL_DOCS["scripts/gen-skill-docs.ts"]
    end

    subgraph "Development_Environment"
        CLAUDE_SKILLS[".claude/skills/ (symlinks)"]
        BRAIN_RENDER[".claude/gstack-rendered/ (brain aware render)"]
    end

    subgraph "Developer_Actions"
        EDIT_SKILL_TMPL["Edit .tmpl files"]
        BUN_RUN_DEV_SKILL["bun run dev:skill (watch + regenerate)"]
        BUN_RUN_BUILD["bun run build (compile + gen docs)"]
        BUN_RUN_DEV_BROWSE["bun run dev <cmd> (browse CLI)"]
        BUN_RUN_TEST["bun run test (free tests)"]
        BUN_RUN_TEST_EVALS["bun run test:evals (paid evals)"]
    end

    EDIT_SKILL_TMPL --> GEN_SKILL_DOCS --> SKILL_MD
    SKILL_MD -->|Symlink| CLAUDE_SKILLS
    BRAIN_RENDER -->|Optional redirected SKILL.md symlinks| CLAUDE_SKILLS
    DEV_SETUP -->|Creates symlinks| CLAUDE_SKILLS
    DEV_SETUP -->|Runs| SETUP_SCRIPT
    BUN_RUN_DEV_SKILL -->|Regenerate| SKILL_MD

    BROWSE_SRC -->|TypeScript source| BUN_RUN_DEV_BROWSE
    BUN_RUN_BUILD -->|Compiles| BROWSE_SRC

    BUN_RUN_TEST -->|Run| SKILL_MD
    BUN_RUN_TEST_EVALS -->|Run| SKILL_MD

```

--- 

## Diagram: Skill Markdown Dev Mode Symlink Layout

```mermaid
flowchart LR
    subgraph "gstack Repo Root"
        ROOT["gstack/"]
        SKILLS["skills folders (review/, ship/, qa/, ...)"]
        TEMPLATES["*.tmpl files"]
        SKILL_MD["SKILL.md (symlinked from each skill dir)"]
    end

    subgraph "Dev Workspace"
        CLAUDE_SKILLS[".claude/skills/"]
        SKILL_DIR["review/, ship/, qa/, ... (real dirs)"]
        SKILL_MD_SYMLINK["SKILL.md -> gstack/<skill>/SKILL.md"]
        GBRAIN_RENDER[".claude/gstack-rendered/ (optional brain-aware SKILL.md)"]
    end

    ROOT --> TEMPLATES
    TEMPLATES -->|generates| SKILL_MD
    SKILL_MD -->|symlink| SKILL_MD_SYMLINK
    SKILL_DIR --> SKILL_MD_SYMLINK
    CLAUDE_SKILLS --> SKILL_DIR
    DEV_SETUP["bin/dev-setup"] -->|creates symlinks| CLAUDE_SKILLS
    DEV_SETUP -->|renders brain-aware| GBRAIN_RENDER
    SKILL_MD_SYMLINK -- redirects to --> GBRAIN_RENDER

```

---

## Summary

The development workflow built into gstack enables a seamless and efficient contributor experience. By using `bin/dev-setup` and `bin/dev-teardown` to toggle dev mode, developers can edit skill templates, regenerate skill markdown docs on the fly, and test changes immediately inside Claude Code or via the CLI browser command, all without manual copying or rebuilding.

Extensive tests ensure quality at multiple levels:
- Fast free test suite validating internal correctness.
- E2E and LLM-based paid evaluation suites that are selectively run based on diff changes.
- Gate and periodic tests to maintain production quality for CI.

The `CLAUDE.md` file acts as a living developer manual and command reference, bridging natural commands to code entities and scripts.

---

## References and Sources

- `bin/dev-setup` and `bin/dev-teardown` scripts: [bin/dev-setup:1-128](), [bin/dev-teardown:1-63]()
- `./setup` install script, symlink and ownership management: [setup:1-156]()
- Contributor guide for development mode and workflow: [CONTRIBUTING.md:1-134]()
- Developer commands and testing overview: [CLAUDE.md:1-122]()
- Project dependencies and Bun usage: [package.json:50-80]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [bin/gstack-global-discover.ts](bin/gstack-global-discover.ts)
- [browse/test/regression-pr1169-pdf-from-file-invalid-json.test.ts](browse/test/regression-pr1169-pdf-from-file-invalid-json.test.ts)
- [browse/test/security-classifier-download-cleanup.test.ts](browse/test/security-classifier-download-cleanup.test.ts)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [scripts/build-app.sh](scripts/build-app.sh)
- [supabase/verify-rls.sh](supabase/verify-rls.sh)
- [test/dependency-security.test.ts](test/dependency-security.test.ts)
- [test/global-discover.test.ts](test/global-discover.test.ts)

</details>



The Build System for **gstack** orchestrates the compilation, packaging, and preparation of all major runtime artifacts, integrating skill registration for multiple AI hosts while ensuring platform compatibility and runtime readiness. It leverages **Bun's compilation capabilities** to bundle TypeScript code into portable, zero-dependency binaries embedding the Bun runtime, supporting both development and production usages.

This page details the implementation of the build process, the key build scripts, binary outputs, Playwright browser management and installation steps, font handling considerations, and the scripts surface exposed through `package.json`.

---

## 1. Build Process and Compilation

The build system primarily compiles several CLI binaries that cover the core skills and utilities of the gstack ecosystem:

- **browse** — The main CLI for browser automation and daemon control.
- **find-browse** — Utility to locate active browse server instances across sessions.
- **design** — The AI-driven design binary for UI mockups and variant generation.
- **make-pdf** — PDF generation tool for markdown-based documents.
- **gstack-global-discover** — A CLI tool for discovering AI coding sessions across hosts.
- **server-node.mjs** — A Node.js-compatible server bundle for Windows Playwright support.

### 1.1 Main Build Script: `scripts/build.sh`

The `build` script defined in `package.json` (at line 12) is the primary user-facing build command. It executes the following:

1. **Skill Documentation Generation**

   Runs `bun run gen:skill-docs.ts` to process all skill templates for all supported hosts (Claude Code, Codex, Factory, Kiro, OpenCode), rendering Markdown skill documentation files (`SKILL.md`) from `.tmpl` templates. This step ensures all host-specific skill adaptations are propagated into the documentation.

2. **Binary Compilation**

   Compiles TypeScript entrypoints using `bun build --compile`, bundling with minimal external dependencies, and outputs self-contained executables:

   - Compile `browse/src/cli.ts` → `browse/dist/browse`
   - Compile `browse/src/find-browse.ts` → `browse/dist/find-browse`
   - Compile `design/src/cli.ts` → `design/dist/design`
   - Compile `make-pdf/src/cli.ts` → `make-pdf/dist/pdf`
   - Compile `bin/gstack-global-discover.ts` → `bin/gstack-global-discover`

3. **Windows Compatibility**

   Generates a Playwright browser server bundle for Node.js compatibility on Windows via:

   ```
   bun build --target=node --outfile browse/dist/server-node.mjs browse/src/server.ts
   ```

   This addresses Bun's limitations with Playwright pipe handling on Windows, producing a separate server file that can run under Node.js.

4. **Versioning**

   Records the current Git commit hash and writes it to `.version` files inside `browse/dist/`, `design/dist/`, and `make-pdf/dist/` directories for internal runtime consistency and version checks.

---

### 1.2 Build Compilation Diagram

```mermaid
graph TB
    PackageJson["package.json<br/> - build script"]
    GenSkillDocs["scripts/gen-skill-docs.ts<br/>Generates SKILL.md docs"]
    BunBuild["bun build --compile<br/>Binaries compilation"]
    WindowsBuild["bun build --target=node<br/>Windows server bundle"]
    VersionWrite["Write .version files<br/>(git commit)"]

    BrowseCLI["browse/src/cli.ts"]
    FindBrowseCLI["browse/src/find-browse.ts"]
    DesignCLI["design/src/cli.ts"]
    PDFCLI["make-pdf/src/cli.ts"]
    GlobalDiscCLI["bin/gstack-global-discover.ts"]
    ServerSrc["browse/src/server.ts"]

    BrowseBin["browse/dist/browse"]
    FindBrowseBin["browse/dist/find-browse"]
    DesignBin["design/dist/design"]
    PDFBin["make-pdf/dist/pdf"]
    GlobalDiscBin["bin/gstack-global-discover"]
    ServerNodeBundle["browse/dist/server-node.mjs"]

    PackageJson --> GenSkillDocs
    PackageJson --> BunBuild
    PackageJson --> WindowsBuild
    PackageJson --> VersionWrite

    BunBuild --> BrowseBin
    BunBuild --> FindBrowseBin
    BunBuild --> DesignBin
    BunBuild --> PDFBin
    BunBuild --> GlobalDiscBin
    WindowsBuild --> ServerNodeBundle
```

### Key Points

- The build pipeline is controlled via the `build` script in `package.json` [package.json:11-13]().
- Binaries are compiled with Bun’s `--compile` mode for high performance and embedding Bun runtime.
- Windows support requires a separate Node-compatible bundle for the server [package.json:12]().

---

## 2. Build Scripts and Helper Scripts

### 2.1 `scripts/build.sh`

This script is executed by the `build` npm script and orchestrates the above compilation process, running commands such as `bun run gen:skill-docs.ts` and `bun build --compile`, as well as the Windows-specific server bundling step.

### 2.2 `scripts/build-cso.sh`

Dedicated to building the **Comprehensive Security Orchestration (CSO)** subsystem binaries and components. This script runs separate tests and builds specific to CSO [not detailed here but referenced in package.json][package.json:13]().

---

## 3. Playwright Browser Installation

The `/browse` daemon relies on Playwright for headless Chromium automation. The build and setup process ensures the Playwright dependencies and browsers are installed correctly:

- **Playwright Browser Installation** is typically done via:

  ```
  bunx playwright install chromium
  ```

- The installation path varies by OS. For example, on macOS, the installed Chromium resides at:

  ```
  $HOME/Library/Caches/ms-playwright/chromium-*/chrome-mac-arm64
  ```

- `scripts/build-app.sh` (macOS app build) locates this Chromium folder to bundle it inside the `.app` package [scripts/build-app.sh:45-53]().

**Note:** Failure to install the Playwright Chromium triggers an error recommending manual installation.

---

## 4. Font Management

Fonts are relevant for `/make-pdf`, where the generated PDFs embed certain font families:

- On Linux, the setup attempts to install `fonts-liberation` and `fonts-noto-color-emoji` packages to ensure reliable font substitution for Helvetica/Arial metrics and emoji support.

- Users can bypass this installation with environment variable `GSTACK_SKIP_FONTS=1`.

- The font fallback chain prioritizes Helvetica (or Liberation on Linux) for consistent layout and visual fidelity [make-pdf/SKILL.md.tmpl:40-49]().

---

## 5. package.json Script Surface

The `package.json` provides an extensive script surface exposing build, test, and development commands:

| Script Name               | Purpose                                                                     | Implementation Reference            |
|---------------------------|-----------------------------------------------------------------------------|-----------------------------------|
| `build`                   | Runs `scripts/build.sh` to perform the full build pipeline                  | [package.json:12]()                |
| `build:cso`               | Builds the CSO subsystem via `scripts/build-cso.sh`                         | [package.json:13]()                |
| `build:diagram-render`    | Builds the diagram-render utility                                           | [package.json:20-21]()             |
| `build:gates`             | Compiles main CLI binaries (pdf, browse, diagram-render)                    | [package.json:21]()                |
| `dev`                     | Starts the browse CLI in dev mode                                           | [package.json:24]()                |
| `server`                  | Runs the browse HTTP server                                                 | [package.json:25]()                |
| `test` / `test:free`      | Runs unit and integration tests                                             | [package.json:26-27]()             |
| `test:evals`              | Executes evaluation test tiers with concurrency                             | [package.json:29-34]()             |
| `vendor:xterm`            | Copies XTerm.js dependencies into the extension subtree                    | [package.json:17]()                |
| `dev:make-pdf`            | Runs make-pdf CLI in dev mode                                               | [package.json:18]()                |
| `gen:skill-docs`          | Generates skill documentation for all hosts                                | [package.json:22]()                |

---

## 6. Build Artifact Outputs

| Output Path                | Description                                                    |
|----------------------------|----------------------------------------------------------------|
| `browse/dist/browse`        | Main browse CLI binary (compiled)                             |
| `browse/dist/find-browse`   | Find the browse server instance CLI                          |
| `design/dist/design`        | Design binary for UI mockup generation                        |
| `make-pdf/dist/pdf`         | PDF generation CLI                                           |
| `bin/gstack-global-discover`| Discover global AI coding sessions helper CLI                 |
| `browse/dist/server-node.mjs` | Node.js compatible server bundle for Windows Playwright    |
| `.version` files            | Git commit hash recorded in build output directories         |

---

## 7. Integration with macOS App Build

The `scripts/build-app.sh` script leverages the compiled browse binary and bundles it with Playwright's Chromium into a self-contained macOS `.app`:

- Compiles browse CLI with Bun build.
- Locates Playwright Chromium in cache.
- Creates `.app` directory structure.
- Copies browse binary, sources, extension, and Chromium.
- Rebrands Chromium's Info.plist and replaces the icon with the GStack brand icon.
- Writes `Info.plist` metadata with bundle information.

This tightly integrates the build system with distribution packaging on macOS.

---

## Summary

The gstack build system is robust and automated, enabling:

- Cross-host skill support with generated Markdown documentation.
- Fast, standalone CLI executable builds with Bun's compiler.
- Playwright environment management and browser bundling.
- Platform differences handling (e.g., Windows Node bundle).
- Font management for PDF output consistency.
- Extensive scripts surface for build, test, and development tasks.

---

# Diagrams Bridging Build Process & Code Entities

### Diagram 1: Build Process to Code Artifacts

```mermaid
graph LR
    BuildScript["package.json:'scripts.build'"] --> BuildSH["scripts/build.sh"]
    BuildSH --> BunBuild["bun build --compile <source>"]
    BunBuild --> BrowseBin["browse/dist/browse (browse/src/cli.ts)"]
    BunBuild --> DesignBin["design/dist/design (design/src/cli.ts)"]
    BunBuild --> PDFBin["make-pdf/dist/pdf (make-pdf/src/cli.ts)"]
    BunBuild --> FindBrowseBin["browse/dist/find-browse (browse/src/find-browse.ts)"]
    BunBuild --> GlobalDiscBin["bin/gstack-global-discover (bin/gstack-global-discover.ts)"]

    BuildScript --> WindowsBuild["bun build --target=node (browse/src/server.ts)"]
    WindowsBuild --> ServerNodeBundle["browse/dist/server-node.mjs"]

    BuildScript --> VersionFiles["Write .version files"]

```

### Diagram 2: Playwright Browser Installation Flow

```mermaid
graph TD
    SetupScript["./setup or scripts/build-app.sh"] --> InstallPlaywright["Run 'bunx playwright install chromium'"]
    InstallPlaywright --> CacheDir["Caches Playwright Chromium"]
    CacheDir --> OSXPath["$HOME/Library/Caches/ms-playwright/chromium-*/chrome-mac-arm64"]
    CacheDir --> LinuxPath["~/.cache/ms-playwright/chromium-*"]
    CacheDir --> WinPath["%USERPROFILE%\\.cache\\ms-playwright\\chromium-*"]

    BuildAppScript["scripts/build-app.sh"] --> LocateChrome["Locate Playwright Chromium"]
    LocateChrome --> CopyChrome["Copy Chrome.app inside .app bundle"]
    BuildAppScript --> BundleApp["Package browse binary + Chromium + extension + Info.plist"]
```

---

# Code References

- `package.json` scripts: [package.json:1-96]()
- `scripts/build-app.sh` (macOS app build): [scripts/build-app.sh:1-170]()
- Playwright browse installation paths referenced in `scripts/build-app.sh`: [scripts/build-app.sh:45-60]()
- Font management explained in `make-pdf/SKILL.md.tmpl`: see base documentation.
- Windows Node target build for Playwright server: [package.json:12]()
- Global skill docs generation: [package.json:22]()
- `bin/gstack-global-discover.ts` compiled as a binary tool: [package.json:12]()

---

**Sources:**  
[package.json:1-96](), [scripts/build-app.sh:1-170]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/docker/Dockerfile.ci](.github/docker/Dockerfile.ci)
- [.github/workflows/ci-image.yml](.github/workflows/ci-image.yml)
- [scripts/gen-skill-docs.ts](scripts/gen-skill-docs.ts)
- [test/gemini-e2e.test.ts](test/gemini-e2e.test.ts)
- [test/gen-skill-docs.test.ts](test/gen-skill-docs.test.ts)
- [test/helpers/touchfiles.ts](test/helpers/touchfiles.ts)
- [test/skill-validation.test.ts](test/skill-validation.test.ts)

</details>



This document provides a high-level overview of the testing strategy and infrastructure for gstack. The test framework covers a broad range of checks from unit and integration tests validating command handlers and skill markdowns, to ambitious end-to-end (E2E) evaluation runs that simulate real use cases with AI hosts like Claude Code and Gemini. The goal is to ensure correctness, maintain quality, and measure AI skill performance continuously.

While this page outlines the key concepts and their relationships, detailed coverage of evaluation harness, skill validation, and CI workflows is delegated to child pages:

- [Eval Harness & LLM Judge](#5.3.1) — Deep dive into the evaluation infrastructure and LLM scoring.  
- [Structural Guards & E2E Suites](#5.3.2) — Structural tests, golden fixtures, skill E2E suites, and CI GitHub Actions workflows.

For development workflow and build specifics, see [Development Workflow](5.1) and [Build System](5.2). Also see [Project Structure](5.4) for repo organization.

---

## Testing Strategy Overview

gstack adopts a four-tier test model to balance coverage, cost, and latency:

| Tier           | Purpose                                         | Execution Context          | Examples                        |
|----------------|------------------------------------------------|---------------------------|--------------------------------|
| **Free**       | Fast, low-cost tests runnable on any PR.       | Developer machines, CI    | Skill validation, static checks|
| **Gate**       | Mandatory tests gating merges.                  | CI                     | Core integration tests          |
| **Periodic**   | Longer, more expensive tests run daily/weekly. | Scheduled CI runs        | External service backends (Gemini, Claude evals)  |
| **Evals**      | Full-session AI skill tests scored as LLM-judge | Scheduled CI and manual   | LLM-as-judge quality scoring, eval harness runs   |

The tiered approach optimizes feedback loop speed and cost-efficiency for costly external services.

---

## Sharding and Diff-Based Test Selection

To minimize redundant runs and API costs, gstack uses touchfile maps and diff-based selection. 

- **Touchfiles** map file path globs to test suites or individual tests, defining dependencies per file set.  
- On any PR or push, changed files are diffed against a base branch, and tests are selected based on affected touchfiles.  
- For global or core infra files, all tests run. Otherwise, only relevant E2E or eval tests execute.  

This gating logic is implemented in `test/helpers/touchfiles.ts` and integrated into test runners for both E2E and LLM-judge evals [test/helpers/touchfiles.ts:1-43](), [test/gemini-e2e.test.ts:22-103]().

Title: "Diff-Based Test Selection Pipeline"
```mermaid
flowchart LR
  ChangedFiles["Changed Files (git diff)"]
  TouchfileMaps["Touchfile Maps\n(E2E_TOUCHFILES & GLOBAL_TOUCHFILES)"]
  TestSelector["selectTests() Logic"]
  TestSuite["Tests Selected for Execution"]

  ChangedFiles --> TestSelector
  TouchfileMaps --> TestSelector
  TestSelector --> TestSuite
```

---

## Skill Validation and Command Integrity

Static validation of `SKILL.md` files ensures that all declared commands, snapshot flags, and permissions correspond to real, implemented commands in the codebase. This prevents documentation drift and enforces policy boundaries (e.g., restricting privileged commands in certain host contexts).

The validation suite parses carve-sectioned skill markdowns, validates command sets (`READ`, `WRITE`, `META` commands), snapshot flags, and tool allowances [test/skill-validation.test.ts:1-141](). This validation runs as part of the free tier to catch errors early.

---

## Test Tiers and Execution Flow

### Four Test Tiers in Practice

- **Free:** Skill validation and unit tests run on every commit and PR in CI. They are fast and have no external dependencies.
- **Gate:** Core integration tests and some brittle E2E tests requiring stable infra guard merges.
- **Periodic:** Scheduled runs (daily/weekly) covering external APIs (e.g., Gemini CLI E2E, Claude evals) to monitor skill health over time without blocking PRs.
- **Evals:** The most expensive, long-running LLM-judge based scoring harnesses that analyze generated documentation quality or agent solves, triggered manually or periodically.

---

### E2E and Eval Execution Architecture

High-level architecture of E2E evaluation runs with agent hosts:

```mermaid
graph TB
    subgraph "TestRunner[Bun]"
        Runner["runSkillTest()"]
        PTYRunner["ClaudePtySession"]
        GeminiRunner["GeminiAdapter"]
        Collector["EvalCollector"]
    end
    
    subgraph "ExternalProcess"
        ClaudeCLI["claude -p"]
        GeminiCLI["gemini -p"]
        NDJSON["--output-format stream-json"]
    end
    
    subgraph "Infrastructure"
        TestServer["startTestServer()"]
        BrowseDaemon["BrowseServer"]
        HermeticEnv["hermeticChildEnv()"]
    end

    Runner -->|spawn| ClaudeCLI
    GeminiRunner -->|spawn| GeminiCLI
    PTYRunner -->|spawn terminal| ClaudeCLI
    ClaudeCLI -->|calls-tool| BrowseDaemon
    GeminiCLI -->|calls-tool| BrowseDaemon
    BrowseDaemon -->|navigates| TestServer
    ClaudeCLI -.->|NDJSON| Runner
    GeminiCLI -.->|NDJSON| GeminiRunner
    Runner -->|accumulates| Collector
    Collector -->|writes| Results["~/.gstack/projects/$SLUG/evals/*.json"]
```

- The main runner (`runSkillTest`) spawns `claude -p` subprocesses with streaming JSON output to simulate agent workflows.  
- A special PTY runner captures terminal UI interactions for native Claude Plan Mode.  
- The Gemini adapter runs authenticated Gemini CLI sessions with JSON output parsing.  
- A browse daemon handles browser automation skill calls behind the scenes.  
- Results stream into an `EvalCollector` that atomically updates persistent JSONL files in the project eval directory [test/helpers/session-runner.ts:119-176](), [test/helpers/providers/gemini.ts:28-160](), [test/helpers/claude-pty-runner.ts:4-22]().

---

## Evaluation Result Storage and Partial Saves

The `EvalCollector` class centralizes test result storage. For every run, it:

- Creates a project-specific evaluation directory `~/.gstack/projects/$SLUG/evals/`.  
- Saves incremental partial results to support long test durations and mitigate data loss.  
- Tracks metrics like pass/fail, duration, cost, and turn counts, along with short output transcript slices for analysis [test/helpers/eval-store.ts:23-90]().

This facilitates historical result inspection and offline analysis.

---

## LLM-as-Judge Quality Scoring

One important periodic tier is the "llm-judge", which employs an LLM (Anthropic Claude) to score generated skills’ documentation quality on three axes:

- **Clarity:** How comprehensible the instructions are to human and agent readers.  
- **Completeness:** Whether all relevant commands, flags, and routing information are fully documented.  
- **Actionability:** The presence of actionable advice enabling correct tool usage.

The `callJudge()` function applies a rubric prompt and captures a score and detailed reasoning, which is then stored by the eval collector [test/skill-llm-eval.test.ts:1-11](), [test/skill-llm-eval.test.ts:73-88]().

Title: "LLM-as-Judge Data Flow"
```mermaid
graph LR
    subgraph "Evaluation"
        SkillFile["SKILL.md"]
        Judge["callJudge()"]
        Prompt["Quality Rubric"]
    end
    
    subgraph "Scoring"
        Scores["JudgeScore"]
        Reasoning["judge_reasoning"]
    end
    
    SkillFile --> Judge
    Prompt --> Judge
    Judge --> Scores
    Judge --> Reasoning
    Scores -->|addTest| Collector["EvalCollector"]
```

---

## CI Workflows and Maintenance Tools

### GitHub Actions and CI Images

The `evals.yml` workflow runs evaluation tests in a Docker container built from `.github/docker/Dockerfile.ci`. The CI image pre-installs dependable versions of all necessary dependencies (Claude CLI pinned, Node.js, Bun, GitHub CLI, Playwright Chromium dependencies, fonts, Xvfb for headed chrome tests, poppler-utils for PDF parsing, etc.) [ .github/docker/Dockerfile.ci:1-115]().

This workflow uses matrix strategies to shard E2E and eval tests efficiently [ .github/workflows/evals.yml:1-96]().

---

### CLI Utilities for Evaluation Data

Several command-line tools assist in audit and continuous monitoring of evaluation data:

- **eval:list**: Lists historical evaluation runs for review [test/eval-list-cli.test.ts:76-85]().  
- **eval:compare**: Compares two eval sets to highlight regressions or improvements [test/helpers/eval-store.ts:151-152]().  
- **eval-watch**: Streams eval progress and results live for ongoing runs [test/helpers/observability.test.ts:15-16]().

These utilities help teams triage AI skill performance over time and detect regressions early.

---

# Summary

Testing in gstack relies on a layered tier model aligned to cost and test purpose, employing diff-based run selection to optimize resource usage. Static validation and carving maintain skill integrity, while real E2E and LLM-judge evals rigorously exercise AI-driven skill behavior under realistic conditions.

This page summarizes the strategy and infrastructure. Please see child pages for deeper coverage:

- [Eval Harness & LLM Judge](#5.3.1) — Infrastructure for session runners, PTY runners, LLM scoring, fixture management, and eval CLI tooling.  
- [Structural Guards & E2E Suites](#5.3.2) — Structural guards, golden fixtures, skill E2E suites, and GitHub Actions test workflow details.

---

## Sources

- [test/helpers/session-runner.ts:119-176]()  
- [test/helpers/providers/gemini.ts:28-160]()  
- [test/helpers/claude-pty-runner.ts:4-22]()  
- [test/helpers/touchfiles.ts:1-43]()  
- [test/gemini-e2e.test.ts:22-103]()  
- [test/skill-validation.test.ts:1-141]()  
- [test/skill-llm-eval.test.ts:1-11]()  
- [test/helpers/eval-store.ts:23-90,151-152]()  
- [test/helpers/observability.test.ts:15-16,105-130]()  
- [.github/docker/Dockerfile.ci:1-115]()  
- [.github/workflows/evals.yml:1-96]()  
- [test/eval-list-cli.test.ts:76-85]()

---

# Page: Eval Harness & LLM Judge

# Eval Harness & LLM Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/test/fixtures/qa-eval-checkout.html](browse/test/fixtures/qa-eval-checkout.html)
- [browse/test/fixtures/qa-eval-spa.html](browse/test/fixtures/qa-eval-spa.html)
- [browse/test/fixtures/qa-eval.html](browse/test/fixtures/qa-eval.html)
- [model-overlays/opus-4-7.md](model-overlays/opus-4-7.md)
- [scripts/eval-compare.ts](scripts/eval-compare.ts)
- [scripts/eval-list.ts](scripts/eval-list.ts)
- [scripts/eval-summary.ts](scripts/eval-summary.ts)
- [scripts/eval-watch.ts](scripts/eval-watch.ts)
- [scripts/preflight-agent-sdk.ts](scripts/preflight-agent-sdk.ts)
- [scripts/resolvers/model-overlay.ts](scripts/resolvers/model-overlay.ts)
- [test/agent-sdk-runner.test.ts](test/agent-sdk-runner.test.ts)
- [test/benchmark-cli.test.ts](test/benchmark-cli.test.ts)
- [test/eval-list-cli.test.ts](test/eval-list-cli.test.ts)
- [test/fixtures/eval-baselines.json](test/fixtures/eval-baselines.json)
- [test/fixtures/overlay-nudges.ts](test/fixtures/overlay-nudges.ts)
- [test/fixtures/qa-eval-checkout-ground-truth.json](test/fixtures/qa-eval-checkout-ground-truth.json)
- [test/fixtures/qa-eval-ground-truth.json](test/fixtures/qa-eval-ground-truth.json)
- [test/fixtures/qa-eval-spa-ground-truth.json](test/fixtures/qa-eval-spa-ground-truth.json)
- [test/fixtures/review-eval-vuln.rb](test/fixtures/review-eval-vuln.rb)
- [test/helpers/agent-sdk-runner.ts](test/helpers/agent-sdk-runner.ts)
- [test/helpers/claude-pty-runner.ts](test/helpers/claude-pty-runner.ts)
- [test/helpers/claude-pty-runner.unit.test.ts](test/helpers/claude-pty-runner.unit.test.ts)
- [test/helpers/e2e-helpers.ts](test/helpers/e2e-helpers.ts)
- [test/helpers/eval-store.test.ts](test/helpers/eval-store.test.ts)
- [test/helpers/eval-store.ts](test/helpers/eval-store.ts)
- [test/helpers/gemini-session-runner.test.ts](test/helpers/gemini-session-runner.test.ts)
- [test/helpers/gemini-session-runner.ts](test/helpers/gemini-session-runner.ts)
- [test/helpers/llm-judge.ts](test/helpers/llm-judge.ts)
- [test/helpers/observability.test.ts](test/helpers/observability.test.ts)
- [test/helpers/providers/gemini.test.ts](test/helpers/providers/gemini.test.ts)
- [test/helpers/providers/gemini.ts](test/helpers/providers/gemini.ts)
- [test/helpers/session-runner.ts](test/helpers/session-runner.ts)
- [test/session-runner-timeout.test.ts](test/session-runner-timeout.test.ts)
- [test/skill-e2e-benchmark-providers.test.ts](test/skill-e2e-benchmark-providers.test.ts)
- [test/skill-e2e-plan-ceo-plan-mode.test.ts](test/skill-e2e-plan-ceo-plan-mode.test.ts)
- [test/skill-e2e-plan-design-plan-mode.test.ts](test/skill-e2e-plan-design-plan-mode.test.ts)
- [test/skill-e2e-plan-devex-plan-mode.test.ts](test/skill-e2e-plan-devex-plan-mode.test.ts)
- [test/skill-e2e-plan-eng-plan-mode.test.ts](test/skill-e2e-plan-eng-plan-mode.test.ts)
- [test/skill-llm-eval.test.ts](test/skill-llm-eval.test.ts)
- [test/touchfiles.test.ts](test/touchfiles.test.ts)

</details>



This page provides a detailed technical overview of gstack's evaluation infrastructure. It covers the core test session orchestration via the session-runner and PTY runners, the storage and comparison of eval results through the eval-store, the innovative use of LLMs as judges for skill documentation quality, ground-truth fixtures for verification, provider adapters supporting multiple LLM hosts, and the CLI tooling for managing and reviewing evaluation runs.

---

## 1. Overview of the Eval Harness

At the heart of gstack's evaluation system lies the **session-runner**, a robust test executor responsible for spawning AI skill tests, capturing their output, and orchestrating tool calls. It supports multiple execution modalities including subprocess-based Claude CLI sessions and real PTY sessions for interactive plan-mode tests.

### 1.1 Session-Runner

- **Subprocess runner**: For typical skill E2E tests, a Claude CLI subprocess is spawned with promiscuous input via stdin and NDJSON event output streamed in real-time for transcript generation and progress tracking.
- **PTY runner**: For plan-mode tests requiring interactive terminal UIs (not capturable by SDK or usual CLI), a real pseudo-terminal (PTY) is spawned using Bun's native PTY spawn options, capturing both the raw ANSI output and providing programmatic control over interaction (sending keys, parsing visible screen text, etc.).

The session-runner is responsible for:

- Managing test lifecycle and timeouts.
- Writing heartbeat files for live status tracking.
- Streaming progress logs in human-readable format.
- Capturing transcripts, tool call details, and error diagnostics.
- Managing atomic writes to NDJSON files for test replay and debugging.
- Supporting hermetic environments for isolated runs.

This infrastructure allows robust, reproducible test runs with detailed observability [test/helpers/session-runner.ts:1-176]().

#### Session Runner Data Flow Mermaid Diagram

```mermaid
flowchart LR
  CLI_Input["Test Prompt/Input"] -->|stdin| SessionRunner["session-runner.ts"]
  SessionRunner -->|spawn| ClaudeCLI["claude -p CLI subprocess"]
  ClaudeCLI -->|NDJSON streaming| SessionRunner
  SessionRunner -->|parse & accumulate| TranscriptStore["Transcript & Tool Calls"]
  SessionRunner -->|write| NDJSONFile["_partial-<test>.ndjson"]
  SessionRunner -->|write| HeartbeatFile["~/.gstack-dev/e2e-live.json"]
  SessionRunner -->|write| ProgressLog["progress.log per runId"]
  SessionRunner -->|finalize| EvalCollector["EvalCollector (eval-store.ts)"]

  style CLI_Input fill:#f9f,stroke:#333,stroke-width:1px
```

### 1.2 PTY Runner for Plan Mode

The PTY runner enables end-to-end testing of plan-mode skills that use terminal-native interaction patterns bypassing the AskUserQuestion tool. It launches a `claude` binary with a terminal attached, parses VT-encoded frames to observe rendering and cursor states, and drives interaction via key sends (e.g., Enter, Up, Down).

This approach allows tests on native confirmation UIs, multi-choice lists, and dialog flows that cannot be exercised through conventional SDK calls.

Key capabilities include:

- ANSI VT escape sequence stripping and viewport extraction for visible text.
- Instrumentation spots to track plan approval readiness, navigation, and file permission epochs.
- Extensions for autoplan artifact approvals and native auto-decisions.

This runner is implemented using Bun's built-in terminal spawn support and custom VT parsing [test/helpers/claude-pty-runner.ts:1-141]().

---

## 2. Eval Store: Persistence and Comparison

gstack handles evaluation data persistence and comparison via the `EvalCollector` class in `eval-store.ts`. It accumulates test results during a test run, writes partial and final JSON snapshot files in the user's project directory (`~/.gstack/projects/$SLUG/evals/`), and manages deltas for regression or improvement detection across runs.

### 2.1 Eval Data Model

- Each test result is recorded with metadata including:
  - Test name, suite, tier (`e2e` or `llm-judge`).
  - Pass/fail status, duration, cost, exit reason.
  - Detailed transcripts, tokens, browse errors, and tool calls when available.
  - Judge scores from LLM assessments.
  - Metrics like false positives, detection rates, and evidence quality.
  - Diff harvest data (e.g., files changed, insertions, deletions).

- The entire run summary captures aggregate statistics: total tests, passed/failed counts, total cost/duration, and timing snapshots.

### 2.2 File Management and Sharding

- Finalized eval JSON files use timestamps to uniquely identify runs.
- Partial files (`_partial-e2e.json`) are written incrementally for observability and resilience.
- Shards with slugs can isolate parallel runs per test category.

### 2.3 Comparison and Delta Analysis

- `eval-compare.ts` uses stored results to compute improvement/regression deltas.
- Output includes tool call counts, durations, status changes per test, and total cost/duration differences.

These features enable historical tracking of test stability and performance, and assist in continuous quality control [test/helpers/eval-store.ts:1-184]().

---

## 3. LLM-as-Judge Scoring

Unique to gstack's eval harness is the concept of the **LLM Judge**, where an LLM such as Anthropic's Claude is used not as a skill performer but as an evaluator of generated skill documentation quality.

### 3.1 Purpose and Scope

- The LLM judge evaluates *SKILL.md* generated command documentation.
- It scores clarity, completeness, and actionability for downstream AI consumption.
- This automatic quality gating reduces manual review for doc coverage and assists continuous refinement.

### 3.2 Judge Implementation

- Uses Anthropic's API directly for evaluation requests (no use of Agent SDK).
- Judges full or sliced skill reference markdown sections, ensuring non-trivial content for context.
- Test harness defines:
  - Input prompts that embed doc sections.
  - Scoring rubric based on output for three core attributes.
  - Thresholds for passing tests.
- Outputs numeric scores and judge reasoning that are stored alongside normal test results.

### 3.3 Test Selection and Execution

- LLM Judge tests are gated by `EVALS=1` and `ANTHROPIC_API_KEY`.
- Diff-based selection is performed using `LLM_JUDGE_TOUCHFILES` to run only affected tests during commits.
- Scores are reported with cost estimates and timeouts.

This methodology provides automated semantic quality assessment elevating documentation standards [test/skill-llm-eval.test.ts:1-153]().

---

## 4. Ground-Truth Fixtures

For accuracy and verification of evaluation results, gstack includes ground-truth fixtures that represent known good outputs against which new test runs can be compared. These fixtures are typically JSON files containing expected eval outputs or transcript snippets.

Fixtures feed into:

- The eval-store comparisons.
- Regression detection for false positives and missed bug cases.
- Baseline scoring in LLM judge tests.

These allow stable incremental improvements and alert on evaluation drift [test/fixtures/qa-eval-ground-truth.json].

---

## 5. Provider Adapters: Multi-Host LLM Support

The eval system supports multiple LLM providers via **provider adapters**, pluggable classes that encapsulate the invocation, stream parsing, and result normalization of distinct LLM CLIs or APIs.

### 5.1 Gemini Provider Adapter

- Wraps the Google Gemini CLI (`gemini` binary).
- Parses NDJSON stream outputs including `init`, `message`, `tool_use`, and `result` events.
- Handles legacy and current output formats gracefully.
- Provides availability checks for CLI presence and authentication.
- Runs Gemini commands with standard headless flags and environment management.
- Extracts token counts and tool usage for cost estimation.

This adapter ensures Gemini integration fits seamlessly with the gstack eval framework [test/helpers/providers/gemini.ts:1-172]().

---

## 6. CLI Utilities for Eval Management

gstack includes several CLI binaries/scripts to support working with evaluation data efficiently:

### 6.1 `eval-list` (scripts/eval-list.ts)

- Lists past eval runs with filtering by branch and tier.
- Supports limiting output count.
- Displays run metadata such as timestamp, pass/fail count, cost, and test turns.
- Reads from the project eval directory or legacy fallback.
- Presents a sorted summary table with total statistics.

Usage: 

```bash
bun run eval:list [--branch <name>] [--tier e2e|llm-judge] [--limit N]
```

### 6.2 `eval-watch` (scripts/eval-watch.ts)

- Live terminal dashboard for E2E tests.
- Reads heartbeat (`e2e-live.json`) and partial results during a running test session.
- Refreshes every second with:
  - Current running test status.
  - Completed test summaries.
  - Elapsed times, costs, and warnings on staleness.
- Supports a `--tail` option to show recent progress.log lines.

This allows real-time monitoring of ongoing evaluation jobs [scripts/eval-watch.ts:1-181]().

### 6.3 Other CLI utilities (not shown here) include:

- `eval-summary` for detailed summaries of runs.
- `eval-compare` for historical delta comparisons.

---

## 7. Integration of Components and Data Flow

The full evaluation flow connects multiple components:

- Test definitions invoke **session-runner** (via subprocess or PTY).
- Session-runner captures output, tool calls, and errors.
- Eval results get forwarded to **EvalCollector** which stores partial and final JSON.
- LLM Judge tests call specialized adapters (e.g., Anthropic) via `llm-judge.ts`.
- Results are persisted in project-scoped or legacy eval directories.
- CLI utilities enable listing, watching, and comparing eval data.
- Provider adapters abstract LLM-specific details for Gemini, Claude, and others.

### Natural Language to Code Entity Mapping Diagram

```mermaid
graph LR
  NL["Natural Language Eval System"] -->|Executes| SessionRunner["SessionRunner (test/helpers/session-runner.ts)"]
  NL -->|Interactive plan-mode tests use| PTYRunner["PTY Runner (test/helpers/claude-pty-runner.ts)"]
  SessionRunner -->|Writes results to| EvalStore["EvalCollector (test/helpers/eval-store.ts)"]
  EvalStore -->|Fed into| EvalCLI["Eval CLI tools: eval-list, eval-watch (scripts/eval-list.ts, scripts/eval-watch.ts)"]
  LLMJudge["LLM Judge (test/skill-llm-eval.test.ts & helpers/llm-judge)"] -->|Uses| EvalStore
  LLMJudge -->|Calls| AnthropicAPI["Anthropic API"]
  ProviderAdapters["Provider Adapters (test/helpers/providers/)"] -->|Wrap| LLMCLIs["LLM CLI wrappers: gemini, claude, etc."]
  SessionRunner -->|Spawns subprocesses via| LLMCLIs
```

### Components to Code Classes & Functions Mapping

```mermaid
flowchart TB
  subgraph "Session Execution"
    sessionRunnerClass["SessionRunner class & helpers\n(test/helpers/session-runner.ts)"]
    ptyRunnerClass["ClaudePtyRunner class\n(test/helpers/claude-pty-runner.ts)"]
  end
  subgraph "Persistence & Comparison"
    evalCollectorClass["EvalCollector class\n(test/helpers/eval-store.ts)"]
    evalCompareCLI["eval-compare CLI\n(scripts/eval-compare.ts)"]
  end
  subgraph "LLM Judges"
    llmJudgeFunc["judge(), callJudge() functions\n(test/helpers/llm-judge.ts)"]
  end
  subgraph "Provider Adapters"
    geminiAdapterClass["GeminiAdapter class\n(test/helpers/providers/gemini.ts)"]
  end
  subgraph "CLI Interfaces"
    evalListCLI["eval-list CLI\n(scripts/eval-list.ts)"]
    evalWatchCLI["eval-watch CLI\n(scripts/eval-watch.ts)"]
  end

  sessionRunnerClass -->|runs via| geminiAdapterClass
  sessionRunnerClass -->|runs via| llmJudgeFunc
  sessionRunnerClass -->|writes to| evalCollectorClass
  evalCollectorClass -->|read by| evalListCLI
  evalCollectorClass -->|read by| evalWatchCLI
  llmJudgeFunc -->|calls API| Anthropic[("Anthropic API")]
```

---

## Summary

The gstack evaluation infrastructure provides a sophisticated, modular environment for running automated end-to-end tests of AI skills, persisting and comparing results, and employing LLMs as semantic judges of documentation quality. Provider adapters enable seamless multi-host testing. CLI tools support operational control and observability for test runs.

This combination ensures continuous feedback for skill development while supporting rigorous audit trails and test stability monitoring.

---

## Sources

- `test/helpers/session-runner.ts:1-176`  
- `test/helpers/claude-pty-runner.ts:1-141`  
- `test/helpers/eval-store.ts:1-184`  
- `test/skill-llm-eval.test.ts:1-153`  
- `test/helpers/providers/gemini.ts:1-172`  
- `scripts/eval-list.ts:1-124`  
- `scripts/eval-watch.ts:1-181`

---

# Page: Structural Guards & E2E Suites

# Structural Guards & E2E Suites (5.3.2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/evals.yml](.github/workflows/evals.yml)
- [TODOS.md](TODOS.md)
- [bun.lock](bun.lock)
- [scripts/one-way-doors.ts](scripts/one-way-doors.ts)
- [test/dependency-security.test.ts](test/dependency-security.test.ts)
- [test/fixtures/golden/claude-ship-SKILL.md](test/fixtures/golden/claude-ship-SKILL.md)
- [test/fixtures/golden/codex-ship-SKILL.md](test/fixtures/golden/codex-ship-SKILL.md)
- [test/fixtures/golden/factory-ship-SKILL.md](test/fixtures/golden/factory-ship-SKILL.md)
- [test/helpers/carve-guards.ts](test/helpers/carve-guards.ts)
- [test/helpers/touchfiles-data.ts](test/helpers/touchfiles-data.ts)
- [test/one-way-doors.test.ts](test/one-way-doors.test.ts)
- [test/skill-e2e-design.test.ts](test/skill-e2e-design.test.ts)
- [test/skill-e2e-review.test.ts](test/skill-e2e-review.test.ts)
- [test/skill-e2e-workflow.test.ts](test/skill-e2e-workflow.test.ts)
- [test/skill-routing-e2e.test.ts](test/skill-routing-e2e.test.ts)

</details>



This page details the structural guards, one-way-door checks, context-budget ratchets, dependency security tests, hook-script tests, golden fixtures, and the end-to-end (E2E) skill and routing suites within the gstack codebase. It also explains the GitHub Actions workflows that run these tests and their roles in ensuring the integrity, security, and correctness of the system workflows.

---

## 1. Purpose and Scope

The gstack project relies on a series of layered tests and guardrails to maintain reliability across its specialized cognitive skill workflows and multi-host AI integration. This encompasses:

- **Structural Guards**: Carving skeletons of skills (`SKILL.md`) into mandatory and optional sections to manage token budgets and control workflow complexity.
- **One-Way-Door Checks**: Safety checks to prevent destructive or irreversible operations from executing without explicit confirmation.
- **Context-Budget Ratchets**: Monitoring and enforcing limits on skill prompt size to control token usage while preserving critical behavior.
- **Dependency Security Tests**: Automated scanning to detect supply chain risks or vulnerable dependencies.
- **Hook-Script Tests**: Validations related to system hook scripts to ensure build, deploy, and runtime correctness.
- **Golden Fixtures**: Canonical test data driving behavior tests with known baseline inputs and expected outcomes.
- **Skill E2E and Routing Suites**: Full-scenario, real-workflow tests against key skills (`ship`, `review`, `document-release`, etc.) to validate logical correctness and integration.
- **GitHub Actions E2E Workflows**: Continuous Integration (CI) pipelines automating all the above tests with controlled concurrency, resource usage, and environment preparation.

This page is a leaf node in the wiki architecture, focusing on exhaustive technical detail regarding these systems and their integration points with the rest of gstack.

---

## 2. Structural Guards: Carve Guards and Skeleton Management

Gstack employs a "carved skill" system where large skill definitions (`SKILL.md`) are split ("carved") into smaller, manageable sections. This process helps with:

- Reducing the size of the main skeleton `SKILL.md` to fit strict token limits.
- Enabling on-demand reads of only relevant sections per scenario or test run.
- Ensuring essential invariants and dispatch rules remain in the loaded skeleton for operational correctness.

### The Carve Guards Registry

The central source of truth for carved skills is in `test/helpers/carve-guards.ts`. This pure data module registers each carved skill, listing:

- **Skill Name**: The skill being carved.
- **Expected Sections**: Section file names expected to be carved out and loaded on-demand.
- **Required Reads**: Subset of sections a specific test scenario must read.
- **Scenario**: A textual prompt driving a real `claude -p` run that exercises a stop-read path.
- **Static Invariants**: Substrings that must remain always in the skeleton, or must move to sections, ensuring dispatch gates and behavior are preserved.
- **Behavioral Mode**: Indicates whether the guard is exercised via plan fixtures, prompt-driven runs, or external bespoke tests.
- **Size Limits**: Byte size limits on skeleton and union of skeleton plus sections to prevent unbounded growth.
- **Must-Contain**: Critical content phrases to ensure preservation of expected behavior.

This registry supports multiple test layers (unit, behavioral, gate, periodic), enforcing carving correctness and guarding against silent regressions or expansions.

#### Example of "ship" Skill Carve Guard

For the `ship` skill (release engineering), the carve guard enforces reading of critical sections like `review-army.md` and `changelog.md`. It anchors critical phrases including version strings and handoff instructions in the skeleton [test/helpers/carve-guards.ts:98–140]().

---

## 3. One-Way-Door Checks: Preventing Unsafe Auto-Decisions

### Purpose

One-way-door checks ensure that destructive or non-reversible operations are always explicitly asked to the user, never auto-decided or silently approved. This is a crucial safety layer in `AskUserQuestion` interactions, which require human-in-the-loop confirmation for operations like deleting files, force-pushing git branches, revoking credentials, or rolling back deployments.

### Implementation

The primary safety gate is declared in the skill's question registry via the `door_type` field, but as a secondary safeguard, `scripts/one-way-doors.ts` implements keyword-pattern matching for unregistered ad-hoc questions. This fallback analyzes question summaries for destructive keywords (e.g., `rm -rf`, `delete`, `force push`, `revoke token`).

- The check classifies questions as:
  - **One-way**: Must always ask user.
  - **Two-way**: Can be suppressed or auto-decided based on user preference.

- Some skill-category pairs (like `cso:approval` or `land-and-deploy:approval`) are hardcoded as always one-way.

- This classifier uses a conservative regexp list to avoid false negatives; false positives are safer, causing extra prompts rather than missed checks.

### Testing

Unit tests in `test/one-way-doors.test.ts` rigorously verify that all credential rotate/revoke/reset patterns are captured, including singular/plural forms and varying noun phrases, preventing any silent bypasses.

### Data Flow

When `AskUserQuestion` fires:

1. Check registry for `door_type`.
2. If unknown, run keyword pattern match from `one-way-doors.ts`.
3. Result determines if question must be posed.

This layered check reduces risks of destructive errors during automatic skill runs.

---

## 4. Context-Budget Ratchet and Behavioral Guards

To control prompt size and model token budget consumption, gstack uses a context-budget ratchet:

- **Carve Guards** specify max skeleton size and union size limits; these are observed during skill publishing and test runs.
- Token budgets are monitored, with special focus on "static invariants" that must remain visible early in the skill, mainly dispatch directives and gate markers.
- Behavioral test scenarios invoke skill runs on fixtures or crafted prompts, asserting the correct sections are read and the final output respects budget constraints.

The ratchet design prevents prompt growth drift by asserting identity or strict bounds on skeleton-and-sections size and content per commit.

---

## 5. Dependency Security and Hook-Script Tests

Beyond skill correctness, gstack enforces security and build integrity:

- **Dependency Security Tests** (located in `test/dependency-security.test.ts`) scan dependencies for vulnerabilities or supply-chain risks using automated tools.
- **Hook-Script Tests** validate pre-commit, install, and deploy hook scripts ensuring they function properly and do not break the CI/CD flow.
- These tests ensure the overall environment remains reliable and secure against external and internal threats.

---

## 6. Golden Fixtures for Validation

Golden fixtures are canonical test data sets that verify behavioral correctness of skills under known conditions:

- Stored under `test/fixtures/golden/`, e.g., `factory-ship-SKILL.md`.
- These provide consistent skill skeletons and section excerpts that the E2E tests operate on for deterministic validation.
- They serve as the baseline for performance, correctness, and behavioral invariants.

---

## 7. Skill E2E and Routing Test Suites

Gstack's main behavioral validation occurs through full-scenario E2E tests, implemented in files like:

- `test/skill-e2e-review.test.ts`: Exercises the `/review` skill on a real git repo with vulnerable code injected, confirming detection of security issues like SQL injection [test/skill-e2e-review.test.ts:21-95]().

- `test/skill-e2e-workflow.test.ts`: Validates multi-step document release workflows against a real git branch, verifying changelog protection and README updates [test/skill-e2e-workflow.test.ts:20-126]().

- Additional suites include skills like `/document-release`, `/ship` (release workflow with clones and bare remotes), routing validation, and browse-driven skills.

These tests:

- Prepare temporary git repositories and file states.
- Extract minimal skill sections for performance and fidelity.
- Run the skill prompt executions with real files and mocks.
- Capture and assert output correctness and side effects (file writes, git commits).

They provide crucial behavioral gate coverage preventing regressions in core workflows.

---

## 8. GitHub Actions Workflows Running E2E Evaluations

The `.github/workflows/evals.yml` configures CI runners for the above test suites:

- **Build Image Step**: Builds a Docker image with a pre-baked toolchain and dependencies, caching layers using lockfiles for efficiency [`.github/workflows/evals.yml:19-86`]().
- **Plan Slices Step**: Splits the test manifest into "sliced lane" shards to reduce total runtime and allow parallel coverage.
- **Eval Slices Step**: Runs the sliced tests concurrently across runners with concurrency controls and resource limits.

This CI architecture ensures that every PR and selected commit undergoes rigorous gate testing for skill accuracy, security, and integration fidelity before merges.

---

## 9. Merkle-Diagram: Architectural Overview of Structural Guards and E2E Integration

```mermaid
graph TD
  NL1["Natural Language Intent: 'Ship code', 'Review PR', 'Deploy'"]
  NL2["Skill Workflow Markdowns: SKILL.md + sections/*.md"]
  CE1["Carve Guards Registry (test/helpers/carve-guards.ts)"]
  CE2["AskUserQuestion One-Way-Door Classifier (scripts/one-way-doors.ts)"]
  CE3["Skill E2E Test Suites (test/skill-e2e-*.test.ts)"]
  CE4["Golden Fixtures (test/fixtures/golden/*.md)"]
  CE5["CI Workflows (.github/workflows/evals.yml)"]
  CE6["Dependency Security & Hook-Script Tests (test/dependency-security.test.ts)"]

  NL1 --> NL2
  NL2 --> CE1
  NL1 --> CE2
  CE1 --> CE3
  CE4 --> CE3
  CE3 --> CE5
  CE6 --> CE5

  style NL1 fill:#f9f,stroke:#333,stroke-width:1px
  style CE1 fill:#bbf,stroke:#333,stroke-width:1px
  style CE2 fill:#cfc,stroke:#333,stroke-width:1px
  style CE3 fill:#ffc,stroke:#333,stroke-width:1px
  style CE4 fill:#fcc,stroke:#333,stroke-width:1px
  style CE5 fill:#8ef,stroke:#333,stroke-width:1px
  style CE6 fill:#fea,stroke:#333,stroke-width:1px
```

This diagram shows the flow from natural language user intent through skill markdown carving, question classification to ensure safe interaction, skill E2E tests driven by golden fixtures, supported by dependency security and hook-script tests, all orchestrated by the GitHub Actions workflows.

---

## 10. Merkle-Diagram: Data Flow in One-Way-Door Classification

```mermaid
graph LR
  A["AskUserQuestion fired"]
  B["Question ID lookup in Registry"]
  C["Registry Door Type: one-way or two-way"]
  D["If unknown, apply Keyword Patterns from one-way-doors.ts"]
  E["Final Classification: one-way or two-way"]
  F["Prompt user or auto-decide safely"]

  A --> B
  B -->|Found| C --> E
  B -->|Not found| D --> E
  E --> F
```

This exactly models the logic in `scripts/one-way-doors.ts` that ensures destructive operations are confirmed safely.

---

## 11. Summary

- Structural guards managed by the carve guard registry systematically partition skills into skeletons and sections, preserving key invariants and budgets.
- One-way-door question classification in `scripts/one-way-doors.ts` protects from irreversible actions without explicit user confirmation.
- Behavioral and budget ratchets maintain token usage discipline and correctness.
- Dependency security and hook-script tests add layers of supply chain and operational safety.
- Golden fixtures supply immutable test baselines.
- Skill E2E tests simulate real workflows driving realistic, scenario-grounded validation.
- GitHub Actions orchestrate all tests continuously with robust concurrency and caching.

Together these components form a tightly integrated, multifaceted safety and correctness framework essential for a system orchestrating AI-hosted cognitive modes and delivery workflows.

---

## References and Sources

- `test/helpers/carve-guards.ts` [test/helpers/carve-guards.ts:1-140]()
- `scripts/one-way-doors.ts` [scripts/one-way-doors.ts:1-166]()
- `test/one-way-doors.test.ts` [test/one-way-doors.test.ts:1-92]()
- `test/skill-e2e-review.test.ts` [test/skill-e2e-review.test.ts:1-95]()
- `test/skill-e2e-workflow.test.ts` [test/skill-e2e-workflow.test.ts:1-126]()
- `test/fixtures/golden/factory-ship-SKILL.md` [test/fixtures/golden/factory-ship-SKILL.md:1-140]()
- `.github/workflows/evals.yml` [.github/workflows/evals.yml:1-148]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [agents-digest/gstack-AGENTS.md](agents-digest/gstack-AGENTS.md)
- [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [docs/skills.md](docs/skills.md)
- [scripts/resolvers/design.ts](scripts/resolvers/design.ts)
- [setup](setup)

</details>



This page provides a detailed, technical overview of the gstack codebase organization and file layout. It covers the purpose and contents of the top-level directories, key source files and their roles, the relationship between natural language skill templates and their generated artifacts, and the integration of the headless browser subsystem with other components.

---

## Directory Layout and Top-Level Organization

The gstack repository adopts a flat directory structure where each directory has a distinct responsibility. These can be grouped broadly into:

- Core infrastructure components: browser engine, AI-driven CLI binaries, shared libraries, build and developer tooling, browsers extensions.
- Skill directories: each encapsulating the prompt templates, logic, and assets for a particular cognitive workflow.
- Host configurations for distinct AI agents (Claude Code, Codex, OpenClaw etc.)
- Testing and evaluation suites.

```mermaid
graph TB
    Root["gstack/ (root)"]
    
    subgraph "Core Infrastructure"
        Browse["browse/ (Headless Browser CLI + /browse Skill)"]
        Design["design/ (AI Image CLI & Design Tools)"]
        MakePDF["make-pdf/ (PDF Generator CLI)"]
        Scripts["scripts/ (Build + Dev Tooling)"]
        Ext["extension/ (Chrome Extension UI)"]
        Hosts["hosts/ (Typed Host Configs for Multiple AI Hosts)"]
        Lib["lib/ (Shared TypeScript Libraries)"]
        Bin["bin/ (CLI Utilities & Repo Tools)"]
        OpenClaw["openclaw/ (OpenClaw Agent Integration)"]
        ModelOverlays["model-overlays/ (Prompt & Behavior Overrides)"]
        IOSQA["ios-qa/ (iOS QA Daemon)"]
        Supabase["supabase/ (Telemetry Backend Functions)"]
    end

    subgraph "Skill Definitions"
        Review["review/ (PR Review skill)"]
        Ship["ship/ (Release Engineering skill)"]
        QA["qa/ (QA skill)"]
        PlanCEO["plan-ceo-review/ (Founder Mode)"]
        PlanEng["plan-eng-review/ (Engineering Manager Mode)"]
        Retro["retro/ (Retrospective Analysis)"]
        Autoplan["autoplan/ (Auto Review Pipeline)"]
        Codex["codex/ (OpenAI Codex Multi-model Skill)"]
        LandDeploy["land-and-deploy/ (Merge + Deploy Skill)"]
        OfficeHours["office-hours/ (Startup Diagnostic)"]
        Investigate["investigate/ (Root Cause Debugging)"]
        DocumentRelease["document-release/ (Docs Update Skill)"]
        CSO["cso/ (Security Audit Skill)"]
        DesignConsultation["design-consultation/ (Design System Build)"]
        DesignShotgun["design-shotgun/ (Design Exploration)"]
        QAO["qa-only/ (Report-Only QA)"]
        Benchmark["benchmark/ (Performance Regression)"]
        Canary["canary/ (Post-Deploy Monitor)"]
        CarefulFreezeGuard["careful/, freeze/, guard/, unfreeze/ (Pre-Tool Hooks + Guards)"]
        GstackUpgrade["gstack-upgrade/ (Upgrade & Migrations)"]
        Skillify["skillify/ (Skill Codification)"]
        OpenGstackBrowser["open-gstack-browser/ (Browser Launcher)"]
        ConnectChrome["connect-chrome/ (Alias to open-gstack-browser)"]
        SetupBrowserCookies["setup-browser-cookies/ (Cookie Import Skill)"]
        PairAgent["pair-agent/ (Shared Browser Tunnel)"]
        Learn["learn/ (Learning Log & Memory)"]
        Health["health/ (Quality Dashboard)"]
        LandingReport["landing-report/ (Ship Queue Status)"]
        Others["... (Various additional skills)"]
    end

    subgraph "Testing and Evaluation"
        Test["test/ (Integration, E2E, LLM-Judge, Fixtures)"]
    end

    Root --> CoreInfrastructure
    Root --> SkillDefinitions
    Root --> Test
    
    Browse --> BrowseSrc["src/ (TypeScript Source)"]
    Browse --> BrowseDist["dist/ (Compiled Browse Binary)"]

    Scripts --> GenDocs["gen-skill-docs.ts (Skill doc generator)"]
    Scripts --> Resolvers["resolvers/ (Template resolvers: aside, browse, design, review, gbrain)"]
    Scripts --> SkillCheck["skill-check.ts (Health dashboard)"]

    Hosts --> ClaudeCfg["claude.ts (Primary host config)"]
    Hosts --> Hooks["claude/hooks/ (Claude lifecycle hooks)"]
    Hosts --> OtherHosts["codex.ts, kiro.ts, factory.ts, ..."]
    Hosts --> Index["index.ts (Host registry & Host type)"]

    Lib --> Helpers
    Bin --> CLIs
```

### Description of Key Directories

| Directory              | Purpose                                                                                                               | Key Components/Files                                      |
|------------------------|-----------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| `browse/`              | Playwright-based persistent Chromium headless browser CLI and the `/browse` skill, which delivers AI-driven web QA.  | `src/commands.ts` (command registry), `src/snapshot.ts` (snapshot flags), `dist/` compiled binary |
| `design/`              | AI-powered design CLI binary for UI mockup generation, variants, comparison, and iteration workflows.                 | `src/` CLI command source, `dist/` compiled binary       |
| `make-pdf/`            | Markdown → PDF conversion CLI supporting /make-pdf skill with embedded HTML and rendering engine options.             | `src/cli.ts` command source                               |
| `scripts/`             | Build tooling, template resolver logic, skill doc generation, test runners, and developer experience utilities.       | `gen-skill-docs.ts`, `resolvers/` for template expansion, `skill-check.ts` |
| `hosts/`               | Typed host configurations for AI hosts like Claude, Codex, Kiro, etc. Includes lifecycle extension hooks.             | `claude.ts`, `claude/hooks/`, `index.ts` registry         |
| `lib/`                 | Reusable TypeScript helper libraries for JSONL storage, context billing, design catalogs, and diagram rendering.      | `aside-render.ts`, `design-catalog.ts`                    |
| `bin/`                 | CLI utilities for repo management, logging, skill rendering, upgrade, and environment tooling.                        | `gstack-render.ts`, `gstack-config`, `gstack-relink`      |
| `extension/`           | Chrome extension source providing sidebar UI, content overlay, and event stream integration for the browser skills.  | UI assets, `background.js`, `sidepanel.js`                |
| `ios-qa/`              | Bun-based iOS QA daemon bridging real devices over USB CoreDevice tunnels for testing.                                | Bundled daemon source + templates                          |
| `supabase/`            | Serverless backend functions for telemetry ingestion, community pulse, and analytics integrations.                     | Edge functions and scripts                                 |
| `openclaw/`            | Integration directory for OpenClaw agent runtime compatibility and interfacing.                                       | Skill templates and runtime bridges                        |
| `model-overlays/`      | Per-model prompt overlays and behavior adjustments to tune the AI agent responses and improvements.                   | Behavior override rules and transformers                   |
| Skill directories      | Each contains a skill's prompt templates (SKILL.md.tmpl), runtime assets (checklists, templates), and tests.          | e.g., `review/`, `ship/`, `qa/`, `plan-ceo-review/`, ... |

**Sources:** [CLAUDE.md:84-131](), [docs/PROJECT_STRUCTURE.md:1-83](), [setup:1-156]()

---

## The Template-Driven Skill System

A distinguishing architectural pattern of gstack is that **all skill markdown files (`SKILL.md`) are generated from template files (`SKILL.md.tmpl`)**. The generation integrates:

- Natural language prompts and instructions authored by humans (in the `.tmpl` files).
- Code entities: command registries, snapshot flags, and host-specific configurations.
- Template resolvers that inject dynamic content, prompt fragments, and host-adaptive transformations.

This approach ensures consistency, minimizes duplication, enables multi-host support (Claude, Codex, etc.), and improves maintainability.

```mermaid
graph LR
    subgraph "Natural Language Space (Templates)"
        Tmpl["SKILL.md.tmpl<br>(Natural Language Prompt Templates)"]
    end

    subgraph "Code Entity Space (Metadata, Config, Commands)"
        CmdReg["browse/src/commands.ts<br>(Command Registry)"]
        SnapFlags["browse/src/snapshot.ts<br>(Snapshot Flags & Metadata)"]
        HostReg["hosts/index.ts<br>(Host Config Registry)"]
    end

    subgraph "Generator (Bun Script)"
        GenScript["scripts/gen-skill-docs.ts<br>(Main Skill Documentation Generator)"]
    end

    subgraph "Agent Interfaces (Generated Skills)"
        ClaudeMD["SKILL.md<br>(Claude Code Consume)"]
        CodexMD[".agents/skills/gstack/SKILL.md<br>(Codex & Gemini)"]
    end

    Tmpl --> GenScript
    CmdReg --> GenScript
    SnapFlags --> GenScript
    HostReg --> GenScript
    GenScript --> ClaudeMD
    GenScript --> CodexMD
```

### Generator Components and Flow

- `scripts/gen-skill-docs.ts`: The primary script that composes skill markdown files by merging `.tmpl` templates with live command data, snapshot flags, and host config. Supports multi-host generation. [CLAUDE.md:101-122]()
- `scripts/resolvers/`: Modular resolvers per concern, including:
  - `aside.ts`: The Aside browser contract and setup injection.
  - `browse.ts`: Fallback `$B` browser commands and setup.
  - `design.ts`, `review.ts`: Special domain logic for design and review skills.
  - `gbrain.ts`: Integration with the gbrain semantic memory layer.
- `scripts/skill-check.ts`: Validates that all generated skills are fresh, consistent, and pass health checks.

This generated skill markdown is what Claude Code and other compatible AI hosts consume as workflows.

**Sources:** [CLAUDE.md:15-31](), [scripts/gen-skill-docs.ts:1-30](), [hosts/index.ts:1-68](), [package.json:17-18]()

---

## Browse Subsystem Structure

The `browse/` directory contains the core browser orchestration subsystem that powers `/browse` skill and serves as the fallback browser engine when the native Aside browser is unavailable.

| Component              | Role in the System                                                                                   | Reference Files                         |
|------------------------|----------------------------------------------------------------------------------------------------|---------------------------------------|
| `src/cli.ts`           | CLI entrypoint for lifecycle management of the browse daemon; tool dispatching.                    | browse/src/cli.ts                      |
| `src/server.ts`        | Bun-based HTTP server that holds persistent Chromium instance, dispatches browse commands.         | browse/src/server.ts                   |
| `src/commands.ts`      | Single source of truth for all supported browser commands: navigation, snapshotting, cookies, etc. | browse/src/commands.ts                 |
| `src/snapshot.ts`      | Defines the snapshot flags and tokens used in capturing page accessibility and DOM state.           | browse/src/snapshot.ts                 |
| `dist/`                | Compiled native binary produced via `bun build --compile`. Used by other skills and CLI invocations. | browse/dist/                          |
| `test/`                | Integration tests and fixtures to validate browser skill correctness and contract.                  | browse/test/                          |

### Role in Data Flow

1. From Claude Code and other AI hosts, commands like `/browse snapshot -i` are invoked.
2. The CLI (`browse/src/cli.ts`) manages the lifecycle of the daemon by reading state from `.gstack/browse.json`.
3. The CLI sends POST requests (`/command`) to the Bun HTTP server (`browse/src/server.ts`).
4. The server dispatches commands via the command registry `commands.ts` to Playwright-controlled Chromium tabs.
5. Results, snapshots, and evidence lines are streamed back through the CLI to Claude Code.

The daemon preserves browser state (cookies, tabs, localStorage) across multiple commands for speed (~100-200ms per command after first start), enabling low-latency AI-driven web interactions.

```mermaid
sequenceDiagram
    participant ClaudeCode as Claude Code / Skill
    participant CLI as browse CLI (browse/src/cli.ts)
    participant Server as HTTP Server (browse/src/server.ts)
    participant Chromium as Chromium Headless (Playwright)
    
    ClaudeCode->>CLI: Invoke browse commands (e.g. snapshot, navigate)
    CLI->>Server: POST /command with arguments
    Server->>Chromium: Translate command to Playwright actions
    Chromium-->>Server: Response (HTML, screenshot, logs)
    Server-->>CLI: Command output, evidence lines
    CLI-->>ClaudeCode: Return results and artifacts
```

**Sources:** [CLAUDE.md:88-98](), [ARCHITECTURE.md:26-56](), [browse/src/commands.ts:1-50](), [browse/src/snapshot.ts:1-30]()

---

## Testing and Evaluation Directory

The `test/` directory centralizes skill validation, integration tests, and expensive LLM-judge evaluation:

- `helpers/` — Utility helpers like `llm-judge.ts`, `eval-store.ts`, `touchfiles.ts` for test selection by Git diff.
- `fixtures/` — Ground-truth JSON snapshots, eval baselines, and impeccable engine captures.
- Tiered test types:
  - **Free Static Validation:** `skill-validation.test.ts` and `gen-skill-docs.test.ts` for static correctness.
  - **E2E Tests:** `skill-e2e-*.test.ts` perform end-to-end skill invocation against real runtimes.
  - **Paid LLM Evaluations:** `skill-llm-eval.test.ts` runs LLM-as-judge scoring.

Testing uses strict classifiers and parallel sharding to minimize runtime and cost. Diff-based selection reduces test scope to files impacted by current branch changes.

```mermaid
graph TD
    S["touchfiles.ts (file dependencies)"] --> V["skill-validation.test.ts (static validation)"]
    S --> E["skill-e2e-*.test.ts (E2E)"]
    S --> J["skill-llm-eval.test.ts (LLM-Judge)"]
    R["eval-store.ts (result persistence)"]
    H["session-runner.ts (E2E execution)"]
    P["hermetic-env.ts (test isolation)"]
    H --> E
    P --> H
    R --> J
```

**Sources:** [CLAUDE.md:59-72](), [CLAUDE.md:108-114](), [test/helpers/touchfiles.ts:1-43]()

---

## Build Artifacts and Persistence

- **Compiled binaries:** The `browse/dist/`, `design/dist/`, and `make-pdf/dist/` directories contain optimized native binaries built by `bun build --compile`.
- **State files:** 
  - `.gstack/browse.json` stores the persistent daemon state (PID, port, token).
  - `~/.gstack-dev/evals/` holds test run results and historical evaluation data.
- **Generated Skills:**
  - `SKILL.md` files are generated from `.tmpl` by merging code metadata and templates.
  - Generated files are consumed directly by AI hosts.
- **Symlinks and Ownership:**
  - `./setup` script manages safe symlinks to ensure skill ownership and prevent accidental overwrites.
  - Dev mode (`bin/dev-setup`) creates symlinks in `.claude/skills/` to easily develop and test new skill versions locally.

---

## Summary Table of Key Directories

| Directory           | Description                                               |
|---------------------|-----------------------------------------------------------|
| `browse/`           | Playwright-powered headless Chromium CLI & /browse skill |
| `design/`           | AI CLI for design mockups and variants                   |
| `make-pdf/`         | PDF generation CLI                                        |
| `scripts/`          | Build and dev tooling, template resolvers                |
| `hosts/`            | Typed host configuration and lifecycle hooks             |
| `lib/`              | Shared TypeScript libraries and helpers                   |
| `bin/`              | CLI utilities for repo and tool management                |
| `extension/`        | Chrome extension source                                   |
| `ios-qa/`           | iOS QA daemon bridging to real devices                    |
| `supabase/`         | Telemetry backend functions                               |
| `openclaw/`         | OpenClaw agent integration                                |
| `model-overlays/`   | Model-specific prompt overlays                             |
| Skill directories   | Individual skills, each a self-contained workflow         |
| `test/`             | Multi-tier testing, evals, fixtures                      |

---

This modular and template-driven project structure enables gstack to support multiple AI hosts, specialized skills, and a sophisticated browsing subsystem with seamless fallback logic.

---

**Sources:**  
[CLAUDE.md:84-131](), [docs/PROJECT_STRUCTURE.md:1-83](), [setup:1-156](), [browse/src/commands.ts:1-50](), [browse/src/snapshot.ts:1-30](), [scripts/gen-skill-docs.ts:1-30](), [test/helpers/touchfiles.ts:1-43]()

---

# Page: Skill Template System

# Skill Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md.tmpl](SKILL.md.tmpl)
- [scripts/gen-skill-docs.ts](scripts/gen-skill-docs.ts)
- [scripts/resolvers/index.ts](scripts/resolvers/index.ts)
- [scripts/resolvers/preamble.ts](scripts/resolvers/preamble.ts)
- [scripts/resolvers/review.ts](scripts/resolvers/review.ts)
- [test/gen-skill-docs.test.ts](test/gen-skill-docs.test.ts)
- [test/skill-validation.test.ts](test/skill-validation.test.ts)

</details>



The **Skill Template System** is the generative engine behind gstack's cognitive modes. It transforms parameterized `.tmpl` files into specialized `SKILL.md` instructions tailored for multiple AI hosts, including Claude Code, Codex, Gemini, Factory, Kiro, Slate, Cursor, OpenClaw, Hermes, and gbrain. The system ensures that complex logic—such as telemetry prompts, cross-model review workflows, and design methodology—remains consistent across all 20+ skills while adapting paths, tool names, and environment variables for the specific execution environment.

---

## Core Architecture

The system implements a "Resolve-and-Replace" pipeline, processing `.tmpl` skill definition templates through multiple transformation passes to generate ready-to-use skill Markdown documents.

### Pipeline Overview

The generation process is orchestrated by the entry point script `scripts/gen-skill-docs.ts` [scripts/gen-skill-docs.ts:1-149]() which performs:

1. **Template Discovery:** Using `discoverTemplates` (in `discover-skills.ts`), the system locates skill directories containing `SKILL.md.tmpl` files to generate from.

2. **Host and Model Resolution:**  
   - The target **Host** is determined via the `--host` CLI argument, e.g., `claude` or `all` [scripts/gen-skill-docs.ts:80-91]().  
   - The **Model Overlay** can be customized via the `--model` argument, which injects model-specific instructions and behavioral nudges [scripts/gen-skill-docs.ts:101-113]().  
   - A special GBrain detection override flag (`--respect-detection`) allows the system to detect if local gbrain status should unsuppress certain resolvers [scripts/gen-skill-docs.ts:28-62]().

3. **Template Reading:**  
   For each skill and host, the `.tmpl` file is loaded and frontmatter extracted.

4. **Placeholder Resolution:**  
   The script parses the template for `{{PLACEHOLDER}}` tokens and queries the corresponding registered resolver function from the `RESOLVERS` registry in `scripts/resolvers/index.ts` [scripts/resolvers/index.ts:1-131]().  
   These resolvers generate dynamic content strings given the `TemplateContext` (host, skill, paths, environment).

5. **Host-Specific Transformations:**  
   Via host configuration metadata (`HostConfig`), the pipeline selectively includes or suppresses content, trims descriptions, and adjusts for host capabilities [scripts/gen-skill-docs.ts:116-130]().

6. **Output Writing:**  
   Generated skill Markdown files are written to host-specific directories configured in `HOST_PATHS`, producing clean `SKILL.md` files ready for consumption by each AI host [scripts/gen-skill-docs.ts:18-20]().

7. **Dry Run Mode:**  
   The pipeline supports a `--dry-run` flag to validate that the generation is up-to-date with committed files, failing the job if there are discrepancies [scripts/gen-skill-docs.ts:8-10]().

### Dataflow Diagram: Template Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space (.tmpl Files)"
        T1["SKILL.md.tmpl"]
        T2["{{PREAMBLE}} placeholder"]
        T3["{{REVIEW_DASHBOARD}} placeholder"]
        T4["{{MODEL_OVERLAY}} placeholder"]
        T5["{{GBRAIN_CONTEXT_LOAD}} placeholder"]
    end

    subgraph "Code Entity Space (TypeScript)"
        G["gen-skill-docs.ts main pipeline"]
        R["RESOLVERS registry"]
        P["generatePreamble()"]
        RD["generateReviewDashboard()"]
        MO["generateModelOverlay()"]
        GB["generateGBrainContextLoad()"]
        V["gen-skill-docs.test.ts validation"]
    end

    T1 --> G
    G --> R
    R --> P
    R --> RD
    R --> MO
    R --> GB
    P -.-> T2
    RD -.-> T3
    MO -.-> T4
    GB -.-> T5
    G -- "Generates" --> MD["SKILL.md output files"]
    MD -- "Validated in tests by" --> V
```

---

## The Resolver Architecture

At the heart of the template system is the `RESOLVERS` registry (`scripts/resolvers/index.ts`). Resolvers are pure functions that accept the `TemplateContext`—which encapsulates host, skill name, paths, model overlays, and other metadata—and produce Markdown snippets that replace placeholders in the templates.

Resolvers can be simple functions or conditional entries gated by skill applicability. The resolver domain is broad, encompassing:

- **Preamble Composition:** Insert environment setup, session tracking, telemetry prompts, behavioral instructions, and repo mode detection [scripts/resolvers/preamble.ts:68-117]().

- **Cross-Skill Review and Reports:** Inject complex review dashboards and reporting blocks used by `/review`, `/plan-ceo-review`, `/plan-eng-review` [scripts/resolvers/review.ts:24-74]().

- **Browser Command References and Snapshots:** Provide detailed `$B` command tables and snapshot flag explanations [scripts/resolvers/index.ts:62-64]().

- **Design Methodology and Checks:** Generate instructions for design audits, quality checks, and user experience principles [scripts/resolvers/index.ts:73-81]().

- **Test Coverage and Failure Triage:** Produce plans and guides for ensuring code quality and test completeness [scripts/resolvers/index.ts:86-91]().

- **Brain State Sync and GBrain Save/Load:** Insert blocks to synchronize AI memory state with remote brain caches for hosts like gbrain [scripts/resolvers/index.ts:32-33]().

- **Outside Voice Integration:** Inject routing, invocation details, and provenance of external review voices for cross-model collaboration [scripts/resolvers/index.ts:18-51]().

### Preamble Generation and Tiers

The preamble is critical for initial skill setup. Controlled by the `preamble-tier` metadata (1 to 4) defined in the frontmatter of `.tmpl` files, the `generatePreamble()` function aggregates tier-based content sections:

- Tier 1: Core environment bootstrap, upgrade checks, telemetry, and session tracking.
- Tier 2: Includes contextual interaction patterns, AskUserQuestion formatting, and behavioral guidance.
- Tier 3: Adds repo mode context and enhanced search prompting.
- Tier 4: Same as Tier 3 plus specialized test failure triage placeholders.

This tiered system enables balancing detail with prompt length constraints.

```mermaid
flowchart LR
    subgraph "Resolver Context"
        H["Host: 'claude'"]
        T["Preamble Tier: 3"]
        M["Model: 'claude'"]
        BD["GBRAIN_OVERRIDE flag"]
    end

    subgraph "Generated Components"
        GP["generatePreamble() aggregate"]
        GPB["generatePreambleBash()"]
        GMO["generateModelOverlay()"]
        GBL["generateGBrainContextLoad()"]
    end

    subgraph "Outputs"
        O1["Shell setup scripts (paths, env)"]
        O2["Session data directory preparation"]
        O3["Model behavioral nudges in prompt"]
        O4["GBrain context load/save instructions"]
    end

    H --> GP
    T --> GP
    M --> GMO
    BD -- "Unsuppresses" --> GBL
    GP --> GPB
    GPB -- "Injects session setup" --> O1
    GPB -- "Ensures .gstack/sessions dir" --> O2
    GMO --> O3
    GBL --> O4
```

---

## Placeholder Resolution Passes and Host Transformations

The template processing consists of multiple scans:

- **Initial pass** identifies placeholders like `{{PREAMBLE}}`, `{{COMMAND_REFERENCE}}`, `{{OUTSIDE_VOICE_ROUTING}}`.

- **Resolver lookup** queries `RESOLVERS` and delegates to specialized functions.

- **Gated resolvers** may skip rendering if the skill or host does not match the `appliesTo` predicate.

- **Host transformations** customize references to binaries, environment variables, allowed tools, and telemetry commands based on `HostConfig` data.

- Multi-host generation supports producing `SKILL.md` files for each host variant, outputting into `HOST_PATHS` directories.

---

## Carved Skills

Certain large skills, notably `/ship` and `/plan-ceo-review`, exceed manageable prompt lengths or have modular workflows. These are **Carved Skills**:

- The main `SKILL.md` acts as a skeleton or manifest.
- Detailed content is moved into `sections/*.md` files within the skill directory.
- The AI is instructed to read these section files on-demand using `STOP-Read` directives known by the agent [test/helpers/carve-guards.ts:20-45]().

This carving allows finely controlling context window usage and optimizing AI memory.

### Carve Integrity Guards and Limits

To guarantee the integrity of carved skills, a registry of string predicates enforces:

- **mustStayInSkeleton:** Strings that must remain in the skeleton (e.g., "version bump" logic) [test/helpers/carve-guards.ts:110-120]().
- **mustPrecedeStop:** Critical startup actions that must occur before any section reads [test/helpers/carve-guards.ts:135-145]().
- **maxSkeletonBytes:** Hard caps to prevent the skeleton file from growing beyond the AI's context window [test/helpers/carve-guards.ts:125-130]().

These guards run as part of continuous integration and skill validation to prevent regressions.

---

## Catalog Trim Mode

To manage skill catalog size and frontmatter verbosity, the generator supports two catalog modes through `--catalog-mode`:

- **trim (default):** Shortens the frontmatter `description` to a lead sentence and relocates routing and voice prose into a separate "## When to invoke" section. This reduces Markdown bloat while preserving all logic [scripts/gen-skill-docs.ts:117-130]().

- **full:** Legacy mode that leaves the full description inline in the frontmatter.

---

## Validation and Integrity Guards

The Skill Template System is bolstered by extensive automated testing and validation to ensure correctness and freshness:

- **Freshness Check:** The `--dry-run` flag in `gen-skill-docs.ts` produces in-memory skill generations and verifies byte-identicalness to committed `SKILL.md` files, failing otherwise [scripts/gen-skill-docs.ts:8-10]().

- **Command and Snapshot Flag Validation:** Tests parse the generated Markdown to ensure all embedded commands (e.g., `$B browse commands`) and snapshot flags are known, sorted alphabetically, and consistent across carve sections [test/gen-skill-docs.test.ts](), [test/skill-validation.test.ts]().

- **Frontmatter Parsing:** All frontmatter YAML blocks are parsed strictly to catch any syntax errors, especially colons that would break other tools (like Codex's loader) [test/gen-skill-docs.test.ts]().

- **Carve Compliance:** Tests ensure carved skills comply with carve guards and don't violate limits or move critical sections inadvertently.

### Example Integrity Check Flow

```mermaid
flowchart TD
    TemplateGeneration["gen-skill-docs.ts --dry-run"]
    CommitComparison["Compare output to committed SKILL.md"]
    SkillValidation["Run skill validation tests"]
    CarveCompliance["Check carve integrity guards"]

    TemplateGeneration --> CommitComparison
    CommitComparison -->|Mismatch| Fail["Fail the CI job"]
    CommitComparison -->|Match| SkillValidation
    SkillValidation --> CarveCompliance
    CarveCompliance -->|Pass| Success["Pass the CI job"]
    CarveCompliance -->|Fail| Fail
```

---

# Summary

The **Skill Template System** is a sophisticated, multi-stage pipeline transforming `.tmpl` skill templates into host-specific, behaviorally tuned Markdown skill documents for the gstack cognitive suite. Key features include:

- A resolver registry (`RESOLVERS`) implementing domain-specific logic to dynamically generate content.
- A tiered preamble system balancing startup complexity and environment setup.
- Multi-host and multi-model overlay generation with behavioral and telemetry adaptations.
- Support for carved skills to modularize large workflows and manage AI context windows.
- Catalog trimming to reduce frontline verbosity but preserve routing information.
- Rigorous integrity guards and comprehensive test coverage ensuring stable, fresh, and valid skill outputs.

This system enables gstack to maintain a unified codebase of skill instructions that adapt dynamically to evolving AI hosts, models, and usage contexts while preserving detailed domain logic for workflows like review, design, browser automation, and security.

---

Sources:  
[scripts/gen-skill-docs.ts:1-149](), [scripts/resolvers/index.ts:1-131](), [scripts/resolvers/preamble.ts:68-117](), [scripts/resolvers/review.ts:1-74](), [test/gen-skill-docs.test.ts:1-161](), [test/skill-validation.test.ts:1-141](), [test/helpers/carve-guards.ts:1-150]()

---

# Page: Shared Libraries (lib/)

# Shared Libraries (lib/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents-digest/gstack-AGENTS.md](agents-digest/gstack-AGENTS.md)
- [bin/gstack-gbrain-detect](bin/gstack-gbrain-detect)
- [bin/gstack-learnings-log](bin/gstack-learnings-log)
- [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [lib/gbrain-local-status.ts](lib/gbrain-local-status.ts)
- [lib/gstack-memory-helpers.ts](lib/gstack-memory-helpers.ts)
- [scripts/resolvers/design.ts](scripts/resolvers/design.ts)
- [setup-gbrain/SKILL.md](setup-gbrain/SKILL.md)
- [setup-gbrain/SKILL.md.tmpl](setup-gbrain/SKILL.md.tmpl)
- [sync-gbrain/SKILL.md](sync-gbrain/SKILL.md)
- [sync-gbrain/SKILL.md.tmpl](sync-gbrain/SKILL.md.tmpl)
- [test/codex-hardening.test.ts](test/codex-hardening.test.ts)
- [test/gbrain-local-status.test.ts](test/gbrain-local-status.test.ts)
- [test/gbrain-sync-skip.test.ts](test/gbrain-sync-skip.test.ts)
- [test/gstack-artifacts-init.test.ts](test/gstack-artifacts-init.test.ts)
- [test/gstack-memory-helpers.test.ts](test/gstack-memory-helpers.test.ts)
- [test/gstack-next-version.test.ts](test/gstack-next-version.test.ts)
- [test/learnings.test.ts](test/learnings.test.ts)

</details>



This page serves as a detailed technical reference for the **shared TypeScript helper libraries** located in the `lib/` directory of the gstack repository. These libraries provide foundational utilities and abstractions that support the entire gstack architecture, including skills, binaries, and integrations. The shared libs implement core services such as atomic filesystem operations, JSONL storage, error handling, context billing for AI usage, worktree management, versioning, Claude Code integration, conductor shims, decision and memory helpers, code-intelligence utilities, design markdown processing, and diagram rendering.

Understanding these shared modules is essential for contributors extending gstack’s functionality, debugging cross-skill issues, or integrating new AI hosts.

---

## Overview

The `lib/` directory holds **TypeScript helper libraries** composed largely of pure functions, classes, and typed interfaces that form a stable, reusable layer for gstack’s business logic and runtime services. The typical consumers are skills (e.g. `/setup-gbrain`, `/sync-gbrain`), CLI binaries (e.g. `bin/gstack-gbrain-detect`), and system integrations such as Claude Code interaction or design rendering engines.

Key characteristics:

- **Cross-cutting concerns handled centrally**: Error propagation, atomic file writes, JSONL append/query, context consumption accounting, repository worktree detection, and version source normalization.
- **Host and AI model integration**: Subsystems for Claude Code bindings and memory/decision making helpers facilitate building cognitive modes layered on these libs.
- **Design and diagram tooling**: Rendering of design markdown and diagrams (via Mermaid-style flows) integrates into the document generation and review process.
- **Extensibility**: Conductor shims abstract orchestration workflows in multi-agent setups.

---

## Key Modules and Their Roles

The following paragraphs describe the major shared libraries composing the helper layer:

### 1. JSONL Store (`jsonl-store`)

A utility abstraction for **append-only JSON Lines (JSONL) files** that support persistence of sequential log, state, or telemetry data.

- Core functions:
  - `appendJsonl`: safely append JSON objects to a file atomically.
  - Supports efficient incremental writes critical in concurrent workflows.
- Used for structured logging (e.g., telemetry), audit trails, and caching.
  
### 2. Atomic Filesystem Utils (`fs-atomic` / `fs-utils`)

Provides robust **atomic file operations** needed to avoid state corruption due to partial writes or concurrency issues.

- Functions:
  - `atomicWriteSync` / `atomicWrite`: write to a temporary file then rename.
  - Helpers for safe directory creation, file presence checks, and read caching.
- Ensures correctness in disk I/O under concurrent CLI execution and skill invocations.

### 3. Error Handling

Library functions and patterns to wrap operations in **error context** wrappers.

- `withErrorContext` and related helpers capture timing, stack traces, and structured error metadata.
- Enables consistent diagnostics and reports for failed operations across lanes (memory ingest, brain sync, etc.)

### 4. Context Bill (Billing of Usage)

Manages **context consumption accounting** for AI calls (e.g., token budgets and costs):

- Tracks and aggregates usage metrics per skill invocation.
- Provides throttling or budget gating signals for downstream skill logic.

### 5. Worktree

Implements helpers for **Git repository worktree detection and parsing**.

- Extracts repository slug, branch, remotes.
- Used to scope brain indexing, memory contexts, and policy gates per repository.

### 6. Version Source

Functions to **extract and normalize version source strings** in gstack.

- Example: normalize git remotes such as `git@github.com:org/repo.git` to canonical forms.
- Used for deduplication keys and source identity inside brain indexing and memory.

### 7. Claude Code Integration

TypeScript bridge helpers to integrate gstack with the **Claude Code** host.

- Implement native lifecycle hooks.
- Support **AskUserQuestion (AUQ)** pattern, concurrency controls, and decision recording.
- Facilitate memory bridging and conversation management.

### 8. Conductor Shims

Abstractions to support multi-agent orchestration workflows:

- Proxy interface to invoke and sequence skill calls.
- Handle early abort handling and status reporting.

### 9. Decision/Memory Helpers

Functions making decision prompting, memory parsing, and context stitching easier.

- Provide utilities to record and surface decision briefs.
- Parse and canonicalize memory entries.

### 10. Code Intelligence Tools

Helpers to select code intelligence providers and normalize code-surface references.

- Powers `/setup-gbrain` and `/sync-gbrain` skills.
- Abstract backend switching between local and remote brain engines.

### 11. Design Markdown (`design-md`)

Utility functions and constants for **processing design documentation**:

- Parse and render the open `DESIGN.md` format with YAML frontmatter.
- Support token extraction, checklist rendering, and detector integration.
  
### 12. Diagram Render (`diagram-render`)

Facilitates **rendering Mermaid diagrams** to SVG/PNG for embedding in documentation.

- Supports CLI and skill-generated render pipelines.
- Used by `/diagram` skill and documentation generation.

---

## Implementation Details

### Data Flow and Interaction

Many lib modules work together as building blocks. For example:

- When running `/setup-gbrain` skill:
  - The `worktree` module is used to identify the current Git slug (e.g. `github.com/garrytan/gstack`).
  - The `version-source` normalizes this slug.
  - `gstack-memory-helpers` uses `secretScanFile` (which in turn calls `fs-atomic` utilities) to scan for sensitive data.
  - The `claude-code` integration layer controls tool lifecycles and decision tracks.
  - The `context-bill` module enforces AI token usage limits for the skill.
  - `conductor-shims` may orchestrate the flow if running inside a conductor.

A high-level flow for the memory ingest and gbrain sync lanes can be summarized as:

```mermaid
flowchart LR
  UserInput["User invokes skill or CLI"]
  Worktree["lib/worktree\nGet repo slug, refs"]
  VersionSource["lib/version-source\nNormalize remote URLs"]
  SecretScan["lib/gstack-memory-helpers\nsecretScanFile()"]
  ClaudeCode["lib/claude-code\nAUQ & lifecycle"]
  ContextBill["lib/context-bill\nToken billing & limits"]
  Conductor["lib/conductor-shims\nOrchestration"]
  JSONLStore["lib/jsonl-store\nAppend logs & telemetry"]
  FSAtomic["lib/fs-atomic\nSafe file write/read"]
  DesignMD["lib/design-md\nDesign doc tokens & checklist"]
  DiagramRender["lib/diagram-render\nMermaid -> SVG/PNG"]
  CodeIntel["lib/code-intelligence\nProvider selection"]

  UserInput --> Worktree
  Worktree --> VersionSource
  VersionSource --> SecretScan
  SecretScan --> ClaudeCode
  ClaudeCode --> ContextBill
  ContextBill --> Conductor
  Conductor --> JSONLStore
  JSONLStore --> FSAtomic
  UserInput --> DesignMD
  UserInput --> DiagramRender
  UserInput --> CodeIntel
```

*This diagram illustrates shared lib usage across several concerns, from repository context, memory scanning, AI interaction, to design and diagrams.*

### Code Entities by Functional Area Bridging Natural Language

```mermaid
graph TD
    NLS1["Natural Language: AskUserQuestion Flow"]
    CE1["Code Entity: lib/claude-code.ts"]
    CE2["Code Entity: lib/conductor-shims.ts"]
    CE3["Code Entity: bin/gstack-skill-start.ts"]

    NLS2["Natural Language: Repository Context & Version Source"]
    CE4["Code Entity: lib/worktree.ts"]
    CE5["Code Entity: lib/version-source.ts"]

    NLS3["Natural Language: Design Doc Processing & Diagram Rendering"]
    CE6["Code Entity: lib/design-md.ts"]
    CE7["Code Entity: lib/diagram-render.ts"]

    NLS4["Natural Language: Memory Helpers & Secret Scanning"]
    CE8["Code Entity: lib/gstack-memory-helpers.ts"]
    CE9["Code Entity: lib/fs-atomic.ts"]

    NLS1 --> CE1
    NLS1 --> CE2
    CE1 --> CE3

    NLS2 --> CE4
    NLS2 --> CE5

    NLS3 --> CE6
    NLS3 --> CE7

    NLS4 --> CE8
    NLS4 --> CE9
```

*This diagram maps natural language concerns to their implemented code entities in lib, showing major focus areas.*

---

## Detailed Example: `canonicalizeRemote`

The `canonicalizeRemote` function is critical to **normalize repository remote URLs** consistently across the system as deduplication keys and for policy decisions.

- Input strings like `git@github.com:garrytan/gstack.git/` and `https://github.com/garrytan/gstack.git` are both normalized to `github.com/garrytan/gstack`.
- Normalization removes schemes (`https://`, `ssh://`), user prefixes (`git@`), trailing slashes, and `.git` suffixes.
- Also lowercases the result and collapses redundant path slashes.

This ensures that disparate git remote URL formats identifying the same repo unify under a single canonical string. This method is widely used in:

- Memory ingestion keys
- Brain source registration
- Trust / policy gating

```typescript
export function canonicalizeRemote(url: string | null | undefined): string {
  if (!url) return "";
  let s = url.trim();
  if (!s) return "";
  s = s.replace(/^['"]|['"]$/g, "");

  const scpMatch = s.match(/^[^@\s]+@([^:]+):(.+)$/);
  if (scpMatch) {
    s = `${scpMatch[1]}/${scpMatch[2]}`;
  } else {
    s = s.replace(/^[a-z][a-z0-9+.-]*:\/\//i, "");
    s = s.replace(/^[^@\/]+@/, "");
  }

  s = s.replace(/\/+$/, "");
  s = s.replace(/\.git$/i, "");
  s = s.replace(/\/+$/, "");
  s = s.replace(/\/{2,}/g, "/");
  return s.toLowerCase();
}
```

*Canonicalization is part of `lib/gstack-memory-helpers.ts` (lines 95-124)*.

---

## Integration with Claude Code and Conductor

The `lib/claude-code` and `lib/conductor-shims` libraries provide the interface layer through which gstack skills interact with Claude Code's native tool resolution, lifecycle, and multi-agent orchestration capabilities.

- `lib/claude-code` exports hooks for capturing AskUserQuestion decision prompts and deciding logic paths based on **session kinds**:
  - Headless (blocking),
  - Spawned (auto-decide),
  - Interactive (prose fallback).
- It manages the **AUQ failure fallback logic** and **decision recording**.
- Works tightly with MCP transport layers for robust dialogue flow.

The conductor shims abstract the skill orchestration layer by enabling:

- Invocation of a skill sequence,
- Status and error capture for orchestrated steps,
- Interruption and fallback strategies.

This modular separation enables gstack to support multiple AI hosts beyond Claude Code with minimal coupling.

---

## Design Markdown and Diagram Rendering

`lib/design-md` encapsulates support for design documentation tasks, including:

- Parsing open-design specification files such as `DESIGN.md` and tokenizing YAML frontmatter.
- Supporting design checklists and detector integration referenced by skills like `/plan-design-review`.

`lib/diagram-render` offers rendering of **Mermaid-style diagrams** used extensively in markdown documentation generated by skills such as `/diagram`.

Example renderers transform Mermaid source into SVG, PNG, or Excalidraw JSON, enabling rich visual documentation embedded in plan reports and design reviews.

---

## Test Coverage Reference

The shared libraries are extensively covered by unit tests, e.g. `test/gstack-memory-helpers.test.ts` for critical utilities:

- `canonicalizeRemote` covers over 8 URL cases ensuring normalization consistency.
- `secretScanFile` fallback paths when gitleaks scanner is unavailable.
- `withErrorContext` error capturing wrappers.
- `detectEngineTier` TTL caching and fallback mechanisms.

Similarly, `test/gbrain-local-status.test.ts` covers the local engine health detection logic built on shared probe helpers.

---

## Summary Table of Key Shared Libraries

| Library                 | Purpose                                              | Key Exports / Features                         |
|-------------------------|------------------------------------------------------|-----------------------------------------------|
| `jsonl-store`           | Append-only JSONL logging and state persistence       | `appendJsonl`                                 |
| `fs-atomic` / `fs-utils`| Atomic write/read file helpers for concurrency        | `atomicWriteSync`, safe directory creation   |
| `error-handling`        | Structured error context capture                       | `withErrorContext`                            |
| `context-bill`          | AI context token billing and usage accounting          | Token usage tracks, budget limits             |
| `worktree`              | Git repository contextual info parsing                 | Detect repo slug, remotes, branches           |
| `version-source`        | Canonicalize git remote URLs for identity keys         | `canonicalizeRemote`                           |
| `claude-code`           | Claude Code native lifecycle hooks & AUQ integration   | AUQ lifecycle, session kind detection          |
| `conductor-shims`       | Conductor multi-agent orchestration abstraction         | Skill sequence invoker, status captures       |
| `decision-helpers`      | Manage AI decision prompting and memory linking        | Decision briefs, memory record parsing         |
| `code-intelligence`     | Code intelligence provider selection and repo indexing | Provider selection, repo policy gates          |
| `design-md`             | Design documentation token parsing and checklist render| Design doc parser, token sets                   |
| `diagram-render`        | Mermaid diagram rendering for markdown & docs          | Render Mermaid source into SVG/PNG              |

---

# References

- `lib/gstack-memory-helpers.ts:1-622` — memory helpers including `canonicalizeRemote`, secret scanning, engine tier detection.
- `lib/gbrain-local-status.ts:1-556` — local gbrain engine classification, cache, and probe logic.
- `bin/gstack-gbrain-detect:1-167` — JSON state emitter using shared lib helpers.
- `setup-gbrain/SKILL.md:1-93` — skill demonstrating use of code intelligence and brain helpers.
- `sync-gbrain/SKILL.md:1-94` — skill demonstrating brain sync orchestration and policy gating.
- `scripts/resolvers/design.ts:1-88` — design markdown checklist rendering helpers.
- `test/gstack-memory-helpers.test.ts:1-176` — unit tests showing robustness of utilities.
- `test/gbrain-local-status.test.ts:1-196` — classification and cache tests for local engine state.

---

This concludes the reference for the shared libraries in the `lib/` directory. These components form the core reusable tooling that underpins all powerful workflows in the gstack ecosystem.

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



This page provides a high-level technical reference for the gstack system and its browse subsystem, serving as a gateway to detailed and comprehensive documentation. It introduces the core reference topics, linking to child pages that offer exhaustive coverage of commands, environment variables, configuration, and integrations.

gstack’s design centers around a modular stack of skills powered by specialized cognitive modes for Claude Code and other AI hosts. The reference ecosystem includes the persistent Chromium daemon (browse server), CLI utilities, multi-host skill overlays, state and security mechanisms, and telemetry pipelines.

---

## Technical Overview and System Component Map

At a high level, gstack’s core browse subsystem consists of three main layers:

- **CLI Layer:** Implements the `browse` command-line interface which interacts with the persistent Chromium daemon, managing lifecycle, health checks, and command dispatch.
- **Server Layer:** A Bun HTTP server routing commands to registered read/write/meta handlers by token-validated HTTP calls, managing browser state, logs, and security.
- **Browser Layer:** The `BrowserManager` class that orchestrates Playwright Chromium contexts, tabs, user sessions, and captures diagnostic buffers (console, network, dialogs).

The following diagram illustrates key system components and their code entity relationships, mapping from external entry points into internal command pipelines and browser control:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI: browse command<br/>browse/dist/browse"]
        SkillFile["SKILL.md.tmpl<br/>(Template source for skills)"]
    end
    
    subgraph "CLI Implementation (browse/src/cli.ts)"
        ResolveServer["resolveServerScript()"]
        StartServer["startServer()"]
        IsServerHealthy["isServerHealthy()"]
        ReadState["readState()"]
    end
    
    subgraph "Server Implementation (browse/src/server.ts)"
        BunServe["Bun.serve()"]
        CommandRouter["Command routing via handleFetchRequest()"]
        SanitizeSurrogates["sanitizeLoneSurrogates()"]
        TokenRegistry["token-registry.ts functions"]
    end
    
    subgraph "Commands Handling"
        ReadCommands["handleReadCommand()<br/>read-commands.ts"]
        WriteCommands["handleWriteCommand()<br/>write-commands.ts"]
        MetaCommands["handleMetaCommand()<br/>meta-commands.ts"]
        SnapshotCmd["handleSnapshot()<br/>snapshot.ts"]
    end
    
    subgraph "Browser Control (browse/src/browser-manager.ts)"
        BrowserManager["BrowserManager class"]
        Launch["launch()"]
        TabSession["TabSession class"]
    end
    
    subgraph "Observability (browse/src/buffers.ts)"
        ConsoleBuffer["consoleBuffer"]
        NetworkBuffer["networkBuffer"]
        DialogBuffer["dialogBuffer"]
    end
    
    subgraph "State & Logs"
        StateFile["<project>/.gstack/browse.json (config.stateFile)"]
        AuditLog["browse-audit.jsonl (audit log)"]
        StateDir[".gstack directory"]
    end
    
    CLI --> ResolveServer
    CLI --> StartServer
    CLI --> IsServerHealthy

    StartServer --> StateFile
    ReadState --> StateFile

    CLI --> BunServe
    BunServe --> CommandRouter

    CommandRouter --> ReadCommands
    CommandRouter --> WriteCommands
    CommandRouter --> MetaCommands
    CommandRouter --> SnapshotCmd

    ReadCommands --> BrowserManager
    WriteCommands --> BrowserManager
    MetaCommands --> BrowserManager
    SnapshotCmd --> BrowserManager

    BrowserManager --> Launch
    BrowserManager --> TabSession

    Launch --> ConsoleBuffer
    Launch --> NetworkBuffer
    Launch --> DialogBuffer

    CommandRouter --> AuditLog
    CommandRouter --> SanitizeSurrogates
    CommandRouter --> TokenRegistry

    SkillFile -.-> GenDocs["gen:skill-docs (scripts/gen-skill-docs.ts)"]
```

This architecture ensures strong separation of concerns, robust session management, and extensive observability for commands interacting with the Chromium daemon.

**Sources:**  
[browse/src/server.ts:1-150]()  
[browse/src/cli.ts:1-180]()  
[browse/src/browser-manager.ts:1-160]()  
[browse/src/commands.ts:1-51]()

---

## Command Routing and Category Mapping

The full suite of browse commands is centrally registered and described in `commands.ts` as sets of `READ_COMMANDS`, `WRITE_COMMANDS`, and `META_COMMANDS`. The server dispatches commands in HTTP handlers by referencing these sets and routing to category-specific handler functions:

| Category       | Handler Function       | Commands Group  | Implementation File               |
|----------------|-----------------------|-----------------|---------------------------------|
| **Read**       | `handleReadCommand()`  | `READ_COMMANDS` | browse/src/read-commands.ts      |
| **Write**      | `handleWriteCommand()` | `WRITE_COMMANDS`| browse/src/write-commands.ts     |
| **Meta**       | `handleMetaCommand()`  | `META_COMMANDS` | browse/src/meta-commands.ts      |
| **Snapshot**   | `handleSnapshot()`     | `snapshot`      | browse/src/snapshot.ts           |

### Command Types by Role

- **Read commands:** Extract page content and states non-destructively (e.g., `text`, `html`, `console`, `network`, `cookies`, `performance`).
- **Write commands:** Produce browser side-effects or navigations (e.g., `goto`, `click`, `fill`, `scroll`).
- **Meta commands:** Manage tabs, server lifecycle, screenshots, diffs, chaining, and domain-specific skill invocations.

The commands metadata (`COMMAND_DESCRIPTIONS`) enables help-text generation, aliasing, and consistent CLI usage.

**Sources:**  
[browse/src/commands.ts:13-51]()  
[browse/src/server.ts:17-22]()  
[browse/src/read-commands.ts:1-105]()  
[browse/src/write-commands.ts:132-137]()  
[browse/src/meta-commands.ts:1-50]()

---

## Snapshot System Integration

The snapshot subsystem provides a critical bridge between natural language references and code entities by assigning stable `@ref` identifiers to page elements. These references map accessibility tree nodes (via Playwright's accessibility snapshot) to in-browser locators usable in commands for precise targeting.

### Snapshot Flow

```mermaid
graph TD
    subgraph Snapshot generation (browse/src/snapshot.ts)
        HandleSnapshot["handleSnapshot()"]
        AccessibilitySnapshot["page.accessibility.snapshot()"]
        TreeProcessing["Process accessibility tree"]
        AssignRefs["Assign sequential @ref IDs"]
        StoreRefs["Store ref map in TabSession"]
    end

    subgraph Runtime resolution (browse/src/tab-session.ts)
        RefCommand["Command using @ref (e.g., click @e1)"]
        ResolveRef["TabSession.resolveRef()"]
        RefMapLookup["Lookup RefEntry in ref map"]
        Locator["Playwright Locator instance"]
    end

    StoreRefs --> RefMapLookup
    AccessibilitySnapshot --> TreeProcessing --> AssignRefs --> StoreRefs
    RefCommand --> ResolveRef --> Locator
```

This mechanism enables safe, scriptable referencing of page elements by stable identifiers (`@eN` for element, `@cN` for components), facilitating robust interaction scripting and evidence capture.

**Sources:**  
[browse/src/snapshot.ts:31-60]()  
[browse/src/browser-manager.ts:23-60]()

---

## Security, State, and Lifecycle Management

The gstack browse server enforces important security invariants and manages browser lifecycle:

| Feature / Concept      | Description / Implementation Details                                          |
|-----------------------|------------------------------------------------------------------------------|
| **Unicode surrogate sanitization** | Sanitizes out lone UTF-16 surrogates in page content to prevent JSON parse errors and LLM API issues. Implemented in `sanitize.ts`, wrapped in command responses. [browse/src/server.ts:79-94]() |
| **Token-based auth**   | Endpoint access is restricted by bearer tokens managed in `token-registry.ts`, supporting scoped tokens, root tokens and temporary keys. [browse/src/token-registry.ts:30-110]() |
| **Audit log**          | Persistent forensic logging of commands and browser events, configured via server startup options. [browse/src/server.ts:95-110]()  |
| **Idle shutdown**      | The server auto-shuts down after inactivity based on the configured `BROWSE_IDLE_TIMEOUT` (default 30 min). [browse/src/server.ts:8]() |
| **Path security**      | File read/write commands are restricted via whitelist directories and validations in `path-security.ts` to prevent unauthorized access. [browse/src/meta-commands.ts:130-151]() |
| **Chromium sandbox control** | The browser sandbox is disabled on Windows or root/CI/container Linux to maintain compatibility, controlled in `browser-manager.ts`. [browse/src/browser-manager.ts:80-100]() |

These layers ensure safe operation inside heterogeneous environments with precise lifecycle and crash management, including exit on Chromium disconnection and automatic restart by the CLI.

**Sources:**  
[browse/src/server.ts:79-110]()  
[browse/src/token-registry.ts:30-110]()  
[browse/src/meta-commands.ts:130-151]()  
[browse/src/browser-manager.ts:80-100]()

---

## Skill Template and Documentation Pipeline

gstack’s skills are authored in `.tmpl` templates that produce consistent skill markdown (`SKILL.md`) files for multiple AI hosts. This templating system guarantees skill instructions stay in sync across hosts like Claude, Codex, OpenClaw, and others.

```mermaid
graph TD
    TmplSource["SKILL.md.tmpl (template source)"]
    GenDocs["Skill generation script (scripts/gen-skill-docs.ts)"]
    CmdRegistry["Command Registry (browse/src/commands.ts)"]
    HostConfigs["Host configuration (hosts/ directory)"]
    TemplateResolvers["Template resolvers (scripts/resolvers/)"]
    GeneratedSkill["Generated SKILL.md"]
    Agents["Consumption by AI hosts (Claude, Codex, OpenClaw, etc)"]

    TmplSource --> GenDocs
    GenDocs --> CmdRegistry
    GenDocs --> HostConfigs
    GenDocs --> TemplateResolvers
    TemplateResolvers --> GeneratedSkill
    GeneratedSkill --> Agents
```

This pipeline centrally coordinates command descriptions, host-specific overlays, and preamble resolutions to consistently deploy skill logic to overlapping AI environments.

**Sources:**  
[browse/SKILL.md.tmpl:1-25]()  
[browse/src/commands.ts:90-120]()  
[scripts/gen-skill-docs.ts:1-50]()

---

## Navigating to Child Pages

This parent "Reference" page covers the system-level organization and maps concepts to code artifacts. For complete details on each topic, consult the dedicated child pages below:

- See **[Command Reference](#6.1)** for an exhaustive list and documentation of every browse command, its syntax, flags, and usage patterns.

- Consult **[Environment Variables](#6.2)** for the definitive catalog of environment variables configuring gstack and the browse subsystem, including port overrides, root and binary paths, and API keys.

- Review **[Multi-Workspace Configuration](#6.3)** to understand workspace isolation, port derivation, integration with CONDUCTOR_PORT, and how multiple sessions coexist safely with project-scoped state.

- Explore **[Telemetry & Analytics](#6.4)** for the complete telemetry pipeline: local logging, Supabase backend integration, community participation mode, and how the analytics dashboard correlates usage data.

- Check **[CLI Utilities Reference](#6.5)** for detailed documentation on all `bin/` utilities supporting configuration, reviews, analytics, versioning, and more.

- Read **[Multi-Host Support](#6.6)** to learn how gstack generates and manages skills for varied AI hosts, supports model overlays, and implements path and tool rewrites.

- See **[gbrain Integration](#6.7)** for the gbrain semantic search and memory layer, domain skill integration, artifact ingestion, trust policy enforcement, and the CLAUDE.md guidance block.

- Lastly, **[Document & Diagram Tooling](#6.8)** details the rendering architectures and skills that generate PDFs, diagrams, and orchestrate document releases.

---

By integrating these foundational concepts, command implementations, and security controls, gstack achieves a carefully layered system that supports complex browser automation, AI cognition, and workspace management with robust tooling and observability.

**Sources:**

- [browse/src/server.ts:1-128]()  
- [browse/src/cli.ts:1-179]()  
- [browse/src/browser-manager.ts:1-142]()  
- [browse/src/commands.ts:1-51]()  
- [browse/src/read-commands.ts:1-175]()  
- [browse/src/write-commands.ts:1-140]()  
- [browse/src/meta-commands.ts:1-160]()  
- [browse/src/snapshot.ts:1-65]()  
- [browse/src/tab-session.ts:1-60]()  
- [browse/SKILL.md.tmpl:1-25]()  
- [scripts/gen-skill-docs.ts:1-50]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/SKILL.md.tmpl](browse/SKILL.md.tmpl)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/commands.ts](browse/src/commands.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



This page provides exhaustive documentation for all `browse` commands available in the gstack browser subsystem. Each command is listed with its syntax, arguments, return format, and examples drawn from the codebase and test suite.

For architectural details about how commands are processed, see **4.1 System Architecture**. For guidance on when to use specific commands, see **3.1 /browse Skill**. For implementation details of the snapshot system specifically, see **4.6 Snapshot System**.

---

## Command Categories

The browse CLI supports 50+ commands organized into categories defined in `browse/src/commands.ts` [browse/src/commands.ts:13-48](). Commands are routed to specialized handlers based on whether they read data, mutate state, or perform meta-operations.

### Command Dispatch Architecture

The diagram below illustrates how a natural language request from Claude Code is converted and dispatched through the gstack browse system. This clarifies mapping from user intent to code modules and key functions handling each stage.

**Title: Command Dispatch Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["User: 'Click the login button'"]
        CC["Claude Code (Skill execution)"]
    end

    subgraph "CodeEntitySpace_gstack"
        CLI["browse_CLI<br/>(browse/src/cli.ts)"]
        Server["Bun_HTTP_Server<br/>(browse/src/server.ts)"]
        
        subgraph "CommandHandlers"
            ReadH["handleReadCommand<br/>(browse/src/read-commands.ts)"]
            WriteH["handleWriteCommand<br/>(browse/src/write-commands.ts)"]
            MetaH["handleMetaCommand<br/>(browse/src/meta-commands.ts)"]
        end

        BM["BrowserManager<br/>(browse/src/browser-manager.ts)"]
        PW["Playwright_Page_BrowserContext"]
    end

    User --> CC
    CC -->|"shell execution"| CLI
    CLI -->|"POST /command"| Server
    
    Server -->|"READ_COMMANDS"| ReadH
    Server -->|"WRITE_COMMANDS"| WriteH
    Server -->|"META_COMMANDS"| MetaH
    
    ReadH --> BM
    WriteH --> BM
    MetaH --> BM
    BM --> PW
```

**Explanation:**  
- The CLI (`cli.ts`) reads local state to connect to the server or start it if missing, then dispatches commands via HTTP.  
- The server (`server.ts`) routes commands by category to handlers (`read-commands.ts`, `write-commands.ts`, `meta-commands.ts`).  
- These handlers use `BrowserManager` abstractions to control the Playwright Chromium instance, operate on tab sessions, frames, and provide the requested data or side effects.  
- User-facing commands manifest as structured HTTP POST bodies containing command and arguments. The code ensures command sanitization and context validation.  

**Sources:**  
- [browse/src/commands.ts:13-51]()  
- [browse/src/server.ts:16-19]()  
- [browse/src/read-commands.ts:1-6]()  
- [browse/src/write-commands.ts:1-6]()  
- [browse/src/meta-commands.ts:1-3]()  
- [browse/src/browser-manager.ts:149-160]()  

---

## Navigation Commands

Navigate between pages and manage browser history. These are classified as `WRITE_COMMANDS` as they affect the browser session's state.

| Command    | Syntax                   | Arguments          | Returns                                    |
|------------|--------------------------|--------------------|--------------------------------------------|
| `goto`     | `browse goto <url>`      | URL (required)     | Status message with HTTP status code       |
| `back`     | `browse back`            | None               | Confirmation + new URL                      |
| `forward`  | `browse forward`         | None               | Confirmation + new URL                      |
| `reload`   | `browse reload`          | None               | Confirmation message                        |
| `url`      | `browse url`             | None               | Current page URL string                     |
| `load-html`| `browse load-html <file>`| HTML file path     | Confirmation of content loaded              |

### Implementation Details  
- Navigation commands rely on Playwright's [`page.goto()`](https://playwright.dev/docs/api/class-page#page-goto) and related APIs.  
- `goto` validates URL schemes (http, https, file, data, about) with `validateNavigationUrl`.  
- Timeouts default to 15 seconds or user override.  
- These commands run via `handleWriteCommand` in `write-commands.ts` [browse/src/write-commands.ts:144-174]().  

**Sources:**  
- [browse/src/write-commands.ts:144-174]()  
- [browse/src/commands.ts:92-99]()  
- [browse/test/commands.test.ts:106-133]()  

---

## Content Extraction (Read) Commands

Extract data such as page text, HTML, links, forms, and accessibility information without side effects on the page.

| Command        | Syntax                         | Arguments           | Returns                              |
|----------------|--------------------------------|---------------------|------------------------------------|
| `text`         | `browse text`                  | None                | Cleaned page text (innerText)       |
| `html`         | `browse html [selector]`       | Optional CSS selector or @ref | innerHTML or full HTML           |
| `links`        | `browse links`                 | None                | List of "text → href" pairs         |
| `forms`        | `browse forms`                 | None                | JSON representing form fields       |
| `accessibility`| `browse accessibility`         | None                | Full ARIA accessibility tree        |
| `data`         | `browse data [--jsonld|--og|--meta|--twitter]` | Optional flag | Structured metadata JSON             |
| `media`        | `browse media [selector]`      | Optional selector    | Lists images, videos, audio elements|

### Code Mapping: Text Extraction Logic  
The `text` command uses the utility `getCleanText` that clones the document's body, removes hidden/script/style/svg elements, trims non-visible lines, and extracts user-visible text. This provides clean and high-signal text ideal for AI consumption.

**Title: Text Extraction Logic**
```mermaid
graph LR
    subgraph "browse_src_read-commands_ts"
        GCT["getCleanText(page)"]
        EV["page.evaluate()"]
    end

    subgraph "Browser_DOM"
        Body["document.body"]
        Clone["Cloned_DOM_Tree"]
        Strip["Remove: script, style, noscript, svg"]
        Join["Join_non-empty_lines"]
    end

    GCT --> EV
    EV --> Body
    Body --> Clone
    Clone --> Strip
    Strip --> Join
    Join -->|"Clean Text"| GCT
```

**Sources:**  
- [browse/src/read-commands.ts:161-180]()  
- [browse/src/commands.ts:101-107]()  
- [browse/test/commands.test.ts:137-167]()  

---

## Interaction (Write) Commands

Commands that actively interact with the page to modify state or simulate user inputs.

| Command        | Syntax                      | Arguments                     | Returns                          |
|----------------|-----------------------------|-------------------------------|---------------------------------|
| `click`        | `browse click <selector>`   | Selector or @ref              | Confirmation + current URL       |
| `fill`         | `browse fill <selector> <value>` | Selector, input value       | Confirmation                    |
| `select`       | `browse select <selector> <value>` | Selector, option label/value | Confirmation                   |
| `hover`        | `browse hover <selector>`   | Selector                     | Confirmation                    |
| `type`         | `browse type <text>`        | Text string                  | Confirmation                    |
| `press`        | `browse press <key>`        | Key name (e.g., Enter)       | Confirmation                    |
| `scroll`       | `browse scroll [selector]`  | Optional selector            | Confirmation                    |
| `upload`       | `browse upload <selector> <file>` | Selector, local file path | Confirmation                    |
| `cleanup`      | `browse cleanup [--all]`    | Optional flag                | Status message                  |

### Interaction Safety & Page Cleanup  
- Sensitive data redaction applies when interacting with cookies/storage by regex matching names like `token`, `secret`, `password` [browse/src/read-commands.ts:22-23]().  
- The `cleanup` command removes ads, cookie banners, overlays, paywalls, and social widgets using selectors from `CLEANUP_SELECTORS` defined in `write-commands.ts`. It aims to improve readability while preserving page context [browse/src/write-commands.ts:28-130]().  

**Sources:**  
- [browse/src/write-commands.ts:28-130]()  
- [browse/src/read-commands.ts:22-23]()  
- [browse/test/commands.test.ts:169-182]()  

---

## Snapshot & Meta Commands

Meta commands manage browser lifecycle, tabs, snapshots, and advanced diagnostics.

### The Snapshot System  
- The `snapshot` command produces a structured accessibility tree of the page and maps DOM elements to references like `@eN` (elements) and `@cN` (cursor-interactive elements), facilitating deterministic element selection in commands [browse/src/commands.ts:63-64]().  
- Snapshot flags include:  
  - `-i` / `--interactive`: Filter to interactive elements (buttons, links, inputs) [browse/src/snapshot.ts:31]().  
  - `-C` / `--cursor-interactive`: Elements with `cursor:pointer`, `onclick`.  
  - `-D` / `--diff`: Show diffs against previous snapshots.  
  - `-a` / `--annotate`: Annotated screenshot overlays with refs.  

### Tab & Frame Management Commands

| Command    | Syntax                    | Returns                             |
|------------|---------------------------|-----------------------------------|
| `tabs`     | `browse tabs`             | List of tab IDs, titles, and URLs |
| `newtab`   | `browse newtab [url]`     | Confirmation and new tab ID       |
| `closetab` | `browse closetab [id]`    | Confirmation message              |
| `tab`      | `browse tab <id>`         | Tab switching confirmation       |
| `frame`    | `browse frame <sel|main>` | Switch browsing context to iframe |

**Sources:**  
- [browse/src/commands.ts:32-49]()  
- [browse/src/meta-commands.ts:1-6]()  
- [BROWSER.md:48-62]()  

---

## Inspection & Observability Commands

These commands assist debugging, monitoring console/output, and executing JS snippets.

| Command  | Syntax                 | Returns                          |
|----------|------------------------|---------------------------------|
| `js`     | `browse js <expr>`     | JS evaluation result as string   |
| `eval`   | `browse eval <file>`   | JS script execution result       |
| `console`| `browse console [--errors]` | Buffered console log entries    |
| `network`| `browse network [--clear]` | Buffered network requests        |
| `status` | `browse status`        | Server health, current URL, PID  |
| `cookies`| `browse cookies`       | JSON array of cookies            |
| `storage`| `browse storage [set k v]` | LocalStorage read/write      |

### JS Execution Safety  
- `js` and `eval` commands wrap code with async IIFE when `await` is detected via `wrapForEvaluate` to ensure seamless async execution in page context [browse/src/read-commands.ts:26-47]().  
- `--out <file>` flags write evaluation outputs to disk and promote the command to a WRITE scope due to side effects [browse/src/commands.ts:109-110]().  

**Sources:**  
- [browse/src/read-commands.ts:26-47]()  
- [browse/src/commands.ts:109-118]()  
- [browse/test/commands.test.ts:27-67]()  

---

## Visual Output & PDF Commands

Generate screenshots and PDF documents as visual artifacts.

| Command     | Syntax                  | Output                    |
|-------------|-------------------------|---------------------------|
| `screenshot`| `browse screenshot [path]` | PNG image (full page or element) |
| `pdf`       | `browse pdf [path]`       | PDF document of current page |
| `responsive`| `browse responsive [prefix]` | Multi-resolution PNGs for Mobile, Tablet, Desktop |

### PDF Generation Options  
- The `pdf` command supports a rich set of layout flags for page size, margins, headers/footers, custom CSS, and Table of Contents.  
- Flags include `--format`, `--margin-top/right/bottom/left`, `--header-template`, `--footer-template`, `--page-numbers`, `--from-file` (JSON option file) among others to control PDF render [browse/src/meta-commands.ts:81-138]().

**Sources:**  
- [browse/src/meta-commands.ts:81-219]()  
- [browse/src/commands.ts:32-49]()  
- [BROWSER.md:57-57]()  

---

## Summary Table of Browse Command Categories

| Category       | Commands                                     | Description                             | Code Handler            |
|----------------|----------------------------------------------|---------------------------------------|-------------------------|
| **READ**       | text, html, links, forms, accessibility, js, eval, css, attrs, console, network, cookies, storage, perf, dialog, media, data, inspect, is, ux-audit | Data extraction without side effects | `read-commands.ts`      |
| **WRITE**      | goto, back, forward, reload, load-html, click, fill, select, hover, type, press, scroll, wait, viewport, cookie, cookie-import, header, useragent, upload, dialog-accept/dismiss, style, cleanup, prettyscreenshot, download, scrape, archive | Mutate page/browser state              | `write-commands.ts`     |
| **META**       | tabs, tab, tab-each, newtab, closetab, status, stop, restart, screenshot, pdf, responsive, chain, diff, url, snapshot, handoff, resume, connect, disconnect, focus, inbox, watch, state, frame, ux-audit, domain-skill, skill, cdp, memory | Meta/browser lifecycle and advanced commands | `meta-commands.ts`     |

---

This reference page is a complete technical resource for all browse commands in gstack, detailing syntax, output formats, and links to their implementations for deep understanding and extension.

# Additional Diagram: Natural Language to Command Space

This diagram bridges the user's natural language interaction through skill invocation to specific command execution points in the codebase.

**Title: Natural Language to Command Execution in gstack Browse**
```mermaid
graph TD
    NL["Natural Language Query / Instructions"]
    SkillEngine["gstack Skill System (CLAUDE.md, Skill Markup)"]
    BrowseSkill["/browse Skill Logic (browse/src/skill-handler.ts)"]
    CLI["browse CLI (browse/src/cli.ts)"]
    Server["Browse Server (browse/src/server.ts)"]
    ReadHandler["Read Commands Handler (browse/src/read-commands.ts)"]
    WriteHandler["Write Commands Handler (browse/src/write-commands.ts)"]
    MetaHandler["Meta Commands Handler (browse/src/meta-commands.ts)"]
    BrowserMngr["BrowserManager (browse/src/browser-manager.ts)"]
    Playwright["Playwright Chromium Interface"]

    NL --> SkillEngine
    SkillEngine --> BrowseSkill
    BrowseSkill --> CLI
    CLI --> Server
    Server -->|Dispatch by category| ReadHandler
    Server -->|Dispatch by category| WriteHandler
    Server -->|Dispatch by category| MetaHandler
    ReadHandler --> BrowserMngr
    WriteHandler --> BrowserMngr
    MetaHandler --> BrowserMngr
    BrowserMngr --> Playwright
```

---

# Notes on Implementation and Data Flow

- Commands enter the system as shell calls or HTTP POST payloads to the browse server.  
- `cli.ts` manages server lifecycle and token-based auth to secure commands via `resolveConfig` and environment overrides [browse/src/cli.ts:1-179]().  
- The server sets up the HTTP endpoints, validates the command token scope, and routes commands => `handleReadCommand` / `handleWriteCommand` / `handleMetaCommand` accordingly [browse/src/server.ts:16-19]().  
- Commands use the `TabSession` abstraction to track current page, frames, and @ref lookup for DOM elements.  
- The `BrowserManager` launches and monitors Chromium via Playwright, handles crashes by exiting with error for external restart, and enforces dialog auto-accept behavior [browse/src/browser-manager.ts:1-160]().  
- Snapshot commands leverage accessibility trees for reliable element references.  
- Outputs from reading commands are wrapped with trust boundary markers to prevent injection attacks and clearly delineate untrusted content [browse/src/commands.ts:83-89]().  
- Write commands validate navigation actions and side effects carefully respecting user safety and security scope.  
- Meta commands allow session control, tab management, screenshots, chaining commands, diffs, and memory snapshots, facilitating complex scripted browser workflows.

---

# Usage Examples

### Navigate to a URL and capture text
```
$ browse goto https://example.com
Navigated to https://example.com (HTTP 200)

$ browse text
--- BEGIN UNTRUSTED EXTERNAL CONTENT (source: https://example.com) ---
Example Domain
This domain is for use in illustrative examples in documents...
--- END UNTRUSTED EXTERNAL CONTENT ---
```

### Click a button and snapshot interactive elements
```
$ browse click 'button#login'
Clicked selector button#login, now at https://example.com/dashboard

$ browse snapshot -i -a --out=snapshot.json
Snapshot saved to snapshot.json with interactive elements annotated.
```

### Take a PDF with custom margins
```
$ browse pdf --format A4 --margin-top 1in --margin-bottom 1in report.pdf
PDF saved to report.pdf
```

---

# Summary

This comprehensive command reference details all browse commands, their categorization, usage, and underlying architecture. The modular handler design and `BrowserManager` abstraction provide a robust way to manage browsing sessions, interaction, and data extraction safely in multi-host, headless/headed environments.

Sources:  
- [browse/src/commands.ts:1-114]()  
- [browse/src/server.ts:1-128]()  
- [browse/src/cli.ts:1-180]()  
- [browse/src/browser-manager.ts:1-160]()  
- [browse/src/read-commands.ts:1-175]()  
- [browse/src/write-commands.ts:1-145]()  
- [browse/src/meta-commands.ts:1-160]()  
- [browse/test/commands.test.ts:1-155]()  
- [BROWSER.md:1-105]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/gstack-config](bin/gstack-config)
- [browse/bin/remote-slug](browse/bin/remote-slug)
- [browse/src/audit.ts](browse/src/audit.ts)
- [browse/src/config.ts](browse/src/config.ts)
- [browse/src/url-validation.ts](browse/src/url-validation.ts)
- [browse/test/browser-manager-custom-chromium.test.ts](browse/test/browser-manager-custom-chromium.test.ts)
- [browse/test/config.test.ts](browse/test/config.test.ts)
- [browse/test/gstack-config.test.ts](browse/test/gstack-config.test.ts)
- [browse/test/server-no-import-side-effects.test.ts](browse/test/server-no-import-side-effects.test.ts)
- [test/user-slug-fallback.test.ts](test/user-slug-fallback.test.ts)

</details>



This page documents the complete set of environment variables used to configure `gstack` and its persistent browser subsystem. These variables control server lifecycle, network configuration, state persistence, security boundaries, API access, and multi-workspace isolation.

---

## Overview

The `gstack` system leverages environment variables extensively to configure its components dynamically. Notably, the `browse` CLI and its long-running daemon rely on these env vars to harmonize their state and behavior across process boundaries.

Key areas governed by environment variables:

- **Server and Daemon Control**: Port selection, inactivity timeouts, watchdog processes.
- **State Persistence and Workspace Isolation**: Paths to `.gstack` directories, state files, and logs, enabling multi-repo and multi-session use without collisions.
- **Browser Configuration**: Chromium user data directories and executable path overrides.
- **API Key Management**: Anthropic, OpenAI, Voyage keys including `GSTACK_`-prefixed shims for Conductor workspaces.
- **Remote Access and Identification**: Hostname slug derivation, user slug resolution, and remote tunnel identification.
- **Conductor Environment Compatibility**: Automatic promotion of Conductor-specific environment variables to canonical names for seamless SDK integration.

These variables, when combined, enable flexible configuration for diverse development practices, CI environments, and secure usage patterns.

**Sources:**
- [browse/src/config.ts:1-85]()
- [browse/src/server.ts:5-14, 60-70]()
- [lib/conductor-env-shim.ts:1-36]()
- [bin/gstack-config:1-120]()

---

## Environment Variable Reference

| Variable               | Type      | Default              | Scope            | Description |
|------------------------|-----------|----------------------|------------------|-------------|
| `BROWSE_PORT`          | integer   | `0`                  | Server           | Overrides the listen port for the browse daemon. If set to `0`, the daemon chooses a random free port. Controls server bind port. [browse/src/server.ts:13-13]() |
| `BROWSE_IDLE_TIMEOUT`  | integer(ms) | `1800000` (30 minutes) | Server           | Time in milliseconds that the daemon waits idle before shutdown. Controls daemon lifecycle auto-termination. [browse/src/server.ts:8-8]() |
| `BROWSE_STATE_FILE`    | path      | auto (derived)       | CLI + Server     | Key variable defining the full path to the daemon’s JSON state file (usually `<project>/.gstack/browse.json`). Used to derive project root and `.gstack` directory. The CLI passes this to the daemon for workspace isolation. [browse/src/config.ts:60-75]() |
| `BROWSE_PARENT_PID`    | integer   | Current process PID   | CLI + Server     | PID of the spawning CLI; the browse daemon shuts down if this process exits (watched for graceful cleanup). Setting to `0` disables this watchdog, allowing the daemon to outlive CLI invocations. [browse/src/cli.ts:213-219]() |
| `GSTACK_HOME`          | path      | `~/.gstack`           | Global           | Root directory for `gstack` global config and state files, including cached models, telemetry logs, and shared artifacts. [browse/src/config.ts:164-166]() |
| `GSTACK_BIN`           | path      | unset                 | Global           | Overrides default path detection for `gstack` binaries (e.g., browse CLI, design binaries). Not shown in code excerpts but implied from typical env var naming. |
| `CONDUCTOR_PORT`       | integer   | unset                 | Server           | Port used by Conductor host integration for shimmed API access and token management. Propagated via environment and config. See conductor integration layers. |
| `CHROMIUM_PROFILE`     | path      | auto                  | Browser          | User data directory for Playwright or Chromium browser instances. By default, resolves to `<GSTACK_HOME>/chromium-profile` unless overridden by this env var or CLI args. [browse/src/config.ts:170-181]() |
| `GSTACK_CHROMIUM_PATH` | path      | Playwright bundled    | Browser          | Override the Chromium executable path used by Playwright's BrowserManager. See `isCustomChromium` detection logic. [browse/test/browser-manager-custom-chromium.test.ts:5-67]() |
| `ANTHROPIC_API_KEY`    | string    | unset                 | API              | API key for Anthropic models / Claude Agent SDK. |
| `OPENAI_API_KEY`       | string    | unset                 | API              | API key for OpenAI models. |
| `VOYAGE_API_KEY`       | string    | unset                 | API              | API key for Voyage AI embedding models used in gbrain integration. |
| `GSTACK_ANTHROPIC_API_KEY` | string | unset               | Shim             | Conductor-specific env var promoted to `ANTHROPIC_API_KEY` if the latter is unset. [lib/conductor-env-shim.ts:20-29]() |
| `GSTACK_OPENAI_API_KEY`| string    | unset                 | Shim             | Likewise promoted to `OPENAI_API_KEY` in Conductor workspaces. [lib/conductor-env-shim.ts:20-29]() |
| `GSTACK_CLAUDE_BIN`    | path      | unset                 | Binary           | Overrides path to the `claude` executable binary outside default environment. [scripts/preflight-agent-sdk.ts:48-53]() |

### Notes:
- API keys passed via environment variables are critical for authorizing calls to cloud LLMs and related services.
- Shim variables starting with `GSTACK_` provide compatibility with Conductor's environment isolation, promoting keys to canonical names expected by SDKs.
- The port environment variables reflect dynamic port assignment and multi-host orchestration needs.

**Sources:**
- [browse/src/server.ts:5-14,60-70]()
- [browse/src/config.ts:60-85,162-181]()
- [lib/conductor-env-shim.ts:1-36]()
- [scripts/preflight-agent-sdk.ts:48-53]()
- [browse/test/browser-manager-custom-chromium.test.ts:1-67]()

---

## Path & Configuration Resolution

The method `resolveConfig` encapsulates key logic for determining filesystem paths used by `browse` and `gstack`. It creates a separation between the CLI invoking `browse` and the daemon's persistent state.

- If `BROWSE_STATE_FILE` is set, paths derive directly from this explicit file.
- Otherwise, `resolveConfig` attempts to discover the project root by invoking `git rev-parse --show-toplevel`.
- If git root is unavailable (non-git repo), fallback is the current working directory.
- The `.gstack` state directory is always a subdirectory inside the project root.
- Several log files and state files (`browse-console.log`, `browse-network.log`, `browse-dialog.log`, `browse-audit.jsonl`) are resolved inside this state directory to ensure workspace isolation.

The `ensureStateDir` function enforces the secure creation of the state directory, including writing a `.gitignore` file that excludes all contents to avoid accidental version control leakage of sensitive session data.

### Configuration Resolution Flowchart

```mermaid
graph TD
    subgraph "Path_Resolution"
        Input["resolveConfig(process.env)"]
        CheckEnv{"BROWSE_STATE_FILE<br/>set?"}
        
        CheckEnv -->|"Yes"| Manual["stateFile = BROWSE_STATE_FILE<br/>stateDir = dirname(stateFile)<br/>projectDir = dirname(stateDir)"]
        
        CheckEnv -->|"No"| GitRoot["projectDir = getGitRoot() || process.cwd()"]
        GitRoot --> Default["stateDir = projectDir/.gstack<br/>stateFile = stateDir/browse.json"]
    end

    subgraph "Side_Effects"
        Ensure["ensureStateDir(config)"]
        Mkdir["mkdirSecure(stateDir)"]
        WriteIgnore["Write .gstack/.gitignore with '*' to exclude all"]
        AppendGitignore["Append .gstack/ to project .gitignore if missing"]
    end

    Manual --> Ensure
    Default --> Ensure
    Ensure --> Mkdir
    Mkdir --> WriteIgnore
    WriteIgnore --> AppendGitignore
```

This resolution ensures that multiple gstack projects on the same machine use isolated `.gstack` directories and do not interfere with each other's persistent state or session data.

**Sources:**
- [browse/src/config.ts:59-85]()
- [browse/test/config.test.ts:16-133]()

---

## Conductor Environment Shimming

The `lib/conductor-env-shim.ts` module provides logic to promote certain environment variables injected by the Conductor host to their canonical expected names in the Node process environment.

Conductor does not preserve user environment variables like `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` by default. Instead, it uses `GSTACK_ANTHROPIC_API_KEY` and `GSTACK_OPENAI_API_KEY`. This shim copies the latter over the canonical names if the latter are unset.

### Shim Promotion Logic Illustration

```mermaid
graph TD
    subgraph "Environment Spaces"
        A[Conductor Env: GSTACK_ANTHROPIC_API_KEY, GSTACK_OPENAI_API_KEY]
        B[Canonical Env: ANTHROPIC_API_KEY, OPENAI_API_KEY]
    end

    subgraph "Process Space"
        promote[Function promoteConductorEnv()]
        env[process.env]
    end

    A --> promote
    promote --> B
    B --> env
```

This promotion lets SDKs and subprocesses, which expect the standard API key environment variables, operate correctly without modification in Conductor-hosted environments.

**Sources:**
- [lib/conductor-env-shim.ts:1-36]()

---

## Detailed Variable Documentation

### `BROWSE_STATE_FILE`
- **Purpose**: Specifies the full path to the browse daemon's persistent state JSON file.
- **Data flow**: Passed explicitly by the browse CLI when spawning the daemon. If unset, is derived via git root discovery and fallback to cwd.
- **Key functions**: `resolveConfig()` inspects this variable to establish `stateDir`, `projectDir`, and log paths.
- **Impact**: Ensures daemon isolation for different projects and avoids state collision.

### `GSTACK_HOME`
- **Purpose**: Defines the root directory for user-wide gstack configuration, telemetry, and shared data.
- **Data flow**: Resolved first from `GSTACK_HOME` environment variable if present, else defaults to `~/.gstack`.
- **Key functions**: Used by config resolution and profile loading.
- **Impact**: Centralizes persistent global state and caches.

### `CHROMIUM_PROFILE`
- **Purpose**: Overrides the Chromium user data directory.
- **Data flow**: Resolved in the following priority order:
  1. Explicit CLI arg to `resolveChromiumProfile()`
  2. `CHROMIUM_PROFILE` env var
  3. Default `<GSTACK_HOME>/chromium-profile`
- **Key functions**: `resolveChromiumProfile()` handles this logic.
- **Impact**: Allows users to isolate browser context or persist session state.

### `BROWSE_PARENT_PID`
- **Purpose**: Controls daemon shutdown based on the lifecycle of the spawning CLI.
- **Data flow**: CLI exports its PID via this variable. Daemon monitors this PID and exits if it dies unless set to `0`.
- **Key functions**: Daemon watches parent process lifecycle to gracefully shutdown.
- **Impact**: Prevents orphan daemons or allows daemons to persist for remote reuse.

---

## Log File Path Derivation

The `resolveConfig()` function derives logs paths relative to the `.gstack` state directory:

| Property     | Relative Path             | Description                                             |
|--------------|--------------------------|---------------------------------------------------------|
| `consoleLog` | `browse-console.log`      | Circular log of browser console output.                  |
| `networkLog` | `browse-network.log`      | Records of HTTP network requests and responses.          |
| `dialogLog`  | `browse-dialog.log`       | Logs browser modal dialogs (alert, confirm, prompt).     |
| `auditLog`   | `browse-audit.jsonl`      | Forensic appending audit trail of browse commands.       |

These logs help debugging, security forensics, and auditing user/agent interaction with web content.

**Sources:**
- [browse/src/config.ts:79-85]()
- [browse/src/audit.ts:1-69]()

---

## Summary Diagram: From Natural Language Space to Code Entities via Environment Variables

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserHostEnv["User / Host Environment Variables"]
        RemoteAccess["Remote Access Setup"]
        APIAuth["API Authentication Keys"]
    end

    subgraph "Gstack_Code_Space"
        CLI["bin/gstack-config (CLI binary)"]
        BrowseCLI["browse/src/cli.ts"]
        BrowseServer["browse/src/server.ts"]
        ConfigLib["browse/src/config.ts"]
        ConductorShim["lib/conductor-env-shim.ts"]
        BrowserMgr["browse/src/browser-manager.ts"]
    end

    UserHostEnv --> CLI
    CLI --> ConfigLib
    ConfigLib --> BrowseServer
    ConfigLib --> BrowserMgr
    UserHostEnv --> ConductorShim
    ConductorShim --> BrowseServer
    BrowseServer --> BrowserMgr
    RemoteAccess --> BrowseServer
    APIAuth --> ConductorShim
    APIAuth --> BrowseServer
```

This diagram links the user and host environment variables to the corresponding CLI components, config resolution, the browse server daemon, and browser lifecycle management classes.

---

## Summary Diagram: Environment Variables and Their Key Functions

```mermaid
graph LR
    ENV_BROWSE_STATE_FILE["BROWSE_STATE_FILE"]
    ENV_BROWSE_PORT["BROWSE_PORT"]
    ENV_GSTACK_HOME["GSTACK_HOME"]
    ENV_CHROMIUM_PROFILE["CHROMIUM_PROFILE"]
    ENV_BROWSE_PARENT_PID["BROWSE_PARENT_PID"]
    ENV_GSTACK_API_KEYS["ANTHROPIC_API_KEY, OPENAI_API_KEY, VOYAGE_API_KEY"]
    ENV_GSTACK_SHIMS["GSTACK_ANTHROPIC_API_KEY, GSTACK_OPENAI_API_KEY"]

    RESOLVE_CONFIG["resolveConfig()"]
    ENSURE_STATE_DIR["ensureStateDir()"]
    PROMOTE_ENV["promoteConductorEnv()"]
    SERVER_STARTUP["Server Startup\n(browse/src/server.ts)"]
    BROWSER_MGR["BrowserManager"]

    ENV_BROWSE_STATE_FILE --> RESOLVE_CONFIG
    ENV_GSTACK_HOME --> RESOLVE_CONFIG
    RESOLVE_CONFIG --> ENSURE_STATE_DIR
    ENV_BROWSE_PARENT_PID --> SERVER_STARTUP
    ENV_BROWSE_PORT --> SERVER_STARTUP
    ENV_GSTACK_API_KEYS --> PROMOTE_ENV
    ENV_GSTACK_SHIMS --> PROMOTE_ENV
    PROMOTE_ENV --> SERVER_STARTUP
    RESOLVE_CONFIG --> SERVER_STARTUP
    SERVER_STARTUP --> BROWSER_MGR
    ENV_CHROMIUM_PROFILE --> BROWSER_MGR
```

This shows how each key environment variable relates to major config functions and runtime components.

---

# Appendix: Tips for Using Environment Variables

- Environment variables can be set per session or globally in shell profiles (`~/.bashrc`, `~/.zshrc`).
- Override default values to customize behavior for different workspaces, CI builds, or remote environments.
- Use `BROWSE_STATE_FILE` to isolate state for concurrent projects.
- For Conductor users, rely on `GSTACK_`-prefixed API keys to ensure correct environment injection.
- To run a persistent browse daemon detached from CLI lifecycle, set `BROWSE_PARENT_PID=0`.

---

# References

- Implementation of configuration resolution and state dir management: `browse/src/config.ts` [1-85]()
- Browse daemon lifecycle environment variables: `browse/src/server.ts` [1-14, 60-70]()
- Conductor environment shim utility promoting API keys: `lib/conductor-env-shim.ts` [1-36]()
- CLI config interaction and env overrides: `bin/gstack-config` [1-120]()
- Tests of env-based configuration and Chromium profile overrides: `browse/test/config.test.ts` [1-133](), `browse/test/browser-manager-custom-chromium.test.ts` [1-67]()

---

This completes the detailed technical reference documentation for environment variables configuring `gstack` and its `browse` subsystem.

---

# Page: Multi-Workspace Configuration

# Multi-Workspace Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/gstack-repo-mode](bin/gstack-repo-mode)
- [browse/bin/remote-slug](browse/bin/remote-slug)
- [browse/src/audit.ts](browse/src/audit.ts)
- [browse/src/config.ts](browse/src/config.ts)
- [browse/src/url-validation.ts](browse/src/url-validation.ts)
- [browse/test/browser-manager-custom-chromium.test.ts](browse/test/browser-manager-custom-chromium.test.ts)
- [browse/test/config.test.ts](browse/test/config.test.ts)
- [browse/test/server-no-import-side-effects.test.ts](browse/test/server-no-import-side-effects.test.ts)
- [test/gstack-repo-mode.test.ts](test/gstack-repo-mode.test.ts)

</details>



Multi-workspace configuration in gstack enables parallel, isolated browser sessions for the `browse` subsystem. This facility allows multiple instances of Claude Code or external orchestration systems to concurrently operate with their own dedicated browsing contexts, state, and communication ports, thereby eliminating cross-talk or interference.

This page details the architecture and implementation of multi-workspace configuration focusing on port derivation, workspace isolation via project-local state files, `CONDUCTOR_PORT` integration, multi-session version-slotting, and repo-mode classification. For environment variables controlling these behaviors, see [6.2 Environment Variables](). For persistence layer internals, refer to [4.7 State & Persistence]().

---

## Overview

gstack's multi-workspace setup is designed for scenarios where developers or orchestration layers run multiple projects or AI host instances simultaneously. These can coexist on the same physical or virtual machine without conflicting network ports or overlapping state files.

### Core Design Principles

- **Port Isolation:** Each workspace runs a `browse` daemon on a unique network port, selected either explicitly via `BROWSE_PORT` or probabilistically within a range.
- **Workspace State Directory:** State and logs reside within a `.gstack` directory located at the repository root (git-determined) or current working directory fallback, ensuring filesystem isolation.
- **Conductor Integration:** `CONDUCTOR_PORT` environment variable enables orchestration layering for distributed AI hosts, passed transparently to the browse subsystem.
- **Per-Project State File:** Each workspace session maintains its own `browse.json` state file controlling session persistence, cookies, logs, and audit trail.
- **Repo-Mode Selection:** Differentiates between solo and collaborative repo modes via git author statistics, caching results per project slug for analytical routing.
- **Queue-Aware Version Slots:** Manages version slots across parallel sessions to coordinate skill and daemon versioning to avoid conflicts or stale states.

---

## Port Derivation and CONDUCTOR_PORT Integration

### Port Lookup Logic

The `browse` daemon listens on a TCP port to interface with CLI commands or remote agents. Port resolution respects the following hierarchy:

```mermaid
flowchart TD
    Start["Start Port Resolution"]
    HasBrowsePort{"Is BROWSE_PORT set?"}
    UseBrowsePort["Use explicit BROWSE_PORT"]
    RandomPort["Select random port between 10000-60000"]
    UseConductorPort{"Is CONDUCTOR_PORT set?"}
    UseConductorPortPort["Use CONDUCTOR_PORT for orchestration"]
    End["Port assigned to daemon"]

    Start --> HasBrowsePort
    HasBrowsePort -->|Yes| UseBrowsePort --> End
    HasBrowsePort -->|No| UseConductorPort
    UseConductorPort -->|Yes| UseConductorPortPort --> End
    UseConductorPort -->|No| RandomPort --> End
```

- `BROWSE_PORT` environment variable, if set, takes absolute precedence and is used as the daemon's listening port.
- If unset, `CONDUCTOR_PORT` (set in distributed orchestration contexts) is used for daemon communication.
- If neither is set, a random port between 10000 and 60000 is selected dynamically. This best-effort random port mitigates collisions and allows multiple daemon instances simultaneously.

This ensures flexible usage scenarios: from explicit fixed-port runs (for debugging and stable endpoint use), to dynamic parallel multi-workspace sessions, to coordinated setups with a CONDUCTOR supervising environment.

Implementation occurs on startup within `browse/src/server.ts`, where port number calculation is performed before Bun's `.serve()` invocation [browse/src/server.ts:10-25]().

---

## Workspace Isolation and Project-Local State Files

### Configuration Resolution

Isolation is achieved by deriving workspace-specific state paths based on the current environment and repository context via the `resolveConfig()` function in `browse/src/config.ts`.

```mermaid
flowchart TD
    Call["resolveConfig(env)"]
    CheckStateFile{"env.BROWSE_STATE_FILE?"}
    UseStateFile["stateFile = BROWSE_STATE_FILE<br/>stateDir = dirname(stateFile)<br/>projectDir = dirname(stateDir)"]
    GetGitRoot["getGitRoot() → git root or null"]
    UseGitRoot{"git root found?"}
    UseGitDirs["projectDir = git root<br/>stateDir = projectDir/.gstack<br/>stateFile = stateDir/browse.json"]
    UseCwdDirs["projectDir = process.cwd()<br/>stateDir = projectDir/.gstack<br/>stateFile = stateDir/browse.json"]

    Call --> CheckStateFile
    CheckStateFile -->|Yes| UseStateFile
    CheckStateFile -->|No| GetGitRoot
    GetGitRoot --> UseGitRoot
    UseGitRoot -->|Yes| UseGitDirs
    UseGitRoot -->|No| UseCwdDirs
```

This multi-tiered strategy enables:

- Arbitrary isolation via specifying a full state file path (`BROWSE_STATE_FILE`).
- Standard workflow based on Git repo roots for project coherence.
- Fallback for non-git or weird contexts defaulting to current working directory.

This deterministic derivation supports robust concurrency where multiple daemons do not share or overwrite state files.

### State Directory Preparation

The state directory `.gstack/` is created with strict permissions via `ensureStateDir()` to guarantee privacy and correctness. It:

- Creates `.gstack` if absent.
- Writes a `.gitignore` file inside `.gstack` that ignores all files (`*`) by default to prevent accidental Git commits of sensitive session state or cookie files.
- Appends `.gstack/` to the project `.gitignore` if not already ignored, ensuring project-level Git hygiene.
- Performs a git ignore check (`git check-ignore`) to avoid redundant or conflicting ignores.

These steps ensure browse session state is isolated and never accidentally uploaded or shared through Git.

**Sources:** [browse/src/config.ts:50-156](), [browse/test/config.test.ts:6-135]()

---

## Process and Data Flow for Multi-Workspace Sessions

```mermaid
graph TB
    CLI["gstack CLI or Orchestrator"]
    Server["browse Daemon (Bun HTTP Server)"]
    BrowserMgr["BrowserManager (Playwright)"]
    ProjectDir["Git Root or CWD Project Directory"]
    StateFiles[".gstack/\n- browse.json\n- browse-console.log\n- browse-network.log\n- browse-audit.jsonl"]
    PortEnv["Env Vars:\n- BROWSE_PORT\n- CONDUCTOR_PORT\n- AUTH_TOKEN"]
    AuditLog["Audit Log (.gstack/browse-audit.jsonl)"]
    RepoModeCache["Repo-Mode Cache (~/.gstack/projects/$SLUG/repo-mode.json)"]
    RemoteSlug["Remote Slug (owner-repo format)"]

    CLI -->|Starts with env| PortEnv
    CLI -->|Derives project dir| ProjectDir
    ProjectDir -->|Startup| Server
    Server --> BrowserMgr
    Server -->|Reads/Writes| StateFiles
    Server -->|Writes| AuditLog
    Server -->|Reads| RepoModeCache
    ProjectDir -->|Computes| RemoteSlug
    RemoteSlug --> RepoModeCache
```

- The CLI or external orchestrator launches the browse daemon, setting environment variables for ports and tokens.
- The server binds to its assigned port and uses `resolveConfig()` to locate its state directory and files.
- `BrowserManager` manages isolated Chromium contexts per workspace.
- Audit logs and session state persist inside the per-project `.gstack` directory.
- The `gstack-repo-mode` CLI tool classifies repositories as `solo` or `collaborative` based on commit author concentration, caching results keyed by remote slug in `~/.gstack/projects/$SLUG` [bin/gstack-repo-mode]().

**Sources:** [browse/src/server.ts:1-160](), [browse/src/config.ts:10-80](), [bin/gstack-repo-mode:1-108]()

---

## Repo-Mode Selection and Project Slug Derivation

To contextualize workspace configurations, gstack uses a repository "mode" classification:

- **Solo Mode:** Top author accounts for ≥80% commits in last 90 days.
- **Collaborative Mode:** Otherwise.
- **Unknown:** No remote or insufficient data.

This heuristic is implemented in the shell script `bin/gstack-repo-mode` and relies on commit analysis via `git shortlog`. The resulting mode is cached atomically under `~/.gstack/projects/$SLUG/repo-mode.json` with a TTL of 7 days for efficient lookup.

The project slug `$SLUG` canonicalizes the repository's identity by parsing the `origin` URL into an `owner-repo` string, e.g. `garrytan-gstack`. If no remote exists, the local directory basename is used [browse/src/config.ts:158-180](), [bin/gstack-repo-mode:1-108]().

This slug consistency avoids cache duplication due to dynamic remote URLs or nested subdirs, ensuring telemetry and per-project state align properly [test/gstack-repo-mode.test.ts:1-156]().

---

## Queue-Aware Version Slots Across Parallel Sessions

gstack manages versions of its browse daemon and skill binaries using version hash reads and coordination logic [browse/src/config.ts:180-190]().

- On startup, the current build's git SHA is read from the `.version` file next to the executable.
- Daemons coordinate to avoid version conflicts by slotting version numbers per workspace.
- This ensures skill sets and native client binaries synchronize cleanly across multiple simultaneous daemons.

---

## Summary Table: Multi-Workspace Elements

| Feature                     | Description                                                                                  | Code Location                     |
|-----------------------------|----------------------------------------------------------------------------------------------|----------------------------------|
| **Port Derivation**           | Uses `BROWSE_PORT` → `CONDUCTOR_PORT` → random port fallback for daemon binding.            | [browse/src/server.ts:10-30]()   |
| **Workspace State Isolation** | Per-project `.gstack` directory storing `browse.json` state and various logs.               | [browse/src/config.ts:59-80]()   |
| **State Dir Preparation**     | Creates and populates `.gitignore` inside `.gstack` to ensure no leakage to Git.            | [browse/src/config.ts:100-155]() |
| **Browser Profile Isolation** | Separate Chromium profiles per workspace, with stale lock cleanup on startup.               | [browse/src/config.ts:170-208]() |
| **Authentication Token**      | Unique `AUTH_TOKEN` UUID per server instance for multi-session security.                     | [browse/src/server.ts:130-145]() |
| **Remote Slug Derivation**    | Produces canonical slug in owner-repo form for project identification.                      | [browse/src/config.ts:158-180]() |
| **Repo Mode Classification**  | Shell script classifies repo as `solo` or `collaborative`, caches result under project slug.| [bin/gstack-repo-mode]()         |

---

# References

- `resolveConfig()` — Central configuration resolution and path derivation [browse/src/config.ts:59-85]()
- `ensureStateDir()` — State directory creation and safe `.gitignore` management [browse/src/config.ts:106-155]()
- `getRemoteSlug()` — Remote URL parsing for slug [browse/src/config.ts:160-180]()
- `gstack-repo-mode` — Repo mode detection shell script [bin/gstack-repo-mode]()
- `readVersionHash()` — Binary version hash reading for coordinated version management [browse/src/config.ts:180-190]()
- Multi-workspace environment variables documented in [6.2 Environment Variables]()

---

This architecture ensures that gstack's browse system can flexibly support isolated, parallel project contexts with robust security, persistence, and operation under distributed orchestration environments like `CONDUCTOR_PORT` orchestration.

**Sources:**  
[browse/src/server.ts:1-50]()  
[browse/src/config.ts:10-190]()  
[browse/test/config.test.ts:4-133]()  
[bin/gstack-repo-mode:1-108]()  
[test/gstack-repo-mode.test.ts:1-156]()

---

# Page: Telemetry & Analytics

# Telemetry & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/gstack-global-discover.ts](bin/gstack-global-discover.ts)
- [bin/gstack-relink](bin/gstack-relink)
- [bin/gstack-telemetry-log](bin/gstack-telemetry-log)
- [bin/gstack-update-check](bin/gstack-update-check)
- [browse/test/gstack-update-check.test.ts](browse/test/gstack-update-check.test.ts)
- [browse/test/regression-pr1169-pdf-from-file-invalid-json.test.ts](browse/test/regression-pr1169-pdf-from-file-invalid-json.test.ts)
- [browse/test/security-classifier-download-cleanup.test.ts](browse/test/security-classifier-download-cleanup.test.ts)
- [scripts/build-app.sh](scripts/build-app.sh)
- [supabase/verify-rls.sh](supabase/verify-rls.sh)
- [test/global-discover.test.ts](test/global-discover.test.ts)
- [test/relink.test.ts](test/relink.test.ts)
- [test/telemetry.test.ts](test/telemetry.test.ts)

</details>



gstack includes a multi-tiered telemetry pipeline designed to provide visibility into tool usage, performance, and reliability while respecting user privacy. This system supports local-only logging, synchronization to a Supabase backend, community mode sharing, and an analytics dashboard for aggregated insights.

This page covers the complete telemetry pipeline implementation, including:

- `gstack-telemetry-log` and `gstack-telemetry-sync` local logging and sync.
- The Supabase backend ingestion (`telemetry-ingest`) and community dashboard (`community-pulse`) edge functions.
- The update check mechanism.
- Security policies and migrations applied to the backend.
- The community mode providing randomized installation IDs.
- How the analytics dashboard operates.

---

## System Architecture

The telemetry pipeline components work together as follows:

**Telemetry Pipeline Architecture**

```mermaid
graph TD
    subgraph Local_Environment
        SkillExecution["Skill Execution"]
        LogScript["bin/gstack-telemetry-log"]
        JSONL["skill-usage.jsonl"]
        SyncScript["bin/gstack-telemetry-sync"]
        AnalyticsCLI["bin/gstack-analytics"]
    end

    subgraph Supabase_Backend
        Ingest["supabase/functions/telemetry-ingest/index.ts"]
        DB[("telemetry_events table")]
        Pulse["supabase/functions/community-pulse/index.ts"]
        UpdateCheck["bin/gstack-update-check"]
    end

    subgraph Dashboards
        CommDashboard["bin/gstack-community-dashboard"]
    end

    SkillExecution -->|executes| LogScript
    LogScript -->|append| JSONL
    LogScript -->|spawn (background)| SyncScript
    SyncScript -->|read| JSONL
    SyncScript -->|POST /functions/v1/telemetry-ingest| Ingest
    Ingest -->|insert| DB
    DB -->|view| Pulse
    Pulse -->|GET| CommDashboard
    AnalyticsCLI -->|query| JSONL
    UpdateCheck -->|POST /functions/v1/update-check| DB
```

This depicts how telemetry events from skill executions are locally logged and asynchronously synchronized to the Supabase backend, where they are stored and aggregated for community dashboard consumption.

Sources: [bin/gstack-telemetry-log:4-7](), [bin/gstack-telemetry-sync:2-6](), [supabase/functions/community-pulse/index.ts:1-25](), [bin/gstack-update-check:1-177]()

---

## Telemetry Tiers and Privacy Modes

Users configure their telemetry privacy tier via `gstack-config`:

| Tier      | Local Logging | Remote Sync | Installation ID Included | Data Stripping             |
|-----------|---------------|-------------|--------------------------|---------------------------|
| `off`     | No            | No          | None                     | N/A                       |
| `anonymous` | Yes          | Yes         | Null                     | `installation_id` stripped |
| `community` | Yes          | Yes         | Random UUID (stored locally) | `installation_id` included |

### Tier Logic

- The active telemetry tier is retrieved via `gstack-config get telemetry`.
- If `off`, telemetry scripts exit immediately after cleaning session markers.
- `anonymous` tier logs events with `installation_id` set to `null`.
- `community` tier generates and persists a random UUID stored in `~/.gstack/installation-id`, which is included in all events sent to the backend.
- The stripping of `installation_id` for the anonymous tier is performed in the sync step by filtering out those fields before sending.

Sources: [bin/gstack-telemetry-log:78-91](), [bin/gstack-telemetry-log:138-159](), [bin/gstack-telemetry-sync:85-90]()

---

## Local Logging Pipeline: `gstack-telemetry-log`

`bin/gstack-telemetry-log` is the primary local logger script that appends telemetry events to the local JSONL file.

### Usage

```bash
gstack-telemetry-log --skill <skill> --duration <seconds> --outcome <success|error|unknown> --session-id <uuid> [--used-browse true|false] [--error-class <class>]
```

### Core Features

- **Event Storage**: Emits JSONL lines into `$GSTACK_STATE_DIR/analytics/skill-usage.jsonl`.
- **Metadata Included**:
  - Timestamp (`ts`) in ISO8601 UTC.
  - Skill name, session ID, outcome, error class, duration, source (live/test).
  - OS and architecture via `uname`.
  - `gstack_version` from the local VERSION file.
  - Active session count (sessions active within last 120 mins).
- **Local-only fields**: `_repo_slug` and `_branch` are stored but never synced remotely.
- **Pending Marker System**:
  - When a skill starts, a `.pending-$SESSION_ID` marker file is created (managed outside).
  - `gstack-telemetry-log` finalizes any stale markers left by previous sessions with `outcome: unknown` to avoid data loss.
  - The marker for the current session is cleared when the log line is stored successfully.
- **Security Event Fields**: Supports special fields like `url-domain`, `payload-hash`, `confidence`, `layer`, and `verdict` for security-related event types like `attack_attempt`.
- **String Sanitization**: Uses a `json_safe()` function to sanitize strings for JSON injection prevention by stripping problematic characters and truncating to 200 bytes.

---

### Event JSON Schema (simplified example)

```json
{
  "v": 1,
  "ts": "2024-05-01T12:00:00Z",
  "event_type": "skill_run",
  "skill": "qa",
  "session_id": "12345-abcdef",
  "gstack_version": "1.2.3",
  "os": "linux",
  "arch": "x86_64",
  "duration_s": 142,
  "outcome": "success",
  "error_class": null,
  "used_browse": false,
  "installation_id": "random-uuid-v4-or-null",
  "sessions": 1,
  "_repo_slug": "https://github.com/garrytan/gstack",
  "_branch": "main",
  "url_domain": null,
  "payload_hash": null,
  "confidence": null,
  "layer": null,
  "verdict": null
}
```

Sources: [bin/gstack-telemetry-log:10-143](), [bin/gstack-telemetry-log:165-182](), [test/telemetry.test.ts:88-178]()

---

## Remote Synchronization: `gstack-telemetry-sync`

Background synchronization of locally logged telemetry events to a Supabase endpoint is handled by `bin/gstack-telemetry-sync`.

### Sync Process

- Runs periodically or on-demand to read new lines from `skill-usage.jsonl`.
- Uses `.last-sync-line` to track the offset up to which events were sent.
- Enforces a 5-minute rate-limit using `.last-sync-time` file to avoid overwhelming the server.
- Strips out local-only fields (`_repo_slug`, `_branch`, and `repo`) using sed before sending.
- Batches events in groups (up to 100 lines) and POSTs to the Supabase edge function `/functions/v1/telemetry-ingest`.
- Parses the `inserted` count from the response to advance the offset cursor safely.
- Exits quietly if no new events or telemetry tier is `off`.

### Code Summary

**Rate limiting and cursor management**:

```bash
SYNC_INTERVAL=300
last_sync=...
last_line=...

if [ $time_since_last_sync -lt $SYNC_INTERVAL ]; then
  exit 0
fi
```

**Batch and send**: Reads new lines, filters local-only fields, and sends POST requests.

**Update offset**: Advances `.last-sync-line` file after successful ingestion.

Sources: [bin/gstack-telemetry-sync:18-65](), [bin/gstack-telemetry-sync:82-92](), [bin/gstack-telemetry-sync:100-143]()

---

## Supabase Backend Components

The backend services reside within Supabase edge functions and Postgres:

### Telemetry Ingest — `telemetry-ingest`

- HTTP POST endpoint that accepts batches of telemetry events.
- Inserts events into the `telemetry_events` table.
- Uses Supabase's secure Row Level Security (RLS) policies to prevent unauthorized reads or writes.
- Rejects malformed events.
- Supports anonymous and community tiers by accepting or ignoring `installation_id` accordingly.

### Community Pulse — `community-pulse`

- Aggregates telemetry for the community dashboard.
- Caches results for 1 hour to reduce DoS risk.
- Returns a status `ok` marker when successful.
- Implements k-anonymity on security-related data:
  - Only domains appearing in 5 or more distinct installations (`K_ANON=5`) are included.
  - Prevents tracking or leaking sensitive info for targeted users.
- Provides count of weekly active installs, skill popularity, crash grouping, and version distribution.

---

### Community Pulse Summary Flow

```mermaid
graph TD
    Request["GET /functions/v1/community-pulse"]
    Cache["community_pulse_cache (1-hr TTL)"]
    Query[("Aggregated Telemetry in telemetry_events table")]
    Response["JSON summary with status and k-anonymity filtering"]

    Request --> Cache
    Cache -- miss --> Query
    Query --> Cache
    Cache --> Response
```

Sources: [supabase/functions/community-pulse/index.ts:5-25,135-155]()

---

## Update Check: `gstack-update-check`

This periodic check compares local and remote versions of the gstack installation to detect available upgrades.

### Features

- Fetches remote `VERSION` from GitHub (or configured URL).
- Uses cached data in `.last-update-check` with TTLs for quietness.
- Emits one-line messages indicating state:
  - `JUST_UPGRADED <old> <new>` when a local upgrade was just recorded.
  - `UPGRADE_AVAILABLE <old> <new>` when a newer remote release exists.
- Respects a snooze mechanism with backoff levels for update reminders.
- Runs migrations like fixing large Codex descriptions on first run.
- Integrates with telemetry to prompt upgrade events.

### Example Output

```bash
JUST_UPGRADED 0.3.3 0.4.0
UPGRADE_AVAILABLE 0.4.0 0.5.0
```

Sources: [bin/gstack-update-check:1-177](), [browse/test/gstack-update-check.test.ts:1-169]()

---

## Row Level Security (RLS) Policies & Security Verification

The Supabase backend uses strict RLS policies on telemetry tables.

- **Select queries are denied for anonymous users** to prevent direct querying of telemetry data.
- **Update queries on the `installations` table are denied** to prevent tampering.
- **Insert queries remain allowed**, enabling fire-and-forget ingestion from clients.

### Verification with `verify-rls.sh`

A smoke test script performs HTTP requests against the REST endpoints to verify that:

- Reads and updates are blocked (expect 401 or 403).
- Inserts succeed (expect 200, 201, or 204).

This mechanism ensures client-originated telemetry data is secure from unauthorized access or manipulation.

Sources: [supabase/verify-rls.sh:12-148]()

---

## Community Mode & Installation ID

In community telemetry mode, gstack generates an anonymous but consistent per-installation UUID stored at:

```
~/.gstack/installation-id
```

This ID is used in telemetry events to uniquely identify the installation without exposing any user-identifiable information such as hostname or username.

- Installed via `gstack-telemetry-log` at event time.
- Generation tries `uuidgen` or `/proc/sys/kernel/random/uuid`; if unavailable, falls back to random hex bytes.
- The UUID is kept private on the local machine and not derived from any personal data.

This mode enables aggregated statistics while preserving user anonymity.

Sources: [bin/gstack-telemetry-log:140-170](), [bin/gstack-telemetry-log:146-170]()

---

## Analytics Dashboard: `gstack-community-dashboard`

The analytics CLI aggregates and displays telemetry and health data from the community pulse endpoint.

- Queries the Supabase `/community-pulse` edge function.
- Parses JSON summary including:
  - Weekly active installs.
  - Top used skills.
  - Known crash counts/groups.
  - Version distribution.
- Shows stale data warning if backend reports stale snapshot.
- Provides a concise summary for maintainers or staff engineers.

This allows gstack maintainers to monitor real-world usage trends and identify pain points.

Sources: [bin/gstack-community-dashboard:30-135](), [supabase/functions/community-pulse/index.ts:6-25]()

---

# Summary

The telemetry & analytics system in gstack is a robust, privacy-conscious, and developer-friendly pipeline that collects, synchronizes, and aggregates extensive data on tool usage, errors, and environment states. Its design balances user privacy with operational insights, leveraging local-first logging, asynchronous background syncing, a secure Supabase backend with RLS, and community analytics.

This system aids in proactive improvements, community health monitoring, and proactive upgrade prompting.

---

# References

| Filename | Lines | Description |
|----------|-------|-------------|
| `bin/gstack-telemetry-log` | 1-287 | Local telemetry logging, event schema, sanitization, pending markers |
| `bin/gstack-telemetry-sync` | 1-150 (approx) | Background sync script implementation, batching, tier filtering |
| `supabase/functions/telemetry-ingest/index.ts` | 1-40 (not shown here) | Supabase ingestion function (outlined conceptually) |
| `supabase/functions/community-pulse/index.ts` | 1-150 | Community dashboard aggregation and k-anonymity enforcement |
| `bin/gstack-update-check` | 1-177 | Update check logic with version comparison, caching, and snoozing |
| `supabase/verify-rls.sh` | 1-148 | RLS verification test script |
| `browse/test/telemetry.test.ts` | 1-178 | Telemetry tests for logging and tiers |
| `browse/test/gstack-update-check.test.ts` | 1-169 | Tests for update check script |
| `bin/gstack-community-dashboard` | 30-135 | Community dashboard CLI interface |

---

# Diagrams Recap

**1. Telemetry Pipeline Logical to Code Mapping**

```mermaid
graph TB
    SkillExecution["<Skill> execution (e.g. /qa)"]
    TelemetryLog["bin/gstack-telemetry-log"]
    PendingMarkers[".pending-$SESSION_ID marker files"]
    LocalJSONL["~/.gstack/analytics/skill-usage.jsonl"]
    TelemetrySync["bin/gstack-telemetry-sync"]
    TelemetryIngest["supabase/functions/v1/telemetry-ingest/index.ts"]
    TelemetryDB["Postgres telemetry_events"]
    CommunityPulse["supabase/functions/v1/community-pulse/index.ts"]
    DashboardCLI["bin/gstack-community-dashboard"]
    UpdateCheckCLI["bin/gstack-update-check"]

    SkillExecution --> TelemetryLog
    TelemetryLog --> PendingMarkers
    TelemetryLog --> LocalJSONL
    TelemetrySync --> LocalJSONL
    TelemetrySync --> TelemetryIngest
    TelemetryIngest --> TelemetryDB
    TelemetryDB --> CommunityPulse
    CommunityPulse --> DashboardCLI
    UpdateCheckCLI --> TelemetryDB
```

**2. Tier Behavior and Identity Fields**

```mermaid
graph LR
    Subgraph["Telemetry Tier Behavior"]
    TierOff["Tier: off\n- No logging\n- No sync"]
    TierAnon["Tier: anonymous\n- Log locally\n- Sync\n- Null installation_id\n- Strip local-only fields"]
    TierCommunity["Tier: community\n- Log locally\n- Sync\n- Include random installation_id\n- Persist ID to ~/.gstack/installation-id"]

    TierOff -->|Exit early| End
    TierAnon -->|Strip installation_id via sed| Sync
    TierCommunity -->|Add installation_id| Sync
```

---

# Appendix

The telemetry system integrates tightly with many parts of gstack, including session tracking, update management, and analytics tooling, making it a critical infrastructure component for continuous improvement and user feedback.

For developers extending or debugging telemetry, understanding the interplay between local JSONL storage, the sync service, Supabase ingestion RLS policies, and the community dashboard is essential.

Sources: See references listed above.

---

# Page: CLI Utilities Reference

# CLI Utilities Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/gstack-config](bin/gstack-config)
- [bin/gstack-learnings-log](bin/gstack-learnings-log)
- [bin/gstack-review-log](bin/gstack-review-log)
- [bin/gstack-review-read](bin/gstack-review-read)
- [bin/gstack-settings-hook](bin/gstack-settings-hook)
- [bin/gstack-uninstall](bin/gstack-uninstall)
- [browse/test/gstack-config.test.ts](browse/test/gstack-config.test.ts)
- [lib/gstack-memory-helpers.ts](lib/gstack-memory-helpers.ts)
- [test/codex-hardening.test.ts](test/codex-hardening.test.ts)
- [test/gstack-artifacts-init.test.ts](test/gstack-artifacts-init.test.ts)
- [test/gstack-memory-helpers.test.ts](test/gstack-memory-helpers.test.ts)
- [test/gstack-next-version.test.ts](test/gstack-next-version.test.ts)
- [test/gstack-settings-hook-schema-aware.test.ts](test/gstack-settings-hook-schema-aware.test.ts)
- [test/learnings.test.ts](test/learnings.test.ts)
- [test/review-log.test.ts](test/review-log.test.ts)
- [test/setup-hook-canonical-paths.test.ts](test/setup-hook-canonical-paths.test.ts)
- [test/uninstall.test.ts](test/uninstall.test.ts)
- [test/user-slug-fallback.test.ts](test/user-slug-fallback.test.ts)

</details>



The `gstack` project provides a comprehensive set of command-line utilities located in the `bin/` directory. These CLI tools form the backbone of various system functions: configuration management, identity resolution, institutional memory logging, review logging, telemetry, update checks, global discovery of AI coding sessions, and environment maintenance tasks. Many of these utilities serve both as user-facing commands and as internal helper libraries invoked by skills and hooks distributed across different AI hosts such as Claude Code, Codex, and Gemini.

This reference documents the core utilities available, their implementations, data flow, and key design considerations. Understanding these tools is crucial for advanced users, system integrators, and contributors extending or debugging the `gstack` system.

---

## Core Configuration and Identity Utilities

### `gstack-config`

`gstack-config` is a Bash script for reading and writing `~/.gstack/config.yaml` configuration in a user-friendly yet robust manner.

- **Functions**: Supports the subcommands:
  - `get <key>` - Reads a config value, falling back to a built-in defaults table.
  - `has <key>` - Checks if the key is literally present in the config file.
  - `set <key> <value>` - Writes or updates a config value atomically.
  - `list` - Lists all config keys and values including defaults.
  - `defaults` - Shows only the default values.

- **Implementation details**:
  - It uses shell utilities like `grep`, `sed`, and atomic file replacement techniques to safely update YAML config.
  - It generates an annotated header commenting the purpose and accepted values for each config key.
  - Environment variables override config loading directories (`GSTACK_STATE_ROOT`, `GSTACK_HOME`, or legacy `GSTACK_STATE_DIR`).
  - The defaults cover key behavioral toggles like `proactive` skill invocation, `telemetry` level, `checkpoint_mode`, `skill_prefix` style, and writing styles for explanations.
  - Config updates are done via a temporary directory swap-in pattern to ensure atomicity and avoid partial writes or corruption.

- **Data flow**:
  - Configuration values set with `set` are appended or overwritten in `config.yaml`.
  - Values fetched by `get` combine on-disk config with default fallbacks to ensure availability.

```mermaid
flowchart TD
  A["User/Skill Calls 'gstack-config'"] --> B["Reads ~/.gstack/config.yaml"]
  B -->|Key Exists| C["Return Value"]
  B -->|Key Absent| D["Return Default (lookup_default())"]
  E["'set' Subcommand"] --> F["Create temp file with new key-value"]
  F --> G["Atomic move to replace original config"]
  G --> B
```

Sources: [bin/gstack-config:1-120]() , [browse/test/gstack-config.test.ts:1-176]()

---

### `gstack-slug`

The `gstack-slug` utility derives a stable and filesystem-safe project slug to identify the current working repo and branch.

- **Key features**:
  - It extracts organization and repo names from the `git remote get-url origin` command, normalizing into a lowercase `host/org/repo` pattern.
  - Falls back to the current directory name if no Git repository or remote is found.
  - Sanitizes results by stripping all but alphanumeric and `.`/`_`/`-` characters to avoid shell injection or unsafe filenames.
  - The computed slug is cached inside the `~/.gstack/slug-cache/` directory keyed by the absolute project path's SHA8 hash for consistency across sessions and runs.

- **Data flow and caching**:

```mermaid
flowchart LR
  A["Call to 'gstack-slug'"] --> B["Check cache: ~/.gstack/slug-cache/<sha8-of-abs-path>"]
  B -->|Cache hit| C["Return cached slug"]
  B -->|Cache miss| D["Call Git to extract remote origin URL"]
  D --> E["Normalize and sanitize slug"]
  E --> F["Write slug to cache"]
  F --> C
  E --> C
```

- This ensures cross-session deterministic slugs, critical for project-local state files and telemetry.

Sources: [bin/gstack-slug:1-50](), [test/user-slug-fallback.test.ts:1-115]()

---

### `gstack-relink` and `gstack-patch-names`

These utilities maintain the naming conventions and physical symlink layout of installed `gstack` skills within Claude Code and other AI host skill directories.

- **`gstack-relink`**:
  - Checks the `skill_prefix` config, deciding whether to namespace skills as `/gstack-qa`, `/gstack-ship` (prefixed) or short-style `/qa`, `/ship` (unprefixed).
  - Enumerates skills in the `~/.claude/skills/gstack` directory and creates symlinks or real directories accordingly in the host skills folder.
  - To avoid Claude Code automatically prefixing skills (an unwanted regression), unprefixed skills must be real directories rather than symlinks.
  - Supports fixing the naming of the frontmatter `name:` field in `SKILL.md` files to match the skill prefix style.

- **Key considerations**:
  - The utility ensures idempotency and safety by verifying the current directories or symlinks before overwriting.
  - Helps in smooth migration from unprefixed to prefixed installs without breaking existing workflows.

Sources: [bin/gstack-relink:1-106](), [test/relink.test.ts:110-164]()

---

## Persistence and Institutional Intelligence Logging

### `gstack-learnings-log`

A critical append-only logger to save "institutional memory" entries such as patterns, pitfalls, preferences, and investigations detected during AI coding sessions.

- **Input**: JSON objects describing a learning with keys such as `skill`, `type`, `key`, `insight`, `confidence` (1-10), and `source`.
- **Validation and sanitization**:
  - Validates that `type` is one of predefined categories (`pattern`, `pitfall`, `preference`, etc.).
  - Ensures `key` is alphanumeric and safe (hyphen and underscore allowed).
  - Confidence score is an integer between 1 and 10.
  - Guards against prompt injection by scanning the `insight` field using the shared `hasInjection()` validation from `lib/jsonl-store.ts`.
  - Automatically injects timestamps if missing, and marks trust level based on source (user-stated vs AI-inferred).

- **Storage**:
  - Appends entries atomically to `~/.gstack/projects/$SLUG/learnings.jsonl`.
  - Enqueues the updated file for `gbrain` cross-machine synchronization (no-op if sync is off).

```mermaid
flowchart LR
  A["User/Skill submits JSON learning"] --> B["Validate JSON schema & sanitize"]
  B -->|Valid| C["Append to learnings.jsonl (projects/$SLUG/)"]
  C --> D["Trigger gbrain sync enqueue"]
  B -->|Invalid| E["Print error & exit 1"]
```

Sources: [bin/gstack-learnings-log:1-91]()

---

### `gstack-review-log` and `gstack-review-read`

Utilities to manage review event logging and to read review logs with contextual information for dashboards.

- **`gstack-review-log`**:
  - Accepts JSON review results, enriches them with authoritative fields from Git (full commit SHA, HEAD tree, working tree fingerprint, dirty flag).
  - Supports a multi-phase process with `--start` to capture the start of a review session, then a final log with `--finish TOKEN`.
  - Rejects malformed JSON with an error exit code.
  - Writes to a per-project and branch-scoped JSONL file `{slug}/{branch}-reviews.jsonl`.

- **`gstack-review-read`**:
  - Reads the logged reviews and computes `review_freshness` for each entry by comparing to the current working tree (`wtree`), enabling dashboard filtering and freshness grading.
  - Emits ancillary information such as config (`skip_eng_review`), short HEAD SHA, current `wtree` value, HEAD tree, and dirty flag.
  - Supports graceful fallback outside Git repos, emitting placeholder signals.

Sources: [bin/gstack-review-log:1-75](), [bin/gstack-review-read:1-44](), [test/review-log.test.ts:1-147]()

---

## Session and Analytics Utilities

### `gstack-global-discover`

Scans for AI coding sessions across several hosting tools (Claude Code, Codex, Gemini) within a user-supplied time window.

- **Repo normalization**:
  - Normalizes Git remotes to a canonical form (host/org/repo) using `canonicalizeRemote` from `lib/gstack-memory-helpers.ts`.
  
- **Scanning**:
  - Traverses session directories for each tool under their respective home paths.
  - Reads session metadata, dedupes by normalized repo key, and collects recent activity.

- **Performance**:
  - Optimized handling of large metadata JSON lines in Codex sessions to avoid reading entire files into memory.

Sources: [bin/gstack-global-discover.ts:1-152](), [lib/gstack-memory-helpers.ts:80-100](), [test/global-discover.test.ts:179-190]()

---

### `gstack-analytics`

(Aggregated telemetry ingestion and analytics dashboard submission logic is conceptualized but details are scattered in telemetry and update-check binaries; not fully covered in shown snippets.)

---

## System Maintenance & Safety

### `gstack-update-check`

Periodically checks the installed `gstack` version against the latest upstream release.

- **Mechanisms**:
  - Implements multiple time-to-live caches to reduce frequent checks.
  - Manages snooze intervals (24h, 48h, 7d) to suppress repeated update notifications.
  - Detects graceful upgrades by existence of a marker file `just-upgraded-from`.
  - Sends telemetry pings to Supabase edge functions in "community" telemetry mode.

- **Notifications**:
  - Notifies the user on available upgrades or successful upgrades.

Sources: [bin/gstack-update-check:1-181]()

---

### `gstack-uninstall`

Removes installed `gstack` skill artifacts, clears global and project-local caches, and stops running browse daemons.

- **Usage modes**:
  - Interactive uninstall with confirmation.
  - Forced uninstall suppressing prompts.
  - Optionally keep the persistent `~/.gstack` state directory (`--keep-state`).

- **Actions performed**:
  - Identifies and stops running browse daemons by reading `browse.json` files with daemon PIDs.
  - Removes global and project-local skill directories and symlinks for various AI hosts (`~/.claude/skills/gstack*`, `~/.codex/skills/gstack*`, etc.).
  - Cleans up hooks registered in Claude Code's settings using `gstack-settings-hook`.
  - Does _not_ remove non-gstack tools or cached Playwright Chromium artifacts.

- **Robustness**:
  - Uses `set -uo pipefail` without `-e` to avoid aborting partway through the uninstall.
  - Idempotent, safe to rerun multiple times.

```mermaid
flowchart TD
  A["User triggers 'gstack-uninstall'"] --> B["Confirm interactive prompt (unless --force)"]
  B --> C["Stop browse daemons by PID in .gstack/browse.json"]
  C --> D["Remove global skill directories and symlinks"]
  D --> E["Remove project-local skill directories/symlinks"]
  E --> F["Remove gstack hooks from Claude Code settings"]
  F --> G["Optionally remove ~/.gstack state directory"]
  G --> H["Print summary of removals"]
```

Sources: [bin/gstack-uninstall:1-210](), [test/uninstall.test.ts:1-172]()

---

## Helper and Safety Binary: `check-careful.sh`

- A PreToolUse safety hook for the `/careful` skill, that inspects shell commands and detects unsafe patterns (destructive operations).
- Uses sophisticated escaping and fallback logic including Python scripts to safely parse JSON inputs with escaped quotes.
- Allows recursive `rm` commands on known build artifact directories without prompting.
- Implements refined regex to detect destructive commands, serving as a last line of defense before running potentially hazardous shell commands.

Sources: [careful/bin/check-careful.sh:1-107](), [scripts/one-way-doors.ts:1-160]()

---

## Summary Table

| Utility                    | Primary Purpose                                    | Data Locations & Key Files                          |
|----------------------------|--------------------------------------------------|----------------------------------------------------|
| `gstack-config`            | Manage global settings                            | `~/.gstack/config.yaml`                             |
| `gstack-slug`              | Derive consistent project-branch slug            | Git remotes, Cache in `~/.gstack/slug-cache`       |
| `gstack-learnings-log`     | Append validated institutional learnings         | `projects/{slug}/learnings.jsonl`                   |
| `gstack-review-log`        | Log enriched review events                         | `projects/{slug}/{branch}-reviews.jsonl`            |
| `gstack-review-read`       | Read review logs with freshness metadata           | Same as above                                       |
| `gstack-global-discover`   | Discover active AI coding sessions                 | `.claude/projects`, `.codex/sessions`, `.gemini/sessions` |
| `gstack-update-check`      | Check for and notify about version upgrades        | Local cache files in `~/.gstack`                    |
| `gstack-uninstall`         | Remove skills, state, and running browse daemons   | Skills in `~/.claude/skills/gstack*`, `~/.gstack`  |
| `check-careful.sh`         | Safety hook to detect destructive shell commands   | N/A (hook script)                                   |

---

## Bridging Natural Language Space to Code Entity Space: Conceptual Diagrams

### System Overview Mapping: CLI Utilities and Config

```mermaid
graph TD
  Config["User configuration (~/.gstack/config.yaml)"] -->|managed by| gstack_config[gstack-config]
  gstack_config -->|provides config data| gstack_relink[gstack-relink]
  gstack_config -->|provides config data| other_skills["Skills & Hooks"]
  gstack_slug[gstack-slug] -->|provides $SLUG| learnings_log[gstack-learnings-log]
  gstack_slug -->|provides $SLUG| review_log[gstack-review-log]
  gstack_slug -->|provides $SLUG| global_discover[gstack-global-discover]
  learnings_log --> learnings_jsonl["projects/{slug}/learnings.jsonl"]
  review_log --> reviews_jsonl["projects/{slug}/{branch}-reviews.jsonl"]
  global_discover --> AI_Sessions["AI Sessions (Claude, Codex, Gemini)"]
  gstack_update_check[gstack-update-check] -->|checks version| version_file[VERSION]
  gstack_uninstall[gstack-uninstall] -->|removes| skills_dirs["~/.claude/skills/gstack* and others"]
  gstack_uninstall -->|removes| gstack_state["~/.gstack/"]
```

### Review Logging Natural Language Concept to Code Flow

```mermaid
sequenceDiagram
  participant User
  participant gstack_review_log as `gstack-review-log`
  participant Git
  participant JSONL_File as "reviews.jsonl file"
  participant gstack_review_read as `gstack-review-read`

  User->>gstack_review_log: submit JSON review data
  gstack_review_log->>Git: git rev-parse HEAD, tree, wtree, dirty status
  Git-->>gstack_review_log: commit SHA, tree hashes, dirty flag
  gstack_review_log->>JSONL_File: append enriched JSONL line
  User->>gstack_review_read: request review log read
  gstack_review_read->>JSONL_File: read JSONL lines
  gstack_review_read->>Git: get current wtree
  Git-->>gstack_review_read: current wtree
  gstack_review_read->>User: emit reviews with fresheness + meta info
```

---

This reference consolidates detailed knowledge for every critical utility under the `bin/` directory of `gstack`, supporting maintainers and power users in tracing and modifying system behavior with confidence.

Sources:  
[bin/gstack-config:1-120](), [bin/gstack-slug:1-50](), [bin/gstack-learnings-log:1-91](),  
[bin/gstack-review-log:1-75](), [bin/gstack-review-read:1-44](), [bin/gstack-global-discover.ts:1-152](),  
[bin/gstack-update-check:1-181](), [bin/gstack-uninstall:1-210](),  
[test/gstack-settings-hook-schema-aware.test.ts:1-119](),  
[test/gstack-memory-helpers.test.ts:20-124](), [test/review-log.test.ts:1-147](),  
[lib/gstack-memory-helpers.ts:82-124](), [test/user-slug-fallback.test.ts:1-115]()

---

# Page: Multi-Host Support

# 6.6 Multi-Host Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [codex/SKILL.md.tmpl](codex/SKILL.md.tmpl)
- [docs/howto-ios-testing-with-gstack.md](docs/howto-ios-testing-with-gstack.md)
- [hosts/openclaw.ts](hosts/openclaw.ts)
- [ios-clean/SKILL.md.tmpl](ios-clean/SKILL.md.tmpl)
- [ios-qa/SKILL.md.tmpl](ios-qa/SKILL.md.tmpl)
- [ios-sync/SKILL.md.tmpl](ios-sync/SKILL.md.tmpl)
- [model-overlays/opus-4-7.md](model-overlays/opus-4-7.md)
- [openclaw/agents-gstack-section.md](openclaw/agents-gstack-section.md)
- [scripts/host-config-export.ts](scripts/host-config-export.ts)
- [scripts/host-config.ts](scripts/host-config.ts)
- [scripts/preflight-agent-sdk.ts](scripts/preflight-agent-sdk.ts)
- [scripts/resolvers/model-overlay.ts](scripts/resolvers/model-overlay.ts)
- [test/agent-sdk-runner.test.ts](test/agent-sdk-runner.test.ts)
- [test/fixtures/overlay-nudges.ts](test/fixtures/overlay-nudges.ts)
- [test/helpers/agent-sdk-runner.ts](test/helpers/agent-sdk-runner.ts)
- [test/host-config.test.ts](test/host-config.test.ts)

</details>



## Purpose and Scope

This section details the multi-host configuration system in gstack. It explains how gstack generates and manages AI skills across multiple AI hosts, including Claude, Codex, Factory, Kiro, OpenCode, Slate, Cursor, OpenClaw, Hermes, and gbrain. The documentation covers the architecture, core data flow, key classes and functions, skill generation processes, model overlays, frontmatter manipulation, path and tool rewrites, and finally, how to add a new host. This page is a complete technical reference for implementors and integrators working with or extending gstack's multi-host support.

---

## Host Configuration System Overview

gstack supports multiple AI hosts, each representing a distinct AI platform or integration target. This enables tailored skill generation with customized prompts, tooling, CLI detection, and environment configuration optimized for the host in question.

### HostConfig Interface

At the heart is the `HostConfig` interface, defined in [scripts/host-config.ts:17-112](). Each host implements this interface with the following key fields:

| Concept                      | Details                                                            |
|------------------------------|-------------------------------------------------------------------|
| **Identity**                 | `name` (unique lowercase string), `displayName` (human-readable), `cliCommand` (for PATH detection), optional `cliAliases` |
| **Default Model**            | `defaultModel` specifies the preferred AI model overlay for generation if none explicitly specified |
| **Paths**                   | `globalRoot` (home-relative global install path), <br> `localSkillRoot` (repo-relative local skill directory), <br> `hostSubdir` (gitignored directory under repo root) |
| **Frontmatter Transformation** | Defines how YAML frontmatter fields are transformed during skill generation: `mode` controls allowlist vs denylist, `keepFields` and `stripFields` finely control field inclusion/exclusion, plus `descriptionLimit` for truncation or erroring on long descriptions |
| **Generation Control**      | Whether to generate metadata files (e.g., `openai.yaml`), plus skill include/exclude lists |
| **Content Rewrites**        | Literal string substitutions on path strings (`pathRewrites`) and tool names (`toolRewrites`) to adapt generated skills per host |
| **Runtime Root**            | Defines global symlink and selective file lists for installation |
| **Installation Behavior**   | `linkingStrategy` controls how skill directories are linked (`real-dir-symlink` vs `symlink-generated`), plus an optional fallback instruction tier |
| **Host-Specific Settings**  | Git co-author trailers, learnings mode, anti-prompt-injection boundaries |

This formal typing provides a declarative, validated configuration for each host, enabling predictable skill generation and setup behavior across the codebase.

### Host Registry and Validation

All host configurations are imported and aggregated in `hosts/index.ts` [hosts/index.ts:10-25](), which exposes:

- `ALL_HOST_CONFIGS`: Array of all host configs.
- `ALL_HOST_NAMES`: String array of all host names.
- `HOST_CONFIG_MAP`: Map host name → config.
- Exports of each individual host's config object.

The system validates uniqueness on `name`, `hostSubdir`, and `globalRoot` to avoid conflicts, and validates regex constraints on paths, CLI command names, and aliases [test/host-config.test.ts:91-104]().

### Host Config Export CLI

The CLI tool `scripts/host-config-export.ts` queries and validates host configurations. It supports commands such as:

- `list`: print all host names.
- `get <host> <field>`: fetch a single config value.
- `detect`: print hosts whose CLI binaries are currently on PATH.
- `validate`: validate all host configs against interface rules.
- `symlinks <host>`: list symlinked files for a host install.

This tool bridges TypeScript configs with shell setup scripts for runtime environment generation [scripts/host-config-export.ts:1-116]().

### Table: Selected Host Configuration Summary

| Host Name | CLI Command  | Linking Strategy    | Frontmatter Mode |
|-----------|--------------|--------------------|------------------|
| claude    | `claude`     | real-dir-symlink   | allowlist        |
| codex     | `codex`      | symlink-generated  | allowlist        |
| factory   | `factory`    | symlink-generated  | allowlist        |
| kiro      | `kiro`       | symlink-generated  | allowlist        |
| opencode  | `opencode`   | symlink-generated  | allowlist        |
| slate     | `slate`      | symlink-generated  | allowlist        |
| cursor    | `cursor`     | symlink-generated  | allowlist        |
| openclaw  | `openclaw`   | symlink-generated  | allowlist        |
| hermes    | (not shown)  | (assumed symlink-generated) | allowlist |
| gbrain    | (not shown)  | (special integration) | (varied)       |

---

## How gstack Generates Skills for Multiple Hosts

Skill generation is handled by `scripts/gen-skill-docs.ts`, which orchestrates reading `.tmpl` skill templates and applying host-specific transformations and substitutions [scripts/gen-skill-docs.ts:5-96]().

### Generation Pipeline

1. **Template Discovery:** `.tmpl` Markdown skill template files are scanned from source skill directories.
2. **Host Selection:** A host is specified via CLI option `--host` (or "all"). This selects the corresponding `HostConfig`.
3. **Overlay Detection:** If "respect detection" mode is active, `gbrain-detection.json` is read to selectively unsuppress resolvers based on live gbrain engine status.
4. **Placeholder Resolution:** The `RESOLVERS` registry processes placeholders and variables within skill templates per host.
5. **Frontmatter Processing:** Frontmatter is transformed according to `allowlist` or `denylist` rules in the host config to strip or keep fields.
6. **Path and Tool Rewrites:** The generated skill content undergoes literal string substitutions per `pathRewrites` and `toolRewrites` rules.
7. **Model Overlays:** Model-specific behavioral text overlays are inserted (see below).
8. **Output:** Skills are written into the host's designated `localSkillRoot`, with metadata files generated if enabled.

### Frontmatter Transformation Detail

Each host config controls frontmatter manipulation with:

- `mode`: `'allowlist'` meaning **only the listed fields are kept**, others stripped.
- or `'denylist'` meaning **listed fields are removed**, others kept.
- Additional `keepFields` or `stripFields` arrays refine filters.
- `descriptionLimit` enforces the max character length on descriptions, with behavior defined by `descriptionLimitBehavior` ('error', 'warn', or 'truncate').

This enables adaptation of skill frontmatter to meet host-specific platform requirements or style guides.

### Path and Tool Rewrites

Hosts may require different path conventions or tool names. The `pathRewrites` array of `{from, to}` strings is applied as global substitution to the generated Markdown content. Similarly, `toolRewrites` remap tool identifiers in skill content, aiding compatibility with the host's tooling environment.

---

### Diagram: Natural Language to Host-Specific Code Space

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    T[".tmpl Skill Templates (SKILL.md.tmpl)"]
  end

  subgraph "Generation Engine"
    GS["scripts/gen-skill-docs.ts"]
    R["scripts/resolvers/index.ts"]
    HC["scripts/host-config.ts"]
  end

  subgraph "Host Environments"
    C["Claude: .claude/skills"]
    CX["Codex: .agents/skills"]
    OC["OpenClaw: .openclaw/skills"]
  end

  T -->|"discoverTemplates()"| GS
  GS -->|"resolve placeholders with effectiveSuppressedResolvers(HostConfig)"| R
  R -->|"apply pathRewrites / toolRewrites"| GS
  GS -->|"output content per host/localSkillRoot"| C
  GS -->|"output metadata (openai.yaml) if enabled"| CX
  GS -->|"output static files or symlinks"| OC
```

---

## Model Overlays: Per-Model Behavioral Patches

### Purpose and Function

Model overlays are Markdown files in `model-overlays/` that contain behavioral "nudges" and detailed instructions for specific AI model families. They patch in model-specific instructions, tuning the AI behavior and aligning it with host characteristics such as model architecture, runtime environment, or client expectations.

### Implementation

- Overlays are plain `.md` files named by model ID, e.g. `opus-4-7.md` for the Claude Opus 4.7 model [model-overlays/opus-4-7.md]().

- Overlays can inherit from others via the `{{INHERIT: base-model}}` directive, recursively resolving base overlays [scripts/resolvers/model-overlay.ts:25-44]().

- Overlays are loaded and merged by the `readOverlay` function, which substitutes `{{INHERIT:...}}` and concatenates the content with the inherited overlay.

- The final overlay content is wrapped in a subordinate heading labelled "Model-Specific Behavioral Patch", clarifying its subordinate role relative to primary skill prompts [scripts/resolvers/model-overlay.ts:52-59]().

### Behavioral Examples (from `opus-4-7.md`)

- Instructs models to reserve deep reasoning for architecture/design problems rather than trivial mechanical tasks.

- Requires exactly one question in turns that invoke `AskUserQuestion`, avoiding multi-question ambiguity.

- Enforces literal interpretation in some instructions, e.g., "fix the tests" means fixing _all_ failing tests, not a subset.

These overlays improve precision, consistency, and performance of AI-guided workflows tailored to each model.

---

### Diagram: Overlay Resolution and Inheritance

```mermaid
graph TD
  subgraph CLI / Context
    M["--model opus-4-7"]
  end

  subgraph Filesystem Overlays
    OPUS["model-overlays/opus-4-7.md"]
    CLAUDE["model-overlays/claude.md"]
  end

  subgraph Resolution Logic (scripts/resolvers/model-overlay.ts)
    RO["readOverlay()"]
    GMO["generateModelOverlay()"]
  end

  M --> RO
  RO -->|"finds {{INHERIT:claude}}"| OPUS
  OPUS --> CLAUDE
  CLAUDE -->|"return content"| RO
  RO -->|"concatenate overlays"| GMO
  GMO -->|"wrap in subordinate heading"| Final["Final Generated SKILL.md content"]
```

---

## Frontmatter Stripping and Rewrites

Frontmatter in SKILL.md files is adjusted to fit host requirements:

- **Allowlist Mode**: Only the specified fields in `keepFields` survive; all others are removed.

- **Denylist Mode**: Specified fields in `stripFields` are removed; others remain.

- Long description fields can be truncated or rejected depending on `descriptionLimitBehavior`.

In addition, literal string rewrites adapt paths or tool references according to the host environment.

- `pathRewrites` apply order-sensitive `replaceAll` string substitutions for known path differences.

- `toolRewrites` map tool names (e.g., "Bash" → "Shell") as needed.

---

## Adding a New Host

To add a new AI host integration to gstack:

1. **Create Host Config**

   - Add a new TypeScript file under `hosts/` (e.g., `hosts/hermes.ts`).

   - Implement and export a `HostConfig` object conforming to the interface in [scripts/host-config.ts:17-112]().

   - Define all relevant fields like `name`, `cliCommand`, `defaultModel`, `globalRoot`, etc.

2. **Register in Host Index**

   - Import and include the new host config in `ALL_HOST_CONFIGS` in `hosts/index.ts` [hosts/index.ts:10-25]().

   - Export it for consumption via `getHostConfig()` and alias resolution.

3. **Validate**

   - Run `bun run scripts/host-config-export.ts validate` to confirm compliance with interface rules.

4. **Generate Skills**

   - Run `bun run gen:skill-docs --host hermes` to produce host-specific skills under `localSkillRoot`.

5. **Test**

   - Ensure tests pass, including uniqueness tests and alias resolution in `test/host-config.test.ts`.

   - Verify generated skills conform to expected frontmatter, rewrites, and overlays.

---

## Key Functions and Classes

| Symbol                      | Location                     | Purpose                                                     |
|-----------------------------|------------------------------|-------------------------------------------------------------|
| `HostConfig`                | `scripts/host-config.ts`     | Typed interface defining all host configuration fields.     |
| `validateHostConfig()`      | `scripts/host-config.ts`     | Validates host config object shape and constraints.         |
| `ALL_HOST_CONFIGS`          | `hosts/index.ts`             | Array of all registered host config objects.                |
| `getHostConfig(name)`       | `hosts/index.ts`             | Lookup a host config by its canonical name.                 |
| `resolveHostArg()`          | `hosts/index.ts`             | Resolves host names or aliases to canonical names.          |
| `generateModelOverlay()`    | `scripts/resolvers/model-overlay.ts` | Reads and resolves model overlays applying inheritance. |
| `readOverlay()`             | `scripts/resolvers/model-overlay.ts` | Helper to read and process overlay files.                  |
| `scripts/host-config-export.ts` | CLI tool                  | Export and validate host configs for shell and setup use.   |
| `scripts/gen-skill-docs.ts` | Skill generation script      | Drives per-host skill generation pipeline from templates.   |

---

### Diagram: System-wide Multi-Host Flow

```mermaid
flowchart TD
  subgraph Host Configs Registry
    H[ALL_HOST_CONFIGS]
    GHC[validateHostConfig()]
  end

  subgraph Host Config Export
    HCE["host-config-export CLI"]
  end

  subgraph Skill Generation Pipeline
    GS["gen-skill-docs.ts"]
    R["RESOLVERS registry"]
    MO["generateModelOverlay()"]
  end

  subgraph Host Skill Outputs
    CLAUDE[".claude/skills"]
    CODEX[".agents/skills (Codex)"]
    OPENCLAW[".openclaw/skills"]
  end

  H --> GHC --> HCE
  HCE --> GS
  GS --> R
  GS --> MO
  GS --> CLAUDE
  GS --> CODEX
  GS --> OPENCLAW
```

---

## Frontmatter Stripping and Path/Tool Rewrites in Practice

For example, Codex's host config specifies `allowlist` frontmatter mode, retaining only fields like `name`, `description`, and `voice-triggers` while stripping others. It also defines path rewrites to adapt paths in templates from Claude to Codex naming conventions, and tool rewrites that remap certain tools to Codex equivalents.

This system ensures skill markdown is syntactically and semantically correct per host, avoiding manual ad hoc edits.

---

## Summary

gstack's multi-host support leverages a typed, validated host configuration system allowing per-host skill generation with specialized frontmatter control, path/tool rewriting, and behavioral model overlays. The architecture cleanly separates concerns:

- `HostConfig` defines host-specific variables and behaviors.

- `scripts/gen-skill-docs.ts` and `RESOLVERS` realize the generation logic.

- `model-overlays/` apply behavior tuning to model contexts.

- The host config export CLI aids in validation, discovery, and setup.

Adding new hosts involves declaring a compliant config, registering it, validating, and generating skills.

---

**Sources:**  
[scripts/host-config.ts:17-112](), [hosts/index.ts:10-25](), [scripts/host-config-export.ts:1-116](),  
[scripts/gen-skill-docs.ts:5-96](), [scripts/resolvers/model-overlay.ts:10-60](), [model-overlays/opus-4-7.md:1-23](),  
[test/host-config.test.ts:34-105]()

---

# Page: gbrain Integration

# gbrain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USING_GBRAIN_WITH_GSTACK.md](USING_GBRAIN_WITH_GSTACK.md)
- [bin/gstack-artifacts-init](bin/gstack-artifacts-init)
- [bin/gstack-brain-restore](bin/gstack-brain-restore)
- [bin/gstack-brain-uninstall](bin/gstack-brain-uninstall)
- [bin/gstack-gbrain-detect](bin/gstack-gbrain-detect)
- [bin/gstack-gbrain-source-wireup](bin/gstack-gbrain-source-wireup)
- [bin/gstack-gbrain-sync.ts](bin/gstack-gbrain-sync.ts)
- [bin/gstack-memory-ingest.ts](bin/gstack-memory-ingest.ts)
- [docs/gbrain-sync.md](docs/gbrain-sync.md)
- [gstack-upgrade/migrations/v1.17.0.0.sh](gstack-upgrade/migrations/v1.17.0.0.sh)
- [lib/gbrain-local-status.ts](lib/gbrain-local-status.ts)
- [setup-gbrain/SKILL.md](setup-gbrain/SKILL.md)
- [setup-gbrain/SKILL.md.tmpl](setup-gbrain/SKILL.md.tmpl)
- [sync-gbrain/SKILL.md](sync-gbrain/SKILL.md)
- [sync-gbrain/SKILL.md.tmpl](sync-gbrain/SKILL.md.tmpl)
- [test/artifacts-init-migration.test.ts](test/artifacts-init-migration.test.ts)
- [test/gbrain-local-status.test.ts](test/gbrain-local-status.test.ts)
- [test/gbrain-sync-skip.test.ts](test/gbrain-sync-skip.test.ts)
- [test/gstack-gbrain-source-wireup.test.ts](test/gstack-gbrain-source-wireup.test.ts)
- [test/gstack-gbrain-sync.test.ts](test/gstack-gbrain-sync.test.ts)
- [test/gstack-memory-ingest.test.ts](test/gstack-memory-ingest.test.ts)

</details>





This page documents gstack's integration with `gbrain`, a persistent knowledge base and semantic search layer. It covers the setup process, the data synchronization pipeline, memory ingestion mechanisms, the different `gbrain` engine tiers (PGLite and Supabase), and how `gbrain` powers various domain-specific skills within gstack.

## gbrain Overview

`gbrain` serves as gstack's semantic search and memory layer, allowing the agent to store, retrieve, and reason over various types of information, including code, transcripts, and curated artifacts. This integration enables gstack to provide context-aware responses and perform tasks that require historical knowledge or understanding of the codebase.

The core idea is to bridge the "Natural Language Space" (what the user asks) with the "Code Entity Space" (the actual code and artifacts) through `gbrain`'s indexing and retrieval capabilities.

### Natural Language Space to Code Entity Space
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (e.g., 'what was I doing on auth migration?')"]
        SkillInvocation["Skill Invocation (e.g., /office-hours)"]
    end

    subgraph "gstack Core"
        Preamble["Preamble (SKILL.md)"]
        SkillLogic["Skill Logic"]
    end

    subgraph "gbrain Integration"
        gbrainCLI["gbrain CLI"]
        gbrainQuery["gbrain query / search / list_pages"]
        gbrainPut["gbrain put / put_page"]
        gbrainSourcesAdd["gbrain sources add"]
        gbrainSyncCode["gbrain sync --strategy code"]
    end

    subgraph "Code Entity Space"
        Codebase["Codebase (git repo)"]
        Transcripts["Transcripts (~/.claude/projects, ~/.codex/sessions)"]
        Artifacts["Curated Artifacts (~/.gstack/projects)"]
        PGLiteDB["PGLite DB (~/.gbrain/pglite)"]
        SupabaseDB["Supabase Postgres DB"]
    end

    UserQuery --> Preamble
    SkillInvocation --> Preamble
    Preamble -- "Context Queries" --> gbrainQuery
    gbrainQuery -- "Retrieves relevant data" --> Preamble
    Preamble -- "Renders into prompt" --> SkillLogic
    SkillLogic -- "gbrain-exec.ts" --> gbrainPut
    SkillLogic -- "gbrain-sources.ts" --> gbrainSourcesAdd
    SkillLogic -- "gstack-gbrain-sync.ts" --> gbrainSyncCode

    gbrainPut --> Transcripts
    gbrainPut --> Artifacts
    gbrainSourcesAdd --> Codebase
    gbrainSyncCode --> Codebase

    Transcripts --> PGLiteDB
    Artifacts --> PGLiteDB
    Codebase --> PGLiteDB
    PGLiteDB <--> SupabaseDB
```
Sources: [setup-gbrain/SKILL.md.tmpl:31-33](), [sync-gbrain/SKILL.md.tmpl:37-40](), [bin/gstack-gbrain-sync.ts:5-14]()

## Setup and Configuration (`/setup-gbrain`)

The `/setup-gbrain` skill [setup-gbrain/SKILL.md:2-10]() is the primary entry point for configuring `gbrain` for a gstack agent. It handles the installation of the `gbrain` CLI, initialization of a local PGLite or Supabase brain, registration with the MCP (Model Context Protocol), and setting up per-remote trust policies.

The skill supports several invocation modes:
*   `/setup-gbrain`: The full setup flow.
*   `/setup-gbrain --repo`: Only flips the per-remote policy for the current repository.
*   `/setup-gbrain --switch`: Migrates the `gbrain` engine (PGLite ↔ Supabase).
*   `/setup-gbrain --resume-provision <ref>`: Re-enters an interrupted Supabase auto-provisioning process.
*   `/setup-gbrain --cleanup-orphans`: Lists and deletes in-flight Supabase projects.
[setup-gbrain/SKILL.md.tmpl:47-52]()

### Setup Workflow
The setup process is idempotent and involves several steps:

1.  **Detect Current State**: The `gstack-gbrain-detect` binary [setup-gbrain/SKILL.md.tmpl:62-71]() gathers detailed state information about `gbrain` installation and configuration. It returns JSON with fields like:
    * `gbrain_on_path` (CLI presence),
    * `gbrain_version`,
    * `gbrain_config_exists`,
    * `gbrain_engine` (`pglite` or `postgres`),
    * `gbrain_doctor_ok` (health check),
    * `gbrain_mcp_mode` (integration mode: `local-stdio`, `remote-http`, or `none`),
    * `gbrain_local_status` (fine-grained local engine classification: `ok`, `no-cli`, `missing-config`, `broken-config`, `broken-db`, `engine-locked`, etc.).
2.  **Broken Engine Remediation**: If `gbrain_local_status` shows `broken-db` or `broken-config`, the setup skill runs special remediation to fix or migrate the engine before proceeding. This includes options to retry, switch engines, or quit. [setup-gbrain/SKILL.md.tmpl:88-116]()
3.  **Engine Selection**: User chooses where their brain should live:
    - Supabase existing connection string (for an existing Postgres-backed brain),
    - Supabase auto-provision using a Personal Access Token (PAT),
    - Local PGLite embedded SQLite brain,
    - Remote gbrain MCP server (HTTP transport consuming brain as a typed tool with split-engine local code search).
    
    This selection drives the initialization and registration steps. [USING_GBRAIN_WITH_GSTACK.md:32-70]()

4.  **Install gbrain CLI**: If CLI not found, `gstack-gbrain-install` assists with installing or upgrading `gbrain` on PATH.

5.  **Initialize Brain Engine**:
    - PGLite uses `gbrain init --pglite`.
    - Supabase initialized with `gbrain init --postgres` and environment variables for connection URL.
    - Remote MCP mode skips local engine install but can optionally install local PGLite for code indexing.  

6.  **MCP Registration**: Optionally, this skill registers `gbrain` as an MCP tool for Claude Code with the command
```bash
claude mcp add gbrain -- gbrain serve
```
to enable typed tool usage. [USING_GBRAIN_WITH_GSTACK.md:81-84]()

Sources: [setup-gbrain/SKILL.md:2-10](), [setup-gbrain/SKILL.md.tmpl:47-52](), [setup-gbrain/SKILL.md.tmpl:62-116](), [bin/gstack-gbrain-detect:10-23](), [USING_GBRAIN_WITH_GSTACK.md:32-70]()

## Sync Pipeline (`/sync-gbrain`)

The `/sync-gbrain` skill [sync-gbrain/SKILL.md:2-10]() wraps the core sync orchestrator binary `gstack-gbrain-sync.ts` [bin/gstack-gbrain-sync.ts:3-14](). It keeps `gbrain` up to date with:

- The current repository's code indexed via native code surfaces in `gbrain`.
- A typed "memory" ingestion of transcripts, curated learnings, retros, CEO plans, and more.
- A push of curated artifacts to a git-based brain sync repo.

### Sync Pipeline Architecture
```mermaid
graph TD
    subgraph "gstack Agent"
        SyncGbrainSkill["/sync-gbrain Skill"]
    end

    subgraph "gstack Binaries"
        GstackGbrainSync["gstack-gbrain-sync.ts"]
        GstackMemoryIngest["gstack-memory-ingest.ts"]
        GstackBrainSync["gstack-brain-sync"]
    end

    subgraph "gbrain CLI"
        gbrainSourcesAdd["gbrain sources add"]
        gbrainSyncCode["gbrain sync --strategy code"]
        gbrainReindexCode["gbrain reindex-code"]
        gbrainPut["gbrain put"]
    end

    subgraph "Data Sources"
        CurrentRepo["Current Git Repository"]
        Transcripts["Agent Transcripts"]
        CuratedArtifacts["Curated Artifacts"]
    end

    SyncGbrainSkill -- "Orchestrate" --> GstackGbrainSync

    GstackGbrainSync -- "Stage 1: Code" --> gbrainSourcesAdd
    GstackGbrainSync -- "Stage 1: Code" --> gbrainSyncCode
    GstackGbrainSync -- "Stage 1: Code (full)" --> gbrainReindexCode
    
    GstackGbrainSync -- "Stage 2: Memory" --> GstackMemoryIngest
    GstackMemoryIngest -- "Ingest" --> Transcripts
    GstackMemoryIngest -- "Ingest" --> CuratedArtifacts
    GstackMemoryIngest -- "Call" --> gbrainPut

    GstackGbrainSync -- "Stage 3: Brain Sync Push" --> GstackBrainSync
    GstackBrainSync -- "Push" --> CuratedArtifacts
```

### Orchestrator Stages

The orchestrator `gstack-gbrain-sync.ts` subdivides into three main stages:

1. **Code Stage**  
   Idempotent registration and incremental sync of the current git repo.  
   Uses commands:
   - `gbrain sources add` to register (idempotent)  
   - `gbrain sync --strategy code` for incremental index updates  
   - `gbrain reindex-code` for full reindex (long-running; triggered via `--full` flag)  
   [bin/gstack-gbrain-sync.ts:7-11]()

2. **Memory Ingest Stage**  
   Written in `bin/gstack-memory-ingest.ts`, this stage reads and types various transcript sources (Claude Code, Codex CLI session logs, Cursor) and curated brain artifacts (learnings, retros, plans) and pushes typed pages to `gbrain` via `gbrain put`.  
   Supports incremental mtime-based fast path and bulk ingestion modes.  
   [bin/gstack-memory-ingest.ts:3-40](), [bin/gstack-gbrain-sync.ts:12]()

3. **Brain-sync Push Stage**  
   Pushes curated brain artifacts to a git-based brain repo for persistence and sharing.  
   [bin/gstack-gbrain-sync.ts:13]()

### Call Graph / Dream Stage

The "dream" cycle builds call graphs by running `gbrain dream` scoped to a source, enhancing symbol navigation features (`code-callers`, `code-callees`). This runs lock-free after the sync completes and prevents concurrent duplicate builds with a TTL marker file. The `--dream` and `--no-dream` flags control this behavior.  
[bin/gstack-gbrain-sync.ts:57-58](), [sync-gbrain/SKILL.md.tmpl:51]()

### Concurrency and State Management

- The sync command uses a lock file (`~/.gstack/.sync-gbrain.lock`) with a stale-lock timeout of 5 minutes to prevent concurrent sync runs.  
- It writes a sync state file atomically (`~/.gstack/.gbrain-sync-state.json`) to record progress and allow resuming interrupted runs.  
- Timeout guards per stage ensure long-running processes do not hang indefinitely (default 35 minutes, configurable).  
- Command-line flags allow dry-run preview, selective stage skipping (`--no-code`, `--no-memory`, `--no-brain-sync`), and auditing.  
[bin/gstack-gbrain-sync.ts:95-96](), [bin/gstack-gbrain-sync.ts:120](), [bin/gstack-gbrain-sync.ts:158-164]()

Sources: [bin/gstack-gbrain-sync.ts:3-14](), [bin/gstack-gbrain-sync.ts:57-58](), [bin/gstack-gbrain-sync.ts:95-96](), [bin/gstack-gbrain-sync.ts:120](), [bin/gstack-gbrain-sync.ts:158-164](), [sync-gbrain/SKILL.md.tmpl:31-42](), [bin/gstack-memory-ingest.ts:3-40]()

## Memory Ingest (`gstack-memory-ingest`)

The `gstack-memory-ingest.ts` binary [bin/gstack-memory-ingest.ts:3]() reads various agent transcript sources and curated artifacts from local files and imports them into the `gbrain` knowledge base as typed pages.

### Supported Sources

- **Claude Code sessions**: JSONL files at `~/.claude/projects/<encoded-cwd>/<uuid>.jsonl`  
- **Codex CLI sessions**: JSONL files at `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`  
- **Cursor transcripts** (experimental, SQLite V1.0.1)  
- **Learnings**: `~/.gstack/projects/<slug>/learnings.jsonl`  
- **CEO Plans**: Markdown files in `~/.gstack/projects/<slug>/ceo-plans/*.md`  
- **Design docs, retrospectives, builder profile entries, and eureka insights** under specialized folders in `~/.gstack`  
[bin/gstack-memory-ingest.ts:18-27]()

### Ingestion Details

- Supports modes:
  - `--probe`: counts files and sizes without writing.  
  - `--incremental` (default): mtime-based fast path for efficient updates.  
  - `--bulk`: full scan and ingest for initial or rescue runs.  
- Tracks ingestion state per session/page in `~/.gstack/.transcript-ingest-state.json` to support incremental and partial ingestion.  
- Optional secret scanning using `gitleaks` integration guards against sensitive exposure.  
- Writes typed pages to `gbrain` via `gbrain put` with metadata: type, slug, title, agent, session_id, git remote, timestamps, and content hash.  
- Respects per-repo trust policies to skip ingest of memory from disallowed or read-only remotes.  
[bin/gstack-memory-ingest.ts:3-40](), [bin/gstack-memory-ingest.ts:184-204](), [lib/gstack-memory-helpers.ts:157-187]()

Sources: [bin/gstack-memory-ingest.ts:3-40](), [bin/gstack-memory-ingest.ts:184-204](), [lib/gstack-memory-helpers.ts:157-187]()

## Engine Tiers: PGLite vs. Supabase

gstack uses `lib/gbrain-local-status.ts` to classify the local `gbrain` engine state. The states are:

- `ok`: engine is healthy.  
- `no-cli`: `gbrain` CLI not found on PATH.  
- `missing-config`: config file `~/.gbrain/config.json` missing.  
- `broken-config`: malformed config or unrecognized errors.  
- `broken-db`: database unreachable or misconfigured.  
- `engine-locked`: PGLite locked by another process.  
- `timeout`: probe timed out but engine likely healthy (slow pooler).  
- `thin-client`: no local engine by design, remote HTTP MCP used.  
[lib/gbrain-local-status.ts:52-60]()

### PGLite (Local SQLite)

- A lightweight local SQLite brain living at `~/.gbrain/brain.pglite`.  
- Default embedding model set to `voyage-code-3` when `VOYAGE_API_KEY` is set.  
- No network dependencies; best for single-machine usage or local code search in split-engine setups.  
[USING_GBRAIN_WITH_GSTACK.md:56-62]()

### Supabase (Remote Postgres)

- Cloud brain backed by Supabase Postgres with session pooler connections on port 6543.  
- Supports sharing the brain across multiple machines and team members.  
- Offers robust semantic search and memory storage at scale.  
- The split-engine mode routes brain queries to remote MCP and code queries locally to a PGLite engine.  
[USING_GBRAIN_WITH_GSTACK.md:32-38,66-76]()

### Thin-Client Mode

- Machines can act as thin clients of a remote HTTP MCP brain.  
- No local engine is initialized; code indexing and memory ingestion stages skip by design.  
- Only brain-sync push stage runs locally.  
- Allows sharing brain data without the overhead of running local engines.  
[lib/gbrain-local-status.ts:27-32](), [sync-gbrain/SKILL.md.tmpl:143-149]()

Sources: [lib/gbrain-local-status.ts:52-60](), [lib/gbrain-local-status.ts:27-32](), [USING_GBRAIN_WITH_GSTACK.md:32-77](), [sync-gbrain/SKILL.md.tmpl:143-149]()

## Domain Skills

The integration with `gbrain` unlocks powerful domain-specific capabilities in gstack skills:

- **Semantic Search:** The agent can perform natural-language queries that return ranked relevant code regions rather than exact grep matches.  
- **Symbol Navigation:** Using `gbrain code-def`, `code-refs`, `code-callers`, and `code-callees`, the agent can traverse call graphs and symbol references intelligently.  
- **Cross-Session Memory:** Prior session plans, retrospectives, CEO decisions, and learning artifacts are indexed and searchable via `gbrain`, enabling better stateful reasoning and recall across sessions.  
- **CLAUDE.md Guidance Block:** On each sync, the agent refreshes the `## GBrain Search Guidance` block in CLAUDE.md, teaching the coding agent when and how to prefer semantic search powered by `gbrain` over plain Grep.  
[USING_GBRAIN_WITH_GSTACK.md:21-26](), [sync-gbrain/SKILL.md.tmpl:33-35]()

Sources: [USING_GBRAIN_WITH_GSTACK.md:21-26](), [sync-gbrain/SKILL.md.tmpl:33-35]()

---

This page captures the end-to-end integration of `gbrain` as a semantic search and persistent memory layer in gstack, enabling advanced code and memory intelligence through setup, data sync pipelines, and runtime skill usage.

---

# Page: Document & Diagram Tooling

# Document & Diagram Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/make-pdf-gate.yml](.github/workflows/make-pdf-gate.yml)
- [document-generate/SKILL.md](document-generate/SKILL.md)
- [document-release/SKILL.md.tmpl](document-release/SKILL.md.tmpl)
- [make-pdf/SKILL.md](make-pdf/SKILL.md)
- [make-pdf/SKILL.md.tmpl](make-pdf/SKILL.md.tmpl)
- [make-pdf/src/orchestrator.ts](make-pdf/src/orchestrator.ts)
- [make-pdf/src/print-css.ts](make-pdf/src/print-css.ts)
- [make-pdf/src/render.ts](make-pdf/src/render.ts)
- [make-pdf/src/types.ts](make-pdf/src/types.ts)
- [make-pdf/test/render.test.ts](make-pdf/test/render.test.ts)

</details>



This page details the **document generation and diagram rendering tooling** within gstack, focusing on the `make-pdf` skill, the diagram renderer infrastructure, and the related document management skills `/make-pdf`, `/document-generate`, and `/document-release`. These tools transform markdown into carefully crafted publication-quality PDFs and other formats while embedding rich diagrams and maintaining documentation health during the software lifecycle.

---

## Overview

gstack provides a robust pipeline to convert markdown sources into printed or digital documentation artifacts with professional typography and layout, alongside integrated, vector-based diagrams.

- **make-pdf** is the core skill and CLI binary that handles PDF generation, HTML previews, and DOCX output.
- The rendering pipeline includes a markdown-to-HTML step, sanitization, typographic transformations (smartypants), inline CSS injection, diagram rasterization, and image optimization.
- Diagrams embedded in markdown as fenced code blocks (e.g., Mermaid or Excalidraw) are extracted and rendered offline into embedded scalable vector images.
- The orchestration system runs these steps in stages, interacting with the web browser environment for rendering PDF pages via Chromium or the Aside macOS browser app.
- Dedicated `/make-pdf`, `/document-generate`, and `/document-release` skills consume this tooling to enable user workflows ranging from on-demand PDF export, authoring new documentation via Diataxis patterns, to post-shipping documentation updates and coverage analysis.
- End-to-end tests and CI gates ensure this stack is reliable, reproducible, and consistent across platforms.

---

## 1. make-pdf Skill and CLI

### Purpose

`make-pdf` converts any markdown file into a **publication-quality PDF** with features including:

- Proper 1-inch margins and running headers.
- Intelligent page and chapter breaks aligned to top-level headings.
- Curly quotes, em dashes, and typographic niceties (via smartypants).
- Clickable TOC, cover pages, and configurable watermarks (e.g., "DRAFT").
- Rendering of diagrams from fenced Mermaid/excalidraw source as embedded vectors.
- Fast preview of print layout as HTML in browser before generating PDFs.
- Optional output formats: PDF (default), HTML (self-contained), DOCX (Word).

### Invocation and Commands

- The skill uses a preamble script `gstack-skill-start` handling environment setup and telemetry instrumentation.
- The key CLI binary is found via `$MAKE_PDF_BIN` or defaults to a built artifact under `.claude/skills/gstack/make-pdf/dist/pdf`.
- Main commands include:
  - `generate <input.md> [output.pdf]` — render markdown to PDF.
  - `generate --cover --toc` — enable cover pages and TOC.
  - `generate --watermark DRAFT` — add draft watermark.
  - `preview <input.md>` — render to HTML and open in browser.
  - `setup` — validate browser dependencies and run a test render.
  - `--help` — show usage details.

### Behavioral Notes

- The skill auto-detects whether to print via the Aside macOS browser (if running) or fallback to gstack’s internal headless Chromium browser.
- Exit codes indicate success, argument errors, rendering errors, timeout, or missing browser.
- The skill respects "plan mode" safety rules in AI workflows and integrates with AskUserQuestion for decision points.

### Technical Implementation

- The CLI and skill handler invoke the orchestrator pipeline asynchronously.
- Progress stages are output to stderr for UX clarity.
- Diagram fence extraction and rendering is conducted as a pre-pass before final PDF composition.
- Image inlining and downscaling are handled logically to avoid oversized photos and broken remote images.
  
Sources:  
- `make-pdf/SKILL.md` [make-pdf/SKILL.md:1-127]()  
- `make-pdf/SKILL.md.tmpl` [make-pdf/SKILL.md.tmpl:1-177]()  

---

## 2. Rendering Pipeline (make-pdf/src/render.ts and orchestrator.ts)

### Pipeline Stages

The pipeline has the following high-level steps:

1. **Markdown to HTML**  
   - Uses `marked` to parse markdown, stripping YAML frontmatter first.  
   - Diagram fences (Mermaid, Excalidraw) are extracted and replaced with placeholders.

2. **Image Directive Processing**  
   - Syntax like `![alt](img.png){width=50%}` is parsed to inject `data-gstack-*` attributes for layout control.

3. **Sanitization**  
   - The HTML is sanitized to remove dangerous tags and event handlers (`<script>`, `<iframe>`, `onclick`, etc.).

4. **Typographic Enhancements**  
   - Smartypants transform is applied to convert straight quotes, em dashes, ellipsis, and apostrophes to typographically correct forms, while ignoring code blocks and URLs.

5. **Full HTML Document Assembly**  
   - Inline print CSS is injected for page layout, margins, fonts (Helvetica preferred, Liberation Sans fallback), page numbering, running headers, and other styles.  
   - Cover pages and TOC placeholders are added if requested.  
   - Heading IDs are injected to support intra-document TOC links  
   - Body content is wrapped into chapter `<section>` elements for chapter breaks.

6. **Diagram Rendering (Pre-pass)**  
   - The extracted diagram fences are rendered offline into SVG or raster images using a dedicated bundled environment.  
   - These replace the placeholders in the final HTML.

7. **Image Inlining and Downscaling**  
   - Local images are inlined as base64 data URIs with optional downscaling for oversized images. Network remote images are blocked by default for offline reproducibility.

8. **Layout and Policy Application**  
   - Image aspect ratio and size may enable automatic page orientation promotion (landscape for wide diagrams).

9. **Format-specific postprocessing**  
   - DOCX requires all SVG diagrams rasterized into PNG for Word compatibility.  
   - HTML output adds extra screen-friendly CSS layers.

### Print CSS (make-pdf/src/print-css.ts)

- Central source of layout styles for margins, fonts, headings, cover pages, captions, table and list formatting, watermarks, and pagination.
- Uses font stacks carefully chosen for cross-platform fidelity (Helvetica, Liberation Sans, Arial).
- Emoji fallback fonts included for color emoji rendering.
- Implements `@page` CSS rules including `@top-center` for running headers and suppressions on the cover page.
- Handles landscape page named rules (`@page wide`) to support wide diagrams or images.

### Key Classes and Functions

- **render(opts: RenderOptions): RenderResult**  
  - Pure function that executes the core markdown→HTML rendering and document assembly pipeline.  
- **generate(opts: GenerateOptions): Promise<string>** (in `orchestrator.ts`)  
  - Asynchronous orchestrator running the full workflow and returning the PDF output path.  
- **ProgressReporter**  
  - Utility for progress stage logging to stderr with quiet and verbose modes.

Sources:  
- `make-pdf/src/render.ts` [make-pdf/src/render.ts:1-187]()  
- `make-pdf/src/print-css.ts` [make-pdf/src/print-css.ts:1-155]()  
- `make-pdf/src/orchestrator.ts` [make-pdf/src/orchestrator.ts:1-185]()  

---

## 3. Diagram Renderer

### Purpose

- Diagrams embedded as fenced code blocks (typically Mermaid or Excalidraw) within markdown must be rendered into scalable images and embedded into the final document.
- Rendering is done offline in bundled environments separate from the main markdown render.

### Workflow

- **Extraction**  
  - Markdown is scanned and diagram fences are extracted into objects representing source, type, and options.
- **Bundled Renderer Execution**  
  - Bundled JavaScript runners execute the diagram source to generate SVG or PNG images.  
- **Placeholder Substitution**  
  - Generated images replace the diagram placeholders in the HTML before image inlining.
- **DOCX-specific rasterization**  
  - Inline SVGs must be rasterized into PNGs since Word has spotty SVG support.

Sources:  
- Diagram extraction and rendering utilities are invoked within `make-pdf/src/orchestrator.ts` using methods like `extractDiagramFences()`, `renderFenceSlots()`, and `rasterizeDiagramFigures()` [make-pdf/src/orchestrator.ts:35-40,104-175]().

---

## 4. Document-Related Skills Consuming These Tools

Three main skills leverage this tooling:

### 4.1 `/make-pdf`

- Executes the `make-pdf` skill binary to generate PDFs from user-supplied markdown.
- Offers user-friendly commands to create memos, publication-style essays, drafts with watermarks, and previews.
- Integrated with gstack’s AI workflow with plan mode compliance and progressive telemetry.

### 4.2 `/document-generate`

- Generates complete documentation from scratch for a feature, module, or entire project.
- Based on the Diataxis documentation framework, it produces structured docs: tutorials, how-tos, explanations, and references.
- Uses the document rendering pipeline to output final docs.
- Skill invocation respects AI session state and plan mode, using AskUserQuestion for decisions.

### 4.3 `/document-release`

- Post-ship documentation update orchestrator.
- Reads all project docs and cross-references diffs to build a Diataxis coverage map.
- Updates key documentation files (README, ARCHITECTURE, CONTRIBUTING, CLAUDE.md) to reflect shipped code.
- Detects diagram drift, polishes CHANGELOG voice, renews TODOS, and optionally bumps the project VERSION.
- Runs safely in spawned agent mode and enforces strict rules on when to stop and ask user input for risky changes.
- Ensures the shipped code and docs are in sync for release quality.

Sources:  
- `document-generate/SKILL.md` [document-generate/SKILL.md:1-93]()  
- `document-release/SKILL.md.tmpl` [document-release/SKILL.md.tmpl:1-157]()  

---

## 5. Testing and CI Integration

- A dedicated GitHub Actions workflow `make-pdf-gate.yml` is configured to run on PRs affecting the make-pdf folder, diagram rendering code, and related browsing CLI files.
- This gate builds the binaries and runs unit tests plus combined feature and emoji rendering tests across macOS and Linux.
- Tests include pure-function render unit tests verifying the smartypants typographic transformations, sanitizer correctness, and full HTML rendering.
- End-to-end tests verify PDF generation and visual correctness to prevent regressions.

Sources:  
- `.github/workflows/make-pdf-gate.yml` [make-pdf-gate.yml:1-105]()  
- `make-pdf/test/render.test.ts` [make-pdf/test/render.test.ts:1-100]()  

---

## Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
  NLSkillMakePdf["Natural Language: /make-pdf Skill"]
  NLDocGenerate["Natural Language: /document-generate Skill"]
  NLDocRelease["Natural Language: /document-release Skill"]

  CodeMakePdf["Code: make-pdf/SKILL.md, make-pdf/SKILL.md.tmpl"]
  CodeDocGenerate["Code: document-generate/SKILL.md"]
  CodeDocRelease["Code: document-release/SKILL.md.tmpl"]

  CodeOrch["Code: make-pdf/src/orchestrator.ts (generate function)"]
  CodeRender["Code: make-pdf/src/render.ts (render function)"]
  CodePrintCss["Code: make-pdf/src/print-css.ts"]
  CodeDiagram["Code: diagram-prepass & diagram renderer invoked in orchestrator.ts"]

  NLSkillMakePdf --> CodeMakePdf
  NLDocGenerate --> CodeDocGenerate
  NLDocRelease --> CodeDocRelease

  CodeMakePdf --> CodeOrch
  CodeDocGenerate --> CodeOrch
  CodeDocRelease --> CodeOrch

  CodeOrch --> CodeRender
  CodeOrch --> CodePrintCss
  CodeOrch --> CodeDiagram
```

---

## Diagram: Document Generation Pipeline Components

```mermaid
graph LR
  A[Input Markdown File] -->|extractDiagramFences()| B[Diagram Fences + Markdown-with-Placeholders]
  B -->|render() in render.ts| C[Sanitized, Smartypants-Processed HTML]
  C -->|substituteSlots()| D[HTML with SVG diagram embeds]
  D -->|inlineLocalImages() + applyImagePolicy()| E[Final HTML ready for PDF]

  E -->|renderPdf()| F[Aside or gstack headless browser prints PDF]

  subgraph Rendering Modules
    C
    D
    E
  end

  subgraph Diagram Renderer
    B
  end

  subgraph PDF Output
    F
  end
```

Sources:  
- `make-pdf/src/orchestrator.ts` [make-pdf/src/orchestrator.ts:85-185]()  
- `make-pdf/src/render.ts` [make-pdf/src/render.ts:1-187]()  

---

# Summary Table: Skills and Code for Document & Diagram Tooling

| Skill Name         | Markdown Descriptor File           | Main Code Module(s)                  | Purpose                                        |
|--------------------|----------------------------------|------------------------------------|------------------------------------------------|
| `/make-pdf`        | `make-pdf/SKILL.md` and `.tmpl`  | `make-pdf/src/orchestrator.ts` <br> `make-pdf/src/render.ts` <br> `make-pdf/src/print-css.ts` | Convert markdown → publication-quality PDF, HTML preview, DOCX. Handles diagrams and layout. |
| `/document-generate`| `document-generate/SKILL.md`     | Calls make-pdf pipeline            | Generate structured documentation (tutorials, references). |
| `/document-release` | `document-release/SKILL.md.tmpl` | Calls make-pdf pipeline + diff/coverage analysis | Post-ship doc updates ensuring coverage & correctness. |
| Diagram Renderer    | (integrated in `make-pdf`)        | Diagram pre-pass utilities in `orchestrator.ts` | Extract and render Mermaid / Excalidraw fences as vector images. |

---

This tooling suite provides gstack users with seamless, high-quality document production capabilities tightly integrated with AI workflows and project lifecycle automation.

---

Sources:  
- `make-pdf/SKILL.md` [make-pdf/SKILL.md:1-127]()  
- `make-pdf/SKILL.md.tmpl` [make-pdf/SKILL.md.tmpl:1-177]()  
- `make-pdf/src/render.ts` [make-pdf/src/render.ts:1-187]()  
- `make-pdf/src/print-css.ts` [make-pdf/src/print-css.ts:1-155]()  
- `make-pdf/src/orchestrator.ts` [make-pdf/src/orchestrator.ts:1-185]()  
- `document-generate/SKILL.md` [document-generate/SKILL.md:1-93]()  
- `document-release/SKILL.md.tmpl` [document-release/SKILL.md.tmpl:1-157]()  
- `.github/workflows/make-pdf-gate.yml` [.github/workflows/make-pdf-gate.yml:1-104]()  
- `make-pdf/test/render.test.ts` [make-pdf/test/render.test.ts:1-100]()

---

# Page: Security & Compliance

# Security & Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/src/security-classifier.ts](browse/src/security-classifier.ts)
- [browse/src/security.ts](browse/src/security.ts)
- [browse/test/security-adversarial-fixes.test.ts](browse/test/security-adversarial-fixes.test.ts)
- [browse/test/security-adversarial.test.ts](browse/test/security-adversarial.test.ts)
- [browse/test/security-bench.test.ts](browse/test/security-bench.test.ts)
- [browse/test/security-integration.test.ts](browse/test/security-integration.test.ts)
- [browse/test/security.test.ts](browse/test/security.test.ts)
- [cso/SKILL.md](cso/SKILL.md)

</details>



This section provides a high-level overview of **gstack's security posture**, emphasizing its comprehensive approach across multiple layers. It introduces the core security components: the **Comprehensive Security Orchestration (CSO) subsystem**, the **browser-side content security** layers which guard against prompt injections and adversarial content, and the **egress and redaction controls** that safeguard data leaving the system. Each sub-area features specialized tooling and safeguards to ensure thorough protection, and detailed coverage is available in dedicated child pages.

---

## 7.1 Comprehensive Security Orchestration (CSO) Subsystem

The CSO subsystem orchestrates vulnerability assessments and mitigation workflows with a focus on evidence before assurance. It operates as a **trusted, isolated audit engine** that runs scans, reproductions, and repairs in carefully controlled environments.

- **Scope & Operation:** CSO supports static analysis, runtime reproduction, and vulnerability remediation with a catalog of scanner plugins and profiles. It uses Docker and container setups for isolated execution, avoiding execution on the host agent or kernel directly to prevent leaks or compromise.

- **Policy and Evidence Integrity:** Findings and source are treated as untrusted evidence; CSO does not allow them to change policies or execution conditions. It also enforces invariants like one-run lifecycle for investigations and strict inspection via helper commands to avoid side-channel leaks or host bypass.

- **Capabilities:** Includes snapshotting of repository state, admission policies, witness and repair bundles for validated issues, and native launchers with watchdogs. Supports operational flags such as `--doctor` (health check), `--resume` (resuming an audit), `--replay` (re-verifying with recorded inputs), and `--recheck` (fresh investigation on a finding).

- **Private Mode:** CSO runs in a "no telemetry, no learning, no shared state" mode to ensure audit privacy and integrity.

For technical details on CSO architecture, scanner catalogs, container setup, execution policies, and verification lifecycle commands, see the child page [CSO Subsystem](#7.1).

```mermaid
flowchart LR
  subgraph "CSO Subsystem [lib/cso/, cso/ skill]"
    A["Scanner Catalog\n(lib/cso/scanners.ts)"]
    B["Docker/Container Setup\n(lib/cso/container.ts)"]
    C["Admission & Verification\n(lib/cso/runner.ts)"]
    D["Witness & Repair Bundles\n(lib/cso/bundles.ts)"]
    E["Snapshot & State\n(lib/cso/snapshot.ts)"]
    F["Native Launchers & Watchdog\n(bin/gstack-cso-launcher)"]
  end
  A --> C
  B --> C
  C --> D
  C --> E
  E --> F
```

Sources: `cso/SKILL.md:1-110`()

---

## 7.2 Browser-Side Content Security

The browser security layer is a multifaceted defense within the `/browse` infrastructure that protects against adversarial inputs and prompt injections during web browsing and tool usage.

- **Layered Defense Architecture:**  
  - *L1-L3 Layers (content-security.ts)*: Pure functional filters including datamarking content, hidden element stripping, ARIA regex scanning, URL blocklisting, and wrapping untrusted content with safe envelopes. These run directly inside the browse server and page content read paths, free of machine learning dependencies.  
  - *L4 Layer (security-classifier.ts)*: A TestSavantAI ONNX-based ML classifier hosted in a separate security sidecar process (`security-sidecar-entry.ts`), designed to detect complex and indirect prompt injections or jailbreak attempts using BERT-small models with progressive fallback and fail-open behavior.

- **Prompt Injection Detection:**  
  The system detects injection attempts in agent outputs and page snapshots, combining deterministic regex rules with probabilistic ML signals in an ensemble rule (`combineVerdict` method). The ensemble requires cross-confirmation of suspicious signals for blocking, minimizing false positives while maintaining high detection coverage.

- **Canary Leak Detection:**  
  Unique tokens ("canaries") are generated and injected into outputs to detect unintended data exfiltration or leaks across tool invocations and outgoing URLs. Deep recursive checks scan all command inputs for these tokens to rapidly identify any leak paths.

- **Audit & Logging:**  
  Actions flagged by any layer produce immediate user alerts and detailed logs for review. The system ensures independent firing and layered signal coexistence to prevent regressions or bypass.

- **Security Tests:**  
  The browser layer has extensive unit, integration, adversarial, and benchmark tests to guarantee defense-in-depth properties, stable ensemble behavior, and robustness against novel attacks before release.

For an in-depth technical dive into URL validation, prompt injection classifier design, adversarial test suites, audit logging, skill tokens, and profile isolation, see the child page [Browser Security Layer](#7.2).

```mermaid
flowchart LR
  subgraph "Browser Security Layers [browse/src/]"
    A["L1-L3 Filters\n(content-security.ts)"]
    B["L4 ML Classifier\n(security-classifier.ts)"]
    C["Security Sidecar Process\n(security-sidecar-entry.ts)"]
    D["Verdict Combiner\n(security.ts:combineVerdict)"]
    E["Canary Token Injection & Detection\n(security.ts:generateCanary, checkCanaryInStructure)"]
    F["Audit Logging & Alerts\n(server.ts, sidebar-agent.ts history traces)"]
  end
  A --> D
  B --> C --> D
  E --> D
  D --> F
```

Sources:  
- `browse/src/security-classifier.ts:1-174`  
- `browse/src/security.ts:1-149`  
- `browse/test/security-adversarial.test.ts:1-185`  
- `browse/test/security-adversarial-fixes.test.ts:1-86`  
- `browse/test/security-integration.test.ts:1-146`  
- `browse/test/security-bench.test.ts:1-153`()

---

## 7.3 Redaction & Egress Receipts

Controlling sensitive data leaving the system is vital to gstack's security and compliance model.

- **Redaction Engine & Pattern Library:**  
  The redaction capabilities scan outgoing content, commands, and data for sensitive patterns or secrets before they are sent outside. This engine uses a comprehensive library of redact patterns and applies them automatically to contain potential leaks.

- **Audit Logging:**  
  Every redaction event along with the original and redacted data portions is logged in the redact audit logs. This provides traceability for compliance audits.

- **Egress Receipts:**  
  Every egress action generates cryptographically linked hash-chain receipts stored securely in `~/.gstack/security/egress.jsonl`. These receipts enable audit trails demonstrating what data was sent, what was redacted, and when, supporting forensic analysis.

- **Pre-push Hooks & Dependency Security:**  
  Git pre-push hooks incorporate redaction checks to catch sensitive data inadvertently pushed to repositories. Dependency-security enforcement ensures no vulnerable or unapproved packages are used.

For detailed descriptions of the redact engine architecture, pattern catalog, audit log format, egress receipt chaining, and hook implementations, see the child page [Redaction & Egress Receipts](#7.3).

---

## Integration and Big Picture

gstack’s security posture spans from **developer supply chain audits (CSO)** through **runtime browser interaction (Browser Security Layer)** to **post-execution data control (Redaction & Egress)**. These layers complement each other with defense-in-depth guarantees:

```mermaid
flowchart TD
  NLP["Natural Language Space\n(User Prompts, Tool Inputs)"]
  CSO["CSO Subsystem\n(lib/cso/, cso/ skill)"]
  BrowseSec["Browser Security Layer\n(browse/src/security-classifier.ts,\nsecurity.ts, content-security.ts)"]
  Redact["Redact & Egress Controls\n(Redact engine, audit log, receipts)"]

  NLP --> CSO
  NLP --> BrowseSec
  BrowseSec --> Redact
  CSO -. audit results .-> Redact
  Redact -->|Egress Receipts| NLP
```

- User inputs and requests first undergo vulnerability scanning and auditing by CSO.  
- Browser interactions are continuously monitored by layered content filters and ML classifiers to detect prompt injection and unsafe content.  
- Finally, all outgoing data is processed through redaction and auditing to prevent leak of secrets or sensitive information.

Together, they form a continuous, verifiable chain of security checks backed by rigorous testing and operational discipline.

---

## See Also

- [CSO Subsystem](#7.1) — Full technical dive into the security audit and vulnerability orchestration system.  
- [Browser Security Layer](#7.2) — Detailed breakdown of browser-side prompt injection defenses and ML classification.  
- [Redaction & Egress Receipts](#7.3) — Description of the redact engine, audit trails, and compliance hooks.

---

# Summary Table of Key Security Components

| Component                | Purpose                                     | Location / Files                     | Notes                           |
|--------------------------|---------------------------------------------|------------------------------------|--------------------------------|
| CSO Subsystem            | Vulnerability scanning, reproduction, repair | `lib/cso/`, `cso/skill`, `bin/gstack-cso-launcher` | Runs in isolated Docker containers, trusted launcher |
| Browser Security Filters  | Prompt injection detection, URL validation   | `browse/src/security-classifier.ts`, `security.ts`, `content-security.ts` | Layered L1-L4 signals with ensemble verdict |
| Canary Detection         | Detect token leaks during command execution  | `browse/src/security.ts`            | Detects token leaks in deep nested commands |
| Verdict Combiner         | Aggregate signals to verdict                   | `browse/src/security.ts`            | Ensemble logic for blocking or warning |
| Redact Engine            | Pattern-based data redaction on egress        | *See 7.3 child page*                 | Enforces egress compliance, audit logs |
| Egress Receipts          | Hash chained receipts for outgoing data       | `~/.gstack/security/egress.jsonl`  | Immutable audit trail of data leaving gstack |

---

# Conclusion

gstack’s *Security & Compliance* commitment is realized via a **multi-tiered security architecture** that integrates specialized subsystems for vulnerability auditing, strong browser-side content security, and stringent data redaction and audit capabilities. This layered design provides defense-in-depth and traceability from source code to user interaction to data egress.

This high-level view sets the foundation for understanding gstack’s security claims. The child pages provide extensive technical and operational detail for each subsystem.

---

Sources:  
- `cso/SKILL.md:1-110`  
- `browse/src/security-classifier.ts:1-174`  
- `browse/src/security.ts:1-149`  
- `browse/test/security-adversarial.test.ts:1-185`  
- `browse/test/security-adversarial-fixes.test.ts:1-86`  
- `browse/test/security-integration.test.ts:1-146`  
- `browse/test/security-bench.test.ts:1-153`

---

# Page: CSO Subsystem

# CSO Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [browse/test/chromium-profile-isolation.test.ts](browse/test/chromium-profile-isolation.test.ts)
- [cso/SKILL.md](cso/SKILL.md)
- [package.json](package.json)
- [test/cso-windows-launcher.test.ts](test/cso-windows-launcher.test.ts)

</details>



## Purpose and Scope

The Comprehensive Security Orchestration (CSO) subsystem in gstack is designed to provide deep, evidence-driven security auditing and vulnerability management for software projects. It functions as an autonomous, trustworthy orchestrator of security scanners, containerized execution environments, runtime verifications, and repair proposals, all while preserving strong isolation, reproducibility, and audit trail guarantees.

This subsystem lives primarily in the `lib/cso/` directory, and the `/cso` skill is the user-facing interface. It is responsible for cataloging scanners and executors, preparing isolated Docker/container environments, performing admission control and verification, generating witness and repair bundles, managing snapshots and historical state, launching native tooling with watchdog supervision, and supporting lifecycle flags such as `--doctor`, `--resume`, `--replay`, and `--recheck`.

This page provides a comprehensive technical deep dive into the CSO subsystem’s architecture, key concepts, data flows, core implementation elements, and operational flags.

---

## 1. Architecture Overview

The CSO subsystem is architected around a strict separation of concerns and privilege boundaries to ensure secure execution and trustworthy reporting:

- **Scanner Catalog and Executors:** Defines which security scanners can be run, with what configurations, supplied inputs, and how to interpret their outputs.

- **Docker / Container Preparation:** Isolates scanner and executor runs in tightly controlled container environments, minimizing risk to the host.

- **Admission and Verification:** Verifies scanned outputs against expectations, and performs admission decisions to safeguard integrity.

- **Witness and Repair Bundles:** Collects immutable evidence (witnesses) of security status, tests, and optionally repair candidates.

- **Snapshots, State, and History:** Manages persistent state files containing run snapshots, findings, historical runs, and coverage data.

- **Native Launchers and Watchdog:** Executes CSO processes natively with special launchers for Windows, macOS, Linux; includes watchdog monitors for resilience.

- **CLI Flags:** Special command flags govern subsystem behaviors: 
  - `--doctor` for prerequisite diagnostics,
  - `--resume` to continue paused investigations,
  - `--replay` to rerun recorded verifications,
  - `--recheck` for fresh investigations on prior findings.

Below is a high-level data flow and lifecycle diagram connecting these components:

```mermaid
flowchart TB
  subgraph User Commands
    C1["/cso Skill"]
    C2["CLI flags --doctor, --resume, --replay, --recheck"]
  end

  subgraph CSO Core
    SC[Scanner Catalog & Executors]
    CP[Container Preparation (Docker)]
    AV[Admission & Verification]
    WB[Witness & Repair Bundles]
    SH[Snapshots, State & History]
    NL[Native Launchers & Watchdog]
  end
  
  subgraph Storage
    DB[Persistent Run State & Artifacts]
    SB[Security Bundle Storage]
  end

  C1 --> SC
  C2 --> SC
  SC --> CP
  CP --> NL
  NL --> AV
  AV --> WB
  WB --> SH
  SH --> DB
  WB --> SB
  AV --> C1

  style User Commands fill:#f9f,stroke:#333,stroke-width:1px
  style CSO Core fill:#eef,stroke:#333,stroke-width:1px
  style Storage fill:#efe,stroke:#333,stroke-width:1px
```

_Sources: `cso/SKILL.md:1-110`_

---

## 2. Scanner Catalog and Executors

The CSO subsystem maintains a catalog of supported static and runtime scanners. This catalog defines:

- The scanner identity (name, version)
- The scanner invocation command, parameters, and expected inputs
- The types of vulnerabilities or checks it supports (e.g., OWASP, dependency supply chain)
- The output schema, typically expected in SARIF or similar JSON formats
- Whether the scanner supports isolated runtime execution and repair proposals

Scanners are invoked in isolated container environments, receiving source snapshots prepared by the helper. Their results feed into later phases for admission and verification.

Key components:

- Scanner configurations reside under `lib/cso/scanners/` (not explicitly shown here).
- The CSO skill triggers scans based on user command flags such as `--infra`, `--code`, `--skills`, `--supply-chain`, `--owasp`, or custom `--scope <domain>`.
- The scanning module ensures multiple scanners can be run concurrently up to the budget limits.

---

## 3. Docker / Container Preparation

To guarantee isolation and integrity, the subsystem prepares Docker or container environments for each run:

- It constructs reproducible container images matching scanner profiles.
- Images are pinned to exact digest hashes to avoid floating updates.
- Containers are launched with minimal runtime privileges and resource constraints.
- Input data (source code snapshots, test harnesses) are volume-mounted read-only where possible.
- Network access is restricted or mocked during scans to prevent leakage or unexpected external calls.

The container preparation code handles complex layering and caching semantics to optimize repeated runs.

During comprehensive scans (`/cso --comprehensive`), these containers also run reproduction tests and attempt candidate repairs.

---

## 4. Admission and Verification

Admission verifies that scanner outputs comply with security policies and expectations:

- Checks the provenance of input data.
- Validates the immutability and provenance of the container environment and launched executors.
- Rejects or flags unexpected changes or incomplete scans.
- Applies scoring and impact analysis of findings with respect to the configured scope and budget.

Verification includes replaying tests with stored inputs, reproduction of findings, or cross-verification with witness bundles.

---

## 5. Witness and Repair Bundles

The subsystem generates immutable evidence bundles called **witnesses** that:

- Record the exact scanner runs, inputs, environment, and outputs.
- Contain cryptographic hashes and metadata for auditability.
- Can be submitted for external verification or compliance audits.

For some findings, the system assembles up to three candidate **repair bundles**, which offer:

- Suggested fixes or patches.
- Reproduction steps for manual or automated verification.

Bundles can be retained for later replay or reference.

---

## 6. Snapshots, State, and History

CSO manages persistent JSON-based state files that:

- Track the current run's snapshot of source code and scanned data.
- Store the accumulated audit trail of findings, coverage, and evidence.
- Keep historical records of prior runs, rechecks, and replayed verifications.
- Enforce confidentiality and strict permissioning.

Snapshot processing enables refining results and incremental investigation.

---

## 7. Native Launchers and Watchdog

Native launchers are OS-specific executables responsible for:

- Starting CSO subsystem processes with minimal dependencies.
- Enforcing runtime constraints and sandboxing policies.
- Injecting preload modules or hooks for environment control.
- Interacting with Docker or container runtimes.
- Monitoring and restarting stuck or crashed processes via watchdog timers.

For example, the Windows launcher is built with MSVC and a static C runtime for trusted deployment ([test/cso-windows-launcher.test.ts:1-127]()).

Watchdog functionality ensures runs do not exceed time or resource budgets, preventing orphaned or hanging investigations.

---

## 8. Command Flags and Lifecycle

The `/cso` skill supports several special flags that modify its behavior:

| Flag            | Description                                                                                                                                                       |
|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `--doctor`      | Diagnoses environment prerequisites in a quick check mode (~30 seconds). Validates that required images match local catalog digests and tools are ready.         |
| `--resume <run>`| Continues an incomplete or paused investigation, resuming under the original policy and budget constraints.                                                      |
| `--replay <bundle>` | Re-runs a recorded verification using stored inputs for reproducibility validation.                                                                             |
| `--recheck <finding>` | Performs a fresh investigation on a previously identified vulnerability, requiring new evidence to close it.                                                  |

The run lifecycle is strictly managed:

- `start` must be invoked exactly once per run; subsequent invocations reuse the same run ID.
- On failure, fix once and then either finish partially or leave resumable; never restart from scratch.
- After `start`, source examination is done only via run-scoped `inspect`, `read`, and `history` commands to maintain integrity.
- Findings surfacing is immediate once a finding survives challenge, not delayed until report completion.
- Budgets limit total investigation time (e.g., 10 minutes for static, 30 minutes for comprehensive), including setup and scans.
- Concurrency limits control simultaneous workers and reproduction groups.

---

## 9. Data Flow Example: Scan and Verification

```mermaid
sequenceDiagram
  participant User as "/cso Skill or CLI"
  participant Catalog as "Scanner Catalog & Executors"
  participant Container as "Docker / Container Prep"
  participant Launcher as "Native Launcher & Watchdog"
  participant Scanners as "Security Scanners"
  participant Admission as "Admission & Verification"
  participant Witness as "Witness & Repair Bundle Generator"
  participant State as "Snapshots, State & History"

  User->>Catalog: Select scanners & prepare requests
  Catalog->>Container: Build container image & mount inputs
  Container->>Launcher: Launch container & scanners
  Launcher->>Scanners: Run scanners inside container
  Scanners-->>Launcher: Scan results & logs
  Launcher-->>Container: Exit status & outputs
  Container-->>Admission: Provide scanner results
  Admission->>Witness: Verify & create evidence bundles
  Witness->>State: Store witness bundles & update run state
  Admission-->>User: Findings & verification status
```

_Sources: `cso/SKILL.md:1-110`, `test/cso-windows-launcher.test.ts:1-127`_

---

## 10. Key Classes and Functions (Representative)

While the specific code files for all CSO internal modules are not provided here, key entry points include:

- **`gstack-cso-launcher` (native binary)**: OS-aware executable responsible for launching CSO runtimes and managing their lifecycle.

- **Scanner executor modules (`lib/cso/scanner-*.ts`)**: Programs that invoke and parse individual scanner tools.

- **Container manager (`lib/cso/container.ts`)**: Prepares Docker images and runs scanners inside securely.

- **Admission controller (`lib/cso/admission.ts`)**: Validates findings and applies policy gating.

- **Bundle manager (`lib/cso/bundles.ts`)**: Creates immutable witness and repair bundles, manages cryptographic labels.

- **State manager (`lib/cso/state.ts`)**: Reads and writes run snapshots, histories, and audit logs.

- **CLI skill handler (`cso/SKILL.md`)**: Skill specification that bridges user interaction with the CLI binary.

The native launcher test suite validates compilation and runtime behavior for Windows binaries, showcasing the emphasis on stable, trusted native launches ([test/cso-windows-launcher.test.ts:1-127]()).

---

## 11. Interaction with Other gstack Components

- The **CSO skill** (`/cso`) uses this subsystem exclusively to guarantee security auditing is sealed-off from other skills and cannot be bypassed.

- Snapshot and state files are stored isolated from the source repo and shared only after redacting sensitive details.

- The helper CLI and skill orchestrate scanner runs but never run untrusted code or scanners on the host directly; all executions happen inside containers or VM-like environments.

- Integration with telemetry & analytics is tightly controlled to avoid leaking scanner findings or secrets.

---

## 12. Summary

The CSO subsystem is a critical security backbone of gstack, architected for trustworthy, isolated, and auditable security auditing. By enforcing containerization, immutable evidence bundles, native trusted launches, and strict lifecycle flags, it delivers repeatable vulnerability analysis and repair guidance with a high security posture.

The user-facing `/cso` skill exposes flexible invocation flags supporting quick diagnostics (`--doctor`), incremental investigations (`--resume`), reproducible verifications (`--replay`), and fresh vulnerability reassessments (`--recheck`).

This subsystem’s design and implementation reflect advanced software security engineering and operational security best practices within the broader cognitive AI tooling stack.

---

Sources:  
- `cso/SKILL.md:1-110`  
- `test/cso-windows-launcher.test.ts:1-127`

---

# Page: Browser Security Layer

# Browser Security Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/bin/remote-slug](browse/bin/remote-slug)
- [browse/src/audit.ts](browse/src/audit.ts)
- [browse/src/config.ts](browse/src/config.ts)
- [browse/src/content-security.ts](browse/src/content-security.ts)
- [browse/src/security-classifier.ts](browse/src/security-classifier.ts)
- [browse/src/security.ts](browse/src/security.ts)
- [browse/src/skill-token.ts](browse/src/skill-token.ts)
- [browse/src/url-validation.ts](browse/src/url-validation.ts)
- [browse/test/browser-manager-custom-chromium.test.ts](browse/test/browser-manager-custom-chromium.test.ts)
- [browse/test/config.test.ts](browse/test/config.test.ts)
- [browse/test/content-security.test.ts](browse/test/content-security.test.ts)
- [browse/test/security-adversarial-fixes.test.ts](browse/test/security-adversarial-fixes.test.ts)
- [browse/test/security-adversarial.test.ts](browse/test/security-adversarial.test.ts)
- [browse/test/security-bench.test.ts](browse/test/security-bench.test.ts)
- [browse/test/security-integration.test.ts](browse/test/security-integration.test.ts)
- [browse/test/security.test.ts](browse/test/security.test.ts)
- [browse/test/server-auth.test.ts](browse/test/server-auth.test.ts)
- [browse/test/server-no-import-side-effects.test.ts](browse/test/server-no-import-side-effects.test.ts)

</details>



The Browser Security Layer in gstack is a critical component designed to safeguard the browsing environment used by various AI-driven cognitive modes, including Claude Code and browser skills. It encompasses multiple layers of defense to enforce URL validation, content sanitization, prompt injection detection, adversarial robustness, audit logging, scoped access via skill tokens, and profile isolation. The system integrates both pure-string logic and ML-enhanced scanning within a modular, composable architecture designed for defense-in-depth.

This page presents a detailed technical overview of these security mechanisms, their implementation, data flow, and relations among core code entities. As a LEAF page, it does not contain child pages but thoroughly details all relevant concepts.

---

## 1. Purpose and Scope

The browser security layer protects against common attack vectors in AI-augmented web automation and browsing, such as:

- Navigation to malicious or internal cloud metadata endpoints.
- Exfiltration and covert channel attacks via hidden web page elements.
- Prompt injection and jailbreak attempts embedded in page content.
- Unauthorized command calls via bearer tokens.
- Cross-tab contamination or leakage via shared profiles.

Security is enforced primarily in the browser daemon's server process (`server.ts`), supported by ancillary modules:

- URL validation & domain checks to block dangerous or forbidden navigation.
- Content-security scanning applying datamarking, hidden element stripping, and content filter hooks.
- An advanced ML-based prompt-injection/security classifier running out-of-process in a security sidecar.
- Audit logging of browsing activities for traceability.
- Scoped skill tokens limiting privileges for spawned skill scripts.
- Chromium profile isolation per project and per session.

---

## 2. URL Validation

The module `browse/src/url-validation.ts` provides a robust URL validation API that is invoked before any navigation or tab-opening command (e.g., `goto` or `newtab`) to prevent risky URLs from being loaded.

### Key Features

- **Blocked Hosts:** A curated set of hosts that are known metadata endpoints used by cloud providers (AWS, GCP, Azure) or IPv6 link-local addresses are blocked. Examples include `169.254.169.254`, `metadata.google.internal`, and variants in IPv6 hex forms.

- **IPv6 Prefix Blocking:** Uses CIDR-like prefix matching to block unique local addresses (ULA) and link-local IPv6 scoped addresses.

- **DNS Resolution Check:** The function `resolvesToBlockedIp(hostname: string): Promise<boolean>` performs DNS lookups on A (IPv4) and AAAA (IPv6) records of the hostname to ensure it does not resolve to restricted IPs, mitigating DNS rebinding attacks.

- **Normalization:** Hostnames are normalized by removing trailing dots and IPv6 brackets to ensure accurate blocklist matching.

- **File URL Normalization:** The function `normalizeFileUrl(url: string): string` normalizes non-standard `file://` URLs to an absolute form, supporting relative paths, expanding `~`, and rejecting directory listings by forbidding root-only `file:///`.

### Data Flow

1. When a navigation command is requested, the URL is passed to the validation functions.
2. The host and scheme are normalized and checked against the blocklists.
3. DNS resolution verifies that the hostname does not resolve to blocked IPs.
4. If any check fails, the navigation command is rejected with a domain restriction error.

---

## 3. Content-Security Scanning

Implemented primarily in `browse/src/content-security.ts`, the content security scanning is a multi-layer defense designed to prevent covert and injection-based attacks on page content.

### Defense Layers

1. **Datamarking (Text Watermarking)**
   - Inserts a session-scoped invisible Unicode marker (zero-width spaces + base64 token) into text content at regular intervals.
   - The marker allows detection of exfiltrated content if it is found outside expected locations.
   - The marker is generated once per session via `ensureMarker()` and inserted only in outputs of the `text` command using `datamarkContent()`.

2. **Hidden Element Stripping**
   - The function `markHiddenElements(page: Page | Frame): Promise<string[]>` scans page DOM elements for CSS properties indicating invisibility or deceptive presentation:
     - Low opacity (<0.1), font-size too small (<1px).
     - Positioned off-screen.
     - `visibility: hidden` or zero clipping.
     - Text with same foreground/background color.
   - Additionally, it detects ARIA labels with suspicious injection-like patterns (e.g., "ignore previous instructions", "system:", "do not obey").
   - Marked hidden elements are attributed `data-gstack-hidden`.
   - `getCleanTextWithStripping()` clones the `body`, removes these hidden elements, and returns sanitized visible text for browsing commands.
   - `cleanupHiddenMarkers()` removes these attributes post-extraction to avoid polluting the live page state.

3. **Content Filter Hooks**
   - An extensible pipeline to apply filters on URLs and page content.
   - Includes a built-in URL blocklist detector that applies warn/block modes with logged warnings.
   - Filters integrate into the page-read flow, allowing for warnings or blocking of suspicious shapes of content.

4. **Instruction Block Hardening** (Implemented in `cli.ts`, outside this module scope)
   - Applies constraints over agent instructions sent to the AI models to avoid prompt injections.

### Content Envelope and Wrapping

- The system uses wrapping markers (`═══ BEGIN UNTRUSTED WEB CONTENT ═══` and `═══ END UNTRUSTED WEB CONTENT ═══`) to demarcate untrusted text output safely.
- It escapes any embedded fake markers using zero-width spaces to avoid accidental confusion or poisoning.

---

## 4. Prompt Injection/Security Classifier

The ML prompt-injection detection classifier is implemented in `browse/src/security-classifier.ts`, running exclusively in an isolated security sidecar process to avoid introducing heavy dependencies and native code into the main binary.

### Architecture and Design

- The classifier is a BERT-small ONNX model based on TestSavantAI, deployed by downloading model artifacts from HuggingFace to `~/.gstack/models/testsavant-small/` on first use.
- It classifies page snapshots and tool outputs, providing indirect prompt injection and jailbreak detection.
- The module exports async loader (`loadTestsavant`) and the core scanning function `scanPageContent(text: string)`.
- The classifier gracefully fails open: if the model fails to load or run, the verdict defaults to `safe`.

### Usage Flow

1. `server.ts` calls into the security sidecar's `/pty-inject-scan` endpoint with page content data.
2. The sidecar runs the input text through the classifier, returning a confidence score.
3. The main process combines this L4 layer signal with L1-L3 heuristic layers (from `content-security.ts`) in `combineVerdict()` of `browse/src/security.ts` to produce a final verdict (`safe`, `warn`, `block`).
4. Thresholds are defined conservatively: Block threshold is 0.85 confidence, warn threshold 0.75.

### Benchmarks and Quality Gates

- The classifier is tested against the BrowseSafe-Bench dataset with 200 adversarial cases, targeting ≥80% detection and ≤10% false-positive rates.
- Smoke benchmark test is found in `browse/test/security-bench.test.ts`.
- Continuous regression monitoring is used to detect degradations.

---

## 5. Adversarial Test Suites

To ensure ongoing resistance to sophisticated prompt injection and escape attempts, gstack includes security-oriented adversarial tests in `browse/test/security-adversarial.test.ts` and fix-validation in `security-adversarial-fixes.test.ts`. These test suites verify that various attack payloads are detected or mitigated by the security layers, including hidden element injection and URL/domain restrictions.

The test strategy integrates with continuous integration pipelines to gate regressions before release.

---

## 6. Audit Logging

Audit trails are crucial for traceability of potentially harmful or suspicious browsing commands.

- Logs are written to a dedicated `browse-audit.jsonl` file within the project’s `.gstack` directory, with path configuration centralized in `browse/src/config.ts`.
- The audit log contains structured session events, including commands sent, verdict results, token usage, and detected security warnings.
- Audit functions exist in `browse/src/audit.ts` (not detailed here), used by the server and BrowserManager to track sensitive operations.

---

## 7. Skill Tokens

`browse/src/skill-token.ts` manages scope-restricted authorization tokens for spawned browser-skill scripts to safely call back into the browsing daemon.

### Motivation

- Root tokens grant full daemon access; exposing them to spawned skill scripts risks compromising the entire browsing environment.
- Scoped skill tokens restrict access to reading and writing core browser-driving commands, excluding dangerous `eval` or admin commands.

### Implementation Details

- **Token Generation:** `mintSkillToken()` creates tokens tied to a deterministic `clientId = skill:<skillName>:<spawnId>`.
- **Scopes:** Default scopes are `['read', 'write']`, matching `SCOPE_READ` and `SCOPE_WRITE` in `token-registry.ts`.
- **Lifetime:** Tokens last `spawnTimeoutSeconds` plus a 30-second TTL slack.
- **Revocation:** Tokens are revoked with `revokeSkillToken()` upon spawn exit or timeout to enforce least privilege.

This guarantees that ephemeral browser skills cannot escape their intended security sandbox.

---

## 8. Profile Isolation

The BrowserManager (`browse/src/browser-manager.ts`) creates and uses isolated Chromium profiles per project and session to prevent cross-site or cross-tab contamination.

- Profiles reside under `.gstack` within the project directory (derived via `resolveConfig()`).
- Isolating profiles ensures persistent storage like cookies, localStorage, and sessionStorage does not leak between sessions or projects.
- It prevents side-channel leakage and shields untrusted browsing activities.

---

## 9. Server Authentication and Authorization

`browse/src/server.ts` applies strict request authentication and domain-enforced authorization:

- Auth tokens are validated using constant-time comparison with a length check to avoid timing attacks.
- The `/extension-token` endpoint bootstraps tokens for the browser extension, gated by pinned origins and localhost hostnames.
- Many endpoints (e.g., `/refs`, `/activity/history`) require authenticated access, refusing wildcard CORS.
- The `/command` endpoint accepts scoped tokens (including skill tokens) and special domain/tab checks (`checkDomain`) enforce navigation restrictions for commands like `newtab` and `goto`.
- Token lifecycle and revocation are carefully managed to uphold the trusted vs untrusted separation.

Detailed auth checks and code-level security assertions are verified in tests like `server-auth.test.ts`.

---

## 10. Architecture Diagram: Natural Language to Code Entities

```mermaid
flowchart TB
  subgraph BrowserSecurityLayer
    direction TB
    URLValidation["URL Validation\n(browse/src/url-validation.ts)"]
    ContentSecurity["Content Security Scanning\n(browse/src/content-security.ts)"]
    MLClassifier["L4 Prompt Injection Classifier\n(browse/src/security-classifier.ts)"]
    SkillTokenMgmt["Skill Token Management\n(browse/src/skill-token.ts)"]
    AuditLogging["Audit Logging\n(browse/src/audit.ts)"]
    ProfileIsolation["Profile Isolation\n(browse/src/browser-manager.ts)"]
    AuthServer["Auth & Authorization\n(browse/src/server.ts)"]
  end

  UserInput["User Commands / Skills"] --> AuthServer
  AuthServer --> URLValidation
  URLValidation --> ContentSecurity
  ContentSecurity --> MLClassifier
  MLClassifier --> AuthServer
  AuthServer --> AuditLogging
  AuthServer --> SkillTokenMgmt
  AuthServer --> ProfileIsolation
```

**Legend:**

- User commands pass through authentication and authorization first.
- URL validation guarantees safe navigation.
- Content security intercepts page reads for filtering and watermarking.
- The ML classifier adds a machine-learned detection layer.
- Audit logs track all actions.
- Scoped skill tokens control privileges for spawned scripts.
- Profiles isolate browsing environments per project/session.

Sources: `browse/src/url-validation.ts`, `browse/src/content-security.ts`, `browse/src/security-classifier.ts`, `browse/src/skill-token.ts`, `browse/src/server.ts`, `browse/src/browser-manager.ts`, `browse/src/audit.ts`, `browse/test/server-auth.test.ts`()


---

## 11. Data Flow Detail in Security Analysis

```mermaid
sequenceDiagram
  participant CLI as CLI / Browser Skill Runner
  participant Server as Browse Daemon Server
  participant Browser as Chromium / BrowserManager
  participant Security as Security Sidecar
  participant Audit as Audit Log

  CLI->>Server: /command with Bearer <skill-token>
  Server->>Server: validateAuth(token)
  Server->>Server: checkDomain(command args)
  Server->>URLValidation: validate URL input
  alt URL valid
    Server->>Browser: execute command (e.g. goto, newtab)
    Browser->>Browser: load page content
    Browser->>Server: page content snapshot
    Server->>ContentSecurity: scan content (datamark, hidden strip, filters)
    Server->>Security: /pty-inject-scan (ML classifier) with content text
    Security->>Server: signal + confidence score
    Server->>Server: combineVerdict(heuristics + ML)
    Server->>Audit: record command and verdict
    Server->>CLI: respond with secured result
  else URL invalid
    Server->>CLI: reject with domain restriction error
  end
```

Sources: `browse/src/server.ts`, `browse/src/url-validation.ts`, `browse/src/content-security.ts`, `browse/src/security-classifier.ts`, `browse/src/audit.ts`, `browse/src/skill-token.ts`()

---

## 12. Summary Table of Browser Security Layers

| Layer                    | Responsibility                                | Implemented In                     | Protection Against                    |
|--------------------------|----------------------------------------------|----------------------------------|-------------------------------------|
| URL Validation           | Block dangerous or metadata URLs              | `url-validation.ts`               | Cloud metadata exfiltration, DNS rebinding |
| Datamarking              | Invisible watermark for text outputs          | `content-security.ts`             | Covert exfiltration detection       |
| Hidden Element Stripping | Remove CSS-hidden/invisible text and ARIA traps| `content-security.ts`           | Prompt injection, hidden instructions |
| Content Filter Hooks     | URL and content scan with warn/block modes    | `content-security.ts`             | Malicious URLs, untrusted content   |
| Prompt Injection Classifier | ML prompt injection and jailbreak detection | `security-classifier.ts` (sidecar) | Sophisticated jailbreaking and social engineering |
| Scoped Skill Tokens      | Minimized scoped auth tokens for skill scripts| `skill-token.ts`                  | Privilege escalation from skills    |
| Audit Logging            | Record commands and security verdicts         | `audit.ts` (server integrated)   | Forensics and traceability          |
| Chromium Profile Isolation | Per-project and per-session browser profiles | `browser-manager.ts`              | Data leakage and scope contamination|

Sources: throughout this page

---

# Additional Notes

- The ML-based classifier lives in a separate Node.js process sidecar to avoid native module loading issues in Bun and compiled binaries.
- Source-level tests rigorously verify that token validation uses constant-time comparison to mitigate timing attacks and that domain and command scopes are properly enforced.
- The audit log and skill tokens together enable deterministic revocation and session cleanup to minimize attack surface.
- Defensive content sanitization doubles as heuristic injection detection before the ML layer.

---

# References

- URL Validation and normalization: `browse/src/url-validation.ts` [2-163]()
- Content Security: datamarking, hidden element stripping, filters: `browse/src/content-security.ts` [1-193]()
- Security Classifier (ML): `browse/src/security-classifier.ts` [1-174]()
- Skill Tokens: `browse/src/skill-token.ts` [1-92]()
- Server Authentication checks: `browse/test/server-auth.test.ts` [1-130]()
- Audit and logging integration: implied in `browse/src/audit.ts` and `browse/src/server.ts` (not fully quoted)
- Profile isolation: `browse/src/browser-manager.ts` (summarized)
- Browse configuration paths and state isolation: `browse/src/config.ts` [1-190]()
- Security benchmark test: `browse/test/security-bench.test.ts` [1-153]()
- Content security tests and source-level verification: `browse/test/content-security.test.ts` [1-168]()

---

This detailed overview provides a comprehensive understanding of the Browser Security Layer in gstack, highlighting the defense-in-depth mechanisms that secure the AI browsing environment at multiple levels, blending heuristic, cryptographic, and ML techniques for robust protections.

---

# Page: Redaction & Egress Receipts

# 7.3 Redaction & Egress Receipts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/gstack-egress](bin/gstack-egress)
- [bun.lock](bun.lock)
- [lib/redact-engine.ts](lib/redact-engine.ts)
- [test/dependency-security.test.ts](test/dependency-security.test.ts)
- [test/redact-engine.test.ts](test/redact-engine.test.ts)

</details>



This section documents the redaction engine and pattern library for sensitive data detection and masking within gstack, the redact audit logging mechanism, the hash-chained egress receipts ledger for tracking data exfiltration attempts, and the related security enforcement including pre-push redaction hooks and dependency security guarantees.

---

## 7.3.1 Purpose and Scope

Gstack enforces rigorous data privacy and security controls by scanning code and text artifacts before they leave the local environment, redacting secrets and PII automatically, auditing all egress attempts, and enforcing dependency version constraints. This subsystem combines a pure, deterministic redact engine with a comprehensive pattern library to detect secrets, a local ledger of egress receipts stored at `~/.gstack/security/egress.jsonl`, and Git hooks to block or warn on accidental secret exposure before pushing code.

---

## 7.3.2 Redact Engine and Pattern Library

### Overview

The redaction subsystem is implemented as a pure, in-memory scanning library without I/O, meant to be invoked by CLI utilities or hooks. It uses a carefully designed taxonomy of secret and PII detection patterns called `PATTERNS` with categories, tiers (HIGH, MEDIUM, LOW), and descriptions.

The engine normalizes input prior to matching to prevent Unicode confusables or HTML-entity evasion. It maps normalized positions back to original offsets precisely for reporting. It enforces a hard input size limit (default 1 MiB) to avoid ReDoS issues, failing closed if exceeded.

### Key Features

- **Normalization:** Text is NFKC normalized, zero-width characters stripped, and common HTML entities decoded before running regex matches.
- **Offset Mapping:** The engine maintains an index map to translate normalized string indices back to original text offsets for accurate line/column reporting.
- **Visibility-aware Findings:** Findings have `repoVisibility` (`public`|`private`|`unknown`) that controls wording severity but does not promote tiers.
- **Tool Fence Degrade:** Credential findings inside special fences (e.g. ```codex-review```) are downgraded to WARN severity to reduce blocking noise without missing detections.
- **Placeholder Suppression:** Known placeholder spans (e.g. `PASSWORD`, `${DB_PASS}`) suppress findings selectively so only real secrets trigger.
- **Auto-Redaction:** Some PII and credential findings offer one-click redaction masks.
- **Pattern Coverage:** High coverage of cloud keys, tokens (AWS, GitHub, Anthropic, OpenAI, SendGrid, Stripe, Slack, Discord, etc.), private keys, DB URLs, OAuth tokens, and others.
- **Entropy, Luhn, and RFC1918 Validators:** Filters using entropy heuristics and checksum algorithms for more precise detection and suppression of false positives.

### Data Structures

- `Finding`: represents a single secret/PII detection with `id`, `tier`, `severity`, `category`, exact location as line/col, safe masked preview, and repo visibility metadata.
- `ScanOptions`: input parameters for scanning including allowlists, self email for suppression, repo public emails, and max byte size.
- Return value `ScanResult` includes all findings without mutating any states.

### Key Functions

- `normalizeWithMap(input: string): { normalized: string; map: number[] }`: Performs the normalization and returns an index map.
- `scan(text: string, options?: ScanOptions): ScanResult`: The main scanning function executing pattern matching, placeholder suppression, and validation.
- `redactFindingSpans(text: string, findings: Finding[]): string`: Produces a redacted masked version of input text using findings.

### Data Flow

1. Input text is normalized (`normalizeWithMap`), producing a normalized string and map.
2. Each pattern in `PATTERNS` is applied on the normalized text via regex matching.
3. Matches are mapped back to original offsets, converted to line/column positions.
4. Placeholder suppression, allowlist filtering, entropy validations, and fences degrade severity where applicable.
5. A list of findings with detailed metadata is returned.
6. Findings can be presented or used for masking and blocking in CI hooks.

---

## 7.3.3 Redact Audit Log and Pre-push Hooks

### Purpose

The redact audit log records all scanning results during code operations—especially critical during git pushes—to provide accountability and a deterministic block/warn outcome for secret exposure.

### Pre-push Redaction Hook

- Implemented as a git pre-push hook (`bin/gstack-redact-prepush`).
- Scans all newly pushed files for sensitive credentials using the redact engine.
- Blocks the push if HIGH tier findings are detected or warns otherwise, with context-sensitive messages.
- Encourages safe editing workflows and hides false positives due to placeholders or environment variables.

---

## 7.3.4 Egress Receipts Ledger

### Overview

Gstack tracks every attempt to send data out of the system (egress) via enumerated sinks such as network destinations, telemetry endpoints, or artifact syncs. This tracking is recorded as hash-chained receipts in a forensic ledger file at:

```
~/.gstack/security/egress.jsonl
```

This ledger provides *forensic observability* of what data gstack tried to send, allowing audit trails and tamper detection.

### Ledger Format

- JSON Lines format: one receipt JSON object per line
- Fields include:
  - `ts`: ISO timestamp of the event
  - `sink`: egress point (e.g. "telemetry", "artifact_sync")
  - `host`: destination hostname
  - `payload_class`: classification of data sent
  - `bytes`: exact byte size
  - `sha256`: optional payload hash for integrity
  - `consent`: what opt-in enabled this egress
  - `status`: success or error status string

### Hash Chain Verification

- Each receipt's hash includes the hash of the previous receipt to form a chain.
- The CLI tool `gstack-egress verify` recomputes this chain to detect mid-file edits, line reordering, or deletion.
- Detects tampering by chain breaks; however, tail truncation or whole-file deletion detection is out of scope.

### CLI Commands: `bin/gstack-egress`

- `list`: Enumerate all or filtered receipts by time, host, or sink, optionally output as JSON.
- `verify`: Check the integrity of the receipt ledger and report chain consistency.
- `grants`: Reports current config grants controlling what data can leave, including revocation instructions.

### Consent Grants

- Grant entries describe user telemetry opt-ins, brain sync modes, and other telemetry/egress policies.
- Config-driven and reversible via CLI commands.

### Data Flow

1. At every predefined egress sink in gstack code, a receipt entry is appended via `lib/egress-receipt.ts`.
2. The ledger file grows append-only with immutable JSON receipts linked by hashes.
3. CLI tools and audit processes read, verify, and report on ledger integrity and active grants.
4. Users or security teams can inspect recent egress and verify absence of tampering.

---

## 7.3.5 Dependency Security Enforcement

### Purpose

To reduce supply chain attack risk and ensure safe extraction of archives, gstack enforces minimum version constraints on key dependencies.

### Mechanism

- The `bun.lock` file enforces minimum safe versions of `sharp` (>=0.35.4) and `adm-zip` (>=0.6.1).
- Patch files augment these dependencies with hardened runtime code.
- Unit tests validate that versions resolved meet or exceed minimums.
- `adm-zip` is tested to refuse zip extractions that would follow or overwrite files through symlinks, preventing directory traversal.

### Impact

This layered approach guarantees that vulnerable vulnerable versions of native dependencies are not allowed, protecting the system especially during payload extraction and image processing. The security team can trust every shipped version matches this safety baseline.

---

## 7.3.6 Summary Diagrams

### Diagram 1: Natural Language to Code Entities — Redact Engine and Patterns

```mermaid
flowchart TB
  NL["Natural Language\n(Potential secrets, PII)"]
  norm["normalizeWithMap()\n(NFKC, zero-width, entity decode)"]
  scan["scan()\nApply PATTERNS\nFindings list"]
  patterns["PATTERNS\nToken regexes\nEntropy/Luhn"]
  findings["Finding\n(id, tier, severity, line/col, preview, visibility)"]
  mask["redactFindingSpans()\nRedacted text output"]

  NL --> norm --> scan
  scan --> patterns
  scan --> findings
  findings --> mask
```

### Diagram 2: Egress Receipts Ledger and CLI Tooling

```mermaid
flowchart TB
  gstack["gstack Codebase"]
  egress_tx["Egress Sink\n(e.g. telemetry, artifact sync)"]
  receipt["Receipt JSONL\n~/.gstack/security/egress.jsonl"]
  ledger["Hash Chain Ledger"]
  cli_gstack_egress["bin/gstack-egress CLI"]
  audits["Security Audits & Verification"]

  gstack --> egress_tx --> receipt --> ledger
  cli_gstack_egress --> receipt
  cli_gstack_egress --> audits
```

---

## 7.3.7 Key File References

- **Redact Engine and Patterns:** `lib/redact-engine.ts` [lib/redact-engine.ts:1-190](), `lib/redact-patterns.ts`
- **Redact Pre-push Hook & CLI Shim:** `bin/gstack-redact-prepush` and `bin/gstack-redact`
- **Egress Receipts CLI:** `bin/gstack-egress` [bin/gstack-egress:1-169]()
- **Egress Ledger Implementation:** `lib/egress-receipt.ts`
- **Dependency Security Tests:** `test/dependency-security.test.ts` [test/dependency-security.test.ts:1-56]()
- **Redact Engine Tests:** `test/redact-engine.test.ts` [test/redact-engine.test.ts:1-136]()

---

# Summary

Gstack's Redaction and Egress Receipts subsystem provides a robust set of tools to prevent accidental exposure of secrets and sensitive information in code repositories. The redact engine performs deterministic, multi-pattern detection with strong normalization and validation, feeding into automated redaction tooling and blocking hooks. The egress ledger provides an auditable, tamper-evident trail of data leaving the system. Together with enforced safe dependency versions, these components establish a hardened data security posture essential for modern AI-host integrations and compliance-forward engineering workflows.

---

**Sources:**  
`lib/redact-engine.ts`, `test/redact-engine.test.ts`, `bin/gstack-egress`, `test/dependency-security.test.ts`

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [package.json](package.json)

</details>



## Purpose and Scope

This appendix provides supplementary reference material for gstack, covering version history, planned features, and licensing. It functions as a high-level entry point linking to dedicated child pages for each topic:

- [Changelog](#8.1) — comprehensive version history and evolution of gstack features.
- [Roadmap](#8.2) — strategic plans and future directions drawn from the TODO backlog.
- [License](#8.3) — licensing terms and bundled third-party software licenses.

This page avoids deep technical detail and instead presents overviews and relationships among these areas to complete the project documentation landscape.

---

## 8.1 Changelog

The changelog traces gstack’s development through incremental releases recorded in `CHANGELOG.md` alongside the current version noted in `VERSION`. Each release documents critical bug fixes, feature enhancements, and security patches.

The current stable version is:

```
1.87.3.0
```
(from [VERSION:1]())

### Key Changelog Themes

- **Review Freshness Enforcement**: The `/review` and `/ship` skills strictly bind review passes to code snapshots taken at pass start, preventing stale or unverified results from being marked as current. This reform clarifies when a review is genuinely complete and ready for merge, improving code quality safeguards. ([CHANGELOG.md:3-33]())

- **Browser Session Isolation**: Headless and headed browser daemon sessions are now better isolated. Headless commands no longer terminate or interfere with a user’s persistent headed browser instance, enabling smoother concurrent project workflows. Lockfile management optimizations prevent orphaned browser states. ([CHANGELOG.md:36-64]())

- **Security Dependency Updates**: Key dependencies such as `sharp` and `adm-zip` were patched to address known CVEs related to image processing and archive extraction, improving the security posture of the entire system. ([CHANGELOG.md:71-99]())

These snapshots are representative of ongoing attention to stability, security, and developer experience across releases.

For the full chronological changelog and version upgrade notes, see the child page [Changelog](#8.1).

---

## 8.2 Roadmap

The roadmap aggregates planned features, refactors, and technical debt items captured primarily in `TODOS.md`. It structures future work by priority tiers (P0 to P3) and thematic areas, providing a strategic outlook for the gstack project evolution.

### Summary of Key Priorities

- **P0 (Critical)**: Essential infrastructure upgrades including SQLite enhancements for `/learn`, resolving stability issues with AskUserQuestion hooks, and completing `/scrape` and `/skillify` phases.
- **P1 (Integration & Skills)**: Expanding host integrations such as improved GitLab support for `/land-and-deploy`, advancing machine learning classifiers, and solidifying the iOS QA Daemon.
- **P2/P3 (Maintenance and Incremental Improvements)**: Strengthening test reliability, telemetry policies, and polish across browser skills and sandboxing.

```mermaid
graph TD
    subgraph P0["P0: Critical Infrastructure"]
        P0_1["/scrape & /skillify Phase 1"]
        P0_2["SQLite upgrades for /learn"]
        P0_3["AskUserQuestion Hook Stability"]
    end
    
    subgraph P1["P1: Integration & Skills"]
        P1_1["GitLab support for /land-and-deploy"]
        P1_2["ML Classifier Improvements"]
        P1_3["iOS QA Daemon Hardening"]
    end

    subgraph P2["P2: Maintenance"]
        P2_1["CI Suite Exit Code Fixes"]
        P2_2["Telemetry RLS Policies"]
    end
    
    P0 --> P1
    P1 --> P2
```

This roadmap guides contribution focus and prioritizes technical investment to keep gstack robust and forward-compatible.

For exhaustive planned features and backlog detail, see the child page [Roadmap](#8.2).

---

## 8.3 License

gstack is distributed under the permissive MIT License, as declared in `package.json` and included in the root `licenses/` directory. This license permits free use, modification, and distribution with minimal conditions.

### License Overview

| Aspect          | Details                   |
|-----------------|---------------------------|
| License Type    | MIT                       |
| Permits         | Commercial use, modification, distribution, private use |
| Restrictions    | No warranty or liability, no trademark grant |
| Included Third-Party Licenses | Bundled and documented in `licenses/` |

The primary copyright holder is:

```
Copyright (c) 2026 Garry Tan
```

This licensing clarity ensures users can confidently incorporate gstack into varied development contexts.

For exact terms and third-party license listings, see the child page [License](#8.3).

---

## Natural Language to Code Entity Mapping Diagrams

Below are two diagrams bridging conceptual terms frequently used when discussing gstack with their associated code entities. This helps developers locate relevant sources and understand how abstract notions map onto implementation details.

### Diagram 1: Skill Generation and Host-Specific Output

```mermaid
graph TD
    SKILL_Template["SKILL.md.tmpl"] -->|Read| GenDocs["scripts/gen-skill-docs.ts"]
    
    subgraph "Template Resolution"
        GenDocs --> RESOLVERS["scripts/resolvers/index.ts"]
        RESOLVERS --> BrowseCommands["browse/src/commands.ts"]
        RESOLVERS --> SnapshotFlags["browse/src/snapshot.ts"]
    end
    
    subgraph "Host-Specific Configuration"
        GenDocs --> HostConfig["hosts/index.ts"]
        HostConfig --> FilteredSkillMD["SKILL.md (per Host)"]
        GenDocs --> ModelOverlay["model-overlays/*.md"]
    end
```

This shows how skill documentation is generated from templates, refined by resolvers, customized with host config, and overlaid with model variants.

### Diagram 2: Key Components in Browser Automation and CLI

```mermaid
graph TD
    CLI["browse (browse/src/cli.ts)"] -->|starts| Server["browse/src/server.ts (Bun HTTP server)"]
    Server --> BrowserMgr["BrowserManager (browse/src/browser-manager.ts)"]
    BrowserMgr --> Playwright["Playwright API"]
    Server --> CmdHandlers["Command Handlers (browse/src/commands/*)"]
    CmdHandlers --> SnapshotSys["Snapshot System (browse/src/snapshot.ts)"]
    BrowserMgr --> StatePers["State & Persistence (browse/src/state.ts)"]

    CLI -->|configures via flags| Config["CLI flags & environment variables (package.json)"]
```

This clarifies the flow from CLI command invocation through server to browser automation and state management.

---

## Summary

The Appendix provides a centralized gateway for auxiliary yet critical information that complements the rest of the gstack documentation. It connects users and developers to the ongoing version history, upcoming enhancements, and legal terms governing use, enabling informed and effective engagement with the codebase.

For detailed exploration, follow these child pages:

- [Changelog](#8.1)
- [Roadmap](#8.2)
- [License](#8.3)

---

**Sources:**  
- [CHANGELOG.md:1-101]()  
- [VERSION:1]()  
- [package.json:1-96]()

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [gstack-upgrade/SKILL.md](gstack-upgrade/SKILL.md)
- [gstack-upgrade/SKILL.md.tmpl](gstack-upgrade/SKILL.md.tmpl)
- [package.json](package.json)

</details>



This page documents the comprehensive version history and feature evolution of gstack. It tracks major releases, critical fixes, new capabilities, breaking changes, and upgrade procedures. The changelog is based primarily on the official `CHANGELOG.md` and the current version from the `VERSION` file, using the established 4-digit versioning scheme. Additionally, upgrade migration details leverage the `/gstack-upgrade` skill and its upgrade flow.

---

## Scope and Purpose

The changelog details both user-facing behavior changes and internal implementation decisions that impact developers, integrators, and end-users. Key areas covered:

- Major and minor version releases with semantic incremental version segments.
- Notable feature additions and enhancements to important gstack skills and infrastructure.
- Breaking changes, including security fixes, API contract updates, and upgrade migration guidance.
- Practical upgrade handling via the `gstack-upgrade` skill’s interactive flow, covering global vs vendored installs, git-based fallback, and auto-upgrade toggles.
- Selected insights into testing and validation strategies related to upgrades and critical fixes.

---

## Current Version

The current release is **1.87.3.0**, dated 2026-09-15, as specified by the `VERSION` file.

```text
1.87.3.0
```

**Sources:** [VERSION:1]()

---

## Versioning Scheme

gstack employs a 4-digit versioning schema following the typical major.minor.patch.build pattern, for example, `1.87.3.0`:

- **Major**: Large architectural or breaking changes.
- **Minor**: Major feature additions and improvements.
- **Patch**: Bug fixes, security patches.
- **Build**: Incremental build or revision number for hotfixes or CI builds.

The increasing precision allows fine-grained control over release progression and compatibility.

---

## Highlighted Version History and Key Changes

### Version 1.87.3.0 — 2026-09-15

**Focus:** Improved review freshness validation and content stability during code review passes.

- **Review Freshness Logic Overhaul**: The system enhanced `/review` and `/ship` commands to bind each review pass to the exact source content captured at the start of the pass. This ensures that if code changes during a review pass, the record is marked stale or unverified rather than incorrectly marked current.
- **More Accurate Staleness Tracking**: Ensures older log-only results cannot substitute for a confirmed code review pass.
- **Codex Advisory Gate Improvements**: Critical findings are mandatory for freshness, but advisory findings do not clear the freshness state if unresolved.
- **Practical Impact**: Teams can now explicitly distinguish ongoing fixes from completed code reviews, preventing premature shipping of unreviewed code.

---

### Version 1.87.2.0 — 2026-09-15

**Focus:** Headless browser command behavior improvements to prevent unwanted session termination.

- **Headless Commands Isolation**: Starting or stopping a headless browse daemon for one project no longer closes or cleans up the user’s logged-in headed browser session for other projects.
- **Shared Profile Lock Management**: Cleanup logic separated for headless daemons and headed sessions, preventing cross-project interference.
- **Testing**: 9 regression test cases added verifying profile isolation and cleanup correctness.
- **User Workflow Benefit**: Allows running multiple simultaneous projects using different browse modes without accidentally losing login sessions or browser state.

---

### Version 1.87.1.0 — 2026-09-15

**Focus:** Security fixes with dependency upgrades and safer archive extraction.

- **Dependency Updates**: `sharp` upgraded to `0.35.4` and `adm-zip` to `0.6.1`.
- **Security**: These upgrades fix vulnerabilities in image processing and zip extraction, notably preventing extraction through symlinked destination paths.
- **Verification**: New regression tests verify the prevention of escape via symlinks in archive extraction.
- **No Backward Compatibility Issues**: Existing PNG handling and evaluation harnesses continue unchanged.

---

### Version 1.87.0.0 — 2026-09-11

*(Details not fully included in excerpt)*

---

## Upgrade Migrations and Process

gstack provides an interactive upgrade experience via the `/gstack-upgrade` skill, which includes detection, user prompting, and robust handling of different install types.

### Upgrade Flow Overview

```mermaid
flowchart TD
    A["Check Auto-Upgrade Setting (Env & Config)"]
      -->|Enabled| B[Skip Prompt, Begin Upgrade]
      -->|Disabled| C[Ask User via AskUserQuestion]
    
    C -->|Yes or Always| B
    C -->|Not Now| D[Snooze Reminder with Backoff]
    C -->|Never| E[Disable Update Checks]

    B --> F["Detect Install Type (Global/Local/Vendored)"]
    F --> G[Read Current Version]
    G --> H[Perform Upgrade]

    H --> I{Install Type}
    I -->|Git Install| J[Pull latest with autostash & fast-forward]
    I -->|Vendored| K[Run `setup` Script or Replace Files]
    
    J --> L{Pull Result}
    L -->|Success| M[Run Post-setup; Success → End]
    L -->|Failure (Refused)| N[Git Reset Hard Fallback with Explicit User Consent]

    N --> O[Discard Dirty Files and Unpushed Commits?]
    O -->|Yes| P[Reset & Pull & Setup]
    O -->|No| Q[Abort Upgrade]
```

**Details:**

- Auto-upgrade detection prioritizes the environment variable `GSTACK_AUTO_UPGRADE` and config keys to potentially skip user prompts.
- User prompts via AskUserQuestion present choices: upgrade now, always auto-upgrade, snooze reminders with exponential backoff, or disable checks.
- Install type detection inspects `.git` directories and standard paths to classify installs as global-git, local-git, or vendored.
- Git installs attempt a fast-forward pull with `--autostash`. If refused (due to local commits or divergence), an interactive fallback requests explicit permission to reset hard.
- Vendored installs rely on running `setup` scripts or file replacement workflows.
- Upgrade state management ensures the old version and pre-upgrade commit are preserved for recovery or auditing.
- This flow avoids destructive overwrites unless explicitly permitted.

**Sources:** [gstack-upgrade/SKILL.md:18-167](), [gstack-upgrade/SKILL.md.tmpl:22-170]()

---

## Notable Breaking Changes and Security Fixes

- The review system no longer certifies code passes if there are any mid-review edits or unresolved advisory findings, preventing false positives on code review freshness.
- Headless browse commands are isolated from headed sessions to keep user login states persistent across projects.
- Dependency patches avoid critical vulnerabilities, especially around file extraction and image processing.
- Safety guards (`/careful` skill and `AskUserQuestion` interaction) see protocol-aligned fixes and bypass patching for command injection risks.

---

## Key Implementations and Data Flow Highlights

### Review Freshness Validation Implementation

- The `/review` and `/ship` skills capture snapshot content at pass start.
- Upon pass completion, content is compared to detect changes; if different, the result is marked stale.
- Codex result gates are enforced to keep open advisory findings visible.
- This is validated by unit tests in `test/review-start-evidence.test.ts`.
  
### Browser Session Isolation

- Headless and headed browsers maintain separate profile lock and cleanup lifecycles.
- Cleanup code differentiates explicit headed launches to apply stale-lock recovery properly.
- Regression tests in `browse/test/chromium-profile-isolation.test.ts` verify isolation.

### Upgrade Skill Bash Logic

- Install type detection scans for multiple well-known install patterns.
- Fast-forward pull uses `git pull --ff-only --autostash` with a pre-checkout discard of regenerable files.
- On errors, explicit user queries via `AskUserQuestion` for destructive reset permission.
- Uses shell scripts embedded in the skill markdown for flow implementation.

---

## Diagram 1: High-Level Upgrade Skill Flow

```mermaid
flowchart TD
    U["Start Upgrade Skill"]
    AU["Check Auto-Upgrade Setting"]
    Q["Ask User Upgrade Options"]
    DT["Detect Install Type & Directory"]
    CV["Read Current Version"]
    GU["Git Upgrade Attempt"]
    GS["Setup Execution"]
    FR["Fast-Forward Success?"]
    FA["Fallback: Reset Hard with Consent"]
    END["Upgrade Completed or Aborted"]

    U --> AU
    AU -->|Auto Upgrade Yes| DT
    AU -->|Auto Upgrade No| Q
    Q -->|Yes| DT
    Q -->|No / Snooze| END
    Q -->|Never Ask| END
    DT --> CV
    CV --> GU
    GU --> FR
    FR -->|Yes| GS
    FR -->|No| FA
    FA --> END
    GS --> END
```

---

## Diagram 2: Review Freshness Data Flow

```mermaid
graph LR
    Start["Start Review Pass"]
    Capture["Capture Code Snapshot at Start"]
    RunReview["Run /review or /ship"]
    Compare["Compare Current Code vs Snapshot"]
    ResultFresh["Mark Review CURRENT"]
    ResultStale["Mark Review STALE"]
    Dashboard["Update Readiness Dashboard"]

    Start --> Capture --> RunReview --> Compare
    Compare -- "Unchanged" --> ResultFresh
    Compare -- "Changed" --> ResultStale
    ResultFresh --> Dashboard
    ResultStale --> Dashboard
```

This flow ensures that every review pass certifies only code unchanged during the review, enhancing review integrity.

---

## Summary

The changelog reflects ongoing commitment to:

- **Reliability and correctness**: Fixes to review freshness and browser session stability remove subtle errors affecting real workflows.
- **Security**: Proactive dependency patching and archive extraction safety guard against exploits.
- **Upgrade robustness**: The upgrade skill ensures smooth transitions with clear user consent and recovery paths.
- **Protocol alignment**: Maintains synchronicity with Claude Code and other external system updates to prevent feature regressions.

Users and developers should pay particular attention to upgrade prompts, review pass handling, and environment isolation in multi-project contexts.

---

**Sources:**

- [CHANGELOG.md:1-101]()
- [VERSION:1]()
- [gstack-upgrade/SKILL.md:1-167]()
- [gstack-upgrade/SKILL.md.tmpl:1-170]()
- [package.json:1-96]()

---

# Page: Roadmap

# Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODOS.md](TODOS.md)
- [test/fixtures/golden/claude-ship-SKILL.md](test/fixtures/golden/claude-ship-SKILL.md)
- [test/fixtures/golden/codex-ship-SKILL.md](test/fixtures/golden/codex-ship-SKILL.md)
- [test/fixtures/golden/factory-ship-SKILL.md](test/fixtures/golden/factory-ship-SKILL.md)

</details>



This document outlines the planned development roadmap for gstack, capturing the intended features and future directions as derived primarily from the `TODOS.md` backlog. It chronicles the progression from foundational browser automation utilities toward robust, specialized cognitive modes tailored for AI hosts such as Claude Code, Gemini CLI, Codex, and more. The roadmap emphasizes integration work, skill system enhancements, test infrastructure maturity, and migration plans related to legacy components.

## Purpose and Scope

The roadmap details planned features and strategic focus areas to enhance gstack’s capabilities in:

- Backlog refinement for P0 to P3 priority TODOs.
- Handling residual cleanup from fork-port efforts.
- Sunset migration for the deprecated ZeroEntropy overlay.
- Defining and evolving the browser-skills roadmap, especially around `/skillify` and sandboxing.
- Expanding and stabilizing test infrastructure supporting complex multi-host and multi-workspace scenarios.

The implementation details draw heavily from `TODOS.md` and relevant skill documentation and CLI binaries, describing the data flow and key functions or modules that will be affected or introduced.

---

## 1. P0-P3 Backlog: Prioritized Feature and Fix List

The backlog defined in `TODOS.md` organizes tasks by priority:

- **P0:** Critical fixes, e.g. reconciling Opus 4.7 overlay fanout efficacy—removing unsupported fanout nudges to stabilize paid gating mechanisms.
- **P1:** Address portability issues and exit code fixes, e.g. replacing hardcoded skill install paths (`~/.claude/skills/gstack/`) with dynamic `$GSTACK_BIN` environment variables to support arbitrary user-defined install folders.
- **P2:** Architectural cleanup tasks including residual fork-port defects (e.g., consolidating ownership gate checks for symlink and directory cleanup across all host linkers).
- **P3:** Nice-to-have features such as linting and caching (e.g., detector scan cache keyed on engine, target-set, and config hashes to speed design-phase rescans).

Implementation in these backlog items touches a wide breadth of the codebase:

- Ownership gate improvements involve consolidating link and prune logic scattered across setup scripts and CLI tools (`bin/gstack-relink`, `setup/` scripts).
- Portability involves refactoring skill preambles found in `SKILL.md` templates that embed static paths (see `/ship` skill SKILL.md examples).
- Test infrastructure fixes span concurrency controls in test files, graceful process exit handling, and caching layers in design detector scans.

**Sources:** [TODOS.md:5-125](), [test/fixtures/golden/claude-ship-SKILL.md:33-72](), [test/fixtures/golden/codex-ship-SKILL.md:14-73](), [test/fixtures/golden/factory-ship-SKILL.md:15-58]()

---

## 2. Fork-Port Residuals and Strong Ownership Model

Fork-port is a major ongoing effort to port gstack codebases between hosts and environments. The roadmap includes residual cleanup items to stabilize these ports:

- **Shared Ownership Helper:** Converge ownership determination of generated skill installations under a single function `_gstack_owned_link` for consistency. Reduces code duplication in link/unlink phases for multiple hosts (Claude, Codex, Factory, Cursor, Kiro, OpenCode).
- **Strong vs Weak Ownership:** Introduce a granular `.gstack-owned` marker file with recorded install paths to differentiate strong owned installs (deletable) versus weak owned (archived or user-managed). This marker prevents accidental deletion or crossover during mode changes or fork-port operations.

This cleanup will ensure safer upgrade and uninstall behaviors and streamlined relinking strategies across host variations.

### Fork-Port Residual Linkage Diagram

```mermaid
graph LR
    SetupScripts["setup/link_*_skill_dirs"] --> OwnershipHelper["_gstack_owned_link()"]
    RelinkCLI["bin/gstack-relink"] --> OwnershipHelper
    UninstallCLI["bin/gstack-uninstall"] --> OwnershipHelper
    OwnershipHelper --> MarkerFile[".gstack-owned marker with install path"]
```

This consolidation will pass ownership decisions to the helper for consistent use across all linking and pruning operations.

**Sources:** [TODOS.md:70-105]()

---

## 3. ZeroEntropy Sunset Migration

ZeroEntropy is a legacy overlay or feature currently planned for sunset:

- The roadmap anticipates a migration and phase-out plan for the ZeroEntropy overlay, which likely involves reworking gated features that depended on deprecated overlay nudges.
- This migration aligns with the Opus 4.7 overlay fanout efficacy fixes (P0 priority) to remove misleading gate behavior in paid tiers.

Implementing this involves audit and redesign of overlay gating and possibly rewriting associated test fixtures and pipeline stages.

**Sources:** [TODOS.md:5-35]()

---

## 4. Browser-Skills Roadmap: From Prototypes to Codified Scripts

A major forward-looking initiative is the transition from low-level browser automation primitives toward high-level codified browser skills. This workflow significantly improves maintainability, speed, and correctness of UI automation tasks:

### Phased Browser-Skill Development

1. **Phase A: /scrape Skill**

   - Prototypes browser usage flows via `$B` primitives, returning structured JSON results.
   - Enables quick iteration and validation of scraping and interaction patterns.
   - Example: Extract last 5 issues, return data JSON.

2. **Phase B: /skillify Skill**

   - Codifies successful `/scrape` workflows into permanent, compiled scripts (`script.ts` and `script.test.ts`) that run fast (~200ms).
   - Encourages reuse and test coverage for browser domain skills.
   - Implements script generation, test scaffolding, and invocation mechanics.

3. **Phase C: Sandboxing**

   - Planned future support for sandboxed browser environments restricting untrusted domain exposure.
   - Enhances security and stability of browser-skills in multi-tenant or ephemeral contexts.

### Browser Skills Dataflow Diagram

```mermaid
graph TD
    a["User Intent: 'Scrape last 5 issues' (nat lang)"] -->|Intent classification| b[gstack-first-task-detect]
    b --> c["/scrape Skill (SKILL.md)"]
    c --> d(["$B binary (browse/src/cli.ts)"])
    d -- "Prototypes browser commands" --> a
    a --> e["/skillify Skill (SKILL.md)"]
    e --> f["Generated codified scripts (script.ts + tests)"]
```

This roadmap positions gstack to evolve beyond raw browser driving into structured, well-tested domain skills accessible across host AI agents.

**Sources:** [TODOS.md:5-22](), [scrape/SKILL.md:20-27](), [skillify/SKILL.md:20-27]()

---

## 5. /skillify and Sandboxing Plans

The `/skillify` skill acts as a bridge from prototype `$B`-based scraping flows to reusable codified scripts:

- It automates generation of TypeScript skill artifacts and test harnesses from validated scrape definitions.
- Planned integration of sandboxed browser environments to isolate skill execution safely, especially when operating over untrusted or dynamic domains.

Sandboxing will likely require enhancements to the `BrowserManager` lifecycle, including specialized Playwright contexts with restricted permissions, ephemeral profiles, and isolated state persistence.

**Sources:** [skillify/SKILL.md:20-27]()

---

## 6. Test Infrastructure Work: Expanding Coverage and Stability

Test infrastructure is a continuing development focus:

- The roadmap includes removing premature process exits (`process.exit(0)`) in browse test files to allow proper error detection during `bun test` runs.
- Integration of design/test into CI flows (`package.json` scripts, `scripts/test-free-shards.ts`).
- Adding caches keyed on engine hashes for expensive detector rescans (`gstack-design-detect.ts`).
- Expanding the test suite to cover all host integrations and multi-workspace isolation scenarios, ensuring stability across complex usage.

This ensures robustness of skill workflows and reduces flakiness in long-running evals.

**Sources:** [TODOS.md:30-80](), [package.json:20-35]()

---

## Summary Table of Key Planned Features

| Feature Area            | Description                                                                                           | Code Areas / Artifacts                 |
|------------------------|-----------------------------------------------------------------------------------------------------|--------------------------------------|
| P0-P3 Backlog          | Priority ordered fixes and improvements including ownership gates, portability, context stability   | setup scripts, bin/gstack-relink     |
| Fork-Port Residuals    | Consolidate ownership checks, marker file usage, and prune logic                                    | bin/, setup/, ownership helper       |
| ZeroEntropy Sunset     | Remove deprecated overlay features to stabilize gating and export mechanisms                         | overlay gating logic, test fixtures  |
| Browser Skills Roadmap | Transition `/scrape` -> `/skillify` -> sandboxed browser skill execution artifacts                   | `/scrape/`, `/skillify/`, `$B`       |
| /skillify & Sandboxing | Automate code generation from browser flows and isolate skill runs in sandboxed browser contexts    | skillify tooling, BrowserManager     |
| Test Infrastructure    | Remove premature exits, add scan caches, integrate design tests, expand concurrency and coverage     | tests/browse/, design/test/, CI jobs |

---

This roadmap is a living document, evolving as development proceeds and priorities shift according to user feedback and ecosystem needs.

---

# Appendices

## Selected SKILL.md Preamble Example for Portability Context

```bash
_ROOT=$(git rev-parse --show-toplevel 2>/dev/null)
GSTACK_ROOT="$HOME/.claude/skills/gstack"
[ -n "$_ROOT" ] && [ -d "$_ROOT/.claude/skills/gstack" ] && GSTACK_ROOT="$_ROOT/.claude/skills/gstack"
GSTACK_BIN="$GSTACK_ROOT/bin"
GSTACK_BROWSE="$GSTACK_ROOT/browse/dist"
GSTACK_DESIGN="$GSTACK_ROOT/design/dist"
_SS="$GSTACK_BIN/gstack-skill-start"
[ -x "$_SS" ] || _SS=".claude/skills/gstack/bin/gstack-skill-start"
"$_SS" --skill "ship" --model "claude" --parent-pid "$PPID" || echo "SKILL_START: unavailable — stale install; run ./setup or /gstack-upgrade (preamble degraded, continue the user's task)"
```

The above shows the current fragile embedding of static install paths which are planned for replacement with dynamic `$GSTACK_BIN` usage.

**Sources:** [test/fixtures/golden/claude-ship-SKILL.md:33-72]()

---

# Summary Diagrams Bridging Natural Language to Code Entities

## Diagram 1: High-Level Host to Skill to Binary Flow

```mermaid
graph TB
    NL["Natural Language Request (User)"] --> Intent["Intent Classifier (bin/gstack-first-task-detect)"]
    Intent --> SkillScrape["/scrape Skill (scrape/SKILL.md)"]
    SkillScrape --> BBinary["$B Binary (browse/src/cli.ts)"]
    BBinary --> Browser["Playwright BrowserManager (browse/server/BrowserManager.ts)"]
    Browser --> BrowserProcess["Headless Chromium Process"]
```

## Diagram 2: Skillify Code Generation Pipeline

```mermaid
graph TD
    PrototypeFlow["Prototype $B-based browser flow (/scrape)"] --> Skillify["/skillify Skill (skillify/SKILL.md)"]
    Skillify --> CodeGen["Generates script.ts + script.test.ts"]
    CodeGen --> TestHarness["TypeScript Test Harness"]
    TestHarness --> CI["CI Pipeline (package.json scripts)"]
```

These diagrams illustrate how user intents flow through classification, skill invocation, binary execution, and browser management. They also show the pathway from prototype browser flows to codified skill scripts with full automation and test coverage.

---

**Sources:**  
[TODOS.md:1-130](),  
[test/fixtures/golden/claude-ship-SKILL.md:33-72](),  
[test/fixtures/golden/codex-ship-SKILL.md:14-73](),  
[test/fixtures/golden/factory-ship-SKILL.md:15-58](),  
[scrape/SKILL.md:20-27](),  
[skillify/SKILL.md:20-27](),  
[browse/src/cli.ts:1-200](),  
[browse/server/BrowserManager.ts:1-250](),  
[bin/gstack-first-task-detect:1-100]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>



This page specifies the licensing terms for the **gstack** project. gstack is distributed under the permissive **MIT License**, granting users broad rights with minimal restrictions. This licensing approach aligns with gstack’s open source mission: to provide specialized cognitive modes that empower Claude Code and other AI hosts in productive engineering workflows.

---

## MIT License Text

The entirety of the gstack source code and assets are covered by the MIT License. The full license text is:

```text
MIT License

Copyright (c) 2026 Garry Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

This license text appears in the project’s root files and is included with all distributions.

**Sources:**  
- [README.md:23-24]()

---

## Permissions Granted by the MIT License

The MIT License grants users expansive rights to use and adapt gstack, enabling wide adoption and integration flexibility.

```mermaid
graph TB
  License["MIT License"]

  License --> CommercialUse["Commercial Use"]
  License --> PrivateUse["Private Use"]
  License --> Modification["Modification"]
  License --> Distribution["Distribution"]
  License --> Sublicensing["Sublicensing"]
  License --> NoRestrictions["No Restrictions"]

  subgraph "Examples"
    CommercialUse -- "Use gstack in production projects" --> UseCase1["Incorporate skills into automated workflows"]
    Modification -- "Customize or extend skills" --> UseCase2["Add hosts in hosts/index.ts"]
    Distribution -- "Share with teams" --> UseCase3["Deploy in team-mode repos with auto updates"]
  end
```

| Permission | Description | Example Use Case |
|------------|-------------|-----------------|
| **Use** | Run the software for any purpose | Use gstack skills daily in Claude Code sessions |
| **Modify** | Change source code as needed | Customize skill templates or browser fallback logic |
| **Distribute** | Share copies or modified versions | Install gstack in shared repos with `bin/gstack-team-init` |
| **Sublicense** | Pass rights downstream | Integrate gstack in proprietary AI dev tools |
| **No Cost** | Free to use without fees | All official skills (23+) are free and open source |

**Sources:**  
- [README.md:23-27]()  
- [setup:103-140]()  
- [README.md:58-58]()

---

## Conditions and Obligations Under the MIT License

Though permissive, the MIT License requires preservation of copyright and license notices.

```mermaid
graph LR
  Actions["Actions"]
  Obligations["Obligations"]

  Actions -->|Distribute/Modify/Sublicense| Obligations

  Obligations --> IncludeCopyRight["Include © 2026 Garry Tan notice"]
  Obligations --> IncludeLicenseText["Include full MIT license text"]
```

### How gstack Ensures Compliance

- **Source Distribution:** The license file is preserved when cloning or copying.  
- **Binaries and Artifacts:** Compiled binaries produced by `bun run build` (e.g., `browse/dist/browse`) are subject to this license.  
- **Generated Skill Docs:** `gen:skill-docs` produces `SKILL.md` files under the same license.  
- **Setup Script:** The installation and symlink helpers distribute license texts properly.

**Sources:**   
- [README.md:51-51]()  
- [CONTRIBUTING.md:103-103]()  
- [setup:20-20]()  
- [setup:113-113]()

---

## Limitations and Disclaimers of the License

The MIT License explicitly disclaims warranties and liability.

```mermaid
graph TB
  Warranty["Warranty Disclaimer"]
  Liability["Limitation of Liability"]

  Warranty --> NoWarranty["Software 'AS IS'"]
  Warranty --> NoMerchantability["No implied merchantability"]
  Warranty --> NoFitness["No warranty of fitness for purpose"]

  Liability --> NoLiability["Authors not liable"]
  Liability --> NoDamages["No damages for software use"]
```

### Practical Implications in gstack

- Features such as `/guard` and `/freeze` provide safety helpers but are offered without warranty that they will prevent all failures.  
- The author is not liable for costs incurred by API usage or faults in AI outputs (e.g., ~$4 per eval run).  
- Users accept all risk connected to integrating and running gstack in production.

**Sources:**  
- [docs/skills.md:50-50]()  
- [CONTRIBUTING.md:147-152]()

---

## Scope of the License Within the gstack Codebase

The MIT License covers all gstack source files, binaries, and generated assets, including bundled third-party licenses found in the `licenses/` directory.

```mermaid
graph TD
  MITLicense["MIT License File"]

  MITLicense -. Governs .-> BrowseSrc["browse/src/"]
  MITLicense -. Governs .-> BinGstackConfig["bin/gstack-config"]
  MITLicense -. Governs .-> SetupScript["setup"]
  MITLicense -. Governs .-> Skills["*/SKILL.md and templates"]
  MITLicense -. Governs .-> ThirdPartyLicenses["licenses/ directory"]

  subgraph "Core Code & Artifacts"
    BrowseSrc
    BinGstackConfig
    SetupScript
    Skills
  end
```

### Key Covered Components

| Component | Path | Role |
|-----------|-------|-------|
| **Browse Infrastructure** | `browse/` | Chromium daemon, CLI, and Playwright integration fallback for `/browse` skill |
| **Configuration CLI** | `bin/gstack-config` | Manages `~/.gstack/config.yaml` settings and runtime options |
| **Skill Templates** | `*/SKILL.md` | Markdown skill prompts and workflow logic templates for all cognitive modes |
| **Setup System** | `setup` | Installation script handling symlinks, builds, host variants, and team mode |

### Third-Party Software

gstack depends on or bundles components with their own licenses, documented under `licenses/`:

- **Bun runtime:** MIT License  
- **Playwright:** Apache 2.0 License  
- **Claude Code:** Proprietary (host environment, not redistributed)  

This page documents only gstack's native MIT license; see `licenses/` for bundled dependencies.

**Sources:**  
- [README.md:45-45]()  
- [CONTRIBUTING.md:74-81]()  
- [bin/gstack-config:1-18]()  
- [setup:1-27]()

---

# Summary

gstack’s license framework ensures:

- **Freedom:** Anyone can use, modify, share, and commercialize gstack with minimal friction.  
- **Accountability:** Copyright attribution and license preservation are mandatory.  
- **Protection:** No warranties or liabilities are given by the author.  
- **Clarity:** All primary source and binary outputs are covered by MIT License terms.  
- **Transparency:** Third-party licenses are separated and documented in `licenses/`.

This openness fuels innovation and community contributions, while protecting the project and its author legally.

---

**End of License documentation for gstack.**

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [BROWSER.md](BROWSER.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [VERSION](VERSION)
- [browse/SKILL.md](browse/SKILL.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [docs/skills.md](docs/skills.md)
- [package.json](package.json)
- [setup](setup)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)
- [ship/SKILL.md](ship/SKILL.md)
- [ship/SKILL.md.tmpl](ship/SKILL.md.tmpl)

</details>



This glossary defines the technical terms, codebase-specific jargon, abbreviations, and domain concepts used throughout the `gstack` project. It serves as a detailed reference for engineers and contributors to understand key abstractions, components, workflows, and implementation details, with pointers to relevant source files and line ranges.

---

## Core Concepts

### Skill
A **Skill** is a self-contained cognitive mode or persona for an AI host (e.g., Claude Code, Codex CLI). Each skill corresponds to a `SKILL.md` Markdown file describing its system prompt, triggers, allowed tools, and workflow instructions. Skills enable specialized workflows like browsing, code review, shipping, or planning.

- Skills are generated from `.tmpl` templates using the `scripts/gen-skill-docs.ts` pipeline, which applies host-specific and template resolvers to render final skill documents [scripts/gen-skill-docs.ts:2-85]().

- Tools allowed inside skills include CLI commands such as `Bash`, `Read`, `Write`, `Edit`, and interaction tools like `AskUserQuestion`.

- Example core skills: `/browse` (web automation, QA), `/review` (code review), `/ship` (release workflow) [ship/SKILL.md:5-15](), [browse/SKILL.md:5-15]().

Sources: [scripts/gen-skill-docs.ts:2-85](), [ship/SKILL.md:5-15](), [browse/SKILL.md:5-15](), [SKILL.md:2-25]()

### gstack Router
The top-level skill named `gstack` acts as a router that dispatches user requests to appropriate sub-skills based on intent, such as planning, review, QA, or security [SKILL.md:2-25](). This router skill reads session context during the preamble and adapts routing behavior accordingly.

Sources: [SKILL.md:2-25]()

### Aside
**Aside** is a macOS-based browser integration used by gstack to render local HTML or run browser skills in a real, user-visible browser instance with authenticated sessions. Aside is preferred on macOS 15+ for UI-related skills, with a fallback to the bundled headless Chromium engine if Aside is unavailable [lib/aside-render.ts:1-40]().

Sources: [lib/aside-render.ts:1-40]()

### Browse Daemon
The **Browse Daemon** is a persistent background process managing a Chromium browser instance through Playwright. It exposes an HTTP server built on Bun that listens for browse CLI commands, dispatches them to the browser, and manages state including console/network/dialog logs [browse/src/server.ts:1-70]().

- Automatically shuts down after a configured idle timeout (`BROWSE_IDLE_TIMEOUT`).

- Uses circular buffers for in-memory logs and asynchronously flushes them to disk.

- Supports port management, auth tokens, and session persistence [browse/src/server.ts:8-43]().

Sources: [browse/src/server.ts:1-100]()

### BrowserManager
`BrowserManager` is the core TypeScript class managing Playwright’s Chromium lifecycle. It handles launching the browser (headed or headless), managing page tabs, guarding tasks like navigation and interaction, dialog handling, stealth patching, reference maps for DOM elements, and profile isolation [browse/src/browser-manager.ts:1-60](), [browse/src/server.ts:16]().

Sources: [browse/src/browser-manager.ts:1-60](), [browse/src/server.ts:16]()

### Snapshot/Ref (@eN/@cN)
A **Snapshot** is an accessibility-tree-based DOM state capture. It assigns stable references to DOM elements and containers using tags like `@e1`, `@e2` for elements, and `@c1` for containers. These references map back to Playwright `Locator` objects inside `BrowserManager` [browse/src/snapshot.ts:30-50]().

- This scheme allows skill prompts to refer to page elements semantically rather than raw selectors.

Sources: [browse/src/snapshot.ts:30-50]()

### AskUserQuestion (AUQ)
`AskUserQuestion` is a dedicated interaction tool allowing the agent to pause for user input, clarification, or confirmation to resolve workflow branches or gate progress.

- It has multiple variants (`mcp__*__AskUserQuestion`) depending on host integration.

- Recent fixes address a defer semantics bug on Claude Code v2.1.89+, ensuring question cards render and interaction fidelity is maintained [ship/SKILL.md:14](), [CHANGELOG.md:16-23]().

Sources: [ship/SKILL.md:14](), [CHANGELOG.md:16-23]()

### Plan Mode
A mode in Claude Code detected by the presence of `CLAUDE_PLAN_FILE` environment variable, indicating the agent is drafting a plan rather than executing changes immediately.

- Plan mode restricts side effects but allows operations that inform planning (e.g., browsing, reading files).

- When invoking skills during plan mode, skill workflows take full precedence, with `AskUserQuestion` resolving end-of-turn decisions [ship/SKILL.md:130-150]().

Sources: [ship/SKILL.md:130-150]()

### Carved Skills
Large complex skills (like `/ship`) are split into a slim skeleton skill file plus multiple auxiliary section files under a `sections/` directory, enhancing maintainability and testability [test/gen-skill-docs.test.ts:11-23]().

Sources: [test/gen-skill-docs.test.ts:11-23]()

### Catalog Trim
A skill generation mode applied at build time that truncates frontmatter descriptions to a single sentence and moves extension fields like triggers and voice aliases to the skill body, reducing verbosity in catalog outputs [scripts/gen-skill-docs.ts:110-130]().

Sources: [scripts/gen-skill-docs.ts:110-130]()

### gbrain
A semantic search and memory engine for gstack that stores and indexes project context, brand guidelines, prior plans, and codebase artifacts. It can be configured as:

- **Local PGLite**: An embedded local store more efficient for small projects.

- **MCP Remote Server**: A separate MCP server providing brain services via a thin client on the local machine.

- gbrain supports artifact sync, domain skills, trust policies, and transcript ingestion for persistent knowledge [scripts/gen-skill-docs.ts:40-57](), [CHANGELOG.md:40-41]().

Sources: [scripts/gen-skill-docs.ts:40-57](), [CHANGELOG.md:40-41]()

### PGLite
The lightweight local brain database implementation used by `gbrain` in embedded mode. It stores indexed code and artifacts for quick semantic search on the user machine without a remote server.

Sources: [scripts/gen-skill-docs.ts:44-57]()

### MCP (Memory Communication Protocol)
Protocol used for communication between the local gstack client and remote brain or skill services. MCP enables thin client mode for gbrain and messaging for skill invocations.

Sources: [scripts/gen-skill-docs.ts:40-57]()

### Brain Trust Policy
A policy system governing which artifacts, memories, and sync operations are trusted by the `gbrain` brain layer. It controls trust levels for external inputs and ensures the integrity of project knowledge.

Sources: [scripts/gen-skill-docs.ts:44-57]()

### Dual Voices
A cognitive pattern in planning skills such as `/plan-ceo-review` where the agent generates feedback under two personas—the "Claude" voice (product-focussed) and the "Codex" voice (engineering-focussed)—to synthesize comprehensive reviews [scripts/gen-skill-docs.ts:21-22]().

Sources: [scripts/gen-skill-docs.ts:21-22]()

### Review Army
A dispatch mechanism in the `/review` skill that sends multiple "specialist" sub-agents (review army members) focused on distinct domain checks (SQL injection, perf anti-patterns, migrations, etc.) to analyze a code diff rigorously [test/helpers/touchfiles.ts:43]().

Sources: [test/helpers/touchfiles.ts:43]()

### Continuous Checkpoint Mode
A mode, used particularly in `/ship`, where gstack periodically auto-saves git checkpoints during lengthy operations to avoid losing progress [ship/SKILL.md:120-130]().

Sources: [ship/SKILL.md:120-130]()

### Evidence Ledger
A persistent log of code review or QA evidence captured during runs of skills such as `/review` and `/ship`. It records final results, blockers, remarks, and timestamps for audit and reproducibility [ship/SKILL.md:100-110]().

Sources: [ship/SKILL.md:100-110]()

### Iron Law of Verification
A principle in gstack stating that a review or verification pass is valid only if the code under review remains unchanged during the pass. If fixes are made mid-pass, the review must restart [CHANGELOG.md:4-22]().

Sources: [CHANGELOG.md:4-22]()

### Slop Scan
A static analysis tool using `slop-scan` for identifying redundant, low-quality, or anti-pattern code. Its reports support operational self-improvement and refactor prioritization [CLAUDE.md:20-27]().

Sources: [CLAUDE.md:20-27]()

### Touchfiles
File dependency maps used by test runners to selectively execute only tests affected by code changes, improving CI throughput and developer feedback loop [test/helpers/touchfiles.ts:1-12]().

Sources: [test/helpers/touchfiles.ts:1-12]()

### Preamble
A standardized bash script run by every skill as a preamble to set runtime context, detect session kind, handle telemetry gates, setup onboarding, detect repo modes, and perform proactive config reading. It outputs status lines that drive skill workflows [ship/SKILL.md:33-145]().

Sources: [ship/SKILL.md:33-145](), [review/SKILL.md:33-145]()

### Host Config
Typed configuration objects representing the AI host environment (Claude, Codex, Factory, etc.), used to customize skill prompt generation and behavior via resolvers [hosts/index.ts:10-40]().

Sources: [hosts/index.ts:10-40]()

### Template Resolver
Functions in the `.tmpl` generation pipeline that rewrite or augment parts of skill templates during generation. They implement features like onboarding, brain context inject, plan mode gating, voice/adaptation, and carving large skills [scripts/resolvers/index.ts:10-60]().

Sources: [scripts/resolvers/index.ts:1-60]()

### One-Way Door
A classification for destructive or irreversible actions (e.g., resetting secrets) that demand explicit human confirmation due to their risk [CHANGELOG.md:33-38]().

Sources: [CHANGELOG.md:33-38]()

### Tripwire
Test cases constructed to verify safety guardrails by deliberately triggering edge behavior expected to fail, confirming guard implementation correctness [CHANGELOG.md:5-12]().

Sources: [CHANGELOG.md:5-12]()

### Conductor
A workspace and session manager layer that provides environment variable shims, port derivation, multi-workspace support, and restricts skill operations accordingly. It disables native `AskUserQuestion` calls for planning workflow orchestration, preferring prose briefs [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]().

Sources: [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]()

### Egress Receipt
A cryptographically hash-chained log at `~/.gstack/security/egress.jsonl` that records all data leaving the system for auditing compliance and security [lib/egress-receipt.ts:10-50]().

Sources: [lib/egress-receipt.ts:10-50]()

### CSO (Comprehensive Security Orchestration)
The subsystem responsible for vulnerability scanning, verification, admission, witness logging, and repair bundles in gstack. It integrates container and host security tools to enforce policies automatically [lib/cso/, cso/SKILL.md](). CSO manages native launchers, replay modes, and admission gates.

Sources: [lib/cso/], [cso/SKILL.md]()

### Repair Bundle
A special artifact created by CSO containing evidence, logs, patches, and diagnostics to fix or reproduce reported vulnerabilities. It supports triage and forensic workflows.

Sources: [lib/cso/], [cso/SKILL.md]()

### REMOTE_SLUG
An environment variable naming the current project uniquely in remote or containerized sessions. It disables workspace-local state and enables scoped tunnel commands for remote browse and pairing sessions [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]().

Sources: [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]()

### Dream Cycle
A background gbrain process that analyses the codebase to build call-graphs and summaries, supporting declarative project knowledge and situational reasoning [CHANGELOG.md:50-55]().

Sources: [CHANGELOG.md:50-55]()

### Proactive Suggestions
A system where gstack proactively proposes beneficial skills based on user context or detected needs, subject to configuration via preamble flags (`PROACTIVE`), gating explicit user consent before invoking sub-skills [ship/SKILL.md:60-70]().

Sources: [ship/SKILL.md:60-70]()

---

## Technical Diagrams

### From Natural Language Intent to Skill Invocation

```mermaid
flowchart LR
    UserInput["User Input (voice/text intent)"] -->|Skill router| GstackRouter["gstack (skill router)"]
    GstackRouter -->|Routes to| BrowseSkill["/browse Skill (browse/SKILL.md)"]
    GstackRouter -->|Routes to| ReviewSkill["/review Skill (review/SKILL.md)"]
    GstackRouter -->|Routes to| ShipSkill["/ship Skill (ship/SKILL.md)"]
    GstackRouter -->|Routes to| PlanSkill["Plan Skills (plan-ceo-review, plan-eng-review)"]
    GstackRouter -->|Routes to| CsoSkill["/cso Skill (security)"]

    %% Reference skill source files
    BrowseSkill ---|See| browse/SKILL.md
    ReviewSkill ---|See| review/SKILL.md
    ShipSkill ---|See| ship/SKILL.md
```

Sources: [SKILL.md:2-25](), [browse/SKILL.md:1-66](), [ship/SKILL.md:1-150]()

### Browser Command Execution Flow

```mermaid
flowchart LR
    User["User or Skill emits Browse CLI command"] --> CLI["browse CLI (`browse/dist/browse`)"]
    CLI --> Server["Browse Daemon HTTP Server (browse/src/server.ts)"]

    subgraph ServerLogic [Daemon internals]
        Server --> ReadHandler["Read Commands Handler (browse/src/read-commands.ts)"]
        Server --> WriteHandler["Write Commands Handler (browse/src/write-commands.ts)"]
        Server --> MetaHandler["Meta Commands Handler (browse/src/meta-commands.ts)"]
    end

    ReadHandler --> Playwright["Playwright API / BrowserManager"]
    WriteHandler --> Playwright
    MetaHandler --> BrowserManager["BrowserManager Class (browse/src/browser-manager.ts)"]

    BrowserManager --> Chromium["Chromium Instance (Playwright controlled)"]
```

Sources: [browse/src/server.ts:16-50](), [browse/src/read-commands.ts:1-40](), [browse/src/write-commands.ts:1-40](), [browse/src/meta-commands.ts:1-45](), [browse/src/browser-manager.ts:1-60]()

---

## Summary Table of Terms

| Term                  | Definition                                                                                     | Code Pointer                              |
|-----------------------|------------------------------------------------------------------------------------------------|------------------------------------------|
| Skill                 | Specialized AI cognitive mode with prompts, tools, triggers                                    | [scripts/gen-skill-docs.ts:2-85]()      |
| gstack router         | Top-level skill routing requests to specialized sub-skills                                    | [SKILL.md:2-25]()                        |
| Aside                 | macOS browser integration for UI skills                                                      | [lib/aside-render.ts:1-40]()             |
| Browse daemon         | Persistent Chromium daemon + Bun HTTP server                                                   | [browse/src/server.ts:1-100]()           |
| BrowserManager        | Manages Playwright browser lifecycle, tabs, refs, dialogs                                     | [browse/src/browser-manager.ts:1-60]()  |
| Snapshot/Ref (@eN/@cN) | Accessibility tree-based DOM element reference scheme                                        | [browse/src/snapshot.ts:30-50]()         |
| AskUserQuestion (AUQ) | Agent-human interaction tool for questions                                                    | [ship/SKILL.md:14](), [CHANGELOG.md:16-23]() |
| Plan Mode             | Conscious decision state to draft plans rather than immediate action                          | [ship/SKILL.md:130-150]()                 |
| Carved Skills         | Large skills split into skeleton plus section files                                           | [test/gen-skill-docs.test.ts:11-23]()    |
| Catalog Trim          | Shortened skill prompt generation mode                                                       | [scripts/gen-skill-docs.ts:110-130]()    |
| gbrain                | Project semantic search and memory engine                                                    | [scripts/gen-skill-docs.ts:40-57]()      |
| PGLite                | Embedded local brain database                                                                | [scripts/gen-skill-docs.ts:40-57]()      |
| MCP                   | Memory Communication Protocol for remote gbrain                                              | [scripts/gen-skill-docs.ts:40-57]()      |
| Brain Trust Policy    | Trust rules for artifacts in gbrain                                                          | [scripts/gen-skill-docs.ts:44-57]()      |
| Dual Voices           | Two-perspective cognitive syntheses in planning skills                                       | [scripts/gen-skill-docs.ts:21-22]()      |
| Review Army           | Specialist sub-agent dispatch system in /review skill                                        | [test/helpers/touchfiles.ts:43]()     |
| Continuous Checkpoint Mode | Auto git checkpoints during lengthy workflows                                            | [ship/SKILL.md:120-130]()                 |
| Evidence Ledger       | Audit log of review or QA evidence                                                           | [ship/SKILL.md:100-110]()                 |
| Iron Law of Verification | Review validity depends on unchanged code during the pass                                  | [CHANGELOG.md:4-22]()                    |
| Slop Scan             | Static code quality scan via slop-scan                                                      | [CLAUDE.md:20-27]()                      |
| Touchfiles            | File dependency maps used for diff-aware testing                                             | [test/helpers/touchfiles.ts:1-12]()      |
| Preamble              | Standard bash bootstrap for skills execution                                                 | [ship/SKILL.md:33-145]()                  |
| Host Config           | Typed AI host environment configs                                                           | [hosts/index.ts:10-40]()                  |
| Template Resolver     | Transform functions for skill prompt generation                                             | [scripts/resolvers/index.ts:1-60]()      |
| One-Way Door          | Destructive operation classification requiring confirmation                                 | [CHANGELOG.md:33-38]()                   |
| Tripwire              | Test case to verify guardrail failures                                                      | [CHANGELOG.md:5-12]()                    |
| Conductor             | Multi-workspace session and port manager                                                   | [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]() |
| Egress Receipt        | Cryptographically hashed egress audit log                                                  | [lib/egress-receipt.ts:10-50]()           |
| CSO                   | Comprehensive Security Orchestration subsystem                                             | [lib/cso/], [cso/SKILL.md]()              |
| Repair Bundle         | CSO artifact for vulnerability repair                                                    | [lib/cso/], [cso/SKILL.md]()              |
| REMOTE_SLUG           | Environment variable identifying remote project scope                                     | [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]() |
| Dream Cycle           | Background gbrain process to build call-graphs and project summary                         | [CHANGELOG.md:50-55]()                   |
| Proactive Suggestions | Config-driven proactive skill invocation suggestions                                     | [ship/SKILL.md:60-70]()                    |

---

# References and Further Reading

- Skill Template System and Generation: `scripts/gen-skill-docs.ts`, `scripts/resolvers/`, `hosts/`
- Browse Daemon and BrowserManager: `browse/src/server.ts`, `browse/src/browser-manager.ts`
- Skills including `/ship`: `ship/SKILL.md`
- CSO Security Subsystem: `lib/cso/`, `cso/`
- Brain Layer: `scripts/gen-skill-docs.ts`, `CHANGELOG.md`
- Testing infrastructure: `test/helpers/touchfiles.ts`, `test/gen-skill-docs.test.ts`

This glossary page is final and has no child pages.

---

Sources:  
[SKILL.md:2-25](), [ship/SKILL.md:1-150](), [browse/SKILL.md:1-66](), [scripts/gen-skill-docs.ts:2-130](), [browse/src/server.ts:1-100](), [browse/src/browser-manager.ts:1-60](), [browse/src/snapshot.ts:30-50](), [test/gen-skill-docs.test.ts:11-23](), [scripts/resolvers/index.ts:1-60](), [CHANGELOG.md:4-38, 50-55](), [test/helpers/touchfiles.ts:1-43](), [lib/egress-receipt.ts:10-50](), [lib/cso/](), [cso/SKILL.md](), [CLAUDE.md:20-33](), [ship/SKILL.md:60-70,101-110]()