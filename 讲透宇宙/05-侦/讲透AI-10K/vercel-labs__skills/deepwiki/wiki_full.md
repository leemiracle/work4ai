# Page: Introduction

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides an overview of the `skills` CLI, a package manager for the open agent skills ecosystem. It introduces the system's architecture, core concepts, and high-level capabilities.

For detailed information about specific commands, see **CLI Commands Reference (4)**. For implementation details of internal systems, see **Architecture and Implementation (5)**. For setup and usage instructions, see **Getting Started (2)**.

**Sources:** [package.json:1-152](), [README.md:1-125]()

## What is the Skills CLI?

The `skills` CLI is a package manager designed to manage **agent skills** — reusable instruction sets that extend AI coding agents' capabilities. The tool enables developers to discover, install, update, and manage skills across 70+ supported AI coding agents, creating an interoperable ecosystem where skills can be shared and reused.

**Key characteristics:**

| Aspect | Description |
|--------|-------------|
| **Package Type** | Agent skills (`SKILL.md` files with YAML frontmatter) |
| **Supported Agents** | 70+ AI coding agents including OpenCode, Claude Code, Codex, Cursor, Cline, Goose, and others |
| **Source Types** | GitHub repos, GitLab repos, local paths, direct URLs, well-known endpoints, generic Git URLs |
| **Installation Scopes** | Global (user-wide) and project-specific |
| **Installation Modes** | Symlink (recommended) and copy (fallback) |
| **Distribution** | Published as `skills` on npm, executable via `npx skills` [package.json:2-9]() |

The CLI follows the agent skills specification and integrates with the `skills.sh` registry for skill discovery.

**Sources:** [package.json:1-118](), [README.md:1-10]()

## System Architecture Overview

The following diagram maps the high-level system architecture to actual code entities:

Titled: "Skills CLI Architecture and Data Flow"
```mermaid
graph TB
    User["User<br/>(Terminal)"]
    
    subgraph CLI_Entry["CLI Entry Point"]
        BinCLI["bin/cli.mjs<br/>(Binary wrapper)"]
        CLIMain["src/cli.ts<br/>CLI dispatcher"]
    end
    
    subgraph Commands["Command Handlers"]
        AddCmd["src/add.ts<br/>runAdd()"]
        RemoveCmd["src/remove.ts<br/>runRemove()"]
        ListCmd["src/list.ts<br/>runList()"]
        FindCmd["src/find.ts<br/>runFind()"]
        UseCmd["src/use.ts<br/>runUse()"]
        SyncCmd["src/sync.ts<br/>runSync()"]
    end
    
    subgraph Core["Core Systems"]
        AgentReg["src/agents.ts<br/>AGENTS config<br/>detectInstalledAgents()"]
        SkillDisc["src/skills.ts<br/>discoverSkills()<br/>parseSkillFile()"]
        InstallEng["src/installer.ts<br/>installSkillForAgent()<br/>createSymlink()"]
        SourceParse["src/source-parser.ts<br/>parseSource()"]
        LockFile["src/skill-lock.ts<br/>SkillLock management"]
        LocalLock["src/local-lock.ts<br/>skills-lock.json"]
    end
    
    subgraph UI["Interactive UI"]
        Prompts["src/prompts/search-multiselect.ts<br/>searchMultiselect()"]
    end
    
    subgraph External["External Systems"]
        GitHub["GitHub API<br/>Tree SHAs"]
        Registry["skills.sh<br/>Registry API"]
        FS["File System<br/>~/.agents/<br/>.agents/"]
    end
    
    User --> BinCLI
    BinCLI --> CLIMain
    
    CLIMain --> AddCmd
    CLIMain --> RemoveCmd
    CLIMain --> ListCmd
    CLIMain --> FindCmd
    CLIMain --> UseCmd
    CLIMain --> SyncCmd
    
    AddCmd --> Prompts
    AddCmd --> SourceParse
    AddCmd --> SkillDisc
    AddCmd --> InstallEng
    AddCmd --> LockFile
    
    RemoveCmd --> Prompts
    RemoveCmd --> InstallEng
    RemoveCmd --> LockFile
    
    ListCmd --> AgentReg
    ListCmd --> FS
    
    FindCmd --> Registry
    FindCmd --> Prompts
    
    UseCmd --> SourceParse
    UseCmd --> SkillDisc
    
    SyncCmd --> SkillDisc
    
    SkillDisc --> FS
    InstallEng --> FS
    InstallEng --> AgentReg
    LockFile --> FS
    LockFile --> GitHub
    LocalLock --> FS
    SourceParse --> GitHub
```

**Description:** The system consists of a CLI dispatcher in `src/cli.ts` that routes user commands to specialized handlers. The `add` command in `src/add.ts` orchestrates source parsing, skill discovery, agent selection via interactive prompts, and installation. The Agent Registry in `src/agents.ts` maintains configurations for 70+ agents. The Skill Lock File system in `src/skill-lock.ts` (global) and `src/local-lock.ts` (project) tracks installed skills with metadata including GitHub tree SHAs for update detection. The Installation Engine in `src/installer.ts` handles both symlink and copy modes. All systems interact with the file system at standard locations like `~/.agents/` (global) and `.agents/` (project).

**Sources:** [package.json:6-9](), [src/cli.ts:1-63](), [src/agents.ts:1-110](), [src/installer.ts:1-40](), [src/skill-lock.ts:1-42]()

## The Agent Skills Lifecycle

Titled: "Agent Skills Lifecycle: From Creation to Consumption"
```mermaid
graph LR
    subgraph Developers["Skill Developers"]
        CreateSkill["Create SKILL.md<br/>with YAML frontmatter"]
        PublishGH["Publish to GitHub/GitLab"]
        RegisterSkill["Register at skills.sh"]
    end
    
    subgraph CLI["Skills CLI"]
        DiscoverCmd["find command<br/>Search registry"]
        AddCmd["add command<br/>Install from source"]
        UpdateCmd["check/update commands<br/>Keep skills current"]
        UseCmd["use command<br/>On-the-fly execution"]
        SyncCmd["experimental_sync<br/>Crawl node_modules"]
    end
    
    subgraph Users["Skill Users"]
        SelectAgent["70+ AI coding agents"]
        UseSkill["Use skills in projects"]
    end
    
    subgraph Storage["Skill Storage"]
        GlobalDir["~/.agents/skills/"]
        ProjectDir[".agents/skills/"]
        AgentDirs["Agent-specific dirs<br/>~/.claude/skills/"]
    end
    
    CreateSkill --> PublishGH
    PublishGH --> RegisterSkill
    RegisterSkill --> DiscoverCmd
    PublishGH --> AddCmd
    
    DiscoverCmd --> AddCmd
    AddCmd --> GlobalDir
    AddCmd --> ProjectDir
    SyncCmd --> ProjectDir
    GlobalDir -.symlink.-> AgentDirs
    ProjectDir -.symlink.-> AgentDirs
    
    AgentDirs --> SelectAgent
    SelectAgent --> UseSkill
    
    UpdateCmd --> GlobalDir
    UpdateCmd --> ProjectDir
```

**Description:** Skills are created as `SKILL.md` files with YAML frontmatter containing metadata. Developers publish skills to Git repositories and optionally register them at [skills.sh](https://skills.sh). Users discover skills through the `find` command or directly install from sources using the `add` command. The `experimental_sync` command allows syncing skills found in `node_modules`. Skills are installed to canonical directories (`.agents/skills/` or `~/.agents/skills/`) and symlinked to agent-specific directories. The `use` command allows using skills without permanent installation by generating prompts on-the-fly [README.md:23-33]().

**Sources:** [README.md:17-48](), [README.md:111-125](), [src/add.ts:1-30](), [src/find.ts:1-34](), [src/sync.ts:1-44]()

## Supported Agents and Installation Architecture

The skills CLI supports two categories of agents with different installation strategies:

| Agent Category | Examples | Installation Strategy |
|----------------|----------|----------------------|
| **Universal Agents** | `amp`, `codex`, `opencode`, `goose`, `iflow-cli` | Directly use `.agents/skills/` (no duplication) |
| **Non-Universal Agents** | `claude-code`, `cline`, `cursor`, `augment`, `continue` | Symlink or copy from `.agents/skills/` to agent-specific directories |

Titled: "Agent Installation Strategy Mapping"
```mermaid
graph TB
    subgraph Universal["Universal Agents"]
        Amp["amp"]
        Codex["codex"]
        OpenCode["opencode"]
        Goose["goose"]
    end
    
    subgraph NonUniversal["Non-Universal Agents"]
        Claude["claude-code"]
        Cline["cline"]
        Cursor["cursor"]
        Others["60+ others..."]
    end
    
    subgraph Canonical["Canonical Storage"]
        GlobalSkills[".agents/skills/<br/>or<br/>~/.agents/skills/<br/><br/>Source of truth"]
    end
    
    subgraph AgentSpecific["Agent-Specific Directories"]
        ClaudeDir["~/.claude/skills/"]
        ClineDir["~/.cline/skills/"]
        CursorDir["~/.cursor/skills/"]
    end
    
    Amp -.direct read.-> GlobalSkills
    Codex -.direct read.-> GlobalSkills
    OpenCode -.direct read.-> GlobalSkills
    Goose -.direct read.-> GlobalSkills
    
    GlobalSkills -.symlink or copy.-> ClaudeDir
    GlobalSkills -.symlink or copy.-> ClineDir
    GlobalSkills -.symlink or copy.-> CursorDir
    
    Claude --> ClaudeDir
    Cline --> ClineDir
    Cursor --> CursorDir
```

**Description:** The Agent Registry in `src/agents.ts` defines metadata for over 70 agents. Universal agents (those with `isUniversal: true` in their configuration) follow XDG Base Directory specifications and read skills directly from the canonical `.agents/skills/` location. Non-universal agents have specific directories that receive symlinks (recommended) or copies (fallback) from the canonical location. The `detectInstalledAgents()` function in `src/agents.ts` scans the file system to determine which agents are present on the user's machine.

**Sources:** [src/agents.ts:1-110](), [README.md:90-105](), [package.json:34-118]()

## Key Capabilities

The skills CLI provides the following core capabilities:

| Command | Functionality | Key Implementation |
|---------|--------------|-------------------|
| **add** | Install skills from multiple source types (GitHub, GitLab, local, URL) [README.md:34-58]() | `src/add.ts` |
| **use** | Use a skill without installing; generates a prompt or starts an agent [README.md:23-33]() | `src/use.ts` |
| **remove** | Uninstall skills from agents, cleaning up symlinks and canonical files | `src/remove.ts` |
| **list** | Display installed skills for all or specific agents | `src/list.ts` |
| **find** | Search the skills.sh registry interactively | `src/find.ts` |
| **update** | Update installed skills by comparing local metadata with remote | `src/cli.ts` & `src/skill-lock.ts` |
| **init** | Create new `SKILL.md` templates with proper structure | `src/cli.ts` |
| **experimental_sync** | Sync skills from `node_modules` into agent directories | `src/sync.ts` |

**Sources:** [README.md:11-125](), [package.json:16-28](), [src/cli.ts:1-63]()

## Installation Sources

The skills CLI supports several distinct source types, each handled by the source parser:

Titled: "Source Parsing and Normalization Flow"
```mermaid
graph LR
    Input["User Input"]
    
    subgraph SourceTypes["Source Types"]
        Local["local<br/>./path or /abs/path"]
        GitHub["github<br/>owner/repo or full URL"]
        GitLab["gitlab<br/>Full GitLab URL"]
        DirectURL["direct-url<br/>example.com/skill.md"]
        WellKnown["well-known<br/>example.com → /.well-known/"]
        Git["git<br/>git@host:repo.git"]
    end
    
    subgraph Parser["src/source-parser.ts"]
        ParseSource["parseSource()"]
    end
    
    subgraph Result["ParsedSource"]
        TypedSource["type: string<br/>url?: string<br/>localPath?: string<br/>ref?: string<br/>subpath?: string"]
    end
    
    Input --> ParseSource
    ParseSource --> Local
    ParseSource --> GitHub
    ParseSource --> GitLab
    ParseSource --> DirectURL
    ParseSource --> WellKnown
    ParseSource --> Git
    
    Local --> TypedSource
    GitHub --> TypedSource
    GitLab --> TypedSource
    DirectURL --> TypedSource
    WellKnown --> TypedSource
    Git --> TypedSource
```

**Description:** The `parseSource()` function in `src/source-parser.ts` implements pattern matching to normalize diverse input formats. It handles local paths, GitHub shorthand, full GitHub/GitLab URLs (parsing branch and path components), direct URLs, well-known endpoints, and generic Git URLs [README.md:34-58](). Each parsed type triggers different acquisition strategies: local sources use filesystem scanning, while remote sources involve cloning to temporary directories via `src/git.ts` or fetching via the provider system in `src/providers/`.

**Sources:** [README.md:28-58](), [src/source-parser.ts:1-50]()

## Technical Foundation

The skills CLI is built with the following technologies:

| Component | Technology | Notes |
|-----------|-----------|-------|
| **Runtime** | Node.js ≥22.20.0 | [package.json:144-146]() |
| **Language** | TypeScript | Compiled to ESM |
| **Build System** | `obuild` | [package.json:17](), [package.json:136]() |
| **CLI Framework** | Custom dispatcher | [src/cli.ts:1-63]() |
| **Prompts** | `@clack/prompts` | [package.json:130]() |
| **Git Operations** | `simple-git` | [package.json:139]() |
| **XDG Compliance** | `xdg-basedir` | [package.json:142]() |
| **Testing** | `vitest` | [package.json:25](), [package.json:141]() |

**Sources:** [package.json:16-152]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section provides a high-level overview of getting up and running with the `skills` CLI, an open agent skills ecosystem designed to extend coding agent capabilities [README.md:1-3](). The skills CLI allows developers to discover, install, update, and manage modular skill packages across multiple supported agents [README.md:6]().

For detailed installation options and system requirements, see [Installation](#2.1). For a fast-track tutorial covering common operations like adding and listing skills, see [Quick Start Guide](#2.2).

---

## Prerequisites and Execution Model

The `skills` CLI is designed to run ephemerally via `npx`, requiring no permanent global installation for standard use. It relies on Node.js and standard terminal environments to parse inputs, resolve remote or local skill sources, and write configurations to local agent directories.

Title: "Code-Level Execution Dispatch"
```mermaid
graph TD
    user["UserTerminal"] --> npx["npx skills <command>"]
    npx --> cli["src/cli.ts"]
    cli --> addCmd["src/commands/add.ts:runAdd()"]
    cli --> useCmd["src/commands/use.ts:runUse()"]
    cli --> listCmd["src/commands/list.ts:runList()"]
```
Sources: [README.md:17-33]()

---

## Installation Overview

The CLI can be executed on-demand using package runners or installed locally within a project workspace. 

For complete instructions regarding environment setup, binary aliases (`skills` and `add-skill`), and troubleshooting, see [Installation](#2.1).

Sources: [README.md:17-21]()

---

## Quick Start and Core Workflows

The primary user workflow involves discovering available skills from remote repositories (such as GitHub, GitLab, or Azure Repos) or local paths, selecting target agents, and installing them either interactively or non-interactively [README.md:34-58]().

Title: "Skill Lifecycle Workflow"
```mermaid
graph LR
    Start["User needs capability"] --> Discover["src/commands/find.ts:runFind()"]
    Discover --> Select["src/utils/search-multiselect.ts"]
    Select --> Install["src/commands/add.ts:runAdd()"]
    Install --> Engine["src/utils/installer.ts:installSkillForAgent()"]
    Engine --> Use["Coding Agent"]
```
Sources: [README.md:85-124]()

For a comprehensive walkthrough of common operations, options (`--global`, `--agent`, `--skill`, `--copy`), and sample commands, see [Quick Start Guide](#2.2).

---

## Next Steps

- **[Installation](#2.1)** — Detailed setup instructions, environment checks, and binary configurations.
- **[Quick Start Guide](#2.2)** — Fast-track tutorial for common operations like adding, listing, and running skills.
- **[Core Concepts](#3)** — Deep dive into SKILL.md formats, supported agents, and installation modes.
- **[CLI Commands Reference](#4)** — Comprehensive reference for all commands and options.

Sources: [README.md:1-125]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli.mjs](bin/cli.mjs)
- [package.json](package.json)

</details>



This page explains how to install the `skills` CLI tool. For information about installing agent skills using the CLI, see [Quick Start Guide](). For details on the CLI command structure, see [CLI Commands Reference]().

---

## Overview

The `skills` CLI is distributed as an ESM-based npm package [package.json:1-5]() and can be utilized via zero-installation execution (`npx`) or global installation. The CLI serves as the control plane for discovering, installing, and managing open agent capabilities across multiple AI coding assistants.

**Sources:** [package.json:1-5]()

---

## Prerequisites and Environment Requirements

The skills CLI enforces strict environment checks to ensure compatibility with modern Node.js features and ESM modules.

| Requirement | Specification | Code Reference | Notes |
| :--- | :--- | :--- | :--- |
| Node.js | `>= 22.20.0` | `package.json:144-146` | Enforced by the `engines` field in `package.json` |
| Package Manager | `pnpm@10.17.1` | `package.json:147` | Used for repository development and dependency resolution |
| Runtime Cache | Compile Cache Enabled | `bin/cli.mjs:6-12` | Utilizes `node:module` compile cache optimization if available |

**Sources:** [package.json:144-147](), [bin/cli.mjs:1-12]()

---

## Installation Methods

### Method 1: Using npx (Zero-Installation)

Execute CLI commands directly without permanently installing the package on your local system:

```bash
npx skills add vercel-labs/agent-skills
```

When invoked via `npx`, npm downloads the package transiently and executes the binary wrapper mapped in `package.json` [package.json:6-9]().

### Method 2: Global Installation

Install the package globally to make the command-line interface available system-wide:

```bash
npm install -g skills
```

This registers two command binaries in the system `PATH`:
*   `skills`: The primary entry point [package.json:7]().
*   `add-skill`: A shorthand alias pointing to the exact same execution target [package.json:8]().

**Sources:** [package.json:6-9]()

---

## Binary Mapping and Entry Points

The following diagram bridges the Natural Language Space (how users invoke the tool) to the Code Entity Space (the physical files implementing the entry points).

**Diagram: CLI Binary Mapping**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        ["UserCommand"]["'skills' or 'add-skill' invocation"]
    end

    subgraph "Package_Definition"
        ["PkgJson"]["package.json bin field"]
    end

    subgraph "Code_Entity_Space"
        ["BinCli"]["bin/cli.mjs"]
        ["DistCli"]["dist/cli.mjs"]
        ["SrcCli"]["src/cli.ts"]
    end

    ["UserCommand"] -->|"resolves binary"| ["PkgJson"]
    ["PkgJson"] -->|"points to"| ["BinCli"]
    ["BinCli"] -->|"dynamic import"| ["DistCli"]
    ["DistCli"] -->|"compiled from"| ["SrcCli"]
```

**Sources:** [package.json:6-9](), [bin/cli.mjs:1-14]()

---

## Execution Flow and Startup Optimization

When the CLI wrapper is executed, it configures Node.js compilation caches before loading the transpiled application logic.

**Diagram: Execution Flow**

```mermaid
graph TD
    subgraph "Execution_Environment"
        ["NodeRuntime"]["Node.js >=22.20.0 Process"]
    end

    subgraph "Code_Entity_Space"
        ["BinCliScript"]["bin/cli.mjs"]
        ["CompileCache"]["module.enableCompileCache()"]
        ["DistCliModule"]["dist/cli.mjs"]
        ["SrcCliDispatcher"]["src/cli.ts"]
    end

    ["NodeRuntime"] -->|"executes shebang"| ["BinCliScript"]
    ["BinCliScript"] -->|"checks process.env.NODE_DISABLE_COMPILE_CACHE"| ["CompileCache"]
    ["BinCliScript"] -->|"imports bundle"| ["DistCliModule"]
    ["DistCliModule"] -->|"routes execution to"| ["SrcCliDispatcher"]
```

The wrapper script `bin/cli.mjs` safely attempts to enable Node.js compile caching [bin/cli.mjs:6-12] before importing the compiled output bundle located at `../dist/cli.mjs` [bin/cli.mjs:14].

**Sources:** [bin/cli.mjs:1-14]()

---

## Package Distribution and Build Assets

The published npm package bundle is carefully restricted to essential artifacts via the `files` array in `package.json`:

| Asset Directory / File | Code Reference | Description |
| :--- | :--- | :--- |
| `dist/` | `package.json:11` | Compiled production JavaScript output |
| `bin/` | `package.json:12` | Executable wrapper scripts (`bin/cli.mjs`) |
| `README.md` | `package.json:13` | Repository documentation |
| `ThirdPartyNoticeText.txt` | `package.json:14` | Generated dependency license attributions |

The build lifecycle is governed by the `prepublishOnly` script [package.json:21](), which invokes license generation (`scripts/generate-licenses.ts`) and the `obuild` bundler [package.json:17-18]().

**Sources:** [package.json:10-21]()

---

## Updating the CLI

### Using npx
To run the absolute latest version without persistent installation:
```bash
npx skills@latest <command>
```

### Global Installation
To upgrade a global installation via npm:
```bash
npm install -g skills@latest
```

**Sources:** [package.json:1-3]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/add.ts](src/add.ts)

</details>



This page provides a fast-track tutorial for the most common operations with the skills CLI. It covers adding skills from various sources, listing installed skills, and using skills without permanent installation.

For detailed installation instructions, see [Installation](2.1). For comprehensive command documentation, see [CLI Commands Reference](4). For conceptual background on skills, agents, and directory structures, see [Core Concepts](3).

Sources: [README.md:1-15]()

---

## First Skill Installation

The most common operation is adding a skill from a GitHub repository. The CLI handles source parsing, skill discovery, agent detection, and installation automatically with interactive prompts.

**Basic command:**

```bash
npx skills add vercel-labs/agent-skills
```

This command triggers the complete installation pipeline implemented in `runAdd()` [src/add.ts:1-207]().

**What happens:**

1. **Source Parsing**: The `parseSource()` function normalizes the GitHub shorthand to a `ParsedSource` object [src/add.ts:6-6]().
2. **Repository Cloning**: `cloneRepo()` creates a temporary directory and clones the repository [src/add.ts:9-9]().
3. **Skill Discovery**: `discoverSkills()` searches predefined paths for `SKILL.md` files [src/add.ts:10-10]().
4. **Interactive Selection**: If multiple skills exist, `searchMultiselect()` presents a fuzzy-searchable list [src/add.ts:8-8]().
5. **Agent Detection**: `detectInstalledAgents()` identifies which coding agents are installed on the local machine [src/add.ts:20-27]().
6. **Scope Selection**: User chooses between project (`./.agents/skills/`) or global (`~/.agents/skills/`) installation [src/add.ts:1-207]().
7. **Mode Selection**: User chooses between symlink (recommended) or copy installation [src/add.ts:1-207]().
8. **Installation**: `installSkillForAgent()` copies files to the canonical directory and creates symlinks for non-universal agents [src/add.ts:11-18]().
9. **Lock File Update**: `addSkillToLock()` tracks installation for future updates [src/add.ts:44-50]().

Sources: [README.md:17-21](), [src/add.ts:1-207]()

---

## Installation Pipeline Flow

```mermaid
graph TB
    Input["npx skills add vercel-labs/agent-skills"]
    
    ParseSource["parseSource()<br/>src/source-parser.ts"]
    CloneRepo["cloneRepo()<br/>src/git.ts"]
    DiscoverSkills["discoverSkills()<br/>src/skills.ts"]
    SearchMultiselect["searchMultiselect()<br/>src/prompts/search-multiselect.ts"]
    DetectAgents["detectInstalledAgents()<br/>src/agents.ts"]
    SelectScope["p.select()<br/>Global or Project"]
    SelectMode["p.select()<br/>Symlink or Copy"]
    InstallLoop["installSkillForAgent()<br/>src/installer.ts"]
    AddLock["addSkillToLock()<br/>src/skill-lock.ts"]
    Complete["Installation Complete"]
    
    Input --> ParseSource
    ParseSource --> CloneRepo
    CloneRepo --> DiscoverSkills
    DiscoverSkills --> SearchMultiselect
    SearchMultiselect --> DetectAgents
    DetectAgents --> SelectScope
    SelectScope --> SelectMode
    SelectMode --> InstallLoop
    InstallLoop --> AddLock
    AddLock --> Complete
```

This diagram maps the user command to the specific functions that execute each step of the installation process.

Sources: [src/add.ts:1-207]()

---

## Source Format Examples

The skills CLI supports multiple source formats, all handled by `parseSource()` [src/add.ts:6-6]().

| Source Format | Example | Type Detected |
|---------------|---------|---------------|
| GitHub shorthand | `vercel-labs/agent-skills` | `github` |
| Full GitHub URL | `https://github.com/vercel-labs/agent-skills` | `github` |
| Direct skill path | `https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines` | `github` (with `subpath`) |
| GitLab URL | `https://gitlab.com/org/repo` | `gitlab` |
| Git URL | `git@github.com:vercel-labs/agent-skills.git` | `git` |
| Local path | `./my-local-skills` | `local` |
| Well-known endpoint | `https://example.com` (with `/.well-known/skills/`) | `well-known` |

**Examples:**

```bash
# GitHub shorthand (most common)
npx skills add vercel-labs/agent-skills

# Install from a specific subdirectory
npx skills add https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines

# Local development
npx skills add ./my-local-skills
```

Sources: [README.md:34-58](), [src/add.ts:6-6]()

---

## Using Skills Without Installing

You can generate a prompt for a skill or launch an agent interactively without permanent installation using `skills use`.

```bash
# Generate prompt and pipe to an agent
npx skills use vercel-labs/agent-skills@web-design-guidelines | claude

# Start an agent interactively with the skill
npx skills use vercel-labs/agent-skills --skill web-design-guidelines --agent claude-code
```

**Implementation:** `runUse()` resolves the source, selects the skill, and generates a prompt. If `--agent` is provided, it calls `startAgent()` to launch the specified binary with the generated prompt as input.

Sources: [README.md:23-33]()

---

## Non-Interactive Installation

For CI/CD environments or scripted installations, use flags to bypass prompts:

```bash
# Install specific skills to specific agents globally without prompts
npx skills add vercel-labs/agent-skills \
  --skill frontend-design \
  --agent claude-code \
  --global \
  --yes

# Install all skills to all agents (equivalent to --all)
npx skills add vercel-labs/agent-skills --all
```

The `--yes` flag is checked throughout `runAdd` to skip confirmation prompts. The `--all` flag is shorthand for `--skill '*' --agent '*' --yes`.

| Flag | Short | Description |
|------|-------|-------------|
| `--global` | `-g` | Install to user directory instead of project [README.md:87]() |
| `--agent` | `-a` | Target specific agents (e.g., `claude-code`) [README.md:88]() |
| `--skill` | `-s` | Install specific skills by name [README.md:89]() |
| `--yes` | `-y` | Skip all confirmation prompts [README.md:92]() |
| `--all` | | Shorthand for `--skill '*' --agent '*' --yes` [README.md:93]() |

Sources: [README.md:83-94, 95-124](), [src/add.ts:1-207]()

---

## Listing Installed Skills

The `list` command scans both canonical and agent-specific directories to show installed skills:

```bash
# List all installed skills (project and global)
npx skills list

# List only global skills
npx skills list -g

# Filter by specific agents
npx skills list -a claude-code
```

**Implementation:** The `runList` command uses `discoverSkills()` to scan the canonical directory `.agents/skills/` and agent-specific directories like `.claude/skills/`.

Sources: [README.md:95-124]()

---

## Agent Selection Process

```mermaid
flowchart TD
    Start["runAdd() invoked<br/>src/add.ts"]
    CheckFlag{"--agent flag<br/>provided?"}
    
    AllAgents["Use all agents<br/>validAgents as AgentType[]"]
    SpecifiedAgents["Use specified agents<br/>options.agent as AgentType[]"]
    
    DetectAgents["detectInstalledAgents()<br/>src/agents.ts"]
    CheckDetected{"Agents<br/>detected?"}
    
    NoAgents["installedAgents.length === 0"]
    CheckYes1{"--yes flag?"}
    UseAll["Use all agents"]
    
    PromptAll["promptForAgents()<br/>src/add.ts"]
    
    OneAgent["installedAgents.length === 1"]
    CheckYes2{"--yes flag?"}
    AutoSelect["Auto-select detected<br/>+ ensureUniversalAgents()"]
    
    Interactive["selectAgentsInteractive()<br/>src/add.ts"]
    
    Continue["Continue to scope selection"]
    
    Start --> CheckFlag
    CheckFlag -->|"'*'"| AllAgents
    CheckFlag -->|"['agent1', 'agent2']"| SpecifiedAgents
    CheckFlag -->|"undefined"| DetectAgents
    
    AllAgents --> Continue
    SpecifiedAgents --> Continue
    
    DetectAgents --> CheckDetected
    CheckDetected -->|"0"| NoAgents
    CheckDetected -->|"1"| OneAgent
    CheckDetected -->|">1"| CheckYes2
    
    NoAgents --> CheckYes1
    CheckYes1 -->|"true"| UseAll
    CheckYes1 -->|"false"| PromptAll
    UseAll --> Continue
    PromptAll --> Continue
    
    OneAgent --> CheckYes2
    CheckYes2 -->|"true"| AutoSelect
    CheckYes2 -->|"false"| Interactive
    AutoSelect --> Continue
    
    Interactive --> Continue
```

**Agent Detection:** The `detectInstalledAgents()` function checks for each agent's presence by calling their `detectInstalled()` method [src/add.ts:20-27]().

**Universal Agents:** The `ensureUniversalAgents()` function guarantees that universal agents (those using the shared `.agents/skills/` directory) are always included when auto-selecting.

Sources: [src/add.ts:20-27]()

---

## Installation Scope and Mode

### Scope Selection

Controlled by the `--global` flag or interactive prompt [src/add.ts:1-207]():

| Scope | Location | Use Case |
|-------|----------|----------|
| **Project** (default) | `./.agents/skills/` | Committed with project [README.md:87]() |
| **Global** | `~/.agents/skills/` | Available across all projects [README.md:87]() |

### Mode Selection

Controlled by the `--copy` flag or interactive prompt [src/add.ts:1-207]():

| Mode | Description |
|------|-------------|
| **Symlink** (recommended) | Single source of truth, easy updates [README.md:91]() |
| **Copy** | Independent copies for each agent [README.md:91]() |

Sources: [README.md:83-94](), [src/add.ts:1-207]()

---

## Updating Skills

Once skills are tracked in lock files, use the `update` command to apply latest changes:

```bash
# Update all installed skills
npx skills update

# Update a specific skill
npx skills update my-skill
```

**Implementation:** `runUpdate()` identifies outdated skills by comparing the `skillFolderHash` in the lock file with the remote GitHub tree SHA.

Sources: [README.md:17-124]()

---

## File Operations During Installation

```mermaid
graph TB
    subgraph "Canonical Directory"
        Canonical["~/.agents/skills/<br/>or ./.agents/skills/"]
        SkillFolder["skill-name/<br/>├── SKILL.md<br/>└── (other files)"]
    end
    
    subgraph "Universal Agents"
        Amp["amp reads<br/>~/.agents/skills/ directly"]
        Cline["cline reads<br/>~/.agents/skills/ directly"]
        Cursor["cursor reads<br/>~/.agents/skills/ directly"]
    end
    
    subgraph "Non-Universal Agents"
        ClaudeSkills["~/.claude/skills/<br/>skill-name → symlink"]
        GooseSkills["~/.config/goose/skills/<br/>skill-name → symlink"]
        WindsurfSkills["~/.codeium/windsurf/skills/<br/>skill-name → symlink"]
    end
    
    Canonical --> SkillFolder
    SkillFolder --> Amp
    SkillFolder --> Cline
    SkillFolder --> Cursor
    
    SkillFolder -.symlink.-> ClaudeSkills
    SkillFolder -.symlink.-> GooseSkills
    SkillFolder -.symlink.-> WindsurfSkills
```

**Symlink Process** [src/add.ts:11-18]():
1. For each non-universal agent, `getInstallPath()` determines the agent-specific path.
2. `symlinkSync()` creates a symbolic link from the agent directory to the canonical directory.
3. On failure, falls back to a direct copy.

Sources: [src/add.ts:11-18]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the fundamental concepts of the skills CLI: what skills are, how agents consume them, where they are installed, and how they are sourced. These concepts form the foundation for understanding the CLI's architecture and behavior.

For detailed command usage, see [CLI Commands Reference](#4). For implementation details, see [Architecture and Implementation](#5).

---

## Overview

The skills CLI implements a package manager for AI agent skills with four core abstractions:

1.  **Skills** - `SKILL.md` files containing reusable instruction sets.
2.  **Agents** - AI coding assistants that consume skills (over 70 supported).
3.  **Installation** - Placement strategies (scope + mode) determining where skills are stored.
4.  **Sources** - Origin points for skills (GitHub, GitLab, local paths, URLs, archives, and well-known endpoints).

These concepts interact through a type system defined in `src/types.ts` and orchestrated by the CLI commands.

Sources: [src/types.ts:1-133](), [README.md:1-125]()

---

## Skill Structure

### The Skill Interface

Skills are represented internally by the `Skill` interface, which captures metadata and content from the source file.

```typescript
export interface Skill {
  name: string;           // Unique identifier (lowercase, hyphens)
  description: string;    // Brief explanation of purpose
  path: string;           // Filesystem location
  rawContent?: string;    // Raw SKILL.md content for hashing
  pluginName?: string;    // Name of the plugin this skill belongs to
  metadata?: Record<string, unknown>; // Optional metadata
}
```

**Diagram: Skill Data Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        [SKILLMD["SKILL.md File"]] -- "Parsed from" --> [YAMLFRONT["YAML Frontmatter"]]
        [SKILLMD] -- "Body content" --> [MDCONTENT["Markdown Instructions"]]
    end
    
    subgraph "Code Entity Space"
        [YAMLFRONT] --> [NameProp["name: string"]]
        [YAMLFRONT] --> [DescProp["description: string"]]
        [MDCONTENT] --> [RawProp["rawContent?: string"]]
        [SKILLMD] --> [PathProp["path: string"]]
    end

    [NameProp] --> [FinalSkill["Skill Object"]]
    [DescProp] --> [FinalSkill]
    [RawProp] --> [FinalSkill]
    [PathProp] --> [FinalSkill]
```

Sources: [src/types.ts:79-88](), [README.md:111-125]()

### SKILL.md Format

Skills are defined in markdown files with YAML frontmatter. For complete details, see [What are Skills?](#3.1).

| Component | Required | Description |
| :--- | :--- | :--- |
| `name` | Yes | Lowercase identifier with hyphens. |
| `description` | Yes | Purpose and use case explanation. |
| `metadata` | No | Optional key-value pairs for extended configuration. |
| Markdown body | Yes | Instructions for the agent. |

Sources: [src/types.ts:79-88](), [README.md:111-125]()

---

## Agent Architecture

### Agent Type System

The CLI supports numerous agents defined by the `AgentType` union type and configured through `AgentConfig` interfaces. For detailed information, see [Supported Agents](#3.2).

**Diagram: Agent Configuration and Discovery**

```mermaid
graph TB
    subgraph "Natural Language Space"
        [UserAgent["User's AI Agent"]] -- "Targeted by name" --> [AgentName["'claude-code'"]]
    end

    subgraph "Code Entity Space"
        [AgentType["AgentType Union [src/types.ts:1-77]"]] -- "Matches" --> [AgentIDs["'claude-code' | 'cursor' | ..."]]
        [AgentConfig["AgentConfig Interface [src/types.ts:90-101]"]] -- "defines" --> [ConfigProps["Properties"]]
    end

    [AgentIDs] -- "Validated against" --> [ConfigProps]
    [ConfigProps] -- "detectInstalled()" --> [DetectFunc["detectInstalled: () => Promise<boolean> [src/types.ts:96-96]"]]
    [ConfigProps] -- "skillsDir" --> [ProjectStorage["skillsDir: string [src/types.ts:93-93]"]]
    [ConfigProps] -- "globalSkillsDir" --> [GlobalStorage["globalSkillsDir: string | undefined [src/types.ts:95-95]"]]

    [AgentName] -- "Input string" --> [AgentIDs]
```

Sources: [src/types.ts:1-77](), [src/types.ts:90-101]()

### Universal vs Non-Universal Agents

| Category | Agents | Skills Directory | Installation Method |
| :--- | :--- | :--- | :--- |
| **Universal** | `universal`, `opencode`, `codex`, `goose`, etc. | `.agents/skills/` or `~/.config/agents/skills/` | Direct - agents read from canonical directory. |
| **Non-Universal** | `claude-code`, `cline`, `cursor`, etc. | Agent-specific paths (`.claude/skills/`, etc.) | Symlink/copy from canonical directory. |

Sources: [src/types.ts:77](), [README.md:5-7](), [README.md:117-125]()

---

## Installation Architecture

### Scopes and Modes

The installation system uses two dimensions: **scope** (where) and **mode** (how). For comprehensive information, see [Installation Scopes and Modes](#3.3).

**Diagram: Installation Matrix**

```mermaid
graph TD
    [InstallCmd["'skills add'"]] -- "Option: --global" --> [ScopeCheck["Scope Selection"]]
    [InstallCmd] -- "Option: --copy" --> [ModeCheck["Mode Selection"]]

    [ScopeCheck] -- "Default" --> [ProjectDir["Project Scope"]]
    [ScopeCheck] -- "Global" --> [UserDir["Global Scope"]]

    [ModeCheck] -- "Default" --> [SymlinkOp["Symlink Mode"]]
    [ModeCheck] -- "Copy" --> [CopyOp["Copy Mode"]]

    [ProjectDir] -- "Location" --> [CanonicalStorage["./.agents/skills/"]]
    [UserDir] -- "Location" --> [CanonicalStorageGlobal["~/.agents/skills/"]]

    [CanonicalStorage] -- "Applied to" --> [AgentSpecificDir["Agent-specific path"]]
```

Sources: [README.md:74-94](), [README.md:117-125]()

---

## Source Types

### ParsedSource Type System

Source inputs (URLs, paths, or shorthands) are normalized into a `ParsedSource` interface. For complete details, see [Source Types](#3.4).

```typescript
export interface ParsedSource {
  type: 'github' | 'gitlab' | 'git' | 'local' | 'well-known' | 'download';
  url: string;
  subpath?: string;
  localPath?: string;
  ref?: string;
  skillFilter?: string;
}
```

Sources: [src/types.ts:103-111]()

### Source Type Reference

| Type | Input Example | Description |
| :--- | :--- | :--- |
| `local` | `./my-skills` | Local filesystem path. |
| `github` | `owner/repo` | GitHub repository (shorthand or URL). |
| `gitlab` | `https://gitlab.com/org/repo` | GitLab repository URL. |
| `git` | `git@github.com:owner/repo.git` | Generic Git URL. |
| `well-known` | `example.com` | RFC 8615 well-known endpoint. |
| `download` | `https://example.com/skill` | Direct SKILL.md or archive download. |

Sources: [README.md:36-58](), [src/types.ts:104]()

---

## Remote Skill Representation

Skills fetched from remote host providers (like well-known endpoints or remote registries) use the `RemoteSkill` interface to preserve origin metadata.

```typescript
export interface RemoteSkill {
  name: string;
  description: string;
  content: string;
  installName: string;
  sourceUrl: string;
  providerId: string;
  sourceIdentifier: string;
  metadata?: Record<string, unknown>;
}
```

Sources: [src/types.ts:116-133]()

---

## Directory Structure

The CLI follows standardized directory conventions for storing skills, ensuring compatibility with XDG Base Directory specifications and project-level isolation. For detailed breakdowns, see [Directory Structure](#3.5).

Sources: [src/types.ts:93-95](), [README.md:117-125]()

---

## Summary

The skills CLI's core concepts define a flexible package management system:

*   **Skills** are `SKILL.md` files containing metadata and instructions.
*   **Agents** are coding assistants categorized as universal or non-universal.
*   **Installation** uses a matrix of scope (global/project) and mode (symlink/copy).
*   **Sources** support diverse formats including GitHub, GitLab, local paths, archives, and well-known endpoints.

For detailed information about each concept, see the child pages: [What are Skills?](#3.1), [Supported Agents](#3.2), [Installation Scopes and Modes](#3.3), [Source Types](#3.4), and [Directory Structure](#3.5).

Sources: [src/types.ts:1-133](), [README.md:1-125]()

---

# Page: What are Skills?

# What are Skills?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/skills.ts](src/skills.ts)
- [tests/sanitize-name.test.ts](tests/sanitize-name.test.ts)
- [tests/skill-matching.test.ts](tests/skill-matching.test.ts)

</details>



This document defines what an agent skill is, explains the structure and format of `SKILL.md` files, and provides technical details on how skills are parsed, discovered, and represented in the codebase.

## Overview

Skills are reusable instruction sets and tool definitions that extend coding agent capabilities. Technically, a skill is a directory containing a `SKILL.md` file which provides the agent with specialized knowledge or workflows [src/skills.ts:66-74]().

The `skills` CLI acts as a package manager for these entities, allowing them to be discovered, installed, and updated across various AI agents. Skills follow a standardized format to ensure they remain agent-agnostic while providing enough metadata for the CLI to manage them.

Sources: [src/skills.ts:66-74](), [README.md:1-7]()

## The SKILL.md Format

A skill is defined by a `SKILL.md` file. The system uses a frontmatter parser to extract metadata while safely catching parsing or type errors [src/skills.ts:80-98]().

### Anatomy of SKILL.md

1.  **YAML Frontmatter**: Structured metadata between `---` delimiters.
2.  **Markdown Content**: The actual instructions, examples, and documentation for the agent.

```markdown
---
name: skill-identifier
description: Brief explanation of what the skill does
metadata:
  internal: false  # Optional: hide from normal discovery
---

# Skill Instructions

Detailed steps for the agent to follow...
```

Sources: [src/skills.ts:80-133]()

### Data Extraction and Validation

The `parseSkillMd` function in [src/skills.ts:80-133]() is the primary entry point for converting a file into a `Skill` object. It enforces strict type checks on frontmatter fields (e.g., ensuring `name` and `description` are strings) [src/skills.ts:109-115]().

| Field | Requirement | Implementation Detail |
| :--- | :--- | :--- |
| **Name** | Required | Extracted from frontmatter. Must be a non-empty string [src/skills.ts:100-115](). |
| **Description** | Required | Extracted from frontmatter. Must be a non-empty string [src/skills.ts:100-115](). |
| **Metadata** | Optional | Arbitrary YAML object stored in `metadata` [src/skills.ts:120-131](). |
| **Internal Flag** | Optional | If `metadata.internal` is true, the skill is hidden unless `INSTALL_INTERNAL_SKILLS=1` is set [src/skills.ts:120-124](). |

Sources: [src/skills.ts:80-133]()

## Code Entity Space: The Skill Object

When a skill is discovered or downloaded, it is represented by the `Skill` interface (for local/cloned skills) or the `RemoteSkill` interface (for skills fetched from host providers).

Title: Mapping SKILL.md to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        YAML["YAMLFrontmatter"]
        MD["MarkdownBody"]
    end

    subgraph "CodeEntitySpace"
        SkillInterface["Skill"]
        NameField["name:string"]
        DescField["description:string"]
        RawField["rawContent:string"]
        PathField["path:string"]
        MetaField["metadata:Record"]
    end

    YAML -- "parseFrontmatter" --> NameField
    YAML -- "parseFrontmatter" --> DescField
    YAML -- "parseFrontmatter" --> MetaField
    MD -- "readFile" --> RawField
    YAML -- "readFile" --> RawField
    
    SkillInterface --> NameField
    SkillInterface --> DescField
    SkillInterface --> RawField
    SkillInterface --> PathField
    SkillInterface --> MetaField
```

Sources: [src/skills.ts:80-133]()

### Implementation of parseSkillMd

The logic for transforming raw file content into the system's internal representation follows a validation pipeline defined in [src/skills.ts:80-133]().

Title: parseSkillMd Logic Flow
```mermaid
flowchart TD
    Input["skillMdPath"] --> ReadFile["readFile"]
    ReadFile --> ParseFM["parseFrontmatter"]
    ParseFM --> ValidateFields["validateNameAndDescription"]
    
    ValidateFields -- "Invalid/Missing" --> ReturnNull["returnNull"]
    ValidateFields -- "Valid" --> InternalCheck["isInternalCheck"]
    
    InternalCheck -- "Internal&Hidden" --> ReturnNull
    InternalCheck -- "Public" --> Construct["constructSkillObject"]
    
    Construct --> ReturnSkill["returnSkill"]

    subgraph "CodeConstruct"
        Construct -- "dirname" --> ObjPath["path"]
        Construct -- "data.name" --> ObjName["name"]
        Construct -- "content" --> ObjRaw["rawContent"]
    end
```

Sources: [src/skills.ts:80-133]()

## Discovery Mechanism

Skills are discovered by searching for `SKILL.md` files through directory trees. The `discoverSkills` function coordinates directory traversal, plugin parsing, and local lock file checks [src/skills.ts:180-202]().

### Priority Search and Directory Structures
The system searches standard agent project directories such as `.agents/skills`, `.claude/skills`, `.cline/skills`, and others defined in [src/skills.ts:12-43]().

### Deduplication and Safety
*   **Path Validation**: `isSubpathSafe` validates that resolved subpaths stay within the base directory, preventing path traversal attacks [src/skills.ts:173-178]().
*   **Bounded Depth**: Discovery uses bounded recursive search functions like `findSkillDirs` with depth limit constraints [src/skills.ts:135-157]().

Sources: [src/skills.ts:12-43](), [src/skills.ts:135-202]()

## Usage in Agents

When a skill is installed, the `rawContent` (including the frontmatter) is made accessible to target agents. The CLI maps these universal skill definitions to agent-specific storage requirements.

Sources: [src/skills.ts:80-133]()

---

# Page: Supported Agents

# Supported Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents.ts](src/agents.ts)
- [src/types.ts](src/types.ts)

</details>



This page documents the coding agents supported by the skills CLI and their configurations as defined in `src/agents.ts` and `src/types.ts`. The CLI supports over 75 agent types, categorized into **universal agents** that share common directory structures (such as `.agents/skills/`), and **non-universal agents** that maintain agent-specific skill directories.

Each agent configuration specifies project-scoped and global-scoped skill directories, along with asynchronous detection logic to determine if the agent is present on the host system.

---

## Agent Architecture: Universal vs Non-Universal

The agent system implements a two-tier architecture designed to optimize skill storage, discovery, and sharing across different AI coding tools. This distinction is governed by the `skillsDir` property within the `AgentConfig` interface [src/types.ts:93-106]() and helper utilities.

### Diagram: Natural Language Space to Code Entity Space (Agent Classification)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["Universal Agents"]
        B["Non-Universal Agents"]
    end
    
    subgraph "CodeEntitySpace"
        C["AgentType: types.ts"]
        D["AgentConfig: types.ts"]
        E["agents: Record<AgentType, AgentConfig> src/agents.ts"]
        F["skillsDir: string"]
        G["globalSkillsDir: string | undefined"]
    end
    
    A -->|"MapsTo"| C
    B -->|"MapsTo"| C
    C -->|"ConfiguredBy"| D
    D -->|"Instance"| E
    E -->|"Defines"| F
    E -->|"Defines"| G
```

Sources: [src/agents.ts:80-202](), [src/types.ts:1-106]()

### Universal Agents
- These agents share the canonical `.agents/skills/` directory directly.
- They avoid the overhead of symbolic links or file duplication within project contexts.
- Configuration examples include `amp` [src/agents.ts:90-98](), `cline` [src/agents.ts:179-187](), and several others.

### Non-Universal Agents
- These agents rely on agent-specific directory paths (e.g., `.claude/skills/` for `claude-code` [src/agents.ts:155-165](), `.aider-desk/skills/` for `aider-desk` [src/agents.ts:81-89](), or `.codeartsdoer/skills/` for `codearts-agent` [src/agents.ts:188-196]()).
- During installation, the CLI establishes symlinks from the canonical source to these specific targets.

Sources: [src/agents.ts:80-202](), [src/types.ts:1-106]()

---

## Agent Registry Structure and Types

The core type definitions and registry mapping are structured to provide strict type safety across all 75+ supported agents.

### Diagram: Type System & Registry Mapping

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        T["AgentType types.ts"]
        AC["AgentConfig types.ts"]
        R["agents Record<AgentType, AgentConfig> src/agents.ts"]
        
        T -->|"KeyOf"| R
        AC -->|"ValueOf"| R
    end
    
    subgraph "Fields"
        AC --> N["name: string"]
        AC --> DN["displayName: string"]
        AC --> SD["skillsDir: string"]
        AC --> GSD["globalSkillsDir: string | undefined"]
        AC --> DI["detectInstalled: () => Promise<boolean>"]
    end
```

Sources: [src/agents.ts:80-89](), [src/types.ts:1-106]()

The `AgentConfig` interface defined in `src/types.ts` specifies the mandatory and optional properties for every registered agent:

```ts
export interface AgentConfig {
  name: string;
  displayName: string;
  skillsDir: string;
  globalSkillsDir: string | undefined;
  detectInstalled: () => Promise<boolean>;
  showInUniversalList?: boolean;
  showInUniversalPrompt?: boolean;
  createProjectSkillsDirByDefault?: boolean;
}
```
Sources: [src/types.ts:93-106]()

---

## XDG Base Directory Compliance

The CLI integrates the `xdg-basedir` package (`xdgConfig`) to determine configuration directories consistently across platforms, aligning with tools like OpenCode, Amp, and Goose [src/agents.ts:4]().

- `configHome` falls back to `~/.config` if `xdgConfig` is undefined [src/agents.ts:9]().
- Global paths for tools like `amp` are constructed relative to `configHome` (`join(configHome, 'agents/skills')`) [src/agents.ts:94]().
- Dedicated environment variables (e.g., `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `VIBE_HOME`, `AUTOHAND_HOME`) take precedence when set [src/agents.ts:10-16]().

Sources: [src/agents.ts:1-19](), [src/agents.ts:90-98]()

---

## Agent Detection System

The CLI dynamically discovers which coding agents are present on a user's machine by executing the `detectInstalled` function defined for each agent [src/agents.ts:86-88]().

### Detection Strategies
1. **Home Directory Checks**: Validating the existence of dotfolders or configuration directories using `existsSync` [src/agents.ts:3](). For instance, `claude-code` checks `claudeHome` [src/agents.ts:162-164]().
2. **Current Working Directory Checks**: Checking local project workspace folders (e.g., `astrbot` checking `data/skills` or home configuration) [src/agents.ts:124-126]().
3. **Application Bundle Checks**: Specialized checks for desktop apps, such as `isZCodeInstalled` checking `/Applications/ZCode.app` or `isMiniMaxCodeInstalled` checking `/Applications/MiniMax Code.app` [src/agents.ts:54,68]().
4. **Environment Fallbacks**: Checking environment overrides such as `CODEX_HOME` or `AUTOHAND_HOME` [src/agents.ts:10,14]().

Sources: [src/agents.ts:20-89](), [src/agents.ts:155-165]()

---

## Selected Agent Configurations

The `agents` dictionary maps each `AgentType` to its respective `AgentConfig` runtime object. Below are representative examples from the registry:

| Agent Name (`AgentType`) | Display Name | Project Skills Directory (`skillsDir`) | Global Skills Directory (`globalSkillsDir`) |
| :--- | :--- | :--- | :--- |
| `aider-desk` [src/agents.ts:81] | AiderDesk [src/agents.ts:83] | `.aider-desk/skills` [src/agents.ts:84] | `~/.aider-desk/skills` [src/agents.ts:85] |
| `amp` [src/agents.ts:90] | Amp [src/agents.ts:92] | `.agents/skills` [src/agents.ts:93] | `~/.config/agents/skills` [src/agents.ts:94] |
| `antigravity` [src/agents.ts:99] | Antigravity [src/agents.ts:101] | `.agents/skills` [src/agents.ts:102] | `~/.gemini/antigravity/skills` [src/agents.ts:103] |
| `claude-code` [src/agents.ts:155] | Claude Code [src/agents.ts:157] | `.claude/skills` [src/agents.ts:158] | `~/.claude/skills` [src/agents.ts:159] |
| `openclaw` [src/agents.ts:166] | OpenClaw [src/agents.ts:168] | `skills` [src/agents.ts:169] | Dynamic via `getOpenClawGlobalSkillsDir()` [src/agents.ts:34-48] |
| `cline` [src/agents.ts:179] | Cline [src/agents.ts:181] | `.agents/skills` [src/agents.ts:182] | `~/.agents/skills` [src/agents.ts:183] |

Sources: [src/agents.ts:80-202](), [src/types.ts:1-77]()

---

## Path Resolution and Scope Data Flow

When installing skills, path resolution uses the agent's configuration fields alongside the installation scope (global or project-local).

### Diagram: Path Resolution Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS["Determine Target Path for Agent Skill"]
    end
    
    subgraph "CodeEntitySpace"
        TC["AgentType types.ts"]
        CFG["agents Record<AgentType, AgentConfig> src/agents.ts"]
        SVD["skillsDir string"]
        GSV["globalSkillsDir string | undefined"]
        
        NS -->|"Input"| TC
        TC -->|"Lookup"| CFG
        CFG -->|"LocalScope"| SVD
        CFG -->|"GlobalScope"| GSV
    end
```

Sources: [src/agents.ts:80-202](), [src/types.ts:93-106]()

---

# Page: Installation Scopes and Modes

# Installation Scopes and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer.ts](src/installer.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)

</details>



The skills CLI implements a two-dimensional installation architecture that manages how and where skills are stored on a user's system.
- **Scopes** determine the base directory (Project vs. Global vs. Eve Subagent).
- **Modes** determine the storage strategy (Symlink vs. Copy).

This architecture enables skill sharing across 70+ agents while respecting agent-specific directory conventions. The system distinguishes between **Universal Agents** (which directly use `.agents/skills/`) and **Non-Universal Agents** (which require symlinks or copies from agent-specific directories).

## Installation Scopes

Installation scopes determine the root directory for skill storage. The `getCanonicalSkillsDir()` function [src/installer.ts:128-131]() selects between project and global paths based on the `global` boolean parameter.

### Project Scope (Default)

Project scope uses the current working directory as the base [src/installer.ts:129]().

- **Canonical location:** `./.agents/skills/<skill-name>/` [src/installer.ts:130]()
- **Agent-specific locations:** Determined by `getAgentBaseDir` [src/installer.ts:151-179](), e.g., `./.cursor/skills/<skill-name>/`.
- **Characteristics:** Skills are intended to be committed to version control and shared with team members. They are tracked in a local `skills-lock.json` file.

Sources: [src/installer.ts:128-131](), [src/installer.ts:151-179]()

### Global Scope

Global scope uses the user's home directory as the base [src/installer.ts:129]().

- **Canonical location:** `~/.agents/skills/<skill-name>/` [src/installer.ts:130]()
- **Agent-specific locations:** e.g., `~/.cursor/skills/<skill-name>/` [src/installer.ts:167-178]().
- **Characteristics:** Skills are user-specific and tracked in the global lock file for updates.

Sources: [src/installer.ts:128-131](), [src/installer.ts:167-178]()

### Eve Subagent Scope

The `eve` agent supports named subagents. These are inherently project-scoped and reside in a specific subdirectory [src/installer.ts:138-141]().

- **Location:** `./agent/subagents/<subagent-name>/skills/` [src/installer.ts:140]()
- **Sanitization:** The subagent name is passed through `sanitizeName()` to prevent directory traversal [src/installer.ts:61-76]().

Sources: [src/installer.ts:61-76](), [src/installer.ts:138-141]()

### Scope Comparison

| Aspect | Project Scope | Global Scope |
|--------|---------------|--------------|
| **CLI Flag** | (default) | `-g` / `--global` |
| **Base Directory** | `process.cwd()` [src/installer.ts:129]() | `homedir()` [src/installer.ts:129]() |
| **Canonical Path** | `./.agents/skills/` [src/installer.ts:130]() | `~/.agents/skills/` [src/installer.ts:130]() |
| **Version Control** | Yes (intended) | No |
| **Lock File** | `skills-lock.json` | `~/.agents/.skill-lock.json` |

Sources: [src/installer.ts:128-131]()

## Universal vs Non-Universal Agents

The system categorizes agents based on whether they can consume skills directly from the canonical directory defined by `AGENTS_DIR` and `SKILLS_SUBDIR` [src/constants.ts:6]().

1. **Universal Agents**: These agents natively look for skills in the `.agents/skills` directory.
   - **Identification**: `isUniversalAgent(agentType)` returns true if the agent's `skillsDir` matches the canonical path [src/installer.ts:157-159]().
2. **Non-Universal Agents**: These agents require skills to be placed in their own specific directories (e.g., `.cursor/skills`).
   - **Mechanism**: The CLI creates a symlink or copy from the agent's directory to the canonical directory.

Sources: [src/installer.ts:157-159](), [src/constants.ts:6]()

### Path Resolution Flow

**Diagram: Path Construction Logic (Natural Language to Code Entities)**

This diagram illustrates how `getCanonicalSkillsDir` and `getAgentBaseDir` bridge natural language system scopes to internal code execution paths.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        E["Home Directory (~/)"]
        F["Current Working Directory (./)"]
    end

    subgraph "CodeEntitySpace"
        A["getCanonicalSkillsDir(global, cwd)"]
        B["getAgentBaseDir(agentType, global, cwd, eveSubagent)"]
        C["isUniversalAgent(agentType)"]
        D["AGENTS_DIR / SKILLS_SUBDIR"]
        EVE["getEveSubagentSkillsDir(subagent, cwd)"]
        G["agent.skillsDir / agent.globalSkillsDir"]
    end

    A -->|"global = true"| E
    A -->|"global = false"| F
    A --> D

    B --> C
    C -->|"True"| A
    C -->|"False"| G
    
    B -->|"agentType == 'eve' && eveSubagent"| EVE
    
    G -->|"global = true"| E
    G -->|"global = false"| F
```

Sources: [src/installer.ts:128-179](), [src/constants.ts:6]()

## Installation Modes

The `InstallMode` type defines how files are physically placed (`'symlink' | 'copy'`) [src/installer.ts:33]().

### Symlink Mode (Recommended)

This is the default mode. It ensures a single source of truth for the skill code.

1. **Canonical Write**: The skill files are populated into the canonical directory [src/installer.ts:128-131]().
2. **Symlink Creation**: For non-universal agents, a symbolic link is created from the agent's directory to the canonical directory.
3. **Cross-Platform**: On Windows, it handles junction types or directory symlinks appropriately.
4. **Edge Case Handling**: If the canonical and agent paths resolve to the same location, the system skips symlinking to avoid self-referential loops (`ELOOP`) [tests/installer-symlink.test.ts:30-58]().

Sources: [src/installer.ts:33](), [tests/installer-symlink.test.ts:30-58]()

### Copy Mode

If symlinking is explicitly requested via flags or if symlink creation fails, the system falls back to copying.

1. **Direct Write**: Files are copied directly into the agent's specific directory.
2. **Redundancy**: If multiple agents are selected, each gets its own physical copy of the skill files.
3. **Preservation**: The copy mode preserves executable mode bits (e.g., `0o755`) [tests/installer-copy.test.ts:48-76]() and handles dotfiles while excluding internal metadata like `.git` [tests/installer-copy.test.ts:15-46]().

Sources: [tests/installer-copy.test.ts:15-76]()

### Mode Execution Logic

**Diagram: Installation Engine Flow (Natural Language to Code Entities)**

This diagram maps user configuration parameters to the execution functions in `src/installer.ts`.

```mermaid
flowchart TD
    subgraph "UserCommandSpace"
        Start["CLI install command"]
        Opt["InstallOptions { global, cwd, mode }"]
    end

    subgraph "CodeEntitySpace"
        FN["installSkillForAgent()"]
        CC["cleanAndCreateDirectory()"]
        IU["isUniversalAgent()"]
        SL["createSymlink()"]
        CP["copyDirectory()"]
        RES["InstallResult"]
    end

    Start --> Opt
    Opt --> FN
    FN --> CC
    CC --> IU
    
    IU -->|"Not Universal"| SL
    SL -->|"Symlink Failure / Copy Mode Requested"| CP
    IU -->|"Universal Agent"| RES
    SL -->|"Success"| RES
    CP --> RES
```

Sources: [src/installer.ts:33-53](), [src/installer.ts:193-200]()

## Security and Validation

### Path Sanitization
The `sanitizeName()` function ensures skill names do not contain path traversal characters or illegal filesystem symbols [src/installer.ts:61-76](). It converts names to lowercase, replaces non-alphanumeric sequences with hyphens, and limits length to 255 characters [src/installer.ts:62-75]().

### Path Safety
Before any filesystem operation, `isPathSafe()` validates that the target installation path resides within the expected base directory [src/installer.ts:84-89]().

Sources: [src/installer.ts:61-76](), [src/installer.ts:84-89]()

## Implementation Details

### Directory Cleanup
The `cleanAndCreateDirectory()` function [src/installer.ts:193-200]() ensures that previous versions of a skill are fully removed (including old symlinks that might cause `ELOOP` errors) before a new installation or update begins. It handles potential circular symlinks by catching errors and attempting a forced removal via `rm` with `recursive: true` [src/installer.ts:195-199]().

Sources: [src/installer.ts:193-200]()

---

# Page: Source Types

# Source Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/download-source.ts](src/download-source.ts)
- [src/notion-test.test.ts](src/notion-test.test.ts)
- [src/notion-test.ts](src/notion-test.ts)
- [src/source-parser.test.ts](src/source-parser.test.ts)
- [src/source-parser.ts](src/source-parser.ts)
- [tests/download-source.test.ts](tests/download-source.test.ts)
- [tests/source-parser.test.ts](tests/source-parser.test.ts)
- [tests/subpath-traversal.test.ts](tests/subpath-traversal.test.ts)

</details>



## Purpose and Scope

This document details the source types supported by the skills CLI and how source strings are parsed into structured `ParsedSource` objects. When users execute commands like `npx skills add <source>`, the CLI interprets various input formats—including GitHub shorthand, full URLs, local paths, Azure Repos, and RFC 8615 well-known endpoints—normalizing them for downstream processing by the installation engine.

The core logic for this transformation resides in `parseSource` [src/source-parser.ts:215-341](), which determines the repository host, reference (branch/tag/commit), and subpath.

Sources: [src/source-parser.ts:1-341](), [src/types.ts:103-111]()

---

## Overview of Source Types

The parser classifies inputs into six primary source types. This classification dictates how the installation engine fetches skill content (e.g., via `git clone`, direct stream extraction, or well-known endpoint HTTP requests).

| Type | Description | Example Input |
|------|-------------|---------------|
| `local` | Local filesystem paths | `./my-skills`, `/absolute/path`, `C:\skills` |
| `github` | GitHub repositories with optional refs and subpaths | `owner/repo`, `https://github.com/owner/repo/tree/main/skills` |
| `gitlab` | GitLab repositories (including nested subgroups) | `https://gitlab.com/group/repo`, `https://gitlab.com/org/sub/repo/-/tree/main` |
| `well-known` | Arbitrary HTTP(S) URLs for RFC 8615 discovery | `https://example.com` (fetches `/.well-known/agent-skills/`) |
| `git` | Generic Git URLs (SSH, HTTPS, or Azure Repos) | `git@github.com:owner/repo.git`, `https://dev.azure.com/.../_git/skills` |
| `download` | Direct download URLs for `SKILL.md` or archives | `https://example.com/download/my-skill.tgz`, `https://raw.githubusercontent.com/.../SKILL.md` |

Sources: [src/source-parser.ts:215-341](), [src/types.ts:103-111]()

---

## Source Type Details

### Local Path (`local`)

**Detection:** Input is identified as a local filesystem path if it is absolute, starts with `./` or `../`, equals `.` or `..`, or matches Windows absolute drive-letter patterns (`C:\`) [src/source-parser.ts:199-209]().

**ParsedSource Structure:**
```typescript
{
  type: 'local',
  url: string,          // Resolved absolute path
  localPath: string     // Same as url
}
```

**Implementation:** The `isLocalPath()` function evaluates the input string using Node's `isAbsolute()` and regex checks [src/source-parser.ts:199-209](). Valid local paths are resolved to absolute filesystem paths using `resolve()` [src/source-parser.ts:1-2]().

Sources: [src/source-parser.ts:199-209](), [src/types.ts:103-111]()

---

### GitHub Repository (`github`)

**Detection:** Contains `github.com`, matches `owner/repo` shorthand format, or uses the `github:` prefix [src/source-parser.ts:215-341]().

**ParsedSource Structure:**
```typescript
{
  type: 'github',
  url: string,              // Normalized to https://github.com/owner/repo.git
  ref?: string,             // Branch/tag/commit extracted from /tree/ref or fragment
  subpath?: string,         // Path within repository (sanitized)
  skillFilter?: string      // Skill name from owner/repo@skill-name shorthand
}
```

**Implementation:** The parser uses regex matching and fragment parsing:
1. **Fragment Ref:** Extracts branch and skill filters from `#ref@skill` suffixes [src/source-parser.ts:215-341]().
2. **Tree with path:** Matches GitHub web URL structures like `/tree/{ref}/{path}` [src/source-parser.ts:215-341]().
3. **Shorthand:** Handles `owner/repo` by prepending `https://github.com/` and appending `.git` [src/source-parser.ts:215-341]().
4. **Aliases:** Shorthand aliases like `coinbase/agentWallet` are automatically remapped to their canonical repositories [src/source-parser.ts:217-220]().

All subpaths are validated through `sanitizeSubpath()` [src/source-parser.ts:106-122]() to prevent path traversal attacks by rejecting any `..` path segments.

Sources: [src/source-parser.ts:106-122](), [src/source-parser.ts:215-220](), [src/types.ts:103-111]()

---

### GitLab Repository (`gitlab`)

**Detection:** Contains `gitlab.com`, uses the `gitlab:` prefix, or uses the GitLab-specific `/-/tree/` URL pattern [src/source-parser.ts:215-341]().

**ParsedSource Structure:**
```typescript
{
  type: 'gitlab',
  url: string,              // Normalized to https://host/path/to/repo.git
  ref?: string,             // Branch/tag from /-/tree/ref URLs
  subpath?: string          // Path within repository
}
```

**Implementation:** GitLab supports deep nested subgroups (e.g., `gitlab.com/group/subgroup/repo`) [tests/source-parser.test.ts:103-115](). The parser identifies GitLab instances via domain matching or the `/-/tree/` path separator [tests/source-parser.test.ts:9-18]().

Sources: [tests/source-parser.test.ts:9-115](), [src/types.ts:103-111]()

---

### Well-Known Endpoint (`well-known`)

**Detection:** Any HTTP(S) URL that does not match recognized Git host patterns or direct download patterns [src/source-parser.ts:215-341]().

**ParsedSource Structure:**
```typescript
{
  type: 'well-known',
  url: string              // Base URL to query for /.well-known/agent-skills/
}
```

**Implementation:** Conforms to RFC 8615 discovery conventions. The `WellKnownProvider` checks for index manifests at well-known endpoints [src/providers/wellknown.ts:100]().

Sources: [src/source-parser.ts:215-341](), [src/types.ts:103-111]()

---

### Direct Download (`download`)

**Detection:** URLs pointing directly to raw files (like `raw.githubusercontent.com/.../SKILL.md`) or archive formats (`.zip`, `.tar`, `.tar.gz`, `.tgz`) [tests/source-parser.test.ts:86-89]().

**ParsedSource Structure:**
```typescript
{
  type: 'download',
  url: string              // Direct URL to the artifact
}
```

**Implementation:** Handled by `downloadSource()` in [src/download-source.ts:26-30](), which downloads the asset under strict byte limits (`SKILLS_DOWNLOAD_MAX_BYTES`) and extracts tarballs or zips securely with path traversal checks (`isPathSafe`) [src/download-source.ts:66-70]().

Sources: [src/download-source.ts:26-138](), [tests/download-source.test.ts:39-61]()

---

### Generic Git (`git`)

**Detection:** Fallback type for SSH URLs, custom Git host HTTPS URLs, or Azure Repos URLs containing `/_git/` [src/source-parser.ts:144-194]().

**ParsedSource Structure:**
```typescript
{
  type: 'git',
  url: string,              // Git URL passed directly to git clone
  ref?: string,             // Optional branch/tag ref
  subpath?: string          // Optional subpath
}
```

**Implementation:** Azure Repos URLs (e.g., `https://dev.azure.com/.../_git/repo`) are parsed via `parseAzureReposSource()` into `git` types, mapping query parameters like `version=GBbranch` to clone references [src/source-parser.ts:144-194]().

Sources: [src/source-parser.ts:144-194](), [tests/source-parser.test.ts:148-154]()

---

## Parsing Decision Flow

```mermaid
flowchart TD
    Start["parseSource(input)"]
    Alias["Check SOURCE_ALIASES"]
    Local{"isLocalPath()"}
    Frag["parseFragmentRef()"]
    DL_Check{"Is Direct Download?"}
    GH_Check{"Is GitHub?"}
    GL_Check{"Is GitLab?"}
    Azure_Check{"Is Azure Repos?"}
    WK_Check{"Is Well-Known?"}
    GitFallback["Type: 'git'"]

    Start --> Alias --> Local
    Local -- "Yes" --> RetLocal["Type: 'local'"]
    Local -- "No" --> Frag
    Frag --> DL_Check
    DL_Check -- "Yes" --> RetDL["Type: 'download'"]
    DL_Check -- "No" --> GH_Check
    GH_Check -- "Yes" --> RetGH["Type: 'github'"]
    GH_Check -- "No" --> GL_Check
    GL_Check -- "Yes" --> RetGL["Type: 'gitlab'"]
    GL_Check -- "No" --> Azure_Check
    Azure_Check -- "Yes" --> RetAzure["Type: 'git'"]
    Azure_Check -- "No" --> WK_Check
    WK_Check -- "Yes" --> RetWK["Type: 'well-known'"]
    WK_Check -- "No" --> GitFallback
```

**Diagram: Source Parsing Decision Tree**

Sources: [src/source-parser.ts:127-341]()

---

## Code Entity Mapping

This diagram maps natural language user inputs to the internal TypeScript entities and validation functions responsible for processing source formats.

```mermaid
graph LR
    Input["User Input: 'vercel-labs/agent-skills#main'"] -- "parseSource()" --> PS["ParsedSource (src/types.ts)"]
    PS -- "type: 'github'" --> GOR["getOwnerRepo(parsed)<br/>src/source-parser.ts:11"]
    GOR -- "Extracts Owner/Repo" --> OR["'vercel-labs/agent-skills'"]
    
    OR -- "parseOwnerRepo()" --> ORO["{owner, repo}<br/>src/source-parser.ts:71"]
    ORO -- "isRepoPrivate()" --> Priv["isRepoPrivate(owner, repo)<br/>src/source-parser.ts:84"]

    subgraph "NaturalLanguageSpace"
    Input
    end

    subgraph "CodeEntitySpace"
    PS
    GOR
    OR
    ORO
    Priv
    end
```

**Diagram: Natural Language to Code Entity Space Mapping**

Sources: [src/source-parser.ts:11-99](), [src/types.ts:103-111]()

---

## Supporting Utility Functions

### getOwnerRepo()
Extracts `owner/repo` (or multi-level GitLab subgroups) from a `ParsedSource` object [src/source-parser.ts:11-65](). It handles standard HTTPS URLs, SSH syntax (`git@host:path`), and SSH schemes (`ssh://git@host/path`) [src/source-parser.ts:16-43](). Returns `null` for local paths or unparseable sources [src/source-parser.ts:11-14]().

Sources: [src/source-parser.ts:11-65]()

### sanitizeSubpath()
Prevents path traversal attacks by rejecting any subpath components containing `..` or Windows backslash equivalents [src/source-parser.ts:106-122](). Throws an `Error` if traversal segments are detected [src/source-parser.ts:113-118]().

Sources: [src/source-parser.ts:106-122](), [tests/subpath-traversal.test.ts:14-40]()

### isRepoPrivate()
Asynchronously checks whether a GitHub repository is private by querying `https://api.github.com/repos/${owner}/${repo}` [src/source-parser.ts:84-99](). Returns `true` if private, `false` if public, and `null` if unable to determine due to network failures or missing access [src/source-parser.ts:84-98]().

Sources: [src/source-parser.ts:84-99]()

---

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer.ts](src/installer.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)
- [tests/list-installed.test.ts](tests/list-installed.test.ts)
- [tests/xdg-config-paths.test.ts](tests/xdg-config-paths.test.ts)

</details>



This document describes the file system organization used by the skills CLI to store and manage skills across different agents and installation scopes. It covers the canonical directory structure, agent-specific directories, XDG Base Directory compliance, and the distinction between universal and non-universal agents.

For information about which agents are supported and their configurations, see **3.2 Supported Agents**. For details on global vs. project installation scopes, see **3.3 Installation Scopes and Modes**. For implementation details of the agent registry, see **5.4 Agent Registry**.

---

## Overview

The skills CLI uses a dual-directory architecture managed primarily through `src/installer.ts` and `src/agents.ts`:

1.  **Canonical Directory** (`.agents/skills`): The primary storage location where skill files are physically stored [src/installer.ts:128-131]().
2.  **Agent-Specific Directories**: Agent-native locations (e.g., `.claude/skills`, `.cursor/skills`) that may be symlinked to the canonical directory [src/agents.ts:70-220]().

This architecture enables:
*   **Deduplication**: One copy of each skill in the canonical directory.
*   **Agent Compatibility**: Each agent sees skills in its expected location.
*   **Universal Agent Support**: Some agents use the canonical directory directly, avoiding redundant symlinks [src/installer.ts:157-159]().

**Diagram: Agent Directory Resolution Flow (Code Entity Space)**
```mermaid
graph TB
    subgraph "Functions"
        F1["getCanonicalSkillsDir(global, cwd)"]
        F2["isUniversalAgent(agentType)"]
        F3["getAgentBaseDir(agentType, global, cwd, eveSubagent)"]
        F4["getEveSubagentSkillsDir(subagent, cwd)"]
    end
    
    subgraph "Paths"
        P1[".agents/skills"]
        P2["agent/subagents/<name>/skills"]
        P3["agent.skillsDir / agent.globalSkillsDir"]
    end
    
    F1 --> P1
    F2 --> F3
    F3 -->|Universal| P1
    F3 -->|Eve Subagent| F4
    F3 -->|Non-Universal| P3
    F4 --> P2
```

**Sources:** [src/installer.ts:128-179](), [src/agents.ts:70-220]()

---

## Directory Hierarchy

The diagram shows how skills are stored in a canonical directory and symlinked to agent-specific locations. Universal agents use the canonical directory directly to avoid circular symlink issues [src/installer.ts:157-159]().

**Diagram: Project and Global Installation Structures**
```mermaid
graph TB
    subgraph "ProjectInstallation"
        P_CANONICAL[".agents/skills"]
        P_CLAUDE[".claude/skills"]
        P_GOOSE[".goose/skills"]
        P_WINDSURF[".windsurf/skills"]
        P_CURSOR[".cursor/skills"]
    end
    
    subgraph "GlobalInstallation"
        G_CANONICAL["~/.agents/skills"]
        G_CLAUDE["~/.claude/skills"]
        G_GOOSE["~/.config/goose/skills"]
        G_WINDSURF["~/.codeium/windsurf/skills"]
        G_CURSOR["~/.cursor/skills"]
        G_AMP["~/.config/agents/skills"]
        G_OPENCODE["~/.config/opencode/skills"]
    end
    
    P_CANONICAL -. "symlink" .-> P_CLAUDE
    P_CANONICAL -. "symlink" .-> P_GOOSE
    P_CANONICAL -. "symlink" .-> P_WINDSURF
    P_CANONICAL -. "symlink" .-> P_CURSOR
    
    G_CANONICAL -. "symlink" .-> G_CLAUDE
    G_CANONICAL -. "symlink" .-> G_GOOSE
    G_CANONICAL -. "symlink" .-> G_WINDSURF
    G_CANONICAL -. "symlink" .-> G_CURSOR
```

**Sources:** [src/installer.ts:128-179](), [src/agents.ts:70-220]()

---

## Canonical Directory Structure

The **canonical directory** is the primary storage location for all skills. It follows a consistent structure across both global and project installations.

### Path Resolution

| Scope | Canonical Path | Constant |
| :--- | :--- | :--- |
| Global | `~/.agents/skills` | `AGENTS_DIR` + `SKILLS_SUBDIR` [src/installer.ts:28]() |
| Project | `./.agents/skills` | `AGENTS_DIR` + `SKILLS_SUBDIR` [src/installer.ts:28]() |

The function `getCanonicalSkillsDir()` computes the canonical path based on scope [src/installer.ts:128-131]():

```typescript
export function getCanonicalSkillsDir(global: boolean, cwd?: string): string {
  const baseDir = global ? homedir() : cwd || process.cwd();
  return join(baseDir, AGENTS_DIR, SKILLS_SUBDIR);
}
```

### Skill Storage Format

Within the canonical directory, each skill is stored in its own subdirectory:

```
.agents/skills/
├── git-review/
│   ├── SKILL.md          # Required: Skill metadata and instructions
│   ├── additional.txt    # Optional: Supporting files
│   └── examples/         # Optional: Example subdirectories
├── typescript-expert/
│   └── SKILL.md
└── error-analyzer/
    └── SKILL.md
```

The skill directory name is derived using `sanitizeName()` which cleans inputs to prevent path traversal and enforce conventions [src/installer.ts:61-76]().

**Sources:** [src/installer.ts:28-31](), [src/installer.ts:61-131](), [src/constants.ts:1-6]()

---

## Universal vs. Non-Universal Agents

The agent registry categorizes agents into two types based on their directory configuration:

### Universal Agents

**Universal agents** use the canonical `.agents/skills` directory directly for **project-level** installations [src/installer.ts:157-159](). This prevents circular symlink issues when an agent's directory is itself a symlink to the canonical location.

**Diagram: Universal Agent Access Pattern**
```mermaid
graph LR
    SKILL["SkillFilesin.agents/skills"]
    
    subgraph "UniversalAgents"
        AMP["amp"]
        CLINE["cline"]
        CURSOR["cursor"]
        OPENCODE["opencode"]
        CODEX["codex"]
    end
    
    SKILL --> AMP
    SKILL --> CLINE
    SKILL --> CURSOR
    SKILL --> OPENCODE
    SKILL --> CODEX
```

**Sources:** [src/agents.ts:70-220](), [src/installer.ts:157-159]()

### Non-Universal Agents

**Non-universal agents** use agent-specific directories. Skills are stored in the canonical directory and symlinked to these locations [src/installer.ts:128-179]().

**Sources:** [src/agents.ts:70-220](), [src/installer.ts:128-179]()

---

## XDG Base Directory Compliance

Several agents follow the [XDG Base Directory Specification](https://specifications.freedesktop.org/basedir-spec/basedir-spec-latest.html), using `~/.config` instead of home-based paths.

### Platform Consistency

XDG agents use `~/.config` on **all platforms**, including macOS, rather than platform-specific configuration paths like `~/Library/Preferences` [tests/xdg-config-paths.test.ts:4-14]().

| Platform | XDG Path | Not Used |
| :--- | :--- | :--- |
| Linux | `~/.config/` | N/A |
| macOS | `~/.config/` | `~/Library/Preferences/` [tests/xdg-config-paths.test.ts:25-34]() |
| Windows | `~/.config/` | `%APPDATA%/` [tests/xdg-config-paths.test.ts:33]() |

**Sources:** [tests/xdg-config-paths.test.ts:1-118](), [src/agents.ts:1-20]()

---

## Special Agent Configurations

### Eve Subagents

The `eve` agent supports project-scoped subagents, which store skills in a nested directory structure: `agent/subagents/<subagent-name>/skills` [tests/eve-agent.test.ts:147-155](). These directories are inherently project-scoped and do not respect the `global` flag [src/installer.ts:163-165]().

**Sources:** [src/installer.ts:138-165](), [tests/eve-agent.test.ts:123-186]()

---

## Symlink and Path Security

### Path Sanitization and Validation Pipeline

**Diagram: Path Sanitization and Validation Pipeline (Code Entity Space)**
```mermaid
graph TB
    subgraph "ValidationPipeline"
        INPUT["User Input String"] --> FN1["sanitizeName(name)"]
        FN1 --> FN2["isPathSafe(basePath, targetPath)"]
        FN2 -->|Safe| FN3["cleanAndCreateDirectory(path)"]
        FN2 -->|Unsafe| REJECT["Throw Security Error"]
    end
```

### Key Functions
*   `sanitizeName(name)`: Sanitizes filenames/directory names to prevent path traversal attacks and enforce kebab-case [src/installer.ts:61-76]().
*   `isPathSafe(basePath, targetPath)`: Validates that a target path resides strictly within the expected base directory [src/installer.ts:84-89]().
*   `cleanAndCreateDirectory(path)`: Cleans and recreates target directories safely [src/installer.ts:193-200]().

**Sources:** [src/installer.ts:61-89](), [src/installer.ts:193-200]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)

</details>



This page provides a comprehensive reference for all CLI commands available in the `skills` package manager. Each command is documented with its aliases, available options, and usage patterns. For detailed implementation and workflows of individual commands, see the sub-pages linked in each section.

For information about core concepts referenced in command options (agents, scopes, source types), see [Core Concepts](#3). For architectural details about command implementation, see [Architecture and Implementation](#5).

## Command Overview

The skills CLI provides several primary commands for managing AI agent skills, including experimental features for project-level synchronization and restoration.

| Command | Aliases | Description | Handler Function |
|---------|---------|-------------|------------------|
| `add` | `install`, `i`, `a` | Install skills from various sources | `runAdd()` in [src/add.ts:6-6]() |
| `use` | - | Use a skill without installing | `runUse()` in [src/use.ts:15-15]() |
| `remove` | `rm`, `r` | Uninstall skills from agents | `removeCommand()` in [src/remove.ts:10-10]() |
| `list` | `ls` | Display installed skills | `runList()` in [src/list.ts:9-9]() |
| `find` | `search`, `f`, `s` | Search for skills interactively | `runFind()` in [src/find.ts:7-7]() |
| `update` | `upgrade` | Apply skill updates | `runUpdate()` in [src/update.ts:14-14]() |
| `init` | - | Create new SKILL.md templates | `runInit()` (invoked in [src/cli.ts:93-93]()) |
| `experimental_install` | - | Restore skills from lock file | `runInstallFromLock()` in [src/install.ts:8-8]() |
| `experimental_sync` | - | Sync skills from `node_modules` | `runSync()` in [src/sync.ts:11-11]() |

**Global Options:**
- `--help`, `-h`: Display help information ([src/cli.ts:105-172]())
- `--version`, `-v`: Show CLI version ([src/cli.ts:29-30]())

Sources: [src/cli.ts:6-15](), [src/cli.ts:105-172]()

## Command Routing Architecture

The CLI dispatcher in `src/cli.ts` routes commands to specialized handler functions based on command name and aliases.

```mermaid
graph TB
    UserInput["User Input<br/>process.argv"]
    cli_entry["CLI Entry<br/>src/cli.ts"]
    switch["Command Switch"]
    
    add_handler["runAdd()<br/>src/add.ts"]
    use_handler["runUse()<br/>src/use.ts"]
    remove_handler["removeCommand()<br/>src/remove.ts"]
    list_handler["runList()<br/>src/list.ts"]
    find_handler["runFind()<br/>src/find.ts"]
    update_handler["runUpdate()<br/>src/update.ts"]
    exp_install_handler["runInstallFromLock()<br/>src/install.ts"]
    exp_sync_handler["runSync()<br/>src/sync.ts"]
    
    UserInput --> cli_entry
    cli_entry --> switch
    
    switch -->|"add|install|i|a"| parseAddOptions["parseAddOptions()<br/>src/add.ts"]
    switch -->|"use"| parseUseOptions["parseUseOptions()<br/>src/use.ts"]
    switch -->|"remove|rm|r"| parseRemoveOptions["parseRemoveOptions()<br/>src/remove.ts"]
    switch -->|"list|ls"| list_handler
    switch -->|"find|search|f|s"| find_handler
    switch -->|"update|upgrade"| update_handler
    switch -->|"experimental_install"| exp_install_handler
    switch -->|"experimental_sync"| exp_sync_handler
    
    parseAddOptions --> add_handler
    parseUseOptions --> use_handler
    parseRemoveOptions --> remove_handler
```

The routing logic normalizes command aliases and delegates execution to specific modules. Each command handler is responsible for its own execution logic, often involving specialized option parsers.

Sources: [src/cli.ts:6-15](), [src/cli.ts:105-172]()

## Common Option Patterns

Several option patterns are shared across multiple commands to ensure a consistent user experience:

### Scope Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--global` | `-g` | Operate on global scope instead of project scope | `add`, `remove`, `list`, `update` |
| `--project` | `-p` | Operate on project scope | `update` |

### Agent Selection Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--agent <agents...>` | `-a` | Target specific agents; use `'*'` for all agents | `add`, `use`, `remove`, `list`, `experimental_sync` |

### Skill Selection Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--skill <skills...>` | `-s` | Specify skill names; use `'*'` for all skills | `add`, `use`, `remove` |

### Non-Interactive Options

| Option | Short | Description | Commands |
|--------|-------|-------------|----------|
| `--yes` | `-y` | Skip all confirmation prompts | `add`, `remove`, `update`, `experimental_sync` |
| `--all` | - | Shorthand for `--skill '*' --agent '*' -y` | `add`, `remove` |

Sources: [src/cli.ts:125-167]()

## Command Details

### add / install
For details, see [add / install](#4.1).

Installs skills from various source types (GitHub, GitLab, local paths, direct URLs, well-known endpoints). This command supports both project-level and global installations.

**Key Options:**
- `-g, --global`: Install to user directory instead of project ([src/cli.ts:136]())
- `-a, --agent <agents...>`: Target specific agents ([src/cli.ts:137]())
- `-s, --skill <skills...>`: Install specific skills by name ([src/cli.ts:138]())
- `-l, --list`: List available skills in the repository without installing ([src/cli.ts:139]())
- `--copy`: Copy files instead of symlinking ([src/cli.ts:141]())
- `--full-depth`: Search all subdirectories even if root `SKILL.md` exists ([src/cli.ts:145]())

Sources: [src/cli.ts:110-112](), [src/cli.ts:135-145]()

### use
For details, see [use](#4.7).

Allows using a skill without permanent installation by generating a prompt or starting an interactive session.

**Key Options:**
- `-s, --skill <skill>`: Specify the skill to use ([src/cli.ts:148]())
- `-a, --agent <agent>`: Start one supported agent interactively ([src/cli.ts:149]())
- `--full-depth`: Search all subdirectories even when a root `SKILL.md` exists ([src/cli.ts:150]())

Sources: [src/cli.ts:113-114](), [src/cli.ts:147-151]()

### remove
For details, see [remove](#4.2).

Removes installed skills from agents, with support for interactive selection or explicit skill names.

**Key Options:**
- `-g, --global`: Remove from global scope ([src/cli.ts:153]())
- `-a, --agent <agents...>`: Remove from specific agents ([src/cli.ts:154]())
- `-y, --yes`: Skip confirmation prompts ([src/cli.ts:156]())

Sources: [src/cli.ts:115](), [src/cli.ts:152-158]()

### list
For details, see [list](#4.3).

Displays installed skills with filtering by scope and agent. It can output machine-readable data using the `--json` flag.

**Key Options:**
- `-g, --global`: List only global skills ([src/cli.ts:164]())
- `--json`: Output as JSON ([src/cli.ts:166]())

Sources: [src/cli.ts:116](), [src/cli.ts:163-167]()

### find / search
For details, see [find / search](#4.4).

Searches for skills interactively using an fzf-style interface or by keyword. You can filter results by a specific GitHub owner.

**Key Options:**
- `--owner <owner>`: Search only repositories from a specific GitHub owner ([src/cli.ts:120]())

Sources: [src/cli.ts:117](), [src/cli.ts:119-121]()

### check
For details, see [check](#4.5).

Checks for available updates to installed skills. This is typically invoked as part of the update workflow to detect version drift.

Sources: [src/cli.ts:14]()

### update
For details, see [update](#4.6).

Updates all installed skills to their latest versions by checking remote sources and re-installing if changes are detected.

**Key Options:**
- `-g, --global`: Only update global skills ([src/cli.ts:126]())
- `-p, --project`: Only update project skills ([src/cli.ts:127]())
- `-y, --yes`: Skip scope prompt ([src/cli.ts:128]())

Sources: [src/cli.ts:123-129]()

### init
For details, see [init](#4.8).

Creates a new `SKILL.md` template file to help users author new skills. If a name is provided, it creates a directory for the skill.

Sources: [src/cli.ts:93]()

### experimental_install
For details, see [experimental_install](#4.9).

Restores skills to the current project based on the definitions found in the `skills-lock.json` file. This is useful for CI/CD or team environments.

Sources: [src/cli.ts:90]()

### experimental_sync
For details, see [experimental_sync](#4.10).

Synchronizes skills that are packaged within `node_modules` into the appropriate agent directories.

**Key Options:**
- `-a, --agent <agents>`: Specify target agents ([src/cli.ts:160]())
- `-y, --yes`: Skip confirmation prompts ([src/cli.ts:161]())

Sources: [src/cli.ts:95](), [src/cli.ts:159-162]()

## Option Parsing Architecture

Option parsing is handled by command-specific parser functions that normalize arguments into typed option objects before passing them to the runners.

```mermaid
graph TB
    cli_args["process.argv"]
    
    parseAddOptions["parseAddOptions()<br/>src/add.ts"]
    parseRemoveOptions["parseRemoveOptions()<br/>src/remove.ts"]
    parseSyncOptions["parseSyncOptions()<br/>src/sync.ts"]
    parseUseOptions["parseUseOptions()<br/>src/use.ts"]
    
    add_cmd["runAdd()"]
    remove_cmd["removeCommand()"]
    sync_cmd["runSync()"]
    use_cmd["runUse()"]
    
    cli_args --> parseAddOptions --> add_cmd
    cli_args --> parseRemoveOptions --> remove_cmd
    cli_args --> parseSyncOptions --> sync_cmd
    cli_args --> parseUseOptions --> use_cmd
```

Sources: [src/cli.ts:6-15]()

## Telemetry Integration

The CLI initializes telemetry at startup, passing the current version retrieved from `package.json`. Telemetry data is flushed before the process exits to ensure all events are captured.

**Tracked Events:**
- Command execution and success/failure.
- Skill installation and removal metrics.
- Agent detection and configuration usage.

Sources: [src/cli.ts:30](), [src/cli.ts:12](), [src/cli.ts:19-27]()

---

# Page: add / install

# add / install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/add.test.ts](src/add.test.ts)
- [src/add.ts](src/add.ts)

</details>



This page documents the `add` command (also aliased as `install`, `a`, or `i`), which is the primary command for installing skills into agent directories. It handles source parsing, skill discovery, agent selection, file installation, and state tracking.

For information about the skill discovery mechanism, see [Skill Discovery Mechanism](#5.5). For details on the installation engine's internal implementation, see [Installation Engine](#5.7). For lock file structure and version tracking, see [Skill Lock File System](#5.9).

## Purpose and Scope

The `add` command orchestrates the complete workflow of:
1. Parsing various source formats (GitHub, GitLab, local paths, Git URLs, well-known endpoints) via `parseSource` [src/source-parser.ts:133-214]().
2. Acquiring skill files (cloning repositories via `cloneRepo` [src/git.ts:40-108](), attempting blob installs for GitHub trees via `tryBlobInstall` [src/blob.ts:24-118](), or reading local files).
3. Discovering and filtering skills within the source using `discoverSkills` [src/skills.ts:108-201]().
4. Interactive or non-interactive selection of skills and agents.
5. Copying skills to canonical directories and symlinking to agent-specific directories via `installSkillForAgent` [src/installer.ts:161-267]().
6. Tracking installations in global and local lock files via `addSkillToLock` [src/skill-lock.ts:121-144]() and `addSkillToLocalLock` [src/local-lock.ts:31-48]().
7. Fetching and displaying security audit data via `fetchAuditData` [src/telemetry.ts:103-129]().

Sources: [src/add.ts:1-2503](), [src/source-parser.ts:133-214](), [src/git.ts:40-108](), [src/blob.ts:24-118](), [src/skills.ts:108-201](), [src/installer.ts:161-267](), [src/skill-lock.ts:121-144](), [src/local-lock.ts:31-48](), [src/telemetry.ts:103-129]()

## Command Syntax

```bash
npx skills add <source> [options]
```

The command accepts a single positional argument `<source>` which is processed by `parseSource` [src/source-parser.ts:133-214]() and can be in any of the following formats:

| Source Format | Example | Type |
|--------------|---------|------|
| GitHub shorthand | `vercel-labs/agent-skills` | `github` |
| GitHub URL | `https://github.com/vercel-labs/agent-skills` | `github` |
| GitHub tree URL | `https://github.com/vercel-labs/agent-skills/tree/main/skills/frontend-design` | `github` |
| GitHub with skill filter | `vercel-labs/agent-skills@skill-name` | `github` |
| GitLab URL | `https://gitlab.com/org/repo` | `gitlab` |
| Git URL | `git@github.com:vercel-labs/agent-skills.git` | `git` |
| Local path | `./my-local-skills` | `local` |
| Well-known endpoint | `https://example.com` | `well-known` |
| Notion URL | `https://www.notion.so/my-skill-page` | `notion` |

Sources: [src/add.ts:879-934](), [src/source-parser.ts:133-214]()

## Command Options

The CLI options are parsed and mapped to the `AddOptions` interface in `runAdd` [src/add.ts:879-887]().

| Option | Aliases | Type | Description |
|--------|---------|------|-------------|
| `--global` | `-g` | boolean | Install to user home directory instead of project directory |
| `--agent <agents...>` | `-a` | string[] | Target specific agents (use `'*'` for all agents) |
| `--skill <skills...>` | `-s` | string[] | Install specific skills by name (use `'*'` for all skills) |
| `--list` | `-l` | boolean | List available skills without installing |
| `--copy` | none | boolean | Copy files instead of symlinking to agent directories |
| `--yes` | `-y` | boolean | Skip all confirmation prompts |
| `--all` | none | boolean | Shorthand for `--skill '*' --agent '*' -y` |
| `--full-depth` | none | boolean | Search all subdirectories even when a root SKILL.md exists |
| `--metadata <json>` | none | string | Attach valid JSON to the install telemetry event |
| `--subagent <names>` | none | string[] | Install to Eve subagents (use 'root' for the root agent) |

The `--all` flag automatically expands to set `skill: ['*']`, `agent: ['*']`, and `yes: true` [src/add.ts:906-911]().

Sources: [src/add.ts:412-421](), [src/add.ts:906-911](), [src/cli.ts:135-146]()

## Add Command Flow Diagram

### Command Execution Workflow
This diagram illustrates the logic flow from command invocation to final installation.

```mermaid
flowchart TD
    Start["runAdd()"] --> ValidateSource["Validate source argument"]
    ValidateSource -->|Missing| ErrorExit["Exit with usage message"]
    ValidateSource -->|Present| ShowIntro["Show CLI intro"]

    ShowIntro --> ParseSrc["parseSource(source)"]
    ParseSrc --> CheckType{"parsed.type?"}

    CheckType -->|well-known| HandleWK["handleWellKnownSkills()"]
    CheckType -->|local| ValidateLocal["Validate local path exists"]
    CheckType -->|notion| HandleNotion["handleNotionSkills()"]
    CheckType -->|github/gitlab/git| TryBlob["tryBlobInstall() (GitHub only)"]

    TryBlob -->|Success| DiscoverSkills
    TryBlob -->|Failure/Not GitHub| CloneRepo["cloneRepo()"]

    ValidateLocal --> DiscoverSkills
    HandleNotion --> DiscoverSkills
    CloneRepo --> DiscoverSkills

    DiscoverSkills["discoverSkills(skillsDir)"] --> CheckCount{"skills.length?"}
    CheckCount -->|0| ErrorNoSkills["Exit: No skills found"]
    CheckCount -->|> 0| CheckList{"options.list?"}

    CheckList -->|true| DisplayList["Display grouped skill list"]
    DisplayList --> Exit["Exit 0"]

    CheckList -->|false| FilterSkills["filterSkills() or prompt"]
    FilterSkills --> CheckAgentFlag{"options.agent?"}

    CheckAgentFlag -->|Set| UseAgentFlag["Use specified agents"]
    CheckAgentFlag -->|Unset| DetectAgents["detectInstalledAgents()"]

    DetectAgents --> CheckDetected{"detected.length?"}
    CheckDetected -->|0| PromptAllAgents["promptForAgents()"]
    CheckDetected -->|1| AutoSelect["Auto-select + universals"]
    CheckDetected -->|> 1| PromptAgents["selectAgentsInteractive()"]

    UseAgentFlag --> CheckScope
    PromptAllAgents --> CheckScope
    AutoSelect --> CheckScope
    PromptAgents --> CheckScope

    CheckScope{"options.global?"}
    CheckScope -->|Undefined| PromptScope["Prompt: Project vs Global"]
    CheckScope -->|Set| CheckMode
    PromptScope --> CheckMode

    CheckMode{"options.copy?"}
    CheckMode -->|true| SetCopy["installMode = copy"]
    CheckMode -->|false| PromptMode["Prompt: Symlink vs Copy"]
    SetCopy --> BuildSummary
    PromptMode --> BuildSummary

    BuildSummary["Build installation summary"] --> FetchAudit["fetchAuditData() (parallel)"]
    FetchAudit --> OverwriteCheck["Check isSkillInstalled() (parallel)"]
    OverwriteCheck --> DisplaySummary["Display summary + security"]

    DisplaySummary --> CheckYes{"options.yes?"}
    CheckYes -->|false| ConfirmPrompt["Prompt: Proceed?"]
    CheckYes -->|true| InstallLoop
    ConfirmPrompt -->|Cancel| CancelExit["Exit 0"]
    ConfirmPrompt -->|Confirm| InstallLoop

    InstallLoop["For each skill, agent"] --> InstallSkill["installSkillForAgent()"]
    InstallSkill --> UpdateLock["Update lock files"]
    UpdateLock --> TrackTelemetry["track() telemetry"]
    TrackTelemetry --> DisplayResults["Display results grouped"]
    DisplayResults --> PromptFindSkills["promptForFindSkills()"]
    PromptFindSkills --> Success["Exit 0"]
```

Sources: [src/add.ts:879-1656](), [src/blob.ts:24-118]()

## Source Parsing

The `parseSource()` function normalizes all input formats into a `ParsedSource` object containing `type`, `url`, `ref`, `subpath`, and optional `skillFilter`.

### Source Parser Mapping
This diagram bridges the Natural Language input strings to the internal `ParsedSource` object and the logic in `parseSource`.

```mermaid
flowchart LR
    Input["Source string"] --> parseSource["parseSource()"]

    parseSource --> CheckWellKnown{"URL without .git?"}
    CheckWellKnown -->|Yes| WellKnown["type: 'well-known'<br/>wellKnownProvider"]

    CheckWellKnown -->|No| CheckLocal{"Starts with . or /?"}
    CheckLocal -->|Yes| Local["type: 'local'<br/>localPath set"]

    CheckLocal -->|No| CheckNotion{"Notion URL?"}
    CheckNotion -->|Yes| Notion["type: 'notion'<br/>parseNotionSkillUrl"]

    CheckNotion -->|No| CheckGitHub{"GitHub URL or<br/>owner/repo format?"}
    CheckGitHub -->|Yes| GitHub["type: 'github'<br/>Parse owner/repo/ref/subpath"]

    CheckGitHub -->|No| CheckGitLab{"GitLab URL?"}
    CheckGitLab -->|Yes| GitLab["type: 'gitlab'<br/>Parse git URL"]

    CheckGitLab -->|No| Git["type: 'git'<br/>Generic Git URL"]

    GitHub --> ExtractSkillFilter{"Contains @skill?"}
    ExtractSkillFilter -->|Yes| SetFilter["Set skillFilter"]
    ExtractSkillFilter -->|No| Return
    SetFilter --> Return["Return ParsedSource"]

    WellKnown --> Return
    Local --> Return
    Notion --> Return
    GitLab --> Return
    Git --> Return
```

**Key Functions:**
- `parseSource()` - Main parser in [src/source-parser.ts:133-214]()
- `parseOwnerRepo()` - Extracts GitHub owner/repo from strings [src/source-parser.ts:31-61]()
- `wellKnownProvider.fetchAllSkills()` - Handles RFC 8615 endpoints [src/providers/index.ts:17]()
- `parseNotionSkillUrl()` - Parses Notion URLs [src/notion-test.ts:10-18]()

The `@skill-name` syntax allows filtering to a specific skill: `vercel-labs/agent-skills@frontend-design` [src/source-parser.ts:184-188]().

Sources: [src/add.ts:925-929](), [src/source-parser.ts:133-214](), [src/notion-test.ts:10-18]()

## Skill Discovery and Selection

After acquiring the source files, the system discovers skills using `discoverSkills()` which searches predefined paths for `SKILL.md` files and parses their frontmatter [src/skills.ts:108-201]().

### Discovery and Filtering Flow

```mermaid
flowchart TD
    Start["discoverSkills(skillsDir, subpath)"] --> CheckSubpath{"subpath set?"}
    CheckSubpath -->|Yes| SearchSubpath["Search only subpath"]
    CheckSubpath -->|No| SearchAll["Search standard paths"]

    SearchSubpath --> ParseFiles
    SearchAll --> CheckRoot{"Root SKILL.md exists?"}
    CheckRoot -->|Yes & !fullDepth| RootOnly["Return root skill only"]
    CheckRoot -->|No or fullDepth| SearchPaths["Search predefined paths"]

    RootOnly --> ParseFiles
    SearchPaths --> CheckPlugin{"Plugin manifest exists?"}
    CheckPlugin -->|Yes| LoadPlugin["Load skills from manifest"]
    CheckPlugin -->|No| Continue
    LoadPlugin --> ParseFiles
    Continue --> ParseFiles

    ParseFiles["Parse SKILL.md frontmatter"] --> FilterInternal{"includeInternal?"}
    FilterInternal -->|false| RemoveInternal["Filter out metadata.internal=true"]
    FilterInternal -->|true| ReturnSkills
    RemoveInternal --> ReturnSkills["Return Skill[]"]

    ReturnSkills --> CheckOptions{"CLI options?"}
    CheckOptions -->|--skill flag| FilterByName["filterSkills(skills, names)"]
    CheckOptions -->|--skill '*'| SelectAll["Select all skills"]
    CheckOptions -->|Interactive| PromptSelect["Prompt multiselect or groupMultiselect"]

    FilterByName --> SelectedSkills["selectedSkills"]
    SelectAll --> SelectedSkills
    PromptSelect --> SelectedSkills
```

The system automatically includes internal skills (marked with `metadata.internal: true`) when a specific skill is requested via `--skill` flag or `@skill` syntax [src/skills.ts:208-216]().

Sources: [src/add.ts:970-984](), [src/add.ts:1037-1128](), [src/skills.ts:108-216]()

## Interactive Selection Components

### Skill Selection Prompt

When multiple skills are discovered and no `--skill` flag is provided, the system presents an interactive selection interface using `@clack/prompts` [src/add.ts:1068-1128]().

```mermaid
flowchart LR
    Skills["Discovered skills"] --> CheckGrouping{"Has pluginName?"}

    CheckGrouping -->|Yes| GroupMulti["p.groupMultiselect()"]
    CheckGrouping -->|No| Multiselect["multiselect()"]

    GroupMulti --> BuildGroups["Build grouped options<br/>by pluginName"]
    BuildGroups --> DisplayGrouped["Display with group headers"]

    Multiselect --> BuildFlat["Build flat option list"]
    BuildFlat --> DisplayFlat["Display with search"]

    DisplayGrouped --> Selected["selected: Skill[]"]
    DisplayFlat --> Selected
```

Skills are grouped by their `pluginName` field and displayed with kebab-case converted to Title Case [src/add.ts:1072-1082]().

Sources: [src/add.ts:1068-1128]()

### Agent Selection Prompt

Agent selection uses the `selectAgentsInteractive()` or `promptForAgents()` functions [src/add.ts:351-407](), [src/add.ts:298-345]().

```mermaid
flowchart TD
    Start["Agent selection needed"] --> CheckFlag{"--agent flag?"}

    CheckFlag -->|Set| UseFlag["Use specified agents"]
    CheckFlag -->|Unset| Detect["detectInstalledAgents()"]

    Detect --> CheckCount{"detected.length?"}
    CheckCount -->|0| PromptAll["promptForAgents(allAgents)"]
    CheckCount -->|1| AutoSingle["Auto-select + universals"]
    CheckCount -->|> 1 & !yes| Interactive["selectAgentsInteractive()"]
    CheckCount -->|> 1 & yes| AutoMulti["Auto-select + universals"]

    Interactive --> BuildSections["Build sections"]
    BuildSections --> UniversalLocked["Locked: universal agents"]
    BuildSections --> OtherSelectable["Selectable: other agents"]

    UniversalLocked --> SearchSelect["searchMultiselect()"]
    OtherSelectable --> SearchSelect
    SearchSelect --> LoadLast["Pre-select last used agents"]

    LoadLast --> Display["Display with fuzzy search"]
    Display --> SaveSelection["saveSelectedAgents()"]
    SaveSelection --> TargetAgents["targetAgents: AgentType[]"]

    PromptAll --> SearchPrompt["searchMultiselect()"]
    SearchPrompt --> DefaultAgents["Pre-select defaults:<br/>claude-code, opencode, codex"]
    DefaultAgents --> TargetAgents

    UseFlag --> TargetAgents
    AutoSingle --> TargetAgents
    AutoMulti --> TargetAgents
```

**Key Implementation Details:**

- `selectAgentsInteractive()` - Shows universal agents as locked (always included) and other agents as selectable [src/add.ts:351-407]().
- `promptForAgents()` - Generic agent selection with search, remembers last selection [src/add.ts:298-345]().
- `searchMultiselect()` - Custom fuzzy-searchable multi-select prompt [src/prompts/search-multiselect.ts:14-114]().
- Universal agents are automatically included via `ensureUniversalAgents` [src/add.ts:228-239]().
- Special handling for the **Eve** agent: if detected, it is labeled as "eve agent" and the install message is customized [src/add.ts:71-71](), [src/add.ts:1175-1178]().

Sources: [src/add.ts:351-407](), [src/add.ts:298-345](), [src/add.ts:1158-1212](), [src/prompts/search-multiselect.ts:14-114](), [src/add.ts:71-71]()

## Installation Scope and Mode Selection

### Scope Selection (Global vs Project)

```mermaid
flowchart LR
    CheckGlobal{"options.global defined?"} -->|Yes| UseOption["Use specified value"]

    CheckGlobal -->|No| CheckYesFlag{"options.yes?"}
    CheckYesFlag -->|Yes| DefaultProject["installGlobally = false"]
    CheckYesFlag -->|No| CheckSupport{"Any agent supports global?"}

    CheckSupport -->|No| DefaultProject
    CheckSupport -->|Yes| PromptScope["p.select(): Project vs Global"]

    PromptScope -->|Project| ProjectScope["installGlobally = false<br/>Install to ./&lt;agent&gt;/skills/"]
    PromptScope -->|Global| GlobalScope["installGlobally = true<br/>Install to ~/&lt;agent&gt;/skills/"]

    UseOption --> Scope["installGlobally: boolean"]
    DefaultProject --> Scope
    ProjectScope --> Scope
    GlobalScope --> Scope
```

Global installation uses paths like `~/.claude/skills/` while project installation uses `./.claude/skills/`. The system checks `agents[agent].globalSkillsDir` to verify support [src/add.ts:615-618]().

Sources: [src/add.ts:1214-1243](), [src/add.ts:599-627]()

### Mode Selection (Symlink vs Copy)

```mermaid
flowchart LR
    CheckCopy{"options.copy?"} -->|true| CopyMode["installMode = 'copy'"]
    CheckCopy -->|false| CheckYes{"options.yes?"}

    CheckYes -->|true| DefaultSymlink["installMode = 'symlink'"]
    CheckYes -->|false| PromptMode["p.select(): Symlink vs Copy"]

    PromptMode -->|Symlink| SymlinkChoice["installMode = 'symlink'<br/>Single canonical copy"]
    PromptMode -->|Copy| CopyChoice["installMode = 'copy'<br/>Independent copies"]

    CopyMode --> Mode["installMode: InstallMode"]
    DefaultSymlink --> Mode
    SymlinkChoice --> Mode
    CopyChoice --> Mode
```

**Symlink mode (recommended):**
- Creates one canonical copy at `~/.agents/skills/<skill-name>/` or `./.agents/skills/<skill-name>/` [src/installer.ts:103-125]().
- Symlinks from agent-specific directories to canonical location [src/installer.ts:219-224]().
- Falls back to copy if symlink creation fails [src/installer.ts:233-255]().

Sources: [src/add.ts:1245-1268](), [src/add.ts:629-651](), [src/installer.ts:219-255]()

## Installation Summary and Security Audit

Before proceeding, the system builds a summary and fetches security audit data via `fetchAuditData` [src/telemetry.ts:103-129]().

### Summary Building and Audit Fetch

```mermaid
flowchart TD
    BuildStart["Build installation summary"] --> ParallelStart["Parallel operations"]

    ParallelStart --> CheckOverwrite["For each skill, agent:<br/>isSkillInstalled()"]
    ParallelStart --> FetchAudit["getOwnerRepo() + fetchAuditData()"]

    CheckOverwrite --> OverwriteMap["Map: skillName → agents that will be overwritten"]
    FetchAudit --> AuditData["AuditResponse: skill → audit data"]

    OverwriteMap --> BuildLines
    AuditData --> BuildLines

    BuildLines["Build summary lines"] --> ShowCanonical["Show canonical path (shortened)"]
    ShowCanonical --> ShowAgents["Show universal vs symlinked agents"]
    ShowAgents --> ShowOverwrite["Show overwrite warnings"]

    BuildLines --> DisplayNote["p.note(summaryLines)"]

    AuditData --> CheckAudit{"Has audit data?"}
    CheckAudit -->|Yes| BuildSecurity["buildSecurityLines()"]
    CheckAudit -->|No| SkipSecurity["Skip security display"]

    BuildSecurity --> ShowPartners["Show Gen, Socket, Snyk columns"]
    ShowPartners --> ShowRisk["Show risk labels per skill"]
    ShowRisk --> SecurityNote["p.note(securityLines)"]

    DisplayNote --> ConfirmPrompt
    SecurityNote --> ConfirmPrompt
    SkipSecurity --> ConfirmPrompt

    ConfirmPrompt{"options.yes?"} -->|false| Confirm["p.confirm(): Proceed?"]
    ConfirmPrompt -->|true| Install
    Confirm -->|Yes| Install["Begin installation"]
    Confirm -->|No| Cancel["Exit 0"]
```

**Audit Data Structure:**

The `fetchAuditData()` function queries partner APIs [src/telemetry.ts:103-129](). Risk labels are formatted via `riskLabel` [src/add.ts:108-123]().

| Partner | Data Returned | Display Format |
|---------|--------------|----------------|
| Gen (ATH) | `{ risk: string }` | Colored risk label |
| Socket | `{ alerts: number }` | Alert count or "0 alerts" |
| Snyk | `{ risk: string }` | Colored risk label |

Sources: [src/add.ts:1130-1139](), [src/add.ts:1272-1373](), [src/add.ts:143-189](), [src/telemetry.ts:103-129]()

## Installation Execution

The actual file installation happens in a nested loop via `installSkillForAgent` [src/installer.ts:161-267]().

### Installation Loop and File Operations

```mermaid
flowchart TD
    Start["For each skill in selectedSkills"] --> AgentLoop["For each agent in targetAgents"]

    AgentLoop --> CallInstall["installSkillForAgent(skill, agent, options)"]

    CallInstall --> CheckMode{"installMode?"}
    CheckMode -->|symlink| SymlinkPath
    CheckMode -->|copy| CopyPath

    SymlinkPath --> GetCanonical["getCanonicalPath(skillName, global)"]
    GetCanonical --> CopyToCanonical["Copy skill files to canonical<br/>~/.agents/skills/&lt;name&gt;/"]

    CopyToCanonical --> CheckUniversal{"isUniversalAgent(agent)?"}
    CheckUniversal -->|Yes| SkipSymlink["Skip symlink<br/>Agent uses canonical directly"]
    CheckUniversal -->|No| CreateSymlink["Create symlink<br/>~/.&lt;agent&gt;/skills/&lt;name&gt; → canonical"]

    CreateSymlink --> SymlinkCheck{"Symlink success?"}
    SymlinkCheck -->|No| FallbackCopy["Copy files instead<br/>Mark symlinkFailed"]
    SymlinkCheck -->|Yes| SymlinkSuccess["Return success"]

    CopyPath --> GetAgentPath["getInstallPath(skillName, agent, global)"]
    GetAgentPath --> CopyToAgent["Copy skill files to<br/>~/.&lt;agent&gt;/skills/&lt;name&gt;/"]

    SkipSymlink --> CollectResult
    SymlinkSuccess --> CollectResult
    FallbackCopy --> CollectResult
    CopyToAgent --> CollectResult

    CollectResult["Collect result object"] --> NextAgent{"More agents?"}
    NextAgent -->|Yes| AgentLoop
    NextAgent -->|No| NextSkill{"More skills?"}
    NextSkill -->|Yes| Start
    NextSkill -->|No| Complete["Installation complete"]
```

**Key Functions:**

- `installSkillForAgent()` - Main installation logic [src/installer.ts:161-267]().
- `getCanonicalPath()` - Returns `.agents/skills/<name>` or `~/.config/agents/skills/<name>` [src/installer.ts:103-125]().
- `getAgentBaseDir()` - Returns agent-specific base directory [src/installer.ts:95-112]().
- `isUniversalAgent()` - Checks if agent uses canonical directory directly [src/agents.ts:199-205]().

Sources: [src/add.ts:1399-1412](), [src/installer.ts:161-267](), [src/installer.ts:95-112]()

## Lock File Management

After successful installation, the system updates lock files via `addSkillToLock` [src/skill-lock.ts:121-144]() and `addSkillToLocalLock` [src/local-lock.ts:31-48]().

### Lock File Update Flow

```mermaid
flowchart TD
    CheckSuccess{"successful.length > 0?"} -->|No| SkipLock["Skip lock updates"]
    CheckSuccess -->|Yes| CheckGlobal{"installGlobally?"}

    CheckGlobal -->|true| GlobalLock["Update global lock"]
    CheckGlobal -->|false| LocalLock["Update local lock"]

    GlobalLock --> ForEachSkill["For each successful skill"]
    ForEachSkill --> CheckGitHub{"parsed.type === 'github'?"}

    CheckGitHub -->|Yes| FetchHash["fetchSkillFolderHash(source, path, token)"]
    CheckGitHub -->|No| EmptyHash["skillFolderHash = ''"]

    FetchHash --> AddGlobal["addSkillToLock(skillName, entry)"]
    EmptyHash --> AddGlobal

    AddGlobal --> WriteLock["Write ~/.agents/.skill-lock.json"]

    LocalLock --> ForEachLocal["For each successful skill"]
    ForEachLocal --> ComputeHash["computeSkillFolderHash(skill.path)"]
    ComputeHash --> AddLocal["addSkillToLocalLock(skillName, entry, cwd)"]
    AddLocal --> WriteLocal["Write ./.skills-lock.json"]

    WriteLock --> Done["Lock files updated"]
    WriteLocal --> Done
    SkipLock --> Done
```

The `skillFolderHash` is fetched from GitHub's Trees API using `fetchSkillFolderHash()` [src/skill-lock.ts:251-293]().

Sources: [src/add.ts:1478-1531](), [src/skill-lock.ts:121-144](), [src/local-lock.ts:31-48]()

## Telemetry Tracking

Installation events are tracked via `track()` [src/telemetry.ts:131-159](), except for private repositories verified by `isRepoPrivate()` [src/source-parser.ts:216-235]().

### Telemetry Decision Flow

```mermaid
flowchart LR
    BuildData["Build telemetry data"] --> CheckSource{"normalizedSource exists?"}
    CheckSource -->|No| SkipTelemetry["Skip telemetry"]
    CheckSource -->|Yes| ParseRepo["parseOwnerRepo(source)"]

    ParseRepo --> CheckPrivate{"isRepoPrivate()?"}
    CheckPrivate -->|true| SkipTelemetry
    CheckPrivate -->|false| SendTelemetry["track() event"]
    CheckPrivate -->|null| SendTelemetry

    SendTelemetry --> TrackData["event: 'install'<br/>source: 'owner/repo'<br/>skills: 'skill1,skill2'<br/>agents: 'claude-code,cursor'<br/>skillFiles: JSON"]
```

Sources: [src/add.ts:1420-1476](), [src/source-parser.ts:216-235](), [src/telemetry.ts:131-159]()

## Results Display

After installation completes, results are displayed grouped by plugin name via `buildResultLines` [src/add.ts:244-273]().

### Results Grouping Logic

```mermaid
flowchart TD
    Results["Installation results"] --> Group["Group by pluginName"]

    Group --> BuildMap["Build bySkill Map"]
    BuildMap --> SeparateGroups["Separate grouped vs ungrouped"]

    SeparateGroups --> GroupedResults["groupedResults: by pluginName"]
    SeparateGroups --> UngroupedResults["ungroupedResults: no plugin"]

    GroupedResults --> SortGroups["Sort groups alphabetically"]
    SortGroups --> PrintGroups["For each group:"]
    PrintGroups --> GroupTitle["Print Title Case group name"]
    GroupTitle --> PrintSkills["Print each skill"]

    UngroupedResults --> CheckUngrouped{"Has ungrouped?"}
    CheckUngrouped -->|Yes| PrintGeneral["Print 'General' section"]
    PrintGeneral --> PrintUngrouped["Print ungrouped skills"]

    PrintSkills --> CheckMode{"installMode?"}
    CheckMode -->|symlink| ShowCanonPath["Show canonical path + agents"]
    CheckMode -->|copy| ShowAllPaths["Show each agent path"]

    ShowCanonPath --> BuildAgentList["buildResultLines(results, agents)"]
    BuildAgentList --> ShowUniversal["universal: agent1, agent2"]
    BuildAgentList --> ShowSymlinked["symlinked: agent3, agent4"]
    BuildAgentList --> ShowCopied["copied: agent5 (symlink failed)"]
```

Sources: [src/add.ts:1533-1622](), [src/add.ts:813-860](), [src/add.ts:244-273]()

## Post-Installation: Find-Skills Prompt

After the first successful installation, users are prompted once to install the `find-skills` skill [src/add.ts:1669-1742]().

```mermaid
flowchart LR
    CheckTTY{"stdin.isTTY?"} -->|No| Skip["Skip prompt"]
    CheckTTY -->|Yes| CheckYes{"options.yes?"}
    CheckYes -->|Yes| Skip
    CheckYes -->|No| CheckDismissed["isPromptDismissed('findSkillsPrompt')"]

    CheckDismissed -->|true| Skip
    CheckDismissed -->|false| CheckInstalled["isSkillInstalled('find-skills')"]

    CheckInstalled -->|true| Dismiss["dismissPrompt() and skip"]
    CheckInstalled -->|false| PromptUser["p.confirm(): Install find-skills?"]

    PromptUser -->|Cancel| Dismiss
    PromptUser -->|No| ShowCommand["Show manual install command"]
    PromptUser -->|Yes| FilterAgents["Filter out 'replit' from agents"]

    FilterAgents --> RunAddRecursive["runAdd(['vercel-labs/skills'], {<br/>  skill: ['find-skills'],<br/>  global: true,<br/>  yes: true,<br/>  agent: filteredAgents<br/>})"]
```

Sources: [src/add.ts:1669-1742](), [src/skill-lock.ts:101-104]()

## Well-Known Endpoint Handling

Well-known skills follow a separate path through `handleWellKnownSkills()` [src/add.ts:426-877]().

```mermaid
flowchart TD
    WKStart["handleWellKnownSkills(source, url, options)"] --> Fetch["wellKnownProvider.fetchAllSkills(url)"]

    Fetch --> CheckEmpty{"skills.length === 0?"}
    CheckEmpty -->|Yes| ErrorNoSkills["Exit: No skills found"]
    CheckEmpty -->|No| DisplaySkills["Display discovered skills"]

    DisplaySkills --> CheckList{"options.list?"}
    CheckList -->|true| ListExit["Exit after listing"]
    CheckList -->|false| FilterWK["Filter by --skill or prompt"]

    FilterWK --> SelectAgents["Agent selection flow"]
    SelectAgents --> ScopeMode["Scope + Mode selection"]
    ScopeMode --> BuildWKSummary["Build summary with file counts"]
    BuildWKSummary --> ConfirmWK["Confirm installation"]

    ConfirmWK --> InstallWKLoop["For each skill, agent"]
    InstallWKLoop --> InstallWKSkill["installWellKnownSkillForAgent()"]

    InstallWKSkill --> UpdateWKLock["Update lock files (no hash)"]
    UpdateWKLock --> TrackWK["track() with sourceType: 'well-known'"]
```

Sources: [src/add.ts:426-877](), [src/providers/index.ts:16]()

## Notion Source Handling

Notion skills are handled by `handleNotionSkills()` [src/add.ts:1744-2499](). This requires the `ntn` CLI to be installed and authenticated.

```mermaid
flowchart TD
    NotionStart["handleNotionSkills(source, parsed, options)"] --> CheckNtnCLI["Check for 'ntn' CLI"]
    CheckNtnCLI -->|Not found| ErrorNtnMissing["Exit: Notion CLI (ntn) is required"]

    CheckNtnCLI -->|Found| PrepareSource["prepareNotionPackSource() or prepareNotionSkillSource()"]
    PrepareSource --> CheckSuccess{"Preparation successful?"}
    CheckSuccess -->|No| ErrorPrepare["Exit: Failed to prepare Notion source"]

    CheckSuccess -->|Yes| DiscoverSkills["discoverSkills(tempDir)"]
    DiscoverSkills --> CheckCount{"skills.length === 0?"}
    CheckCount -->|Yes| ErrorNoSkills["Exit: No skills found"]

    CheckCount -->|No| CheckList{"options.list?"}
    CheckList -->|true| DisplayList["Display grouped skill list"]
    DisplayList --> Exit["Exit 0"]

    CheckList -->|false| FilterSkills["filterSkills() or prompt"]
    FilterSkills --> CheckAgentFlag{"options.agent?"}

    CheckAgentFlag -->|Set| UseAgentFlag["Use specified agents"]
    CheckAgentFlag -->|Unset| DetectAgents["detectInstalledAgents()"]

    DetectAgents --> CheckDetected{"detected.length?"}
    CheckDetected -->|0| PromptAllAgents["promptForAgents()"]
    CheckDetected -->|1| AutoSelect["Auto-select + universals"]
    CheckDetected -->|> 1| PromptAgents["selectAgentsInteractive()"]

    UseAgentFlag --> CheckScope
    PromptAllAgents --> CheckScope
    AutoSelect --> CheckScope
    PromptAgents --> CheckScope

    CheckScope{"options.global?"}
    CheckScope -->|Undefined| PromptScope["Prompt: Project vs Global"]
    CheckScope -->|Set| CheckMode
    PromptScope --> CheckMode

    CheckMode{"options.copy?"}
    CheckMode -->|true| SetCopy["installMode = copy"]
    CheckMode -->|false| PromptMode["Prompt: Symlink vs Copy"]
    SetCopy --> BuildSummary
    PromptMode --> BuildSummary

    BuildSummary["Build installation summary"] --> OverwriteCheck["Check isSkillInstalled() (parallel)"]
    OverwriteCheck --> DisplaySummary["Display summary"]

    DisplaySummary --> CheckYes{"options.yes?"}
    CheckYes -->|false| ConfirmPrompt["Prompt: Proceed?"]
    CheckYes -->|true| InstallLoop
    ConfirmPrompt -->|Cancel| CancelExit["Exit 0"]
    ConfirmPrompt -->|Confirm| InstallLoop

    InstallLoop["For each skill, agent"] --> InstallSkill["installSkillForAgent()"]
    InstallSkill --> UpdateLock["Update lock files (no hash)"]
    UpdateLock --> TrackTelemetry["track() telemetry"]
    TrackTelemetry --> DisplayResults["Display results grouped"]
    DisplayResults --> Cleanup["cleanupTempDir()"]
    Cleanup --> Success["Exit 0"]
```

Sources: [src/add.ts:1744-2499](), [src/notion-test.ts:20-40]()

## Error Handling and Cleanup

The add command implements comprehensive error handling:

| Error Type | Handling | Location |
|-----------|----------|----------|
| Missing source argument | Display usage message and exit | [src/add.ts:891-904]() |
| Invalid local path | Validate with `existsSync()`, exit with error | [src/add.ts:941-947]() |
| Git clone failure | Catch `GitCloneError`, display formatted message | [src/add.ts:1640-1652]() |
| No skills found | Exit with error after discovery | [src/add.ts:976-983]() |
| Invalid agents | Validate against `agents` object keys | [src/add.ts:1148-1155]() |
| Notion CLI missing | Check for `ntn` executable, display installation instructions | [src/add.ts:1750-1789]()

The `cleanup()` helper ensures temporary directories are removed via `cleanupTempDir` [src/git.ts:110-120]().

Sources: [src/add.ts:879-1656](), [src/git.ts:110-120](), [src/add.ts:1750-1789]()

---

# Page: remove

# remove

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parse-remove-options.test.ts](src/parse-remove-options.test.ts)
- [src/remove.test.ts](src/remove.test.ts)
- [src/remove.ts](src/remove.ts)
- [tests/remove-canonical.test.ts](tests/remove-canonical.test.ts)
- [tests/resolve-skills-to-remove.test.ts](tests/resolve-skills-to-remove.test.ts)

</details>



The `remove` command uninstalls skills from agent directories by deleting skill files from the filesystem and updating the lock files that track installed skills. This command provides both interactive selection and command-line specification of skills to remove, with support for filtering by scope (global/project) and agent.

For information about installing skills, see [add / install](4.1). For information about listing installed skills, see [list](4.3). For details on the lock file system that tracks installations, see [Skill Lock File System](5.9).

---

## Command Syntax

The `remove` command can be invoked using multiple aliases:

```bash
npx skills remove [skills...] [options]
npx skills rm [skills...]           # alias
npx skills r [skills...]            # short alias
```

**Arguments:**
- `skills` (optional): Space-separated list of skill names to remove. If omitted, an interactive selection menu is displayed [src/remove.ts:151-176]().

**Sources:** [src/remove.ts:61-61](), [src/cli.ts:115-115](), [src/remove.test.ts:151-156]()

---

## Options Reference

| Option | Alias | Description |
|--------|-------|-------------|
| `-g` | `--global` | Remove from global scope (`~/.agents/skills`) instead of project scope [src/remove.ts:93-93]() |
| `-a` | `--agent <agents...>` | Remove from specific agents only [src/remove.ts:167-176]() |
| `-y` | `--yes` | Skip all confirmation prompts (auto-enabled if running inside an agent) [src/remove.ts:64-71]() |
| `--all` | - | Removes all installed skills and stale lock entries in the current scope [src/remove.ts:75-78]() |

**Sources:** [src/remove.ts:19-24](), [src/cli.ts:152-157]()

---

## Removal Workflow

The `removeCommand` follows a multi-stage process to identify, validate, and delete skill assets while maintaining system integrity across multiple agents. It specifically handles the mapping between sanitized on-disk folder names and original lock file keys.

### Process Flow
1.  **Auto-detection**: Checks if running inside an AI agent to automatically enable non-interactive mode (`--yes`) [src/remove.ts:63-71]().
2.  **Argument Validation**: Prevents combining `--all` with specific skill names to avoid accidental mass-deletions [src/remove.ts:81-91]().
3.  **Scanning**: Scans both canonical and agent-specific directories to build a list of unique installed skills [src/remove.ts:98-143]().
4.  **Lock Reading**: Reads the relevant lock file (global or local) to identify tracked skills, including stale entries that might not exist on disk [src/remove.ts:148-153]().
5.  **Resolution**: Uses `resolveSkillsToRemove` to map requested names to the correct identities (prioritizing lock keys for cleanup) [src/remove.ts:154-159]().
6.  **Selection**: Filters based on arguments, the `--all` flag, or interactive `p.multiselect` [src/remove.ts:154-176]() (if no skills are provided via arguments).
7.  **Agent Targeting**: Validates agent filters or defaults to all known agents to ensure cleanup of legacy/ghost symlinks [src/remove.ts:167-186]().
8.  **Deletion**: Iterates through selected skills, removing files from agent directories and then conditionally from the canonical directory [src/remove.ts:213-267]().

**Workflow Diagram**
```mermaid
flowchart TD
    Start["removeCommand(skillNames, options)"] --> DetectAgent["detectAgent()<br/>(Auto-enable --yes if agent)"]
    DetectAgent --> ValidateArgs["Validate --all and skillNames combination"]
    ValidateArgs --> Scan["Scan Directories<br/>(scanDir)"]
    Scan --> ReadLock["Read Lock File<br/>(readSkillLock / readLocalLock)"]
    ReadLock --> Resolve["resolveSkillsToRemove()<br/>Map folder names to lock keys"]
    
    Resolve --> Selection{"Skills provided<br/>in args?"}
    Selection -->|No| Prompt["p.multiselect() interactive prompt"]
    Selection -->|Yes| Filter["Filter by name<br/>(prioritize lock keys)"]
    
    Prompt --> AgentCheck{"--agent flag?"}
    Filter --> AgentCheck
    
    AgentCheck -->|Yes| ValidateAgents["Validate agent names<br/>against agents registry"]
    AgentCheck -->|No| AllAgents["Target all known agents<br/>(Object.keys(agents))"]
    
    ValidateAgents --> Confirm{"--yes flag?"}
    AllAgents --> Confirm
    
    Confirm -->|No| ConfirmPrompt["p.confirm() prompt"]
    Confirm -->|Yes| DeleteLoop["For each selectedSkill"]
    
    ConfirmPrompt -->|Confirmed| DeleteLoop
    
    DeleteLoop --> GetPaths["getCanonicalPath()<br/>getInstallPath()"]
    GetPaths --> CleanupAgents["Delete from agent-specific dirs<br/>(rm recursive: true)"]
    CleanupAgents --> UsageCheck{"Is skill still used<br/>by other agents?"}
    
    UsageCheck -->|No| DeleteCanon["Delete from canonical dir<br/>(.agents/skills/)"]
    UsageCheck -->|Yes| SkipCanon["Preserve canonical dir"]
    
    DeleteCanon --> UpdateLock["removeSkillFromLock()<br/>Update lock file"]
    SkipCanon --> UpdateLock
    
    UpdateLock --> Telemetry["track() telemetry event"]
    Telemetry --> End["Display Results"]
```

**Sources:** [src/remove.ts:61-267](), [src/remove.ts:39-59]()

---

## Skill Resolution and Selection

### resolveSkillsToRemove
This function addresses the mismatch between on-disk folder names (which are sanitized) and lock file keys (which may contain characters like `:`).
- It creates a map of sanitized names to their original identities [src/remove.ts:44-51]().
- **Lock keys win**: If a skill is in the lock file, that exact key is returned to ensure lock removal succeeds [src/remove.ts:49-51]().
- It enables cleaning of "stale" lock entries where the folder is already gone from disk [src/remove.ts:53-57]().

### Directory Scanning
The command actively scans the filesystem to find installed skills [src/remove.ts:98-143](). It checks:
1.  **Canonical Directory**: `.agents/skills` (local) or `~/.agents/skills` (global) via `getCanonicalSkillsDir` [src/remove.ts:128-128]().
2.  **Agent Directories**: Scans the specific `skillsDir` defined for every supported agent [src/remove.ts:135-137]().
3.  **Eve Subagents**: Specifically checks subagent directories under `agent/subagents/<name>/skills` via `getEveSubagentSkillsDir` [src/remove.ts:140-142]().

**Sources:** [src/remove.ts:39-59](), [src/remove.ts:98-143](), [tests/resolve-skills-to-remove.test.ts:1-75]()

---

## File System Operations

The removal process handles both the primary (canonical) storage and the agent-specific links or copies.

### Agent Cleanup
For each targeted agent, the system calculates the `pathToCleanup`. It handles the transition of agents by checking their specific skill directories [src/remove.ts:223-238](). For the `eve` agent, it iterates through subagents to clean up their specific skill directories [src/remove.ts:232-236]().

### Canonical Path Protection
The canonical path (`.agents/skills/{name}`) is **only** deleted if no other detected agents are still using that skill [src/remove.ts:258-265](). This is verified by calling `detectInstalledAgents()` and checking if the skill exists in any other agent's skill directory [src/remove.ts:259-264]().

### Path Resolution and Entities
The diagram below maps the command logic to specific filesystem entities and path resolution functions.

```mermaid
graph LR
    subgraph "Code Entity Space"
        RC["removeCommand"]
        RSTR["resolveSkillsToRemove"]
        GCP["getCanonicalPath"]
        GIP["getInstallPath"]
        DIA["detectInstalledAgents"]
        SL["removeSkillFromLock / removeSkillFromLocalLock"]
    end

    subgraph "Filesystem Space"
        CanonDir[".agents/skills/my-skill"]
        AgentDir[".claude/skills/my-skill"]
        LockFile["skills-lock.json"]
    end

    RC --> RSTR
    RC --> GCP
    RC --> GIP
    RC --> DIA
    GIP -.-> AgentDir
    DIA -.-> UsageCheck{Check Usage}
    UsageCheck -- "Not Used" --> CanonDir
    RC --> SL
    SL -.-> LockFile
```

**Sources:** [src/remove.ts:223-267](), [src/remove.test.ts:81-103](), [src/remove.test.ts:195-215]()

---

## Implementation Details

### Key Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `removeCommand` | [src/remove.ts:61]() | Orchestrates the entire uninstallation flow. |
| `resolveSkillsToRemove` | [src/remove.ts:39]() | Resolves requested names to canonical identities, prioritizing lock keys. |
| `scanDir` | [src/remove.ts:101]() | Helper that populates the set of unique installed skill names from a directory. |
| `removeSkillFromLock` | [src/skill-lock.ts:145]() | Updates the global lock file to remove skill metadata. |
| `removeSkillFromLocalLock` | [src/local-lock.ts:65]() | Updates the project-level lock file to remove skill metadata. |
| `detectAgent` | [src/detect-agent.ts:11]() | Detects if the CLI is running inside an AI agent to auto-enable non-interactive mode [src/remove.ts:63-71](). |

### Telemetry
Every successful removal triggers a telemetry event including the skill name, source, and source type (retrieved from the lock file before deletion) [src/remove.ts:276-295]().

**Sources:** [src/remove.ts:25-59](), [src/remove.ts:276-295](), [src/remove.test.ts:81-103]()

---

## Usage Examples

### Remove Specific Skills
```bash
# Remove multiple skills with confirmation
npx skills remove skill-one skill-two
```

### Remove All Skills (Including Stale Lock Entries)
```bash
# Remove everything in current project without asking
npx skills remove --all -y
```

### Targeted Agent Removal
```bash
# Remove a skill only from Claude Code
npx skills remove my-skill --agent claude-code
```

**Sources:** [src/remove.test.ts:151-186](), [src/cli.ts:172-180]()

---

# Page: list

# list

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/list.test.ts](src/list.test.ts)
- [src/list.ts](src/list.ts)
- [tests/cross-platform-paths.test.ts](tests/cross-platform-paths.test.ts)
- [tests/list-installed.test.ts](tests/list-installed.test.ts)
- [tests/xdg-config-paths.test.ts](tests/xdg-config-paths.test.ts)

</details>



## Purpose and Scope

The `list` command (aliased as `ls`) provides a comprehensive view of all skills currently installed on the system. It discovers skills by scanning both the **canonical directory** (where the source code lives) and **agent-specific directories** (where agents expect to find them). The command attributes skills to specific agents based on the presence of symlinks or copies, and groups them by their parent plugin using metadata from the lock file system. [src/list.ts:76-112](), [src/installer.ts:23-26]()

## Command Syntax

```bash
npx skills list [options]
npx skills ls [options]
```

The command supports filtering by scope (Global vs. Project) and by specific agent types. It also provides a JSON output mode for programmatic integration. [src/list.ts:55-74]()

### Options Reference

| Option | Alias | Description |
| :--- | :--- | :--- |
| `-g, --global` | | Lists skills installed in the global scope (e.g., `~/.agents/skills/`). [src/list.ts:60-61]() |
| `-a, --agent` | | Filters the list to skills linked to one or more specific agents (e.g., `cursor`, `claude-code`). [src/list.ts:64-70]() |
| `--json` | | Outputs the results as a raw JSON array without terminal formatting or truncation. [src/list.ts:62-63]() |

**Sources:** [src/list.ts:55-74](), [src/list.test.ts:37-90]()

---

## Discovery and Attribution

The `list` command relies on `listInstalledSkills` to crawl the filesystem. This function distinguishes between "Universal Agents" (which share the canonical directory) and standard agents (which require individual subdirectories). [src/installer.ts:23-26](), [src/agents.ts:21-27]()

### Attribution Flow: Code Entity Space to Logic
This diagram illustrates how the `listInstalledSkills` function maps physical directory structures to the `InstalledSkill` object.

```mermaid
graph TD
    "listInstalledSkills"["listInstalledSkills(options)"] --> "detectAgents"["detectInstalledAgents()"]
    "detectAgents" --> "DirScan"["Scan Canonical Dir:<br/>getCanonicalSkillsDir()"]
    
    subgraph "Skill Attribution Logic"
        "DirScan" --> "Parse"["parseSkillMd()"]
        "Parse" --> "CheckSymlinks"["Check agent dirs for links:<br/>getAgentBaseDir()"]
        "CheckSymlinks" --> "UniversalCheck"{"isUniversalAgent()?"}
        "UniversalCheck" -- "Yes" --> "AutoAttr"["Attributed to all installed universal agents"]
        "UniversalCheck" -- "No" --> "LinkCheck"["Verify symlink/copy exists in agent dir"]
    end

    "LinkCheck" --> "ResultObj"["Return InstalledSkill[]"]
    "AutoAttr" --> "ResultObj"
```
**Sources:** [src/installer.ts:23-26](), [src/agents.ts:21-27]()

### Key Attribution Rules
1.  **Installed Agent Validation**: A skill is only attributed to an agent if that agent is actually detected as installed on the host system via `detectInstalledAgents`. [tests/list-installed.test.ts:197-210]()
2.  **Universal Agents**: Agents like `amp` or `opencode` are marked as universal. If a skill exists in the canonical global directory, it is automatically attributed to all installed universal agents without checking for individual symlinks. [tests/list-installed.test.ts:150-177](), [src/agents.ts:24]()
3.  **Eve Subagents**: The discovery logic specifically handles Eve's project-scoped subagent structure (`agent/subagents/<name>/skills`).

**Sources:** [tests/list-installed.test.ts:150-210](), [src/agents.ts:21-27]()

---

## Data Transformation and Display

### Terminal Sanitization (CWE-150 Defense)
Because skill metadata (name, description) originates from potentially untrusted `SKILL.md` files or remote sources, the `list` command passes all strings through `sanitizeMetadata`. [src/list.ts:160](), [src/sanitize.ts:61-65]()

-   **`stripTerminalEscapes`**: Removes CSI (Control Sequence Introducer), OSC (Operating System Command), and other escape sequences that could be used to clear the terminal screen or inject malicious text. [src/sanitize.ts:44-52]()
-   **Newline Collapsing**: Converts internal newlines into spaces to ensure the list remains a clean, single-line-per-entry format. [src/sanitize.ts:63]()

**Sources:** [src/sanitize.ts:1-65](), [src/list.ts:160-170]()

### Path Normalization
The CLI uses `shortenPath` to make the output more readable by replacing absolute paths with context-aware prefixes. [src/list.ts:32-41]()

| Path Type | Transformation |
| :--- | :--- |
| **Home Directory** | `/Users/name/path` → `~/path` [src/list.ts:34-36]() |
| **Current Project** | `/current/cwd/path` → `./path` [src/list.ts:37-39]() |

**Sources:** [src/list.ts:32-41](), [tests/cross-platform-paths.test.ts:58-116]()

### Plugin Grouping
The command uses `getAllLockedSkills` (for global) or `readLocalLock` (for project) to fetch grouping information. If multiple skills were installed from the same repository (a "plugin"), they are grouped under a shared header. [src/list.ts:104-106](), [src/list.ts:177-205]()

```mermaid
graph LR
    "runList" --> "getLock"["getAllLockedSkills() / readLocalLock()"]
    "getLock" --> "LockData"["Record&lt;string, ListLockEntry&gt;"]
    "LockData" --> "GroupLogic"{"Has pluginName?"}
    "GroupLogic" -- "Yes" --> "PluginGroup"["Display under Plugin Header"]
    "GroupLogic" -- "No" --> "GeneralGroup"["Display under 'General'"]
```
**Sources:** [src/list.ts:177-205](), [src/skill-lock.ts:6](), [src/local-lock.ts:7]()

---

## Technical Reference: `InstalledSkill` Interface

The `list` command processes objects of the `InstalledSkill` type, which aggregates data from the filesystem, frontmatter, and agent registry.

```typescript
// src/installer.ts:16-21
export interface InstalledSkill {
  name: string;
  description: string;
  path: string;          // Original installation path
  canonicalPath: string; // Path in the .agents/skills directory
  scope: 'project' | 'global';
  agents: AgentType[];   // List of agents this skill is linked to
}
```

**Sources:** [src/installer.ts:16-21]()

---

# Page: find / search

# find / search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/find-skills/SKILL.md](skills/find-skills/SKILL.md)
- [src/find.test.ts](src/find.test.ts)
- [src/find.ts](src/find.ts)

</details>



## Purpose and Scope

The `find` command (aliased as `search`) is the primary discovery mechanism for the skills ecosystem. It allows users to query a remote registry of skills, browse results interactively, and trigger installations directly from the search interface. It serves as a bridge between high-level user intent ("I need a skill for React") and the low-level `add` command which requires specific source identifiers.

---

## Command Overview

The `find` command provides two modes of operation:
- **Interactive mode**: Launches a custom fzf-style searchable prompt to browse skills via the `skills.sh` API.
- **Keyword mode**: Pre-filters the interactive search using a query provided as a CLI argument.

### Command Aliases

The following command forms are equivalent and dispatched to the same handler:

| Command | Alias |
|---------|-------|
| `npx skills find` | Primary command |
| `npx skills search` | Semantic alias |
| `npx skills f` | Short form (handled by dispatcher) |
| `npx skills s` | Short form (handled by dispatcher) |

**Sources:** []()

---

## Technical Architecture

The `find` implementation relies on a remote API for data and a raw `readline` implementation for the terminal UI.

### Data Flow: Natural Language to Code Entity

This diagram illustrates how a user's natural language query travels from the terminal through the API to become a `SearchSkill` object that can be passed to the installation engine.

Title: Search Data Flow
```mermaid
flowchart TD
    UserQuery["User Input (String)<br/>'react testing'"]
    CLI["cli.ts dispatcher"]
    SearchAPI["find.ts:87<br/>searchSkillsAPI(query, owner)"]
    RemoteEndpoint["https://skills.sh/api/search"]
    
    subgraph "Code Entity Space"
        SkillInterface["interface SearchSkill<br/>src/find.ts:27-32"]
        AddCmd["runAdd(args, options)<br/>src/add.ts:210"]
    end

    UserQuery --> CLI
    CLI --> SearchAPI
    SearchAPI -->|"fetch(url)"| RemoteEndpoint
    RemoteEndpoint -->|"JSON Response"| SearchAPI
    SearchAPI -->|"Map to SearchSkill[]"| SkillInterface
    SkillInterface -->|"User selects item"| AddCmd
```

**Sources:** [src/find.ts:17-116](), [src/find.ts:27-32]()

### UI Interaction Logic

The interactive prompt handles keyboard events directly to manage state and selection.

Title: Interactive Selection Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant F as "src/find.ts:runSearchPrompt"
    participant API as "skills.sh API"
    participant A as "src/add.ts:runAdd"

    U->>F: "npx skills find 'query'"
    F->>F: "process.stdin.setRawMode(true)"
    F->>API: "searchSkillsAPI(q, owner)"
    API-->>F: "Array of SearchSkill[]"
    F->>U: "Render List (ANSI Escape Codes)"
    U->>F: "Keypress (Up/Down/Enter)"
    Note over F: "handleKeypress logic [src/find.ts:253]"
    U->>F: "Selects skill"
    F->>F: "cleanup() [src/find.ts:243]"
    F->>A: "runAdd([selected.source], options)"
```

**Sources:** [src/find.ts:126-291](), [src/find.ts:87-116](), [src/find.ts:253-287]()

---

## Implementation Details

### Search API Integration
The command queries the registry defined by `SEARCH_API_BASE` (defaulting to `https://skills.sh`). It expects a JSON response containing an array of skill objects.

- **Endpoint**: `${SEARCH_API_BASE}/api/search?q=${query}&limit=20` [src/find.ts:89-91]().
- **Owner Scoping**: Users can filter results by a specific GitHub owner using `--owner <name>` [src/find.ts:46-84](). The owner is validated against `GITHUB_OWNER_PATTERN` [src/find.ts:44]().
- **Sorting**: Results are automatically sorted by the `installs` count in descending order [src/find.ts:112]().
- **Interface**: The `SearchSkill` interface captures `name`, `slug`, `source`, and `installs` [src/find.ts:27-32]().
- **Sanitization**: Metadata from the API is passed through `sanitizeMetadata` to ensure safe terminal rendering [src/find.ts:107-109]().

### Interactive Terminal UI
The CLI implements a custom "fzf-style" prompt using Node.js `readline` and raw ANSI escape codes to provide a responsive search experience.

- **Raw Mode**: The terminal is set to raw mode to capture individual keypresses [src/find.ts:136]().
- **Adaptive Debounce**: To minimize API pressure, the debounce timer scales based on query length: 2 chars = 250ms, 3 chars = 200ms, 4+ chars = 150ms [src/find.ts:221-225]().
- **Rendering**: The `render()` function uses `MOVE_UP` and `CLEAR_DOWN` ANSI codes to redraw the list in-place, preventing terminal flicker [src/find.ts:148-198]().
- **Input Handling**: The `handleKeypress` function processes navigation (`up`, `down`), selection (`return`), and cancellation (`escape`, `ctrl+c`) [src/find.ts:253-287]().

### Visual Formatting
The UI includes metadata to help users judge skill quality:
- **Install Count**: Formatted using `formatInstalls` (e.g., "1.2K installs", "1M installs") [src/find.ts:20-25]().
- **Source**: Displays the repository or author origin in a dimmed style [src/find.ts:180]().

**Sources:** [src/find.ts:20-25](), [src/find.ts:107-109](), [src/find.ts:126-234](), [src/find.ts:253-287]()

---

## Integration with Add Command

The `find` command is not just a search tool; it is a frontend for `add`. Once a user selects a skill in the interactive UI, the following occurs:

1. The `runSearchPrompt` promise resolves with the selected `SearchSkill` object [src/find.ts:266]().
2. The code uses the `source` property of the selected skill [src/find.ts:304]().
3. It invokes `runAdd()` with the resolved source, passing through any relevant CLI options [src/find.ts:307-311]().

```typescript
// src/find.ts:307-311
await runAdd([selected.source], {
  ...options,
  yes: options.yes,
});
```

**Sources:** [src/find.ts:304-311](), [src/find.ts:266]()

---

## Agent Environment Handling

When running inside an AI agent (e.g., Claude Code, Cursor), the CLI behavior adapts to the environment.

- **Detection**: Uses `isRunningInAgent()` to determine if interactive prompts should be skipped [src/find.ts:6]().
- **Behavior**: If an agent is detected, the command skips the interactive prompt and simply displays the results, preventing the agent from getting stuck in a raw terminal mode [src/find.ts:299-301]().
- **Metadata Guidance**: The `find-skills` skill [skills/find-skills/SKILL.md:1-141]() provides specific instructions for agents on how to use `npx skills find` to help users, including checking leaderboards and verifying skill quality via install counts [skills/find-skills/SKILL.md:43-72]().

**Sources:** [src/find.ts:6](), [src/find.ts:299-301](), [skills/find-skills/SKILL.md:1-141]()

---

## Summary

The `find` command implementation in `src/find.ts` provides:
- **API-driven discovery**: Fetches data from `skills.sh` with support for owner-based filtering [src/find.ts:87]().
- **Low-level UI**: Uses ANSI escape codes for a high-performance interactive list [src/find.ts:119-123]().
- **Quality signals**: Surfaces install counts and source metadata [src/find.ts:181-182]().
- **Direct Action**: Transitions immediately into the `add` workflow upon selection [src/find.ts:307]().

**Sources:** [src/find.ts:1-325]()

---

# Page: check

# check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/update.ts](src/update.ts)
- [tests/update.test.ts](tests/update.test.ts)
- [tests/wellknown-update.test.ts](tests/wellknown-update.test.ts)

</details>



The `check` command identifies which installed skills have updates available by comparing local version hashes against the latest version on remote providers. It supports both project-level skills (tracked in `skills-lock.json`) and global skills (tracked in the global lock file). The command examines trackable skills and queries remote APIs (primarily GitHub) to detect changes, displaying skills that have newer versions without automatically applying them.

For information about actually applying updates, see [update](#4.6). For details about the lock file structure, see [Skill Lock File System](#5.9).

**Sources:** [src/update.ts:37-43]()

## Command Syntax

```bash
npx skills check [options] [skills...]
```

### Options
- `-g`, `--global`: Check for updates in the global installation scope. [src/update.ts:70]()
- `-p`, `--project`: Check for updates in the current project directory. [src/update.ts:71]()
- `-y`, `--yes`: Skip interactive scope selection prompts. [src/update.ts:72]()
- `[skills...]`: Optional positional arguments to filter checks to specific skills. [src/update.ts:79-81]()

**Sources:** [src/update.ts:60-83]()

## Execution Workflow

The `check` command is technically a mode of the `runUpdate` function where the `isCheckOnly` parameter is set to `true`. It uses `resolveUpdateScope` to determine if it should check project-level skills, global skills, or both. It then iterates through the relevant lock files to identify changes.

Title: check Command Execution Flow
```mermaid
flowchart TD
    Start["runUpdate(options, isCheckOnly=true)"] --> Scope["resolveUpdateScope(options)"]
    Scope -->|Project/Both| ProjectCheck["getProjectSkillsForUpdate()"]
    Scope -->|Global/Both| GlobalCheck["getGlobalSkillsForUpdate()"]
    
    ProjectCheck --> ReadLocal["readLocalLock()"]
    GlobalCheck --> ReadGlobal["readSkillLock()"]
    
    ReadLocal --> DetectProject["Check for remote changes via Git/Hashes"]
    ReadGlobal --> DetectGlobal["Check for remote changes via GitHub Tree SHA"]
    
    DetectProject --> Results["Aggregate Updates"]
    DetectGlobal --> Results
    
    Results --> Print["printUpdateStatus()"]
    Print --> Skipped["printSkippedSkills()"]
    Skipped --> End["Exit"]
```

**Sources:** [src/update.ts:121-170](), [src/update.ts:352-360](), [src/cli.ts:253-257]()

## Scope Detection

The CLI intelligently detects the update scope based on the presence of local configuration.

1. **Explicit Flags**: If `--global` or `--project` is provided, that scope is used. [src/update.ts:121-126]()
2. **Auto-Detection**: If no flags are provided and the environment is non-interactive or `--yes` is used, the CLI checks `hasProjectSkills()`. [src/update.ts:139-141]()
3. **Interactive Prompt**: In a TTY, the user is prompted to choose between "Project", "Global", or "Both". [src/update.ts:143-162]()

`hasProjectSkills()` returns true if `skills-lock.json` exists in the current directory or if `.agents/skills/` contains at least one valid skill folder containing a `SKILL.md` file. [src/update.ts:86-112]()

**Sources:** [src/update.ts:86-170]()

## Update Detection Mechanisms

The detection logic varies depending on the installation scope and the source type of the skill.

### Global Update Detection (GitHub Tree SHA)
Global skills primarily use GitHub's Trees API to obtain a folder-level hash. This is implemented via `fetchSkillFolderHash` which utilizes the `blob.ts` utilities.

Title: Global Update Detection Sequence
```mermaid
sequenceDiagram
    participant CLI as "getGlobalSkillsForUpdate()"
    participant Auth as "getGitHubToken()"
    participant Fetch as "fetchSkillFolderHash()"
    participant Blob as "blob.ts"
    
    CLI->>Auth: Get GitHub token
    loop For each skill in Global Lock
        CLI->>Fetch: fetchSkillFolderHash(source, skillPath, token)
        Fetch->>Blob: fetchRepoTree(ownerRepo, ref, token)
        Blob-->>Fetch: tree structure
        Fetch->>Blob: getSkillFolderHashFromTree(tree, skillPath)
        Blob-->>CLI: latestHash
        
        CLI->>CLI: Compare latestHash !== entry.skillFolderHash
    end
```

The tree SHA changes whenever **any file** within the skill folder changes, providing efficient detection without downloading full contents. [src/skill-lock.ts:191-201]()

### Project Update Detection (Local/Git)
Project-level skills are checked by comparing the `computedHash` in `skills-lock.json` against the remote. If the skill is from a Git source, the CLI may perform a `cloneRepo` to a temporary directory to verify the current state. [src/update.ts:262-288](), [src/git.ts:40-45]()

### Well-Known Skill Update Detection
For skills installed from well-known endpoints (RFC 8615), the `checkWellKnownForUpdates` function is used. This function fetches the latest `index.json` from the well-known provider and compares the `digest` of each skill. If the provider uses a v2 index, it directly uses the provided digest. For v1 indexes, it fetches the `SKILL.md` content and computes a deterministic SHA256 hash of the skill's files to detect changes.

Title: Well-Known Skill Update Detection
```mermaid
sequenceDiagram
    participant CLI as "checkWellKnownForUpdates()"
    participant Provider as "wellKnownProvider"
    participant Fetch as "fetch()"
    
    CLI->>Provider: Fetch index.json from BASE_URL
    Provider->>Fetch: GET /.well-known/skills/index.json
    Fetch-->>Provider: index.json content
    
    alt Index is v2
        Provider->>CLI: Compare installed digest with index digest
    else Index is v1
        loop For each skill in index
            Provider->>Fetch: GET SKILL.md content
            Fetch-->>Provider: SKILL.md content
            Provider->>CLI: Compute digest from content
        end
        CLI->>CLI: Compare installed digest with computed digest
    end
    CLI-->>CLI: Classify as 'current', 'changed', 'removed', or 'error'
```

**Sources:** [src/update.ts:262-288](), [src/skill-lock.ts:191-201](), [src/git.ts:40-45](), [src/update.ts:382-400](), [src/providers/index.ts:17](), [tests/wellknown-update.test.ts:131-185]()

## Source Formatting for Updates

When a skill needs an update, the CLI must construct a source string that the `add` command can use. This is handled by `buildUpdateInstallSource` and `buildLocalUpdateSource`. These functions ensure that subpaths (skill folders) are only appended to hosts that support them (GitHub and GitLab), preventing the creation of unclonable URLs for generic Git or SSH sources. [src/update-source.ts:46-58](), [src/update-source.ts:73-90]()

Title: Source URL Construction for Updates
```mermaid
flowchart LR
    Entry["SkillLockEntry / LocalSkillLockEntry"] --> TypeCheck{"supportsAppendedSubpath()"}
    TypeCheck -->|GitHub/GitLab| Append["Append Folder & Ref"]
    TypeCheck -->|SSH/Generic Git| Raw["Format Raw Source & Ref"]
    Append --> Result["npx skills add [Result]"]
    Raw --> Result
```

**Sources:** [src/update-source.ts:46-90]()

## Skipped Skills and Limitations

Not all skills can be checked automatically. The `check` command identifies these and provides instructions for manual updates.

| Reason | Description |
|--------|-------------|
| **Local Path** | Installed from a local directory; no remote to check. [src/update.ts:187-189]() |
| **Git URL** | Generic Git URLs without specific hash tracking in the lock file. [src/update.ts:190-192]() |
| **Well-known** | Skills from RFC 8615 endpoints. [src/update.ts:193-195]() |
| **Private/Deleted** | Repository is no longer accessible via the provided token or recorded path is missing. [src/update.ts:196-201]() |

The `printSkippedSkills` function groups these by source and displays the `npx skills add` command required to update them manually. The `getInstallSource` helper function formats the source URL for display, including stripping `.well-known` paths if necessary. [src/update.ts:205-210](), [src/update.ts:216-237]()

**Sources:** [src/update.ts:186-237]()

## Implementation Summary

### Key Code Entities

| Entity | Location | Role |
|----------|----------|---------|
| `resolveUpdateScope()` | [src/update.ts:121]() | Determines whether to check global, project, or both scopes. |
| `getProjectSkillsForUpdate()` | [src/update.ts:262]() | Reads `skills-lock.json` and filters for trackable project skills. |
| `getGlobalSkillsForUpdate()` | [src/update.ts:290]() | Reads the global skill lock and identifies updates via GitHub API. |
| `checkWellKnownForUpdates()` | [src/update.ts:382]() | Checks for updates for skills installed from well-known endpoints. |
| `fetchSkillFolderHash()` | [src/skill-lock.ts:191]() | Fetches the latest tree SHA from GitHub for a specific subpath. |
| `getGitHubToken()` | [src/skill-lock.ts:148]() | Resolves authentication tokens for higher API rate limits. |
| `buildUpdateInstallSource()` | [src/update-source.ts:73]() | Constructs the source string for updates, handling branch/path ambiguity. |
| `supportsAppendedSubpath()` | [src/update-source.ts:46]() | Determines if a source supports subpath appending (GitHub/GitLab only). |

**Sources:** [src/update.ts:121-400](), [src/skill-lock.ts:148-201](), [src/update-source.ts:1-90]()

---

# Page: update

# update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/update-source.test.ts](src/update-source.test.ts)
- [src/update-source.ts](src/update-source.ts)
- [src/update.ts](src/update.ts)
- [tests/wellknown-update.test.ts](tests/wellknown-update.test.ts)

</details>



The `update` command upgrades installed skills to their latest versions by detecting changes through hash comparison and re-running the installation process. It supports both global skills (tracked in `~/.agents/.skill-lock.json`) and project-level skills (tracked in `skills-lock.json`).

For information about checking which skills have available updates without applying them, see [check](#4.5). For details on the initial installation process that the update command re-invokes, see [add / install](#4.1).

---

## Command Usage

The `update` command can target specific scopes or individual skills:

```bash
npx skills update [skills...] [options]
npx skills upgrade [skills...] [options] # alias
```

### Options

| Option | Alias | Description |
|--------|-------|-------------|
| `--global` | `-g` | Update global skills only [src/update.ts:70]() |
| `--project` | `-p` | Update project skills only [src/update.ts:72]() |
| `--yes` | `-y` | Skip scope prompt and confirmation [src/update.ts:74]() |

**Sources:** [src/update.ts:66-83]()

---

## Update Detection Mechanism

### GitHub Tree SHA Comparison

For GitHub-sourced skills, the update system uses GitHub's Trees API to detect changes at the folder level. Each skill's lock entry contains a `skillFolderHash` field [src/update.ts:8]() (for global) or `computedHash` [src/update.ts:9]() (for project) that stores the tree SHA for the entire skill folder.

Title: "Update Detection Using GitHub Tree SHAs"
```mermaid
graph TB
    Lock["SkillLockEntry<br/>(Global: SkillLockEntry, Project: LocalSkillLockEntry)"]
    Entry["Lock Entry<br/>skillFolderHash: 'abc'<br/>source: 'owner/repo'<br/>skillPath: 'skills/a/SKILL.md'"]
    GitHub["fetchRepoTree<br/>src/blob.ts"]
    Tree["getSkillFolderHashFromTree<br/>src/blob.ts"]
    Compare{{"Compare<br/>Local Hash vs Remote Hash"}}
    Update["Update Available"]
    UpToDate["Up to Date"]
    
    Lock --> Entry
    Entry --> GitHub
    GitHub --> Tree
    Tree --> Compare
    Compare -->|Different| Update
    Compare -->|Same| UpToDate
```

The `fetchSkillFolderHash` function performs the comparison:
1. Fetches the repository tree from GitHub via `fetchRepoTree` [src/update.ts:19]().
2. Extracts the SHA for the specific skill folder using `getSkillFolderHashFromTree` [src/update.ts:19]().
3. Returns the SHA or null if not found.

**Sources:** [src/update.ts:19](), [src/update.ts:8](), [src/update.ts:9]()

### Well-Known Skill Digest Comparison

For skills sourced from well-known endpoints, the update mechanism compares cryptographic digests. The `checkWellKnownForUpdates` function [tests/wellknown-update.test.ts:2]() fetches the latest index from the well-known endpoint and computes digests for the remote skills. These are then compared against the locally stored digests.

Title: "Well-Known Skill Update Detection"
```mermaid
graph TD
    LocalLock["Local Skill Lock<br/>(WellKnownUpdateItem[])"]
    WellKnownProvider["wellKnownProvider.fetchAllSkills<br/>src/providers/index.ts"]
    ComputeDigest["computeWellKnownSkillDigest<br/>src/providers/index.ts"]
    CheckUpdates["checkWellKnownForUpdates<br/>src/update.ts"]
    CompareDigests{{"Compare<br/>Local Digest vs Remote Digest"}}
    Update["Update Available"]
    UpToDate["Up to Date"]

    LocalLock --> CheckUpdates
    CheckUpdates --> WellKnownProvider
    WellKnownProvider --> ComputeDigest
    ComputeDigest --> CompareDigests
    CompareDigests -->|Different| Update
    CompareDigests -->|Same| UpToDate
```

The `computeWellKnownSkillDigest` function [src/update.ts:25]() (and [tests/wellknown-update.test.ts:75]()) calculates a SHA256 hash of the skill's content files. If the well-known index provides a digest (v2 schema), that digest is used directly [tests/wellknown-update.test.ts:83-95](). Otherwise, for v1 entries, it hashes the concatenated content of all skill files deterministically [tests/wellknown-update.test.ts:97-115]().

**Sources:** [src/update.ts:25](), [tests/wellknown-update.test.ts:2](), [tests/wellknown-update.test.ts:75](), [tests/wellknown-update.test.ts:83-95](), [tests/wellknown-update.test.ts:97-115]()

---

## Update Execution Flow

Title: "Update Command Execution Sequence"
```mermaid
sequenceDiagram
    participant User
    participant CLI["skills CLI"]
    participant UpdateModule["src/update.ts"]
    participant UpdateSourceModule["src/update-source.ts"]
    participant AddCommand["skills add command"]
    participant GitModule["src/git.ts"]
    participant BlobModule["src/blob.ts"]
    
    User->>CLI: npx skills update [options]
    CLI->>UpdateModule: resolveUpdateScope(options)
    UpdateModule-->>CLI: UpdateScope ('global'/'project'/'both')
    
    alt Global Update (updateGlobalSkills)
        UpdateModule->>UpdateModule: readSkillLock()
        loop For each global skill entry
            UpdateModule->>BlobModule: fetchRepoTree() / getSkillFolderHashFromTree()
            BlobModule-->>UpdateModule: Remote SHA
            UpdateModule->>UpdateModule: Compare local skillFolderHash with Remote SHA
            alt Update needed
                UpdateModule->>UpdateSourceModule: buildUpdateInstallSource(entry)
                UpdateSourceModule-->>UpdateModule: Formatted source string
                UpdateModule->>AddCommand: spawnSync('skills add [source] -g -y')
            end
        end
    else Project Update (updateProjectSkills)
        UpdateModule->>UpdateModule: readLocalLock()
        loop For each project skill entry
            UpdateModule->>GitModule: cloneRepo() (if full depth needed)
            UpdateModule->>BlobModule: fetchRepoTree() / getSkillFolderHashFromTree()
            BlobModule-->>UpdateModule: Remote SHA
            UpdateModule->>UpdateModule: Compare local computedHash with Remote SHA
            alt Update needed
                UpdateModule->>UpdateSourceModule: buildLocalUpdateSource(entry)
                UpdateSourceModule-->>UpdateModule: Formatted source string
                UpdateModule->>AddCommand: spawnSync('skills add [source] -p -y')
            end
        end
    end
    
    UpdateModule->>UpdateModule: printSkippedSkills()
    UpdateModule->>UpdateModule: track() telemetry
    CLI-->>User: Update summary
```

**Sources:** [src/update.ts:1-26](), [src/update-source.ts:115-132](), [src/update.ts:53-58]()

---

## Implementation Details

### Scope Detection

The `resolveUpdateScope` function [src/update.ts:122-170]() determines whether to update global, project, or both types of skills.
- If `--global` or `--project` flags are provided, it uses those.
- If specific skill names are provided, it assumes a 'both' scope unless a flag specifies otherwise.
- If no flags or skills are specified, it interactively prompts the user for the scope, or defaults to 'project' if `hasProjectSkills()` [src/update.ts:86-117]() is true and `process.stdin.isTTY` is false (non-interactive environment).

**Sources:** [src/update.ts:122-170](), [src/update.ts:86-117]()

### URL Construction

The update command uses specific utilities in `src/update-source.ts` to construct the argument for the `add` command, ensuring that path-targeted updates avoid ambiguity.

#### Global Updates: `buildUpdateInstallSource`
1. Uses `deriveSkillFolder` to strip `SKILL.md` from the `skillPath` [src/update-source.ts:28-39]().
2. Appends the folder and Git ref to the source identifier [src/update-source.ts:102-109]().
3. Validates if the source host (GitHub/GitLab) supports subpath appending via `supportsAppendedSubpath` [src/update-source.ts:49-61]().

#### Project Updates: `buildLocalUpdateSource`
Local lock entries use `buildLocalUpdateSource` [src/update-source.ts:140-149](). If a `skillPath` exists, it attempts to append the folder to the source identifier to ensure the specific skill is re-installed correctly [src/update-source.ts:148]().

**Sources:** [src/update-source.ts:1-149](), [src/update.ts:12-14]()

### Token Resolution

The update command uses `getGitHubToken` [src/update.ts:8]() to handle authentication for higher rate limits. It also ensures that GitHub updates are pinned to `github.com` by setting the `GH_HOST` environment variable if the source is GitHub [src/update.ts:53-58]().

**Sources:** [src/update.ts:8](), [src/update.ts:53-58]()

### Update Application via spawnSync

Updates are applied by spawning a new process that runs the `add` command [src/update.ts:1](). This ensures that the installation logic (symlinking, path validation, agent registry updates) is consistent with a fresh install.

**Sources:** [src/update.ts:1]()

---

## Update Process State Machine

Title: "Update State Logic and Cleanup"
```mermaid
stateDiagram-v2
    [*] --> DetermineScope: resolveUpdateScope()
    
    state DetermineScope {
        [*] --> CheckFlags
        CheckFlags --> Global: updateGlobalSkills()
        CheckFlags --> Project: updateProjectSkills()
        CheckFlags --> Both: updateGlobalSkills() & updateProjectSkills()
    }
    
    state ProjectUpdate {
        [*] --> ReadLocalLock: readLocalLock()
        ReadLocalLock --> CheckForUpdates: For each skill
        CheckForUpdates --> FetchRemote: cloneRepo() / fetchRepoTree()
        FetchRemote --> CompareHashes: computeSkillFolderHash() / getGitTreeHash()
        CompareHashes --> ApplyAdd: If New/Changed, spawnSync('skills add')
        CompareHashes --> PromptDelete: If skill missing from source, prompt remove
    }

    state GlobalUpdate {
        [*] --> ReadSkillLock: readSkillLock()
        ReadSkillLock --> CheckForUpdates: For each skill
        CheckForUpdates --> FetchHashes: fetchRepoTree() / getSkillFolderHashFromTree()
        FetchHashes --> ApplyAddGlobal: If Hash mismatch, spawnSync('skills add')
    }
    
    DetermineScope --> ProjectUpdate: Scope = project
    DetermineScope --> GlobalUpdate: Scope = global
    DetermineScope --> ProjectUpdate: Scope = both
    DetermineScope --> GlobalUpdate: Scope = both
```

### Cleanup of Deleted Skills
During a project update, the CLI checks if `skills-lock.json` exists or if the `.agents/skills/` directory contains active skills [src/update.ts:89-112](). If a previously installed skill is no longer present in the source repository during an update, the CLI prompts the user to remove the orphaned local skill [tests/update.test.ts:89-131](). This cleanup uses `removeCommand` internally [src/update.ts:26]().

**Sources:** [src/update.ts:86-112](), [src/update.ts:26](), [tests/update.test.ts:89-131]()

---

## Output and Telemetry

### Telemetry Events

The update command tracks the outcome and sends a telemetry event via the `track` function [src/update.ts:28]().

**Sources:** [src/update.ts:28]()

### Error Handling

If a skill cannot be updated (e.g., private repo, local path, or deleted source), it is categorized as a "Skipped Skill" [src/update.ts:178-184](). The CLI identifies these via `getSkipReason` [src/update.ts:186-203]() and prints instructions for manual updates [src/update.ts:216-243]().

**Sources:** [src/update.ts:178-184](), [src/update.ts:186-203](), [src/update.ts:216-243]()

---

# Page: use

# use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/use.test.ts](src/use.test.ts)
- [src/use.ts](src/use.ts)

</details>



## Purpose and Scope

The `use` command facilitates one-off skill execution without permanent installation. It allows users to quickly trial a skill or pipe its instructions directly into a compatible agent. This command is designed for ephemeral workflows, such as testing a new skill or using a specialized capability for a single session.

Key features include:
- **Materialization**: Downloading and extracting skill contents to a temporary directory [src/use.ts:159-160]().
- **Prompt Generation**: Constructing a standardized natural language prompt containing the `SKILL.md` instructions and local paths to supporting files [src/use.ts:138-156]().
- **Agent Integration**: Launching supported agents (e.g., Claude Code, Codex) interactively with the skill prompt pre-loaded [src/use.ts:245-249]().
- **Stdout Piping**: Outputting the skill prompt to `stdout` for use with Unix pipes [src/use.ts:261-263]().

**Sources:** [src/use.ts:1-26](), [src/cli.ts:113-114]()

---

## Command Invocation

### Basic Usage

```bash
# Direct execution with an agent
npx skills use vercel-labs/agent-skills@vercel-optimize --agent claude-code

# Piping to an agent
npx skills use vercel-labs/agent-skills@vercel-optimize | claude
```

### Options Reference

| Option | Alias | Description |
| :--- | :--- | :--- |
| `<package>@<skill>` | - | The source and specific skill name to use. |
| `--skill <name>` | `-s` | Explicitly specify the skill name if not in the source string [src/use.ts:101-111](). |
| `--agent <agent>` | `-a` | Launch a supported agent interactively [src/use.ts:112-125](). |
| `--full-depth` | - | Search all subdirectories for `SKILL.md` files [src/use.ts:99-100](). |

**Sources:** [src/cli.ts:147-152](), [src/use.ts:88-136]()

---

## Implementation Architecture

The `use` command workflow bridges the gap between remote skill sources and local execution environments.

### System Data Flow

```mermaid
flowchart TD
    "CLI"["skills use <source>"] --> "Parse"["parseUseOptions()"]
    "Parse" --> "Resolve"["parseSource() & getSkill()"]
    
    subgraph "Materialization Layer"
        "Resolve" --> "Blob"["tryBlobInstall()"]
        "Resolve" --> "Git"["cloneRepo()"]
        "Resolve" --> "WellKnown"["wellKnownProvider.fetchAllSkills()"]
        "Blob" --> "Temp"["materializeUseSkill()"]
        "Git" --> "Temp"
        "WellKnown" --> "Temp"
    end
    
    subgraph "Execution Layer"
        "Temp" --> "Prompt"["buildUsePrompt()"]
        "Prompt" --> "Agent"["launchAgentInteractively()"]
        "Prompt" --> "Stdout"["process.stdout.write()"]
    end
```

**Sources:** [src/use.ts:182-269](), [src/source-parser.ts:12-25]()

### Skill Materialization

When a skill is "used," it must be materialized onto the local filesystem to allow agents to read supporting files (scripts, templates, etc.). The `materializeUseSkill` function handles this [src/use.ts:158]().

1.  **Temp Directory**: A unique directory is created using `mkdtemp` in the OS temporary folder [src/use.ts:159]().
2.  **Safety Check**: The `isPathSafe` utility prevents path traversal attacks during directory creation [src/use.ts:162-164]().
3.  **File Writing**:
    -   **Blobs**: For trusted GitHub owners, files are written directly from memory snapshots [src/use.ts:171](). The `writeSnapshotFiles` function handles this [src/use.ts:171]().
    -   **Well-Known**: Skills from well-known endpoints are written from the `WellKnownFileContent` map [src/use.ts:172](). The `writeMapFiles` function handles this [src/use.ts:172]().
    -   **Disk/Git**: Files are copied or cloned into the temp directory [src/use.ts:173-174](). The `copySkillDirectory` function handles this [src/use.ts:174]().

**Sources:** [src/use.ts:158-180](), [src/installer.ts:120-130]()

---

## Agent Integration

The command supports launching specific agents interactively. Currently, `claude-code`, `codex`, and `sarvam-code` are supported for direct invocation [src/use.ts:82-86]().

### Supported Agents Mapping

| Agent ID | CLI Command | Implementation |
| :--- | :--- | :--- |
| `claude-code` | `claude` | `USE_AGENT_CONFIGS['claude-code']` [src/use.ts:83]() |
| `codex` | `codex` | `USE_AGENT_CONFIGS['codex']` [src/use.ts:84]() |
| `sarvam-code` | `sarvam-code` | `USE_AGENT_CONFIGS['sarvam-code']` [src/use.ts:85]() |

### Interactive Launch Logic

The `launchAgentInteractively` function uses `child_process.spawn` to hand over control to the agent's own CLI [src/use.test.ts:186]().

```mermaid
sequenceDiagram
    participant U as Use Command (runUse)
    participant S as Spawn (child_process)
    participant A as Agent CLI (claude/codex/sarvam-code)
    
    U->>S: spawn(command, [prompt], {stdio: 'inherit'})
    S->>A: Execute Agent
    A-->>U: exit(code)
    U->>U: cleanupTempDir()
```

The prompt is passed as a single string argument to the agent command [src/use.test.ts:191](). The `stdio: 'inherit'` option ensures the agent maintains full interactive terminal capabilities [src/use.test.ts:192]().

**Sources:** [src/use.ts:271-287](), [src/use.test.ts:181-193]()

---

## Prompt Construction

The prompt generated by `buildUsePrompt` is the primary interface between the skill and the agent [src/use.ts:138]().

### Prompt Structure

The prompt follows a strict template to ensure the agent understands its role:

1.  **Instruction Header**: "You are being given a Skill to execute..." [src/use.ts:144]().
2.  **Skill Content**: The `SKILL.md` text wrapped in `<SKILL.md>` XML-like tags [src/use.ts:146]().
3.  **Context (Optional)**: If the skill contains supporting files (e.g., Python scripts, JSON schemas), the prompt includes the absolute path to the temporary directory and instructs the agent to resolve relative paths from there [src/use.ts:149-153]().

**Sources:** [src/use.ts:138-156](), [src/use.test.ts:115-136]()

---

## Security and Verification

### Blob Fast-Path
To improve performance, the `use` command attempts a "blob install" via `tryBlobInstall` for allowed owners (`vercel`, `vercel-labs`, `heygen-com`, `remotion-dev`) [src/use.ts:80](). This avoids a full `git clone` by fetching the skill contents via the GitHub API.

### Path Sanitization
The command uses `sanitizeName` [src/use.ts:160]() and `isPathSafe` [src/use.ts:162]() to ensure that skill directory names do not contain malicious characters that could lead to path traversal outside the temporary directory.

**Sources:** [src/use.ts:80](), [src/use.ts:160-164](), [src/blob.ts:25-35]()

---

# Page: init

# init

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/init.test.ts](src/init.test.ts)

</details>



## Purpose and Scope

The `init` command is a scaffolding utility designed to streamline the creation of new skill templates. It generates a pre-populated `SKILL.md` file containing the required YAML frontmatter and Markdown structure, ensuring compatibility with the skills CLI ecosystem.

This command serves as the entry point for skill authors, providing immediate guidance on how to define, test, and eventually publish their agent capabilities.

**Sources:** [src/cli.ts:93-94](), [src/cli.ts:132-132]()

---

## Overview

The `init` command automates the boilerplate setup for a skill. By providing a consistent starting point, it ensures that authors include essential metadata like the skill name and description, which are required for discovery and installation.

**Key Implementation Details:**
- **In-place vs. Subdirectory:** If a name is provided as an argument, a new directory is created. If omitted, the command initializes the skill directly in the current working directory [src/cli.ts:93-94]().
- **Frontmatter Generation:** Automatically populates the `name` and `description` fields in the YAML header to ensure the file is valid for the `parseSkill` logic [src/cli.ts:93-94]().
- **Safety Checks:** Uses `fs.existsSync` to prevent overwriting existing `SKILL.md` files, preserving existing work [src/cli.ts:93-94]().
- **Publishing Guidance:** Generates dynamic help text showing how to add the new skill via GitHub or direct URL based on the provided name or directory structure [src/cli.ts:93-94]().

**Sources:** [src/cli.ts:93-94](), [src/init.test.ts:21-40]()

---

## Command Syntax

```bash
npx skills init [name]
```

### Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `name` | No | The name of the skill. Creates a directory with this name if provided. If omitted, uses the current directory's `basename` as the skill name [src/cli.ts:93-94](). |

### Examples

| Command | Resulting File Path |
|---------|---------------------|
| `npx skills init` | `./SKILL.md` |
| `npx skills init my-tool` | `./my-tool/SKILL.md` |

**Sources:** [src/cli.ts:132-132](), [src/init.test.ts:77-88]()

---

## Implementation Logic

The following diagram maps the natural language command to the internal code entities and logic flow within the `runInit` function.

### Logic Flow: Command to File System

```mermaid
graph TD
    User["User runs 'init [name]'"]
    RunInit["runInit(args: string[])"]
    ParseName["Determine 'skillName' & 'hasName'"]
    ResolvePath["Resolve 'skillDir' & 'skillFile'"]
    CheckExist{"fs.existsSync(skillFile)"}
    Error["Display 'already exists'"]
    Mkdir["fs.mkdirSync(skillDir, { recursive: true })"]
    Template["Generate 'skillContent' string"]
    Write["fs.writeFileSync(skillFile, skillContent)"]
    Notify["Print Publishing Hints"]

    User --> RunInit
    RunInit --> ParseName
    ParseName --> ResolvePath
    ResolvePath --> CheckExist
    CheckExist -- "True" --> Error
    CheckExist -- "False" --> Mkdir
    Mkdir --> Template
    Template --> Write
    Write --> Notify
```

**Sources:** [src/cli.ts:93-94]()

---

## Template Structure

The generated `SKILL.md` uses a standardized format that the CLI's discovery mechanism expects.

```markdown
---
name: [skill-name]
description: A brief description of what this skill does
---

# [skill-name]

Instructions for the agent to follow when this skill is activated.

## When to use
Describe when this skill should be used.

## Instructions
1. First step
...
```

### Code Entity Association

| Markdown Component | Code Entity / Source | Purpose |
|--------------------|----------------------|---------|
| YAML Frontmatter | `skillContent` [src/cli.ts:93-94]() | Metadata parsed by `discoverSkills` |
| Skill Name | `skillName` [src/cli.ts:93-94]() | Unique identifier used in `add` command |
| Instructions | Template String [src/cli.ts:93-94]() | Core content injected into agent system prompts |

**Sources:** [src/cli.ts:93-94]()

---

## Data Flow and Path Resolution

The `runInit` function handles pathing differently based on user input to support both single-skill repositories and multi-skill monorepos.

### Path Resolution Sequence

```mermaid
sequenceDiagram
    participant U as User Input
    participant R as runInit()
    participant FS as File System

    U->>R: "skills init my-skill"
    Note over R: skillName = "my-skill"
    Note over R: hasName = true
    Note over R: skillDir = path.join(process.cwd(), "my-skill")
    R->>FS: "mkdirSync(skillDir, {recursive: true})"
    R->>FS: "writeFileSync(skillDir/SKILL.md, skillContent)"

    U->>R: "skills init" (no args)
    Note over R: skillName = path.basename(process.cwd())
    Note over R: hasName = false
    Note over R: skillDir = process.cwd()
    R->>FS: "writeFileSync(cwd/SKILL.md, skillContent)"
```

**Sources:** [src/cli.ts:93-94](), [src/init.test.ts:77-88]()

---

## Output and Guidance

Once the file is written, the CLI provides immediate feedback and actionable next steps to the user.

### Terminal Feedback Structure
1. **Confirmation:** Confirms the initialized skill name [src/cli.ts:93-94]().
2. **Path Reference:** Displays the relative path to the created file for easy access [src/cli.ts:93-94]().
3. **Next Steps:** Advises the user to edit the instructions and update the frontmatter [src/cli.ts:93-94]().
4. **Publishing Hints:** 
   - **GitHub:** Explains how to push to a repository and use `npx skills add <owner>/<repo>` [src/cli.ts:93-94]().
   - **URL:** Provides a dynamic example URL based on the skill name [src/cli.ts:93-94]().

**Sources:** [src/cli.ts:93-94](), [src/init.test.ts:23-40]()

---

## Error Handling

The `init` command is designed to be non-destructive. If a `SKILL.md` file already exists at the target location, the process terminates with a specific error message to prevent accidental data loss.

| Scenario | Behavior | Source |
|----------|----------|--------|
| File exists | Prints "Skill already exists at [path]" and exits | [src/cli.ts:93-94]() |
| Directory missing | `mkdirSync` is called with `{ recursive: true }` to ensure the path exists | [src/cli.ts:93-94]() |
| Invalid/Missing Name | Falls back to `path.basename(process.cwd())` | [src/cli.ts:93-94]() |

**Sources:** [src/cli.ts:93-94](), [src/init.test.ts:100-107]()

---

# Page: experimental_install

# experimental_install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/local-lock.ts](src/local-lock.ts)
- [tests/install.test.ts](tests/install.test.ts)
- [tests/local-lock.test.ts](tests/local-lock.test.ts)

</details>



## Purpose and Scope

The `experimental_install` command restores skills from the project-level lock file (`skills-lock.json`). It reads the local lock file to determine which skills were previously added to the project and reinstalls them into the canonical `.agents/skills/` directory. This command is essential for project portability, allowing developers to share agent capabilities across environments by checking the lock file into version control.

This command handles two types of skills:
1.  **Remote Skills**: Skills from GitHub, GitLab, or local paths are restored by invoking the `runAdd` command logic [src/install.ts:72-76]().
2.  **Node Module Skills**: Skills bundled within `node_modules` are restored by invoking the `runSync` logic [src/install.ts:91]().

**Sources:** [src/install.ts:10-17](), [src/install.ts:72-76](), [src/install.ts:91]()

---

## Command Invocation

### Basic Usage

```bash
npx skills experimental_install
```

The command reads the `skills-lock.json` in the current working directory and restores all tracked skills to the project's universal agent directory [src/install.ts:19-21]().

### Example Scenarios

| Scenario | Command | Result |
|----------|---------|--------|
| Clone a repo with skills | `npx skills experimental_install` | Restores all project skills to `.agents/skills/` |
| Sync after `npm install` | `npx skills experimental_install` | Re-links skills found in `node_modules` |
| Recover deleted `.agents` | `npx skills experimental_install` | Rebuilds the project's skill directory |

**Sources:** [src/install.ts:19-29]()

---

## Lock File Integration

### Local Lock File Location

The command reads from the project-scoped lock file. The path is determined by `getLocalLockPath()`, which defaults to the current working directory [src/local-lock.ts:63-67]():

```
./skills-lock.json
```

This file is intentionally minimal and sorted to minimize merge conflicts in collaborative environments [src/local-lock.ts:110-123]().

### Local Lock File Structure

The `LocalSkillLockFile` interface defines the schema for this file [src/local-lock.ts:55-60]().

**Local Lock Entity Mapping**

```mermaid
classDiagram
    class "LocalSkillLockFile" {
        +number version
        +Record~string, LocalSkillLockEntry~ skills
    }
    class "LocalSkillLockEntry" {
        +string source
        +string? sourceUrl
        +string? ref
        +string sourceType
        +string? skillPath
        +string computedHash
        +string[]? subagents
        +string? wellKnownDigest
    }
    "LocalSkillLockFile" "1" *-- "many" "LocalSkillLockEntry" : "contains"
```

**Sources:** [src/local-lock.ts:15-60](), [tests/local-lock.test.ts:38-63]()

---

## Restoration Process

### Process Flow

The restoration process, implemented in `runInstallFromLock` [src/install.ts:18](), categorizes skills by their source type to determine the appropriate installation engine.

**Execution Path: Lock to Agent Directories**

```mermaid
flowchart TD
    "Start"["runInstallFromLock(args)"]
    "ReadLock"["readLocalLock(cwd)"]
    
    "Group"["Group skills by entry.sourceType"]
    
    subgraph "Remote Restoration"
        "BuildSource"["buildLocalUpdateSource(entry)"]
        "RemoteSource"["Group by installSource"]
        "RunAdd"["runAdd([source], {skill, agent, yes: true})"]
    end
    
    subgraph "Node Module Restoration"
        "RunSync"["runSync(args, {yes: true, agent})"]
    end
    
    "Start" --> "ReadLock"
    "ReadLock" --> "Group"
    "Group" -->|"github / gitlab / git / local"| "BuildSource"
    "BuildSource" --> "RemoteSource"
    "RemoteSource" --> "RunAdd"
    "Group" -->|"node_modules"| "RunSync"
    
    "RunAdd" --> "End"["Restoration Complete"]
    "RunSync" --> "End"
```

**Sources:** [src/install.ts:18-60](), [src/install.ts:72-76](), [src/install.ts:91]()

### Key Operations

1.  **Lock File Reading**: `readLocalLock()` [src/local-lock.ts:74-100]() parses the project's JSON lock file. It handles corrupted files or merge conflict markers by returning an empty lock structure [src/local-lock.ts:87-96]().
2.  **Source Reconstruction**: For generic Git sources, it uses `buildLocalUpdateSource(entry)` to reconstruct the installation URL from the `sourceUrl` stored in the lock [src/install.ts:44-50]().
3.  **Universal Targeting**: All skills are restored specifically to universal agents (target directory `.agents/skills/`) using `getUniversalAgents()` [src/install.ts:32]().
4.  **Batch Installation**: Remote skills from the same source (e.g., multiple skills from one GitHub repo) are grouped and installed in a single `runAdd` call [src/install.ts:72-76]().

**Sources:** [src/install.ts:32-60](), [src/install.ts:72-76](), [src/local-lock.ts:74-100]()

---

## Implementation Details

### Restoration Logic (`runInstallFromLock`)

The implementation in `src/install.ts` serves as a coordinator between the `add` and `sync` modules.

| Logic Step | Code Entity | Purpose |
| :--- | :--- | :--- |
| Load Lock | `readLocalLock(cwd)` | Retrieves the list of required skills [src/install.ts:20](). |
| Filter Agents | `getUniversalAgents()` | Ensures skills go to the project-local `.agents/skills/` path [src/install.ts:32](). |
| Build Source | `buildLocalUpdateSource()` | Reconstructs the source URL for Git/GitHub/GitLab entries [src/install.ts:44](). |
| Remote Restoration | `runAdd()` | Re-downloads and installs remote skills [src/install.ts:72-76](). |
| Sync Restoration | `runSync()` | Re-scans `node_modules` and re-links local package skills [src/install.ts:91](). |

**Sources:** [src/install.ts:18-98](), [tests/install.test.ts:21-45]()

### Hashing and Verification

The local lock file uses a content-based hashing mechanism to track skill integrity.

```mermaid
flowchart LR
    "SkillDir"["Skill Directory"] --> "collectFiles"["collectFiles()"]
    "collectFiles" --> "Sort"["Sort by relativePath"]
    "Sort" --> "Hash"["SHA-256 update(path + content)"]
    "Hash" --> "Digest"["computeSkillFolderHash result"]
```

*   **Function**: `computeSkillFolderHash(skillDir)` [src/local-lock.ts:145-160]().
*   **Mechanism**: `collectFiles` recursively gathers all files in a skill directory [src/local-lock.ts:162-184](). Files are sorted by relative path for determinism [src/local-lock.ts:150]().
*   **Exclusions**: The `.git` and `node_modules` directories are ignored during file collection [src/local-lock.ts:175]().

**Sources:** [src/local-lock.ts:145-184](), [tests/local-lock.test.ts:10-12]()

---

## Error Handling

*   **Missing Lock File**: If `skills-lock.json` is missing, `readLocalLock` returns an empty structure [src/local-lock.ts:74-79](), and the command informs the user how to add project-level skills [src/install.ts:23-29]().
*   **Corrupted JSON**: `readLocalLock` catches parsing errors (including git merge conflict markers) and returns an empty lock structure [src/local-lock.ts:87-96]().
*   **Missing sourceUrl**: For generic Git sources, if the `sourceUrl` is missing from the lock file, the command logs an error and skips that skill [src/install.ts:45-50]().
*   **Installation Failures**: Errors during the restoration of a specific source group or `node_modules` sync are caught and logged, allowing the process to continue with remaining operations [src/install.ts:77-81](), [src/install.ts:92-96]().

**Sources:** [src/local-lock.ts:74-96](), [src/install.ts:45-50](), [src/install.ts:77-81](), [src/install.ts:92-96]()

---

# Page: experimental_sync

# experimental_sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/add-prompt.test.ts](src/add-prompt.test.ts)
- [src/prompts/search-multiselect.ts](src/prompts/search-multiselect.ts)
- [src/sync.ts](src/sync.ts)
- [tests/search-multiselect-render.test.ts](tests/search-multiselect-render.test.ts)
- [tests/search-multiselect-visual-rows.test.ts](tests/search-multiselect-visual-rows.test.ts)
- [tests/sync.test.ts](tests/sync.test.ts)

</details>



## Purpose and Scope

The `experimental_sync` command synchronizes skills from npm packages installed in `node_modules` into agent skill directories [src/cli.ts:96-97](). This command provides an automated discovery mechanism for skills distributed as npm packages, identifying `SKILL.md` files within package structures and installing them to supported agents [src/sync.ts:48-52](). It utilizes a local lock file (`skills-lock.json`) to track versions via content hashing, ensuring that only modified skills are reinstalled during subsequent syncs [src/sync.ts:190-210](), [src/local-lock.ts:16-26]().

For installing skills from GitHub repositories or other sources, see [4.1. add / install](). For restoring skills from lock files, see [4.9. experimental_install]().

## Command Syntax

```bash
npx skills experimental_sync [options]
```

The command accepts the following options:

| Option | Alias | Description |
|--------|-------|-------------|
| `--agent <agents>` | `-a` | Specify target agents (use `'*'` for all agents) [src/cli.ts:160]() |
| `--yes` | `-y` | Skip confirmation prompts [src/cli.ts:161]() |
| `--force` | `-f` | Reinstall all discovered skills regardless of lock file state [src/sync.ts:26]() |

**Sources:** [src/sync.ts:23-27](), [src/cli.ts:159-162]()

## Conceptual Overview

The `experimental_sync` command automates the "Skill-as-a-Dependency" workflow. It crawls the local `node_modules` directory, parses any `SKILL.md` files found, and bridges them into the agent ecosystem [src/sync.ts:48-52]().

### Discovery Logic
The crawler, `discoverNodeModuleSkills`, looks for `SKILL.md` in three primary locations within each package [src/sync.ts:61-71]():
1. The package root (`node_modules/pkg/SKILL.md`).
2. A `skills/` subdirectory (`node_modules/pkg/skills/*/SKILL.md`).
3. An `.agents/skills/` subdirectory (`node_modules/pkg/.agents/skills/*/SKILL.md`).

### Agent Detection
The command includes logic to detect if it is running inside an AI agent environment (e.g., Cursor, Claude Code) using `detectAgent` [src/sync.ts:138-139](). If detected, it automatically enables non-interactive mode (`options.yes = true`) and attempts to map the host agent to the appropriate `AgentType` for installation [src/sync.ts:140-151](). This mapping is handled by `getAgentType` which translates environment names like `cursor-cli` or `cowork` to internal identifiers [src/detect-agent.ts:11-24]().

### Telemetry Integration
Each sync operation tracks performance and usage via the `track` function, sending `SyncTelemetryData` which includes the skill count, success count, and the target agents [src/telemetry.ts:46-51]().

### Sync Workflow

```mermaid
flowchart TB
    START["runSync(args, options)"] --> DETECT["detectAgent()"]
    DETECT --> CRAWL["discoverNodeModuleSkills(cwd)"]
    CRAWL --> LOCK_READ["readLocalLock(cwd)"]
    LOCK_READ --> FILTER{"Is skill up to date?"}

    FILTER -- "No / --force" --> AGENTS_PROMPT["promptForAgents()"]
    FILTER -- "Yes" --> SKIP["Skip skill"]

    AGENTS_PROMPT --> INSTALL["installSkillForAgent()"]
    INSTALL --> UPDATELOCK["addSkillToLocalLock()"]
    UPDATELOCK --> TELEMETRY["track({ event: 'experimental_sync' })"]
    TELEMETRY --> END["p.outro()"]

    subgraph "Content Hashing"
    HASH["computeSkillFolderHash(skill.path)"]
    COMPARE["Compare with skills-lock.json"]
    end

    FILTER -.-> HASH
    HASH -.-> COMPARE
```

**Diagram: experimental_sync Command Flow**

**Sources:** [src/sync.ts:134-310](), [src/local-lock.ts:98-113](), [src/detect-agent.ts:30-37](), [src/telemetry.ts:46-51]()

## Implementation Details

### Node Module Discovery
The function `discoverNodeModuleSkills` recursively scans the `node_modules` directory [src/sync.ts:48-52](). It handles both standard packages and scoped packages (e.g., `@org/package`) by reading the scope directory entries [src/sync.ts:106-121](). For each package directory, `processPackageDir` attempts to parse metadata using `parseSkillMd` [src/sync.ts:61-64]().

### Local Lock System (`skills-lock.json`)
Unlike the global lock file, the local lock file is project-specific and intended to be checked into version control [src/local-lock.ts:16-30](). It uses a SHA-256 hash of the skill folder's contents to detect changes [src/local-lock.ts:98-113]().

**Key Functions:**
- `computeSkillFolderHash(skillDir)`: Generates a deterministic hash by reading all files (excluding `.git` and `node_modules`), sorting them by relative path, and hashing their concatenated contents [src/local-lock.ts:98-113]().
- `addSkillToLocalLock(skillName, entry)`: Updates the `skills-lock.json` with the new hash and source information, ensuring the lock file is sorted alphabetically [src/local-lock.ts:142-150](), [tests/sync.test.ts:147-169]().

**Sources:** [src/sync.ts:48-132](), [src/local-lock.ts:1-40]()

## Integration with Code Entities

The following diagram maps the natural language sync process to the specific code entities responsible for each stage.

```mermaid
sequenceDiagram
    participant CLI as "cli.ts"
    participant SYNC as "sync.ts"
    participant DETECT as "detect-agent.ts"
    participant DISCO as "discoverNodeModuleSkills()"
    participant LOCK as "local-lock.ts"
    participant PROMPT as "searchMultiselect()"
    participant INST as "installer.ts"
    participant TEL as "telemetry.ts"

    CLI->>SYNC: "runSync(args, options)"
    SYNC->>DETECT: "detectAgent()"
    SYNC->>DISCO: "discoverNodeModuleSkills(cwd)"
    DISCO-->>SYNC: "discoveredSkills"
    SYNC->>LOCK: "readLocalLock(cwd)"
    loop "For each discoveredSkill"
        SYNC->>LOCK: "computeSkillFolderHash(skill.path)"
        Note over SYNC,LOCK: "Compare with existingEntry.computedHash"
    end
    SYNC->>PROMPT: "searchMultiselect()"
    PROMPT-->>SYNC: "selectedAgents"
    loop "For each skill to install"
        SYNC->>INST: "installSkillForAgent(skill, agent)"
        SYNC->>LOCK: "addSkillToLocalLock(name, entry)"
    end
    SYNC->>TEL: "track(SyncTelemetryData)"
```

**Diagram: Sync Process Code Entity Map**

**Sources:** [src/sync.ts:134-222](), [src/local-lock.ts:54-59](), [src/installer.ts:7-13](), [src/detect-agent.ts:30-37](), [src/telemetry.ts:140-142](), [src/prompts/search-multiselect.ts:51]()

## Usage Examples

### Syncing with Content Verification
By default, the command checks the `skills-lock.json`. If a package in `node_modules` hasn't changed (based on `computedHash`), it is skipped [src/sync.ts:200-210]().

```bash
# First run: installs all found skills
npx skills experimental_sync -y -a claude-code

# Second run: "All skills are up to date"
npx skills experimental_sync -y -a claude-code
```

### Forcing Reinstallation
To ignore the lock file and overwrite existing installations, the `--force` flag can be used [src/sync.ts:196-198]().

```bash
npx skills experimental_sync --force -a cursor
```

**Sources:** [src/sync.ts:195-198](), [tests/sync.test.ts:193-214]()

## Data Structures

### SyncOptions
The options interface used by the CLI dispatcher to pass arguments to the sync logic [src/sync.ts:23-27]().

```typescript
export interface SyncOptions {
  agent?: string[]; // Target agents from -a flag
  yes?: boolean;    // Skip prompts from -y flag
  force?: boolean;  // Reinstall all from --force flag
}
```

### LocalSkillLockEntry
The structure of an entry in `skills-lock.json` [src/local-lock.ts:16-26]().

| Field | Type | Description |
|-------|------|-------------|
| `source` | `string` | The npm package name [src/local-lock.ts:17]() |
| `sourceType` | `string` | Always `"node_modules"` for this command [src/local-lock.ts:19]() |
| `computedHash` | `string` | SHA-256 hash of the skill's file contents [src/local-lock.ts:25]() |

### SyncTelemetryData
Data payload sent to telemetry after a sync operation [src/telemetry.ts:46-51]().

| Field | Type | Description |
|-------|------|-------------|
| `event` | `'experimental_sync'` | Event identifier [src/telemetry.ts:47]() |
| `skillCount` | `string` | Number of skills processed [src/telemetry.ts:48]() |
| `successCount` | `string` | Number of skills successfully installed [src/telemetry.ts:49]() |
| `agents` | `string` | Comma-separated list of target agents [src/telemetry.ts:50]() |

**Sources:** [src/sync.ts:23-27](), [src/local-lock.ts:16-26](), [src/telemetry.ts:46-51]()

## Relationship to Other Commands

| Related Command | Relationship |
|----------------|--------------|
| [4.1. add / install]() | `add` handles remote Git/URL sources; `sync` handles local `node_modules` [src/sync.ts:48-52](). |
| [4.9. experimental_install]() | `install` restores based on a lock file; `sync` populates that lock file from `node_modules` [src/local-lock.ts:142-150](). |
| [4.3. list]() | Displays skills regardless of whether they were added manually or synced [src/sync.ts:183-188](). |

**Sources:** [src/sync.ts:142-188](), [src/cli.ts:90-97]()

---

# Page: Architecture and Implementation

# Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/types.ts](src/types.ts)

</details>





This document provides a comprehensive overview of the skills CLI system architecture and its internal implementation. It explains how the command-line tool orchestrates skill discovery, installation, and management across supported AI agents through a layered architecture with distinct separation of concerns.

For detailed information about specific subsystems, refer to the following pages:
- Type definitions and data structures: [Type System](#5.2)
- Command routing and execution: [CLI Dispatcher](#5.3)
- Agent configuration and detection: [Agent Registry](#5.4)
- Skill file discovery: [Skill Discovery Mechanism](#5.5)
- Input source parsing: [Source Parser](#5.6)
- Skill installation process: [Installation Engine](#5.7)
- Repository cloning: [Git Operations](#5.8)
- Version tracking: [Skill Lock File System](#5.9)
- User interaction: [Interactive Prompts](#5.10)
- Update detection: [Update and Version Tracking](#5.11)
- Security measures: [Security and Path Validation](#5.12)
- Usage tracking: [Telemetry System](#5.13)
- Extensible provider system: [Provider System](#5.14)
- Fast-path installation: [Blob Fast-Path](#5.15)

---

## Architectural Layers

The skills CLI is structured as a five-layer architecture, with each layer handling a specific concern in the skill management lifecycle.

### Layer Architecture Diagram

```mermaid
graph TB
    subgraph Layer1["Layer 1: CLI Interface"]
        cli["cli.ts Entry Point<br/>src/cli.ts:1-171"]
        showBanner["showBanner()<br/>src/cli.ts:64-103"]
        showHelp["showHelp()<br/>src/cli.ts:105-171"]
    end
    
    subgraph Layer2["Layer 2: Command Handlers"]
        runAdd["runAdd()<br/>src/add.ts"]
        removeCommand["removeCommand()<br/>src/remove.ts"]
        runList["runList()<br/>src/list.ts"]
        runFind["runFind()<br/>src/find.ts"]
        runUpdate["runUpdate()<br/>src/update.ts"]
        runInstallFromLock["runInstallFromLock()<br/>src/install.ts"]
        runSync["runSync()<br/>src/sync.ts"]
        runUse["runUse()<br/>src/use.ts"]
    end
    
    subgraph Layer3["Layer 3: Business Logic"]
        parseSource["parseSource()<br/>src/source-parser.ts"]
        discoverSkills["discoverSkills()<br/>src/skills.ts"]
        installSkillForAgent["installSkillForAgent()<br/>src/installer.ts"]
        detectInstalledAgents["detectInstalledAgents()"]
        searchMultiselect["searchMultiselect()<br/>src/prompts/search-multiselect.ts"]
    end
    
    subgraph Layer4["Layer 4: External Integration"]
        cloneRepo["cloneRepo()<br/>src/git.ts"]
        fetchSkillFolderHash["fetchSkillFolderHash()<br/>src/skill-lock.ts"]
        ProviderRegistry["ProviderRegistry<br/>src/providers/registry.ts"]
        track["track()<br/>src/telemetry.ts"]
    end
    
    subgraph Layer5["Layer 5: State & File System"]
        readSkillLock["readSkillLock()<br/>src/skill-lock.ts"]
        writeSkillLock["writeSkillLock()<br/>src/skill-lock.ts"]
        addSkillToLock["addSkillToLock()<br/>src/skill-lock.ts"]
        removeSkillFromLock["removeSkillFromLock()<br/>src/skill-lock.ts"]
    end
    
    cli --> runAdd
    cli --> removeCommand
    cli --> runList
    cli --> runFind
    cli --> runUpdate
    cli --> runInstallFromLock
    cli --> runSync
    cli --> runUse
    
    runAdd --> parseSource
    runAdd --> discoverSkills
    runAdd --> installSkillForAgent
    runAdd --> searchMultiselect
    
    runUpdate --> fetchSkillFolderHash
    
    parseSource --> cloneRepo
    parseSource --> ProviderRegistry
    
    installSkillForAgent --> addSkillToLock
    removeCommand --> removeSkillFromLock
    
    runAdd --> track
    removeCommand --> track
    runUpdate --> track
```

**Sources:** [src/cli.ts:1-171]()

---

## Core Data Flow

The system processes commands through a well-defined pipeline that transforms user input into file system operations tracked in lock files.

### Command Execution Pipeline

```mermaid
flowchart TD
    UserInput["User Input<br/>npx skills add owner/repo"]
    
    parseArgs["parseAddOptions()<br/>src/add.ts"]
    
    parseSourceNode["parseSource()<br/>src/source-parser.ts"]
    
    acquireSource["Source Acquisition<br/>cloneRepo() or Provider fetch"]
    
    discoverNode["discoverSkills()<br/>src/skills.ts"]
    
    promptUser["searchMultiselect()<br/>src/prompts/search-multiselect.ts"]
    
    promptAgents["promptForAgents()<br/>src/add.ts"]
    
    installLoop["installSkillForAgent()<br/>src/installer.ts"]
    
    updateLockFiles["addSkillToLock()<br/>src/skill-lock.ts"]
    
    trackTelemetry["track()<br/>src/telemetry.ts"]
    
    UserInput --> parseArgs
    parseArgs --> parseSourceNode
    parseSourceNode --> acquireSource
    acquireSource --> discoverNode
    discoverNode --> promptUser
    promptUser --> promptAgents
    promptAgents --> installLoop
    installLoop --> updateLockFiles
    updateLockFiles --> trackTelemetry
```

**Sources:** [src/cli.ts:6-15]()

---

## Type System Overview

The system defines core interfaces that model the domain:

| Type | File | Purpose |
|------|------|---------|
| `AgentType` | [src/types.ts:1-80]() | Union type of supported agent identifiers (e.g., `aider-desk`, `claude-code`) plus `universal` |
| `Skill` | [src/types.ts:82-91]() | Metadata extracted from `SKILL.md` files including path and description |
| `AgentConfig` | [src/types.ts:93-106]() | Configuration for each agent including installation paths and detection logic |
| `ParsedSource` | [src/types.ts:108-116]() | Normalized representation of skill sources (GitHub, GitLab, Local, etc.) |
| `RemoteSkill` | [src/types.ts:121-138]() | Skills fetched from host providers via the Provider System |

These types flow through the system as follows:

```mermaid
graph LR
    Input["User Input<br/>String"]
    ParsedSource["ParsedSource<br/>src/types.ts:108-116"]
    Skills["Skill[]<br/>src/types.ts:82-91"]
    AgentConfig["AgentConfig<br/>src/types.ts:93-106"]
    InstallResult["File System<br/>Installed skills"]
    
    Input -->|"parseSource()"| ParsedSource
    ParsedSource -->|"discoverSkills()"| Skills
    Skills -->|"promptForAgents()"| AgentConfig
    AgentConfig -->|"installSkillForAgent()"| InstallResult
```

**Sources:** [src/types.ts:1-138]()

---

## CLI Command Dispatcher

The command routing logic in `cli.ts` acts as the central command dispatcher, routing user input to appropriate handlers through a switch statement.

### Command Routing Table

| Command | Aliases | Handler Function | Description |
|---------|---------|-----------------|-------------|
| `add` | `a`, `install`, `i` | `runAdd()` | Install skills from sources |
| `remove` | `rm`, `r` | `removeCommand()` | Uninstall skills |
| `list` | `ls` | `runList()` | Display installed skills |
| `find` | `search`, `f`, `s` | `runFind()` | Search available skills |
| `update` | `upgrade` | `runUpdate()` | Apply skill updates |
| `use` | - | `runUse()` | Generate prompt for single skill |
| `experimental_install` | - | `runInstallFromLock()` | Restore from lock file |
| `experimental_sync` | - | `runSync()` | Sync from node_modules |
| `init` | - | `runInit()` | Create new skill template |

**Sources:** [src/cli.ts:6-15](), [src/cli.ts:105-171]()

---

## Agent Configuration System

The agent registry defines `AgentConfig` objects, each specifying:

- `name`: Identifier matching `AgentType` [src/types.ts:94]()
- `displayName`: Human-readable name [src/types.ts:95]()
- `skillsDir`: Project-level skills directory path [src/types.ts:96]()
- `globalSkillsDir`: User-level skills directory path [src/types.ts:98]()
- `detectInstalled()`: Async function to verify agent presence [src/types.ts:99]()

### Agent Categories

```mermaid
graph TB
    AllAgents["AgentConfig Registry<br/>src/types.ts:93-106"]
    
    Universal["Universal Agents<br/>showInUniversalList: true"]
    NonUniversal["Non-Universal Agents<br/>showInUniversalList: false"]
    
    UniversalPath["Use canonical path directly<br/>.agents/skills/"]
    NonUniversalPath["Use agent-specific path<br/>e.g., .claude/skills/"]
    
    AllAgents --> Universal
    AllAgents --> NonUniversal
    
    Universal --> UniversalPath
    NonUniversal --> NonUniversalPath
```

**Sources:** [src/types.ts:93-106]()

---

## Directory Structure and File Operations

The system maintains a dual hierarchy for global and project installations, following XDG Base Directory standards where applicable.

### Directory Hierarchy

| Scope | Canonical Directory | Agent-Specific Examples |
|-------|---------------------|------------------------|
| Global | `~/.agents/skills/` | `~/.claude/skills/`, `~/.config/agents/skills/` |
| Project | `./.agents/skills/` | `./.claude/skills/`, `./.vibe/skills/` |

**Sources:** [src/types.ts:96-98]()

---

## Source Resolution and Acquisition

The `parseSource()` function normalizes diverse input formats into `ParsedSource` objects.

### Supported Source Types

| Source Type | Input Pattern | Example |
|-------------|---------------|---------|
| GitHub shorthand | `owner/repo` | `vercel-labs/agent-skills` |
| GitHub URL | `github.com/...` | `https://github.com/vercel-labs/agent-skills` |
| GitLab URL | `gitlab.com/...` | `https://gitlab.com/group/repo` |
| Local path | Relative/absolute | `./my-skills` |
| Well-known | Domain | `example.com` |

**Sources:** [src/types.ts:108-116]()

---

## Skill Discovery Process

The `discoverSkills()` function searches predefined paths for `SKILL.md` files and extracts frontmatter metadata. It also handles plugin manifests and marks skills with their `pluginName` if they are part of a larger collection.

**Sources:** [src/types.ts:82-91]()

---

## Installation Engine

The `installSkillForAgent()` function performs the core installation logic for a single skill-agent pair, handling directory creation and symlinking or copying based on user preference or environment constraints.

**Sources:** [src/types.ts:93-106]()

---

## Lock File System

The system maintains two lock files to track installed state:
- **Global:** Typically `~/.agents/.skill-lock.json`
- **Local:** `./skills-lock.json`

These files track source URLs, `skillFolderHash` (GitHub tree SHA for the skill folder), and installation timestamps to enable reproducible environments and update checks.

**Sources:** [src/cli.ts:90-96]()

---

## Telemetry System

The `track()` function in `src/telemetry.ts` records usage events for product analytics. The system is initialized at CLI startup with the current version using `initTelemetry(VERSION)` [src/cli.ts:30]().

**Sources:** [src/cli.ts:30]()

---

This architecture enables the skills CLI to manage agent capabilities efficiently while maintaining security, supporting diverse skill sources, and providing a smooth user experience. For implementation details of specific components, refer to the linked sub-pages.

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/add.ts](src/add.ts)
- [src/cli.ts](src/cli.ts)

</details>



## Purpose and Scope

This document provides a high-level architecture overview of the skills CLI, illustrating how major components interact to enable the discovery, installation, management, and version tracking of agent skills. It bridges conceptual understanding with concrete code entities to help developers navigate the codebase.

The system is designed as a universal bridge between various skill sources (GitHub, GitLab, local, well-known endpoints, and archives) and a wide array of AI agents (over 70 supported types including `claude-code`, `cursor`, `windsurf`, and `roo`).

**Sources:** [package.json:3-4](), [package.json:34-115](), [README.md:1-7]()

---

## Architectural Layers

The skills CLI follows a layered architecture that separates concerns from user input handling down to low-level file system operations.

### Layer Diagram

```mermaid
graph TB
    subgraph "1. Command Interface Layer"
        CLI["cli.ts<br/>main router"]
    end
    
    subgraph "2. Command Handler Layer"
        ADD["add.ts<br/>runAdd()"]
        REMOVE["remove.ts<br/>removeCommand()"]
        LIST["list.ts<br/>runList()"]
        FIND["find.ts<br/>runFind()"]
        UPDATE["update.ts<br/>runUpdate()"]
        USE["use.ts<br/>runUse()"]
        SYNC["sync.ts<br/>runSync()"]
        INST_LOCK["install.ts<br/>runInstallFromLock()"]
    end
    
    subgraph "3. Business Logic Layer"
        PARSER["source-parser.ts<br/>parseSource()"]
        DISCOVERY["skills.ts<br/>discoverSkills()"]
        INSTALLER["installer.ts<br/>installSkillForAgent()"]
        AGENTS["agents.ts<br/>agents config"]
        GITOPS["git.ts<br/>cloneRepo()"]
        BLOB["blob.ts<br/>tryBlobInstall()"]
        WELL_KNOWN["providers/index.ts<br/>wellKnownProvider"]
        NOTION["notion-test.ts<br/>isNotionSource()"]
    end
    
    subgraph "4. State & Integration Layer"
        LOCK["skill-lock.ts<br/>addSkillToLock()"]
        LOCAL_LOCK["local-lock.ts<br/>addSkillToLocalLock()"]
        TELEMETRY["telemetry.ts<br/>flushTelemetry()"]
        PROMPTS["prompts/search-multiselect.ts<br/>searchMultiselect()"]
    end
    
    subgraph "5. File System Layer"
        FS["Node.js fs module<br/>Symlink/Copy logic"]
    end
    
    CLI --> ADD
    CLI --> REMOVE
    CLI --> LIST
    CLI --> FIND
    CLI --> UPDATE
    CLI --> USE
    CLI --> SYNC
    CLI --> INST_LOCK
    
    ADD --> PARSER
    ADD --> DISCOVERY
    ADD --> INSTALLER
    ADD --> PROMPTS
    ADD --> LOCK
    ADD --> TELEMETRY
    ADD --> BLOB
    ADD --> WELL_KNOWN
    ADD --> NOTION
    
    REMOVE --> LOCK
    REMOVE --> PROMPTS
    
    LIST --> AGENTS
    LIST --> DISCOVERY
    
    UPDATE --> LOCK
    UPDATE --> LOCAL_LOCK
    
    USE --> PARSER
    USE --> DISCOVERY
    
    PARSER --> GITOPS
    INSTALLER --> AGENTS
    INSTALLER --> FS
    
    GITOPS --> FS
    LOCK --> FS
```

**Sources:** [src/cli.ts:6-15](), [src/cli.ts:105-184](), [src/add.ts:6-10](), [src/add.ts:38-41](), [src/add.ts:50-51](), [src/add.ts:53-60](), [src/add.ts:63-67]()

---

## Core Components and Code Entities

This section maps system components to their concrete implementations in code.

### Command Routing

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| **CLI Entry Point** | `src/cli.ts` | Implicit main | Entry point that initializes telemetry and parses arguments [src/cli.ts:1-30]() |
| **Command Dispatcher** | `src/cli.ts` | `switch (command)` | Routes commands like `add`, `list`, `find`, and `update` to their respective handlers [src/cli.ts:186-267]() |
| **Help System** | `src/cli.ts` | `showHelp()`, `showBanner()` | Displays usage information and the ASCII logo [src/cli.ts:64-168]() |

**Sources:** [src/cli.ts:1-267]()

### Source Processing

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| **Source Parser** | `src/source-parser.ts` | `parseSource()` | Normalizes GitHub, GitLab, Git, local, and well-known URLs into a `ParsedSource` object [src/add.ts:6]() |
| **Git Operations** | `src/git.ts` | `cloneRepo()` | Clones remote repositories to temporary directories for skill extraction [src/add.ts:9]() |
| **Blob Fast-Path** | `src/blob.ts` | `tryBlobInstall()` | Fetches skills from trusted GitHub repositories using tarball streams instead of full clones [src/add.ts:54]() |
| **Well-Known Provider** | `src/providers/index.ts` | `wellKnownProvider` | Handles skills from well-known endpoints [src/add.ts:38]() |
| **Notion Source Handler** | `src/notion-test.ts` | `isNotionSource()`, `parseNotionSkillUrl()` | Detects and parses Notion URLs as skill sources [src/add.ts:63-64]() |

**Sources:** [src/add.ts:6](), [src/add.ts:9](), [src/add.ts:38](), [src/add.ts:54](), [src/add.ts:63-64]()

### Skill Discovery and Management

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| **Skill Discovery** | `src/skills.ts` | `discoverSkills()` | Recursively searches for `SKILL.md` files or plugin manifests [src/add.ts:10]() |
| **Agent Detection** | `src/detect-agent.ts`| `isRunningInAgent()` | Detects if the CLI is being executed within an agent's environment [src/cli.ts:13]() |
| **Interactive Prompts**| `src/prompts/search-multiselect.ts` | `searchMultiselect()` | Handles user interaction for selecting agents and skills [src/add.ts:8]() |

**Sources:** [src/add.ts:8](), [src/add.ts:10](), [src/cli.ts:13]()

---

## Type System Overview

The system relies on a central set of TypeScript interfaces to ensure data consistency as skills move from remote sources to local installation.

```mermaid
graph LR
    subgraph "Input Space"
        PS["ParsedSource<br/>(src/types.ts)"]
        REMOTE["RemoteSkill<br/>(src/types.ts)"]
        WELL_KNOWN_SKILL["WellKnownSkill<br/>(src/providers/index.ts)"]
        BLOB_SKILL["BlobSkill<br/>(src/blob.ts)"]
    end
    
    subgraph "Code Entity Space"
        SKILL["Skill Interface<br/>(src/types.ts)"]
        AGENT["AgentConfig<br/>(src/types.ts)"]
        TYPE["AgentType<br/>(src/types.ts)"]
    end
    
    PS --> SKILL
    REMOTE --> SKILL
    WELL_KNOWN_SKILL --> SKILL
    BLOB_SKILL --> SKILL
    TYPE --> AGENT
```

**Sources:** [src/add.ts:52](), [src/add.ts:40](), [src/add.ts:58]()

---

## Skill Installation Data Flow

This diagram illustrates the bridge between Natural Language Space (user commands) and Code Entity Space (internal functions and state).

```mermaid
graph TB
    USER["User Command: npx skills add vercel-labs/agent-skills"]
    
    subgraph "Natural Language Space"
        USER
    end

    subgraph "Code Entity Space"
        PARSE_OPTS["add.ts: parseAddOptions()"]
        RUN_ADD["add.ts: runAdd()"]
        INSTALLER["installer.ts: installSkillForAgent()"]
        LOCK["skill-lock.ts: addSkillToLock()"]
        LOCAL_LOCK["local-lock.ts: addSkillToLocalLock()"]
        BLOB_INSTALLER["blob.ts: tryBlobInstall()"]
        WELL_KNOWN_INSTALLER["installer.ts: installWellKnownSkillForAgent()"]
    end
    
    USER --> PARSE_OPTS
    PARSE_OPTS --> RUN_ADD
    RUN_ADD --> INSTALLER
    RUN_ADD --> LOCK
    RUN_ADD --> LOCAL_LOCK
    RUN_ADD --> BLOB_INSTALLER
    RUN_ADD --> WELL_KNOWN_INSTALLER
```

**Sources:** [src/cli.ts:6](), [src/add.ts:12](), [src/add.ts:16](), [src/add.ts:50](), [src/add.ts:51](), [src/add.ts:54]()

---

## Directory Structure and File Layout

The CLI manages two primary scopes: Global (user-level) and Project (current directory).

### Directory Architecture

```mermaid
graph TB
    subgraph "Global Scope"
        GCAN["~/.agents/skills/<br/>Canonical Store"]
        GLOCK["~/.agents/.skill-lock.json<br/>Global State"]
    end
    
    subgraph "Project Scope"
        PCAN["./.agents/skills/<br/>Canonical Store"]
        PLOCK["./skills-lock.json<br/>Project Lock File"]
    end
```

**Key Logic:**
- **Version Tracking**: The CLI retrieves its own version from `package.json` to initialize telemetry [src/cli.ts:19-30]().
- **Lock Files**: `skills-lock.json` is used for project-level tracking and restoration via `experimental_install` [src/cli.ts:90-91]().
- **Installation Methods**: Supports both `Symlink` (recommended for single source of truth) and `Copy` (for environments without symlink support) [src/add.ts:17]().

**Sources:** [src/cli.ts:19-30](), [src/cli.ts:90-91](), [src/add.ts:17]()

---

## Update and Version Tracking

Update detection relies on comparing local state against remote sources.

| Command | File | Logic |
|----------|------|-------|
| `skills update` | `src/update.ts` | Routes to `runUpdate` to check for newer versions of installed skills [src/cli.ts:14]() |
| `skills experimental_install` | `src/install.ts` | Restores the exact skill versions defined in `skills-lock.json` [src/cli.ts:8]() |
| `skills experimental_sync` | `src/sync.ts` | Synchronizes skills found in `node_modules` into agent-specific directories [src/cli.ts:11]() |

**Sources:** [src/cli.ts:8](), [src/cli.ts:11](), [src/cli.ts:14]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.ts](src/constants.ts)
- [src/types.ts](src/types.ts)
- [tests/nested-container-discovery.test.ts](tests/nested-container-discovery.test.ts)

</details>



## Purpose and Scope

This document describes the core TypeScript interfaces and type definitions that form the foundation of the `skills` CLI. These types define the data structures used throughout the system for representing skills, agents, sources, and persistent state.

The type system facilitates the flow of skill data from various sources (GitHub, GitLab, local files, or remote providers) into a standardized format that can be installed into specific AI coding agents.

---

## Core Type Hierarchy

The type system organizes around five primary categories: skill representations, agent configurations, source specifications, lock file entries, and utility types.

### Type Category Overview

```mermaid
graph TB
    subgraph "Skill_Representations"
        [Skill]
        [RemoteSkill]
    end
    
    subgraph "Agent_System"
        [AgentType]
        [AgentConfig]
    end
    
    subgraph "Source_Parsing"
        [ParsedSource]
    end
    
    subgraph "Persistence_Layer"
        [SkillLockEntry]
        [SkillLockFile]
    end
    
    [Skill] --> [Installation_Engine]
    [RemoteSkill] --> [Installation_Engine]
    
    [AgentType] --> [AgentConfig]
    [AgentConfig] --> [Installation_Engine]
    
    [ParsedSource] --> [Acquisition_Strategy]
    [Acquisition_Strategy] --> [Skill]
    [Acquisition_Strategy] --> [RemoteSkill]
    
    [Installation_Engine] --> [SkillLockEntry]
    [SkillLockEntry] --> [SkillLockFile]
```

**Sources:** [src/types.ts:1-138]()

---

## Skill Type

The `Skill` interface represents a skill discovered from a local filesystem or cloned repository. It contains the essential metadata parsed from a `SKILL.md` file.

### Skill Interface Structure

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | `string` | Yes | Display name extracted from YAML frontmatter [src/types.ts:83]() |
| `description` | `string` | Yes | Skill description from frontmatter [src/types.ts:84]() |
| `path` | `string` | Yes | Absolute filesystem path to the skill directory [src/types.ts:85]() |
| `rawContent` | `string` | No | Complete SKILL.md content for hashing [src/types.ts:87]() |
| `pluginName` | `string` | No | Name of the plugin this skill belongs to [src/types.ts:89]() |
| `metadata` | `Record<string, unknown>` | No | Additional frontmatter fields [src/types.ts:90]() |

**Usage Context:** The `Skill` type is returned by `discoverSkills()` [tests/nested-container-discovery.test.ts:54]() and represents skills available for installation. The `path` field is used by the installation engine to copy or symlink files to agent-specific directories.

```mermaid
graph LR
    ["SKILL.md_file"] --> ["YAML_Parser"]
    ["YAML_Parser"] --> ["Skill_object"]
    
    ["Skill_object"] --> ["name:_string"]
    ["Skill_object"] --> ["description:_string"]
    ["Skill_object"] --> ["path:_string"]
    ["Skill_object"] --> ["rawContent?:_string"]
    ["Skill_object"] --> ["pluginName?:_string"]
    ["Skill_object"] --> ["metadata?:_Record"]
```

**Sources:** [src/types.ts:82-91]()

---

## RemoteSkill Type

The `RemoteSkill` interface represents a skill fetched from a remote host provider (e.g., via RFC 8615 well-known endpoints) rather than discovered via filesystem traversal.

### RemoteSkill Interface Structure

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | `string` | Yes | Display name from frontmatter [src/types.ts:121]() |
| `description` | `string` | Yes | Skill description from frontmatter [src/types.ts:123]() |
| `content` | `string` | Yes | Full markdown content including frontmatter [src/types.ts:125]() |
| `installName` | `string` | Yes | Identifier used for installation directory name [src/types.ts:127]() |
| `sourceUrl` | `string` | Yes | Original source URL [src/types.ts:129]() |
| `providerId` | `string` | Yes | Provider that fetched this skill [src/types.ts:131]() |
| `sourceIdentifier` | `string` | Yes | Identifier for telemetry (e.g., "mintlify.com") [src/types.ts:133]() |
| `metadata` | `Record<string, unknown>` | No | Additional frontmatter fields [src/types.ts:136]() |

**Key Differences from Skill:**
- Contains `content` instead of `path` (no local filesystem reference yet) [src/types.ts:125]()
- Includes `installName` for directory creation [src/types.ts:127]()
- Tracks `providerId` and `sourceIdentifier` for telemetry [src/types.ts:131-133]()

**Sources:** [src/types.ts:119-138]()

---

## Agent Types

The agent system uses two primary types: `AgentType` (a discriminated union of all supported agents) and `AgentConfig` (configuration for each agent).

### AgentType Union

`AgentType` is a union of string literals representing all supported AI coding agents. The list includes over 70 specific agents.

```typescript
export type AgentType =
  | 'aider-desk'
  | 'amp'
  | 'antigravity'
  // ... (many more)
  | 'universal';
```

The complete list includes: `aider-desk`, `amp`, `antigravity`, `antigravity-cli`, `astrbot`, `autohand-code`, `augment`, `bob`, `claude-code`, `openclaw`, `cline`, `codearts-agent`, `codebuddy`, `codemaker`, `codestudio`, `codex`, `command-code`, `continue`, `cortex`, `crush`, `cursor`, `deepagents`, `devin`, `dexto`, `droid`, `eve`, `firebender`, `forgecode`, `fx`, `gemini-cli`, `github-copilot`, `goose`, `grok`, `hermes-agent`, `inference-sh`, `iflow-cli`, `jazz`, `junie`, `kilo`, `kimchi`, `kimi-code-cli`, `kiro-cli`, `kode`, `lingma`, `loaf`, `mcpjam`, `minimax-code`, `mistral-vibe`, `moxby`, `mux`, `neovate`, `opencode`, `openhands`, `ona`, `pi`, `posit-assistant`, `qoder`, `qoder-cn`, `qwen-code`, `replit`, `reasonix`, `roo`, `rovodev`, `sarvam-code`, `tabnine-cli`, `terramind`, `tinycloud`, `trae`, `trae-cn`, `warp`, `windsurf`, `zed`, `zcode`, `zencoder`, `zenflow`, `pochi`, `promptscript`, `adal`, and `universal`.

**Sources:** [src/types.ts:1-80]()

### AgentConfig Interface

The `AgentConfig` interface defines the configuration for each agent, including installation paths and detection logic.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | `string` | Yes | Agent identifier matching `AgentType` [src/types.ts:94]() |
| `displayName` | `string` | Yes | Human-readable agent name [src/types.ts:95]() |
| `skillsDir` | `string` | Yes | Project-scope skills directory path [src/types.ts:96]() |
| `globalSkillsDir` | `string \| undefined` | Yes | Global skills directory, or undefined if not supported [src/types.ts:98]() |
| `detectInstalled` | `() => Promise<boolean>` | Yes | Async function to detect if agent is installed [src/types.ts:99]() |
| `showInUniversalList` | `boolean` | No | Whether to show this agent in the universal agents list. Defaults to true. [src/types.ts:101]() |
| `showInUniversalPrompt` | `boolean` | No | Whether to display this universal agent in the interactive locked section. Defaults to true. [src/types.ts:103]() |
| `createProjectSkillsDirByDefault` | `boolean` | No | Whether automatic project installs may create this agent's missing skills root. [src/types.ts:105]()

### Agent Configuration Pattern

```mermaid
graph TB
    [AgentType_literal] --> ["Lookup:_agents[type]"]
    ["Lookup:_agents[type]"] --> [AgentConfig_object]
    
    [AgentConfig_object] --> ["name:_string"]
    [AgentConfig_object] --> ["displayName:_string"]
    [AgentConfig_object] --> ["skillsDir:_string"]
    [AgentConfig_object] --> ["globalSkillsDir:_string?"]
    [AgentConfig_object] --> ["detectInstalled:_async_fn"]
    [AgentConfig_object] --> ["showInUniversalList?:_boolean"]
    [AgentConfig_object] --> ["showInUniversalPrompt?:_boolean"]
    [AgentConfig_object] --> ["createProjectSkillsDirByDefault?:_boolean"]
    
    ["detectInstalled:_async_fn"] --> ["CheckFS:_filesystem_checks"]
    ["CheckFS:_filesystem_checks"] --> ["Result:_Promise<boolean>"]
```

**Sources:** [src/types.ts:93-106]()

---

## ParsedSource Type

The `ParsedSource` interface represents a normalized source specification after parsing by the source parser. It abstracts over various input formats like GitHub URLs or local paths.

### ParsedSource Interface Structure

| Property | Type | Values | Description |
|----------|------|--------|-------------|
| `type` | `string` | `'github' \| 'gitlab' \| 'git' \| 'local' \| 'well-known' \| 'download'` | Discriminator for source type [src/types.ts:109]() |
| `url` | `string` | - | Normalized URL for remote sources [src/types.ts:110]() |
| `subpath` | `string` | - | Path within repository (optional) [src/types.ts:111]() |
| `localPath` | `string` | - | Absolute path for local sources (optional) [src/types.ts:112]() |
| `ref` | `string` | - | Git reference (branch/tag/commit) (optional) [src/types.ts:113]() |
| `skillFilter` | `string` | - | Skill name from `@skill` syntax (optional) [src/types.ts:115]()

### ParsedSource Type Discrimination

```mermaid
graph TB
    ["User_Input"] --> ["parseSource_function"]
    
    ["parseSource_function"] --> ["type:_'github'"]
    ["parseSource_function"] --> ["type:_'gitlab'"]
    ["parseSource_function"] --> ["type:_'git'"]
    ["parseSource_function"] --> ["type:_'local'"]
    ["parseSource_function"] --> ["type:_'well-known'"]
    ["parseSource_function"] --> ["type:_'download'"]
    
    ["type:_'github'"] --> ["Strategy:_Clone_repo_or_Blob"]
    ["type:_'gitlab'"] --> ["Strategy:_Clone_repo"]
    ["type:_'git'"] --> ["Strategy:_Clone_repo"]
    ["type:_'local'"] --> ["Strategy:_Local_FS_read"]
    ["type:_'well-known'"] --> ["Strategy:_Provider_fetch"]
```

**Sources:** [src/types.ts:108-116]()

---

# Page: CLI Dispatcher

# CLI Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)

</details>



The CLI Dispatcher is the main entry point and command routing system for the skills CLI. It parses command-line arguments, displays the banner and help text, routes commands to their respective handlers, and implements several commands directly (such as `init` and `check`).

## Entry Point and Initialization

The CLI dispatcher is implemented in [src/cli.ts:1-419](). The file begins with a shebang directive `#!/usr/bin/env node` [src/cli.ts:1](), making it executable. When distributed, the entry point is wrapped by `bin/cli.mjs`, which enables the Node.js compile cache for improved performance [bin/cli.mjs:6-12]().

The initialization sequence performs these operations:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `getVersion()` | Reads version from `package.json` [src/cli.ts:19-27]() |
| 2 | `initTelemetry(VERSION)` | Initializes telemetry tracking with version [src/cli.ts:30]() |
| 3 | `main()` | Begins command parsing and routing [src/cli.ts:412]() |

The `main()` function [src/cli.ts:412]() serves as the asynchronous entry point, parsing `process.argv.slice(2)` to extract the command and its arguments [src/cli.ts:412]().

Title: CLI Entry Logic
```mermaid
graph TD
    subgraph "CLI Entry Logic (src/cli.ts)"
        Entry["#!/usr/bin/env node"] --> GetVer["getVersion()"]
        GetVer --> InitTelem["initTelemetry(VERSION)"]
        InitTelem --> Main["main()"]
        Main --> ParseArgs["args = process.argv.slice(2)"]
        ParseArgs --> CheckEmpty{"args.length === 0?"}
        CheckEmpty -- "Yes" --> ShowBanner["showBanner()"]
        CheckEmpty -- "No" --> Route["switch(command)"]
    end
```

**Sources:** [src/cli.ts:1-30](), [src/cli.ts:412](), [bin/cli.mjs:1-14]()

## Command Routing Architecture

The command routing system uses a `switch` statement [src/cli.ts:412]() to dispatch commands. The dispatcher recognizes command aliases and routes them to the same handler.

### Command Routing Table

| Command(s) | Handler | Implementation Location | Direct/Delegated |
|-----------|---------|------------------------|------------------|
| `add`, `a`, `install`, `i` | `runAdd()` | [src/add.ts]() | Delegated |
| `use` | `runUse()` | [src/use.ts]() | Delegated |
| `remove`, `rm`, `r` | `removeCommand()` | [src/remove.ts]() | Delegated |
| `list`, `ls` | `runList()` | [src/list.ts]() | Delegated |
| `find`, `search`, `f`, `s` | `runFind()` | [src/find.ts]() | Delegated |
| `check` | `runCheck()` | [src/cli.ts:412]() | Direct |
| `update`, `upgrade` | `runUpdate()` | [src/update.ts]() | Delegated |
| `init` | `runInit()` | [src/cli.ts:361-412]() | Direct |
| `experimental_install` | `runInstallFromLock()` | [src/install.ts]() | Delegated |
| `experimental_sync` | `runSync()` | [src/sync.ts]() | Delegated |
| `--help`, `-h` | `showHelp()` | [src/cli.ts:105-192]() | Direct |
| `--version`, `-v` | Version display | [src/cli.ts:412]() | Direct |

Title: CLI Command Dispatching
```mermaid
flowchart LR
    subgraph "CLI Dispatcher (src/cli.ts)"
        Switch["switch(command)"]
    end
    
    subgraph "External Handlers"
        Add["runAdd()<br/>src/add.ts"]
        Use["runUse()<br/>src/use.ts"]
        Remove["removeCommand()<br/>src/remove.ts"]
        List["runList()<br/>src/list.ts"]
        Find["runFind()<br/>src/find.ts"]
        Update["runUpdate()<br/>src/update.ts"]
        InstallLock["runInstallFromLock()<br/>src/install.ts"]
        Sync["runSync()<br/>src/sync.ts"]
    end
    
    subgraph "Internal Handlers"
        Check["runCheck()"]
        Init["runInit()"]
        Help["showHelp()"]
    end
    
    Switch -->|"add/install"| Add
    Switch -->|"use"| Use
    Switch -->|"remove/rm"| Remove
    Switch -->|"list/ls"| List
    Switch -->|"find/search"| Find
    Switch -->|"check"| Check
    Switch -->|"update"| Update
    Switch -->|"init"| Init
    Switch -->|"experimental_install"| InstallLock
    Switch -->|"experimental_sync"| Sync
    Switch -->|"--help"| Help
```

**Sources:** [src/cli.ts:412]()

### Command Parsing Patterns

Commands follow two parsing patterns based on implementation location:

**Delegated Commands** use dedicated parser functions to extract options before calling the runner:
- `parseAddOptions(restArgs)` → `{ source, options }` [src/cli.ts:412]()
- `parseUseOptions(restArgs)` → `{ source, options }` [src/cli.ts:412]()
- `parseRemoveOptions(restArgs)` → `{ skills, options }` [src/cli.ts:412]()
- `parseSyncOptions(restArgs)` → `{ options }` [src/cli.ts:412]()

**Direct Commands** consume `restArgs` (the remainder of `process.argv`) directly within their implementation in `cli.ts`.

**Sources:** [src/cli.ts:412]()

## Banner and Help System

The CLI implements a branded visual interface with ASCII art and styled help text.

### Visual Components

The banner system uses three display functions:

| Function | Lines | Purpose |
|----------|-------|---------|
| `showLogo()` | 57-62 | Displays ASCII art logo with gradient colors |
| `showBanner()` | 64-103 | Shows logo + tagline + command summary |
| `showHelp()` | 105-192 | Detailed command documentation |
| `showRemoveHelp()` | 194-223 | Specialized help for remove command |

**Color Scheme:**
- Uses 256-color ANSI codes for terminal compatibility [src/cli.ts:32-55]()
- `DIM` (`\x1b[38;5;102m`): Secondary text [src/cli.ts:35]()
- `TEXT` (`\x1b[38;5;145m`): Primary text [src/cli.ts:36]()
- `BOLD` (`\x1b[1m`): Emphasis [src/cli.ts:33]()
- `GRAYS[]`: Six-step gradient for logo [src/cli.ts:48-55]()

**Logo Storage:**
The ASCII logo is stored as a constant array `LOGO_LINES` [src/cli.ts:38-45]() containing six pre-formatted strings.

Title: Visual Interface Flow
```mermaid
flowchart TD
    Main["main()"] --> CheckEmpty{"args.length === 0"}
    CheckEmpty -- "Yes" --> ShowBanner
    
    ShowBanner["showBanner()"] --> ShowLogo["showLogo()"]
    ShowLogo --> RenderLogo["LOGO_LINES.forEach()<br/>Apply GRAYS gradient"]
    RenderLogo --> Tagline["Print tagline"]
    Tagline --> QuickCmds["Print command summary"]
    
    CheckEmpty -- "Command: --help" --> ShowHelp["showHelp()"]
    ShowHelp --> DetailedHelp["Print Usage, Options, Examples"]
```

**Sources:** [src/cli.ts:32-62](), [src/cli.ts:64-103](), [src/cli.ts:105-192](), [src/cli.ts:194-223]()

## Directly Implemented Commands

The `init` and `check` commands are implemented directly in `cli.ts`.

### Init Command

The `runInit()` function [src/cli.ts:361-412]() creates a new skill template.

**Behavior:**
1. Extracts skill name from `args[0]` or defaults to `basename(cwd)` [src/cli.ts:363]()
2. Determines target directory: `<cwd>/<name>` or `<cwd>` [src/cli.ts:366]()
3. Checks for existing `SKILL.md` [src/cli.ts:370]()
4. Creates directory if name provided [src/cli.ts:375-377]()
5. Writes template with frontmatter and boilerplate instructions [src/cli.ts:379-397]()

**Sources:** [src/cli.ts:361-412]()

### Check Command

The `runCheck()` function [src/cli.ts:412]() identifies skills with available updates by comparing local GitHub tree SHAs against the remote.

**Algorithm:**
1. Reads the global lock file via `readSkillLock()` [src/cli.ts:412]().
2. Groups skills by source to optimize API calls [src/cli.ts:412]().
3. For GitHub sources, fetches the latest tree SHA using `fetchSkillFolderHash()` [src/cli.ts:412]().
4. Compares `latestHash` with the recorded `skillFolderHash` [src/cli.ts:412]().
5. Displays a table of updates or a "up to date" message [src/cli.ts:412]().

**Sources:** [src/cli.ts:412](), [src/cli.ts:412]()

## Lock File Integration

The CLI dispatcher includes lock file utilities used by `runCheck`.

### Lock File Constants

```typescript
const AGENTS_DIR = '.agents';           // [src/cli.ts:428]
const LOCK_FILE = '.skill-lock.json';   // [src/cli.ts:429]
const CURRENT_LOCK_VERSION = 3;         // [src/cli.ts:431]
```

### Lock File Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `getSkillLockPath()` | 472-474 | Returns `~/.agents/.skill-lock.json` |
| `readSkillLock()` | 476-493 | Reads and validates lock file, handles version migration |
| `writeSkillLock()` | 495-502 | Writes lock file with directory creation |

**Version Migration:**
The lock file system uses versioned schemas. If `readSkillLock()` encounters a version older than `CURRENT_LOCK_VERSION` (version 3), it returns an empty lock to force fresh state tracking [src/cli.ts:412]().

**Sources:** [src/cli.ts:412]()

## Command Execution Flow

The complete execution flow from shell invocation to handler execution:

Title: System Dispatch Flow
```mermaid
flowchart TD
    Shell["$ npx skills add ..."] --> Node["Node.js"]
    Node --> Main["main() in src/cli.ts"]
    Main --> Parse["Parse command & args"]
    Parse --> Dispatch{"Switch Command"}
    
    Dispatch -- "add" --> AddHandler["runAdd() in src/add.ts"]
    Dispatch -- "check" --> CheckHandler["runCheck() in src/cli.ts"]
    Dispatch -- "list" --> ListHandler["runList() in src/list.ts"]
    Dispatch -- "unknown" --> Error["Print 'Unknown command'"]
```

**Sources:** [src/cli.ts:412]()

## Error Handling and Edge Cases

The dispatcher implements basic error handling for the routing layer:

1. **Unknown Command:** Prints "Unknown command: <cmd>" and suggests running `--help` [src/cli.ts:412]().
2. **Empty Arguments:** Displays the high-level banner and quick-start examples [src/cli.ts:412]().
3. **Version Parsing Failure:** If `package.json` cannot be read, `getVersion()` returns `'0.0.0'` to prevent crashes [src/cli.ts:19-27]().
4. **Missing Lock File:** `readSkillLock()` returns a default empty lock structure if the file doesn't exist [src/cli.ts:412]().

**Sources:** [src/cli.ts:412](), [src/cli.ts:412](), [src/cli.ts:19-27](), [src/cli.ts:412]()

---

# Page: Agent Registry

# Agent Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents.ts](src/agents.ts)
- [src/detect-agent.test.ts](src/detect-agent.test.ts)
- [src/detect-agent.ts](src/detect-agent.ts)
- [tests/openclaw-paths.test.ts](tests/openclaw-paths.test.ts)
- [tests/sarvam-code-agent.test.ts](tests/sarvam-code-agent.test.ts)

</details>



The Agent Registry is a centralized configuration system that defines installation paths, detection logic, and metadata for 70+ supported AI coding agents. It provides a single source of truth for how skills should be installed to each agent's expected directory structure, whether agents follow XDG Base Directory specification, and which agents are classified as "universal" (sharing a common `.agents/skills` directory).

For information about how skills are actually installed using this registry, see [5.7 Installation Engine](). For details on agent detection during the add command workflow, see [4.1 add / install]().

---

## Core Data Structure

The registry is defined as a typed Record object that maps agent type strings to `AgentConfig` objects. Each configuration specifies installation directories, display names, detection logic, and optional visibility flags.

**Agent Configuration Properties**

```mermaid
graph LR
    AgentConfig["AgentConfig Interface"]
    AgentConfig --> name["name: string<br/>Internal identifier"]
    AgentConfig --> displayName["displayName: string<br/>User-facing name"]
    AgentConfig --> skillsDir["skillsDir: string<br/>Project-level path"]
    AgentConfig --> globalSkillsDir["globalSkillsDir: string<br/>User-level path"]
    AgentConfig --> detectInstalled["detectInstalled(): Promise&lt;boolean&gt;<br/>Detection function"]
    AgentConfig --> showInUniversalList["showInUniversalList?: boolean<br/>Visibility flag"]
    AgentConfig --> showInUniversalPrompt["showInUniversalPrompt?: boolean<br/>Interactive visibility"]
```

**Registry Structure**

The `agents` object in [src/agents.ts:80-202]() is a Record where keys are `AgentType` (defined in [src/types.ts:5-5]()) and values are `AgentConfig` objects [src/types.ts:85-96]().

```mermaid
graph TB
    Registry["agents: Record&lt;AgentType, AgentConfig&gt;"]
    Registry --> amp["amp"]
    Registry --> claude["claude-code"]
    Registry --> autohand["autohand-code"]
    Registry --> openclaw["openclaw"]
    Registry --> grok["grok"]
    Registry --> sarvam["sarvam-code"]
    Registry --> more["... 65+ more agents"]
    
    amp --> ampConfig["name: 'amp'<br/>displayName: 'Amp'<br/>skillsDir: '.agents/skills'<br/>globalSkillsDir: 'configHome/agents/skills'"]
    claude --> claudeConfig["name: 'claude-code'<br/>displayName: 'Claude Code'<br/>skillsDir: '.claude/skills'<br/>globalSkillsDir: 'claudeHome/skills'"]
    autohand --> autohandConfig["name: 'autohand-code'<br/>displayName: 'Autohand Code CLI'<br/>skillsDir: '.autohand/skills'<br/>globalSkillsDir: 'autohandHome/skills'"]
    grok --> grokConfig["name: 'grok'<br/>displayName: 'Grok Build'<br/>skillsDir: '.grok/skills'<br/>globalSkillsDir: 'grokHome/skills'"]
    sarvam --> sarvamConfig["name: 'sarvam-code'<br/>displayName: 'Sarvam Code'<br/>skillsDir: '.agents/skills'<br/>globalSkillsDir: 'home/.agents/skills'"]
```

Sources: [src/agents.ts:80-202](), [src/types.ts:5-5](), [src/types.ts:85-96]()

---

## Installation Directories

Each agent configuration defines two directory paths:

| Property | Description | Example |
|----------|-------------|---------|
| `skillsDir` | Project-scoped directory (relative to project root) | `.claude/skills`, `.agents/skills` |
| `globalSkillsDir` | User-scoped directory (absolute path) | `~/.claude/skills`, `~/.config/agents/skills` |

The `skillsDir` is used when installing with project scope, while `globalSkillsDir` is used for global installations.

**Directory Resolution Logic**

```mermaid
graph TB
    InstallRequest["Skill Installation Request"]
    InstallRequest --> ScopeCheck{"Installation<br/>Scope?"}
    
    ScopeCheck -->|"global (-g)"| GlobalDir["Use agent.globalSkillsDir"]
    ScopeCheck -->|project| ProjectDir["Use agent.skillsDir"]
    
    GlobalDir --> GlobalPath["Absolute path:<br/>~/.claude/skills or<br/>~/.config/agents/skills"]
    ProjectDir --> ProjectPath["Relative path:<br/>.claude/skills or<br/>.agents/skills"]
    
    GlobalPath --> Install["Installation Engine"]
    ProjectPath --> Install
```

Sources: [src/agents.ts:83-84](), [src/agents.ts:146-147](), [src/agents.ts:159-160]()

---

## Agent Detection Logic

Each agent configuration includes a `detectInstalled` async function that determines whether the agent is installed on the system. Detection typically checks for the existence of specific directories or environment-defined paths.

**Detection Patterns**

```mermaid
graph TB
    Detection["detectInstalled() Function"]
    Detection --> CheckConfig["Check config directory"]
    Detection --> CheckProject["Check project directory"]
    Detection --> CheckEnv["Check environment-specific paths"]
    Detection --> CheckHelper["Check specialized helpers"]
    
    CheckConfig --> Example1["existsSync(claudeHome)<br/>for claude-code"]
    CheckProject --> Example2["existsSync(join(process.cwd(), 'data/skills'))<br/>for astrbot"]
    CheckEnv --> Example3["existsSync(autohandHome)<br/>for autohand-code"]
    CheckHelper --> Example4["isZCodeInstalled()<br/>checks /Applications or ~/.zcode"]
    
    Example1 --> Result["Return boolean"]
    Example2 --> Result
    Example3 --> Result
    Example4 --> Result
```

**Common Detection Patterns**

| Pattern | Example | Agents Using This Pattern |
|---------|---------|---------------------------|
| Home directory check | `existsSync(join(home, '.aider-desk'))` | `aider-desk`, `augment`, `bob` |
| Config directory check | `existsSync(join(configHome, 'amp'))` | `amp` |
| Multiple fallback checks | `existsSync(join(home, '.openclaw')) || existsSync(join(home, '.clawdbot'))` | `openclaw` |
| Project or home check | `existsSync(join(process.cwd(), 'data/skills')) || existsSync(join(home, '.astrbot'))` | `astrbot` |
| Environment variable + fallback | `existsSync(autohandHome)` | `autohand-code` |
| Package.json dependency | `packageJsonHasDependency(..., 'eve')` | `eve` |

**Runtime Environment Detection**

The system also provides `detectAgent()` in [src/detect-agent.ts:60-67]() to identify if the CLI is currently being executed *by* an agent. This uses `@vercel/detect-agent` and maps names to internal types via `agentNameToType` [src/detect-agent.ts:41-54](). A refinement step `refineAgentResult` [src/detect-agent.ts:19-35]() is applied to ensure stronger signals for agents like Cursor, preventing false positives from integrated terminals [src/detect-agent.ts:11-16]().

Sources: [src/agents.ts:19-31](), [src/agents.ts:85-87](), [src/agents.ts:95-97](), [src/agents.ts:124-126](), [src/agents.ts:133-135](), [src/agents.ts:142-144](), [src/agents.ts:150-152](), [src/agents.ts:161-163](), [src/agents.ts:172-174](), [src/agents.ts:184-186](), [src/agents.ts:193-195](), [src/agents.ts:200-202](), [src/detect-agent.ts:11-16](), [src/detect-agent.ts:19-35](), [src/detect-agent.ts:41-67]()

---

## Universal vs Non-Universal Agents

The registry classifies agents into two architectural categories based on their `skillsDir` value. This distinction is fundamental to the installation strategy.

**Universal Agents**

Universal agents use the standardized `.agents/skills` directory for project-level skills. These agents can share a common skill location, eliminating the need for redundant copies between agent-specific directories.

```mermaid
graph LR
    UniversalAgents["Universal Agents<br/>(skillsDir === '.agents/skills')"]
    UniversalAgents --> amp["amp"]
    UniversalAgents --> antigravity["antigravity"]
    UniversalAgents --> antigravitycli["antigravity-cli"]
    UniversalAgents --> autohandcode["autohand-code"]
    UniversalAgents --> cline["cline"]
    UniversalAgents --> sarvamcode["sarvam-code"]
    
    SharedDir[".agents/skills/<br/>Shared canonical location"]
    amp --> SharedDir
    antigravity --> SharedDir
    antigravitycli --> SharedDir
    autohandcode --> SharedDir
    cline --> SharedDir
    sarvamcode --> SharedDir
```

**Non-Universal Agents**

Non-universal agents use agent-specific directories. Skills installed for these agents require either symlinks from the canonical `.agents/skills` location or independent copies.

```mermaid
graph TB
    NonUniversal["Non-Universal Agents<br/>(skillsDir !== '.agents/skills')"]
    NonUniversal --> aiderdesk["aider-desk<br/>.aider-desk/skills"]
    NonUniversal --> astrbot["astrbot<br/>data/skills"]
    NonUniversal --> augment["augment<br/>.augment/skills"]
    NonUniversal --> bob["bob<br/>.bob/skills"]
    NonUniversal --> claudecode["claude-code<br/>.claude/skills"]
    NonUniversal --> codeartsagent["codearts-agent<br/>.codeartsdoer/skills"]
    NonUniversal --> codebuddy["codebuddy<br/>.codebuddy/skills"]
    NonUniversal --> openclaw["openclaw<br/>skills"]
    
    Canonical[".agents/skills/<br/>Canonical storage"]
    
    aiderdesk -.symlink or copy.-> Canonical
    astrbot -.symlink or copy.-> Canonical
    augment -.symlink or copy.-> Canonical
    bob -.symlink or copy.-> Canonical
    claudecode -.symlink or copy.-> Canonical
    codeartsagent -.symlink or copy.-> Canonical
    codebuddy -.symlink or copy.-> Canonical
    openclaw -.symlink or copy.-> Canonical
```

Sources: [src/agents.ts:80-202](), [tests/sarvam-code-agent.test.ts:18-19]()

---

## XDG Base Directory Compliance

Several agents follow the XDG Base Directory specification (XDG BDS). The registry uses the `xdg-basedir` package to compute XDG-compliant paths, ensuring consistency with agents like Amp.

**XDG Configuration Resolution**

```mermaid
graph TB
    XDG["XDG Base Directory Resolution"]
    XDG --> EnvCheck{"XDG_CONFIG_HOME<br/>set?"}
    
    EnvCheck -->|Yes| EnvValue["Use $XDG_CONFIG_HOME"]
    EnvCheck -->|No| DefaultValue["Use ~/.config"]
    
    EnvValue --> ConfigHome["configHome variable"]
    DefaultValue --> ConfigHome
    
    ConfigHome --> AmpPath["amp: configHome/agents/skills"]
```

**Critical Implementation Detail**

The registry imports `xdgConfig` from `xdg-basedir` at [src/agents.ts:4]() and computes `configHome` at [src/agents.ts:9](). This ensures XDG compliance matches the behavior of agents that also use `xdg-basedir`. The paths resolve to `~/.config` (or the environment override) consistently across platforms, avoiding platform-specific variations like `~/Library/Preferences` on macOS.

Sources: [src/agents.ts:4-9](), [src/agents.ts:94]()

---

## Environment Variable Support

The registry supports environment variables that allow users to customize installation locations for specific agents.

**Supported Environment Variables**

| Variable | Agent | Default Value | Example |
|----------|-------|---------------|---------|
| `CODEX_HOME` | `codex` | `~/.codex` | `/custom/codex/path` |
| `CLAUDE_CONFIG_DIR` | `claude-code` | `~/.claude` | `/opt/claude` |
| `VIBE_HOME` | `mistral-vibe` | `~/.vibe` | `/custom/vibe` |
| `HERMES_HOME` | `hermes-agent` | `~/.hermes` | `/custom/hermes` |
| `AUTOHAND_HOME` | `autohand-code` | `~/.autohand` | `/custom/autohand` |
| `GROK_HOME` | `grok` | `~/.grok` | `/custom/grok` |
| `SARVAM_HOME` | `sarvam-code` | `~/.sarvam` | `/custom/sarvam` |

**Environment Variable Resolution**

```mermaid
graph LR
    AutohandConfig["autohand-code agent config"]
    ClaudeConfig["claude-code agent config"]
    SarvamConfig["sarvam-code agent config"]
    
    AutohandConfig --> AutohandEnv{"process.env.AUTOHAND_HOME?"}
    AutohandEnv -->|Set| AutohandCustom["Use AUTOHAND_HOME value"]
    AutohandEnv -->|Not Set| AutohandDefault["Use ~/.autohand"]
    
    ClaudeConfig --> ClaudeEnv{"process.env.CLAUDE_CONFIG_DIR?"}
    ClaudeEnv -->|Set| ClaudeCustom["Use CLAUDE_CONFIG_DIR value"]
    ClaudeEnv -->|Not Set| ClaudeDefault["Use ~/.claude"]

    SarvamConfig --> SarvamEnv{"process.env.SARVAM_HOME?"}
    SarvamEnv -->|Set| SarvamCustom["Use SARVAM_HOME value"]
    SarvamEnv -->|Not Set| SarvamDefault["Use ~/.sarvam"]
```

The environment variables are read and trimmed at [src/agents.ts:10-16]() using `process.env.CODEX_HOME?.trim()`, `process.env.CLAUDE_CONFIG_DIR?.trim()`, `process.env.VIBE_HOME?.trim()`, `process.env.HERMES_HOME?.trim()`, `process.env.AUTOHAND_HOME?.trim()`, `process.env.GROK_HOME?.trim()`, and `process.env.SARVAM_HOME?.trim()`.

Sources: [src/agents.ts:10-16](), [src/agents.ts:132](), [src/agents.ts:159](), [tests/sarvam-code-agent.test.ts:23-25]()

---

## Registry Access Functions

The registry exports several functions for querying agent configurations and detecting installed agents.

**Function Reference**

| Function | Implementation Details |
|----------|------------------------|
| `detectInstalledAgents()` | Maps over all entries in the `agents` object, calls each agent's `detectInstalled()` function via `Promise.all()`, and filters results to return only agent types where `installed === true`. |
| `getOpenClawGlobalSkillsDir()` | Handles fallback logic for OpenClaw-related directory structures (`.openclaw`, `.clawdbot`, `.moltbot`). [src/agents.ts:34-47]() |
| `isZCodeInstalled()` | Checks for `~/.zcode` directory or `/Applications/ZCode.app` bundle. [src/agents.ts:50-55]() |
| `isKimchiInstalled()` | Checks for `~/.config/kimchi` directory. [src/agents.ts:57-62]() |
| `isMiniMaxCodeInstalled()` | Checks for `~/.minimax` directory or `/Applications/MiniMax Code.app` bundle. [src/agents.ts:64-69]() |
| `isPositAssistantInstalled()` | Checks for `~/.posit/assistant` or `~/.positai` directories. [src/agents.ts:71-78]() |

Sources: [src/agents.ts:34-78](), [src/agents.ts:80-202]()

---

## Complete Agent Listing

The registry currently supports 70+ AI coding agents. Below is a subset of the agents and their directory configurations.

| Agent Type | Display Name | Project Dir | Global Dir |
|------------|--------------|-------------|------------|
| `aider-desk` | AiderDesk | `.aider-desk/skills` | `home/.aider-desk/skills` |
| `amp` | Amp | `.agents/skills` | `configHome/agents/skills` |
| `antigravity` | Antigravity | `.agents/skills` | `home/.gemini/antigravity/skills` |
| `astrbot` | AstrBot | `data/skills` | `home/.astrbot/data/skills` |
| `autohand-code` | Autohand Code CLI | `.autohand/skills` | `autohandHome/skills` |
| `claude-code`| Claude Code | `.claude/skills` | `claudeHome/skills` |
| `cline` | Cline | `.agents/skills` | `home/.agents/skills` |
| `codearts-agent` | CodeArts Agent | `.codeartsdoer/skills` | `home/.codeartsdoer/skills` |
| `codebuddy` | CodeBuddy | `.codebuddy/skills` | `home/.codebuddy/skills` |
| `openclaw` | OpenClaw | `skills` | `getOpenClawGlobalSkillsDir()` |
| `sarvam-code` | Sarvam Code | `.agents/skills` | `home/.agents/skills` |

**Special Cases**

- **openclaw**: Checks multiple fallback directories (`~/.openclaw`, `~/.clawdbot`, `~/.moltbot`) to determine the global skills path via `getOpenClawGlobalSkillsDir` at [src/agents.ts:34-47]().
- **Dependency Detection**: The helper `packageJsonHasDependency` allows for detecting agents based on `package.json` content [src/agents.ts:20-32]().
- **Attribution Logic**: When listing skills, the system only attributes global skills to agents that are actually installed, even if they share a canonical directory.

Sources: [src/agents.ts:20-78](), [src/agents.ts:80-202](), [tests/openclaw-paths.test.ts:1-30]()

---

## Maintenance and Synchronization

The Agent Registry is maintained through a set of validation and synchronization scripts to ensure consistency between the code and documentation.

- **Validation**: `scripts/validate-agents.ts` checks for duplicate `displayName` values.
- **Synchronization**: `scripts/sync-agents.ts` automatically updates the `README.md` and `package.json` keywords whenever the registry changes. It groups agents by path to generate the supported agents table.

---

## Integration with Other Systems

The Agent Registry serves as a foundational data layer for multiple CLI subsystems:

**Dependent Systems**

| System | Usage |
|--------|-------|
| **Installation Engine** | Queries `globalSkillsDir` and `skillsDir` for target paths. |
| **Interactive Prompts** | Uses registry to determine which agents to show in multiselect. |
| **Add Command** | Calls `detectInstalledAgents()` to show available agents to the user. |
| **List Command** | Iterates over the registry to scan all agent directories for installed skills. |

```mermaid
graph TB
    Registry["Agent Registry<br/>src/agents.ts"]
    
    Registry --> Add["Add Command<br/>detectInstalledAgents()"]
    Registry --> Install["Installation Engine<br/>getAgentConfig()"]
    Registry --> Prompts["Interactive Prompts<br/>UI generation"]
    Registry --> List["List Command<br/>agents object iteration"]
    
    Add --> UserSelection["Show available agents<br/>to user"]
    Install --> PathResolution["Resolve installation<br/>target paths"]
    Prompts --> Selection["Select agents in UI"]
```

Sources: [src/agents.ts:80-202](), [src/detect-agent.ts:41-54]()

---

# Page: Skill Discovery Mechanism

# Skill Discovery Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin-manifest.ts](src/plugin-manifest.ts)
- [src/skill-relocation.test.ts](src/skill-relocation.test.ts)
- [src/skill-relocation.ts](src/skill-relocation.ts)
- [src/skills.ts](src/skills.ts)
- [tests/full-depth-discovery.test.ts](tests/full-depth-discovery.test.ts)
- [tests/plugin-grouping.test.ts](tests/plugin-grouping.test.ts)
- [tests/plugin-manifest-discovery.test.ts](tests/plugin-manifest-discovery.test.ts)
- [tests/sanitize-name.test.ts](tests/sanitize-name.test.ts)
- [tests/skill-matching.test.ts](tests/skill-matching.test.ts)

</details>





## Purpose and Scope

This document explains the skill discovery mechanism implemented in [src/skills.ts](). The discovery system is responsible for locating and parsing skill definitions (`SKILL.md` files) within a source directory, whether that source is a cloned Git repository, local filesystem path, or well-known endpoint.

The discovery mechanism handles:
- Recursive directory traversal with optimization through priority search paths [src/skills.ts:208-251]().
- Bounded depth-3 discovery inside skill container directories (e.g., `skills/<category>/<skill>/SKILL.md`) [src/skills.ts:232-248]().
- Parsing and validation of `SKILL.md` frontmatter [src/skills.ts:77-130]().
- Plugin manifest integration for grouped skill discovery via `marketplace.json` and `plugin.json` [src/plugin-manifest.ts:51-112]().
- Internal skill filtering based on environment variables [src/skills.ts:58-61]().
- Security validation to prevent path traversal attacks [src/skills.ts:168-173]().

---

## Discovery Pipeline Flow

The following diagram illustrates the complete skill discovery workflow from initial input through final skill list output:

Title: "Skill Discovery Workflow"
```mermaid
flowchart TD
    Input["discoverSkills(basePath, subpath, options)"]
    ReadLock["readLocalLock(basePath)"]
    ValidateSubpath["isSubpathSafe(basePath, subpath)"]
    DetermineSearchPath["searchPath = subpath ? join(basePath, subpath) : basePath"]
    LoadPluginGroupings["getPluginGroupings(searchPath)"]
    
    CheckDirectSkill{"hasSkillMd(searchPath)?"}
    ParseDirectSkill["parseSkillMd(searchPath/SKILL.md)"]
    IsProjectSkill{"isInstalledProjectSkill(skill)?"}
    CheckFullDepth{"options.fullDepth?"}
    EarlyReturn["Return [skill]"]
    
    SearchPriority["Search prioritySearchDirs array"]
    AddPluginPaths["getPluginSkillPaths(searchPath)"]
    IteratePriorityDirs["For each dir in prioritySearchDirs"]
    ReadDirEntries["readdir(dir, withFileTypes: true)"]
    
    CheckSkillMd{"hasSkillMd(skillDir)?"}
    CheckDepth3{"Bounded Depth-3 Descent?"}
    ParseSkillMd["parseSkillMd(skillDir/SKILL.md)"]
    CheckDuplicate{"!seenNames.has(skill.name)?"}
    EnhanceSkill["enhanceSkill(skill) - add pluginName"]
    AddToList["skills.push(skill), seenNames.add(skill.name)"]
    
    CheckFallback{"skills.length === 0 || options.fullDepth?"}
    RecursiveSearch["findSkillDirs(searchPath, depth=0, maxDepth=5)"]
    ParseRecursive["Parse each found SKILL.md"]
    
    Output["Return skills array"]
    
    Input --> ReadLock
    ReadLock --> ValidateSubpath
    ValidateSubpath -->|Invalid| ThrowError["Throw path traversal error"]
    ValidateSubpath -->|Valid| DetermineSearchPath
    DetermineSearchPath --> LoadPluginGroupings
    LoadPluginGroupings --> CheckDirectSkill
    
    CheckDirectSkill -->|Yes| ParseDirectSkill
    ParseDirectSkill --> IsProjectSkill
    IsProjectSkill -->|Yes| SearchPriority
    IsProjectSkill -->|No| CheckFullDepth
    CheckFullDepth -->|No| EarlyReturn
    CheckFullDepth -->|Yes| SearchPriority
    CheckDirectSkill -->|No| SearchPriority
    
    SearchPriority --> AddPluginPaths
    AddPluginPaths --> IteratePriorityDirs
    IteratePriorityDirs --> ReadDirEntries
    ReadDirEntries --> CheckSkillMd
    CheckSkillMd -->|Yes| ParseSkillMd
    CheckSkillMd -->|No| CheckDepth3
    CheckDepth3 -->|Yes| ReadDirEntries
    
    ParseSkillMd --> CheckDuplicate
    CheckDuplicate -->|Yes| EnhanceSkill
    CheckDuplicate -->|No| IteratePriorityDirs
    EnhanceSkill --> AddToList
    AddToList --> IteratePriorityDirs
    
    IteratePriorityDirs -->|Done| CheckFallback
    CheckFallback -->|Yes| RecursiveSearch
    CheckFallback -->|No| Output
    RecursiveSearch --> ParseRecursive
    ParseRecursive --> Output
```

**Sources:** [src/skills.ts:175-285](), [src/skills.ts:132-154]()

---

## Discovery Entry Point

The `discoverSkills` function serves as the primary entry point for skill discovery. Its signature is:

```typescript
async function discoverSkills(
  basePath: string,
  subpath?: string,
  options?: DiscoverSkillsOptions
): Promise<Skill[]>
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `basePath` | `string` | Root directory to search (e.g., cloned repo path) |
| `subpath` | `string?` | Optional subdirectory within basePath |
| `options` | `DiscoverSkillsOptions?` | Discovery configuration options |

### DiscoverSkillsOptions Interface

```typescript
export interface DiscoverSkillsOptions {
  includeInternal?: boolean;  // Include internal skills in results
  fullDepth?: boolean;        // Search all subdirectories even when a root SKILL.md exists
  includeDuplicateNames?: boolean; // Preserve duplicate skill names so callers can detect ambiguous locations
}
```

The `includeInternal` option bypasses the internal skills filter [src/skills.ts:119-121](), while `fullDepth` forces a complete directory traversal even when a root-level `SKILL.md` is found [src/skills.ts:280-282](). The `includeDuplicateNames` option allows returning multiple skills with the same name, which is useful for detecting ambiguous skill locations [tests/full-depth-discovery.test.ts:226-228]().

**Sources:** [src/skills.ts:156-166](), [src/skills.ts:175-179]()

---

## Priority Search Strategy

The discovery mechanism uses a tiered search strategy to optimize performance and support common repository layouts.

### Phase 1: Priority Directories and Depth-3 Descent

The system first searches a predefined list of common skill locations. For specific "container" directories (like `skills/` or `.agents/skills/`), it performs a **bounded depth-3 descent** to find nested skills (e.g., `skills/category/skill-name/SKILL.md`) without requiring the `--full-depth` flag [src/skills.ts:241-257](). This depth is controlled by `DEFAULT_SKILL_CONTAINER_DEPTH` [src/constants.ts:6]().

Title: "Priority Search Hierarchy"
```mermaid
graph TB
    subgraph "PrioritySearchDirectories"
        Root["searchPath (root)"]
        SkillsDir["searchPath/skills"]
        Curated["searchPath/skills/.curated"]
        Experimental["searchPath/skills/.experimental"]
        System["searchPath/skills/.system"]
        
        AgentDirs["Agent-Specific Directories"]
        Agent1["searchPath/.agents/skills"]
        Agent2["searchPath/.claude/skills"]
        Agent3["searchPath/.cline/skills"]
        AgentEtc["... (20+ total agent dirs)"]
        
        PluginPaths["Plugin-Declared Paths"]
        Plugin1["getPluginSkillPaths(searchPath)"]
    end
    
    Root --> SkillsDir
    SkillsDir --> Curated
    SkillsDir --> Experimental
    SkillsDir --> System
    Root --> AgentDirs
    AgentDirs --> Agent1
    AgentDirs --> Agent2
    AgentDirs --> Agent3
    AgentDirs --> AgentEtc
    Root --> PluginPaths
    PluginPaths --> Plugin1
```

**Key Priority Locations:**
- **Standard locations:** `searchPath`, `searchPath/skills` [src/skills.ts:219-220]().
- **Internal directories:** `.curated`, `.experimental`, `.system` (under `skills/`) [src/skills.ts:221-223]().
- **Agent-specific directories:** A comprehensive list of hidden agent directories (e.g., `.claude/skills`, `.roo/skills`) defined in `AGENT_PROJECT_SKILL_DIRS` [src/skills.ts:12-40](), [src/skills.ts:224-239]().
- **Plugin-declared paths:** Dynamically loaded from plugin manifests via `getPluginSkillPaths()` [src/plugin-manifest.ts:51-112]().

**Sources:** [src/skills.ts:217-260](), [src/skills.ts:12-40](), [src/constants.ts:1-6]()

### Phase 2: Recursive Fallback

If no skills are found in priority directories, or if `options.fullDepth` is set, the system falls back to a recursive directory traversal using `findSkillDirs()`:

```typescript
async function findSkillDirs(dir: string, depth = 0, maxDepth = 5): Promise<string[]>
```

This function:
1. Checks if current directory contains `SKILL.md` using `hasSkillMd()` [src/skills.ts:137]().
2. Recursively searches subdirectories up to `maxDepth = 5` levels [src/skills.ts:132]().
3. Skips directories in `SKIP_DIRS` array: `['node_modules', '.git', 'dist', 'build', '__pycache__']` [src/skills.ts:10](), [src/skills.ts:146]().
4. Uses parallel directory scanning with `readdir` and `Promise.all()` for performance [src/skills.ts:144-148]().

**Sources:** [src/skills.ts:132-154](), [src/skills.ts:280-283]()

---

## SKILL.md Parsing and Validation

The `parseSkillMd` function extracts skill metadata from YAML frontmatter:

Title: "Parsing Logic Flow"
```mermaid
flowchart LR
    Input["parseSkillMd(skillMdPath, options)"]
    Read["readFile(skillMdPath, 'utf-8')"]
    Parse["parseFrontmatter(content)"]
    
    ValidateFields{"name && description exist?"}
    ValidateType{"typeof name/desc === 'string'?"}
    
    CheckInternal{"metadata.internal === true?"}
    CheckEnv{"shouldInstallInternalSkills()?"}
    CheckOption{"options?.includeInternal?"}
    
    BuildSkill["Build Skill object"]
    ReturnNull["return null"]
    ReturnSkill["return Skill"]
    
    Input --> Read
    Read --> Parse
    Parse --> ValidateFields
    ValidateFields -->|No| ReturnNull
    ValidateFields -->|Yes| ValidateType
    ValidateType -->|No| ReturnNull
    ValidateType -->|Yes| CheckInternal
    
    CheckInternal -->|Yes| CheckEnv
    CheckInternal -->|No| BuildSkill
    CheckEnv -->|Yes| BuildSkill
    CheckEnv -->|No| CheckOption
    CheckOption -->|Yes| BuildSkill
    CheckOption -->|No| ReturnNull
    
    BuildSkill --> ReturnSkill
```

### Validation Rules

1. **Required fields:** Both `name` and `description` must be present and must be strings [src/skills.ts:97-112]().
2. **Internal filtering:** Skills with `metadata.internal: true` are excluded unless the `INSTALL_INTERNAL_SKILLS` env var is set or the `includeInternal` option is true [src/skills.ts:117-121]().
3. **Project Skill Filtering:** `discoverSkills` uses `isInstalledProjectSkill` to ignore skills already tracked in the local `skills-lock.json` when they are found within agent-specific project directories [src/skills.ts:183-184](), [src/skills.ts:208-216]().

**Sources:** [src/skills.ts:77-130](), [src/skills.ts:208-216]()

---

## Plugin Manifest Integration

The discovery system integrates with plugin manifests to handle grouped skill installations.

### Plugin Path Extraction

The `getPluginSkillPaths` function parses `.claude-plugin/marketplace.json` or `.claude-plugin/plugin.json` to find additional search directories [src/plugin-manifest.ts:51-112]().

1. **marketplace.json**: Handles multiple plugins. It respects `metadata.pluginRoot` and iterates through the `plugins` array [src/plugin-manifest.ts:79-97]().
2. **plugin.json**: Handles a single plugin at the root [src/plugin-manifest.ts:104-109]().
3. **Security**: Only local paths starting with `./` are processed [src/plugin-manifest.ts:18-20](); remote source objects are skipped [src/plugin-manifest.ts:89-92](). All paths are validated with `isContainedIn` to prevent traversal [src/plugin-manifest.ts:58]().

### Plugin Grouping

The `getPluginGroupings` function returns a `Map<AbsolutePath, PluginName>` [src/plugin-manifest.ts:120-183](). This map is used by the `enhanceSkill` helper in `discoverSkills` to associate discovered skills with their parent plugin [src/skills.ts:200-206]().

**Sources:** [src/plugin-manifest.ts:51-183](), [src/skills.ts:197-206]()

---

## Security: Path Traversal Prevention

The discovery mechanism includes security validation to prevent path traversal attacks:

Title: "Security Path Validation"
```mermaid
flowchart TD
    Input["discoverSkills(basePath, subpath)"]
    CheckSubpath{"subpath provided?"}
    ValidatePath["isSubpathSafe(basePath, subpath)"]
    
    NormalizeBase["normalize(resolve(basePath))"]
    NormalizeTarget["normalize(resolve(join(basePath, subpath)))"]
    CheckPrefix{"target.startsWith(base + sep)?"}
    CheckEqual{"target === base?"}
    
    ThrowError["throw Error: Invalid subpath"]
    Continue["Continue with discovery"]
    
    Input --> CheckSubpath
    CheckSubpath -->|No| Continue
    CheckSubpath -->|Yes| ValidatePath
    
    ValidatePath --> NormalizeBase
    ValidatePath --> NormalizeTarget
    NormalizeBase --> CheckPrefix
    NormalizeTarget --> CheckPrefix
    
    CheckPrefix -->|No| CheckEqual
    CheckPrefix -->|Yes| Continue
    CheckEqual -->|No| ThrowError
    CheckEqual -->|Yes| Continue
```

### Validation Implementation

The `isSubpathSafe` function [src/skills.ts:168-173]():
1. **Normalizes** both `basePath` and the joined `basePath + subpath`.
2. **Checks** that the normalized target path starts with the normalized base path followed by a path separator or is exactly equal to the base path.
3. **Rejects** any path that escapes the base directory (e.g., using `..` segments).

**Sources:** [src/skills.ts:168-173](), [src/skills.ts:187-191]()

---

## Code Entity Reference Map

This diagram maps the key discovery mechanism components to their code entities:

Title: "Code Entity Reference Map"
```mermaid
graph TB
    subgraph "MainFunctions"
        DiscoverSkills["discoverSkills()<br/>src/skills.ts:175"]
        FindSkillDirs["findSkillDirs()<br/>src/skills.ts:132"]
        ParseSkillMd["parseSkillMd()<br/>src/skills.ts:77"]
        HasSkillMd["hasSkillMd()<br/>src/skills.ts:63"]
    end
    
    subgraph "SecurityValidation"
        IsSubpathSafe["isSubpathSafe()<br/>src/skills.ts:168"]
        IsContainedIn["isContainedIn()<br/>src/plugin-manifest.ts:8"]
    end
    
    subgraph "InternalSkills"
        ShouldInstall["shouldInstallInternalSkills()<br/>src/skills.ts:58"]
        EnvCheck["process.env.INSTALL_INTERNAL_SKILLS"]
    end
    
    subgraph "PluginIntegration"
        GetPluginGroupings["getPluginGroupings()<br/>src/plugin-manifest.ts:120"]
        GetPluginSkillPaths["getPluginSkillPaths()<br/>src/plugin-manifest.ts:51"]
        EnhanceSkill["enhanceSkill helper<br/>src/skills.ts:200"]
    end
    
    subgraph "TypesAndConstants"
        Skill["Skill interface<br/>src/types.ts"]
        AgentDirs["AGENT_PROJECT_SKILL_DIRS<br/>src/skills.ts:12"]
        SkipDirs["SKIP_DIRS<br/>src/skills.ts:10"]
        DepthConst["DEFAULT_SKILL_CONTAINER_DEPTH<br/>src/constants.ts:6"]
    end
    
    DiscoverSkills --> IsSubpathSafe
    DiscoverSkills --> HasSkillMd
    DiscoverSkills --> GetPluginGroupings
    DiscoverSkills --> GetPluginSkillPaths
    DiscoverSkills --> EnhanceSkill
    DiscoverSkills --> FindSkillDirs
    DiscoverSkills --> ParseSkillMd
    
    FindSkillDirs --> HasSkillMd
    FindSkillDirs --> SkipDirs
    
    ParseSkillMd --> ShouldInstall
    ParseSkillMd --> Skill
    
    GetPluginSkillPaths --> IsContainedIn
    EnhanceSkill --> GetPluginGroupings
```

**Sources:** [src/skills.ts:1-285](), [src/plugin-manifest.ts:1-183](), [src/constants.ts:1-6]()

---

# Page: Source Parser

# Source Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/github-host.ts](src/github-host.ts)
- [src/source-parser.test.ts](src/source-parser.test.ts)
- [src/source-parser.ts](src/source-parser.ts)
- [tests/source-parser.test.ts](tests/source-parser.test.ts)
- [tests/subpath-traversal.test.ts](tests/subpath-traversal.test.ts)

</details>



The Source Parser is responsible for normalizing diverse skill source inputs into a unified `ParsedSource` structure. It accepts GitHub URLs, GitLab URLs, local file paths, Git repository URLs, well-known endpoints, hosted download URLs, and shorthand notations, then extracts metadata such as repository URL, branch reference, and subpath.

This page documents the parsing logic in [src/source-parser.ts:1-598](). For information about how parsed sources are used during installation, see [5.7 Installation Engine](). For Git cloning operations, see [5.8 Git Operations]().

## Overview

The `parseSource()` function is the entry point for all source normalization. It takes a string input and returns a `ParsedSource` object containing structured metadata about the source type and location [src/source-parser.ts:240-598]().

**Key Functions:**
- `parseSource()`: Main parsing logic [src/source-parser.ts:240-598]().
- `getOwnerRepo()`: Extract owner/repo identifier for telemetry and lockfiles [src/source-parser.ts:11-65]().
- `sanitizeSubpath()`: Validate subpath for security by rejecting `..` segments [src/source-parser.ts:106-122]().
- `isLocalPath()`: Detect local file system paths [src/source-parser.ts:199-209]()
- `parseFragmentRef()`: Extract branch and skill filter from URL fragments (e.g., `#ref@filter`) [src/source-parser.ts:222-234]().
- `isRepoPrivate()`: Check GitHub repository visibility via API [src/source-parser.ts:84-99]().
- `parseAzureReposSource()`: Specific parser for Azure Repos URLs [src/source-parser.ts:144-194]().

Sources: [src/source-parser.ts:1-598]()

## ParsedSource Type Structure

The `ParsedSource` interface varies by source type. All variants include a `type` discriminator and `url` field, with additional fields depending on the source type:

| Field | Type | Present When | Description |
|-------|------|--------------|-------------|
| `type` | `'github' \| 'gitlab' \| 'local' \| 'git' \| 'well-known' \| 'download'` | Always | Discriminator for source type |
| `url` | `string` | Always | Repository URL, local path, or download URL |
| `ref` | `string` | `github`, `gitlab`, `git` | Git branch, tag, or commit SHA |
| `subpath` | `string` | `github`, `gitlab`, `git` | Path within repository to skill directory |
| `skillFilter` | `string` | `github`, `git` | Skill name filter (from `@skill-name` syntax) |
| `localPath` | `string` | `local` | Resolved absolute path |

Sources: [src/source-parser.ts:2-2](), [src/types.ts:1-100]()

## Source Type Detection Flow

The parser uses a cascading pattern-matching approach. It first handles local paths, then extracts fragment-based references, and finally matches against specific host patterns or falls back to generic types.

Title: Source Detection Flow in parseSource
```mermaid
flowchart TD
    Input["Input String"]
    
    Alias["Check SOURCE_ALIASES"]
    LocalCheck["isLocalPath()"]
    Fragment["parseFragmentRef()"]
    DownloadCheck["isHostedArtifactUrl()"]
    AzureCheck["parseAzureReposSource()"]
    GithubPrefix["Match github: prefix"]
    GitlabPrefix["Match gitlab: prefix"]
    GithubTree["Match github.com/.../tree/..."]
    GithubRepo["Match github.com/owner/repo"]
    GitlabTree["Match .../-/tree/..."]
    GitlabRepo["Match gitlab.com/..."]
    Shorthand["Match owner/repo pattern"]
    WellKnown["isWellKnownUrl()"]
    GitFallback["Fallback to git type"]
    
    LocalResult["type: local<br/>localPath: resolved"]
    DownloadResult["type: download<br/>url: artifact URL"]
    AzureResult["type: git<br/>url, ref, subpath"]
    GithubResult["type: github<br/>url, ref, subpath"]
    GitlabResult["type: gitlab<br/>url, ref, subpath"]
    GitResult["type: git<br/>url"]
    WellKnownResult["type: well-known<br/>url"]
    
    Input --> Alias
    Alias -->|"Alias found"| Input
    Alias -->|"No alias"| LocalCheck
    LocalCheck -->|"isLocalPath = true"| LocalResult
    LocalCheck -->|"isLocalPath = false"| Fragment
    Fragment --> DownloadCheck
    DownloadCheck -->|"isHostedArtifact = true"| DownloadResult
    DownloadCheck -->|"isHostedArtifact = false"| AzureCheck
    AzureCheck -->|"Matches Azure Repos"| AzureResult
    AzureCheck -->|"No match"| GithubPrefix
    GithubPrefix -->|"github:..."| Shorthand
    GithubPrefix -->|"No match"| GitlabPrefix
    GitlabPrefix -->|"gitlab:..."| GitlabTree
    GitlabPrefix -->|"No match"| GithubTree
    GithubTree -->|"Matches tree/branch/path"| GithubResult
    GithubTree -->|"No match"| GithubRepo
    GithubRepo -->|"Matches github.com"| GithubResult
    GithubRepo -->|"No match"| GitlabTree
    GitlabTree -->|"Matches /-/tree/"| GitlabResult
    GitlabTree -->|"No match"| GitlabRepo
    GitlabRepo -->|"Matches gitlab.com"| GitlabResult
    GitlabRepo -->|"No match"| Shorthand
    Shorthand -->|"Matches owner/repo"| GithubResult
    Shorthand -->|"No match"| WellKnown
    WellKnown -->|"HTTP(S) URL"| WellKnownResult
    WellKnown -->|"Other"| GitFallback
    GitFallback --> GitResult
```

Sources: [src/source-parser.ts:145-148](), [src/source-parser.ts:240-598](), [tests/source-parser.test.ts:15-207]()

## GitHub Source Parsing

GitHub sources are detected through multiple patterns. The parser handles the extraction of Git references and skill filters from URL fragments (e.g., `#main@my-skill`) via `parseFragmentRef` [src/source-parser.ts:222-234]().

### GitHub Enterprise Support
If the `GH_HOST` environment variable is set, shorthand sources and `github:` prefixes are treated as generic `git` sources pointing to the Enterprise host instead of `github.com` [src/source-parser.ts:276-285](), [src/github-host.ts:10-32]().

### GitHub URL Patterns

Title: GitHub Pattern Matching Logic
```mermaid
flowchart LR
    Input["GitHub Input"]
    
    TreePath["github.com/owner/repo/tree/branch/path"]
    TreeBranch["github.com/owner/repo/tree/branch"]
    Repo["github.com/owner/repo"]
    ShorthandFilter["owner/repo@skill-name"]
    ShorthandPath["owner/repo/path/to/skill"]
    
    ResultTreePath["type: github<br/>url: .../owner/repo.git<br/>ref: branch<br/>subpath: path"]
    ResultTreeBranch["type: github<br/>url: .../owner/repo.git<br/>ref: branch"]
    ResultRepo["type: github<br/>url: .../owner/repo.git"]
    ResultFilter["type: github<br/>url: .../owner/repo.git<br/>skillFilter: skill-name"]
    ResultPath["type: github<br/>url: .../owner/repo.git<br/>subpath: path/to/skill"]
    
    Input --> TreePath
    Input --> TreeBranch
    Input --> Repo
    Input --> ShorthandFilter
    Input --> ShorthandPath
    
    TreePath --> ResultTreePath
    TreeBranch --> ResultTreeBranch
    Repo --> ResultRepo
    ShorthandFilter --> ResultFilter
    ShorthandPath --> ResultPath
```

**Full URL Examples:**
- `https://github.com/owner/repo/tree/main/skills/my-skill` → `type: github`, `ref: main`, `subpath: skills/my-skill` [tests/source-parser.test.ts:53-59]().
- `https://github.com/owner/repo/blob/main/README.md#L10` → Anchor `#L10` is ignored for blobs [tests/source-parser.test.ts:38-43]().

Sources: [src/source-parser.ts:272-316](), [src/github-host.ts:1-38](), [tests/source-parser.test.ts:16-71]()

## GitLab Source Parsing

GitLab parsing supports `gitlab.com` and self-hosted instances. It distinguishes between the repository URL and the reference/path using the `/-/tree/` segment [src/source-parser.ts:318-344]().

### GitLab URL Patterns

**Deep Subgroup Path:**
```
https://gitlab.com/group/subgroup/repo/-/tree/main/path/to/skill
→ { type: 'gitlab', url: 'https://gitlab.com/group/subgroup/repo.git', ref: 'main', subpath: 'path/to/skill' }
```

**Self-hosted GitLab:**
```
https://git.corp.com/group/project/-/tree/v1.0
→ { type: 'gitlab', url: 'https://git.corp.com/group/project.git', ref: 'v1.0' }
```

Sources: [src/source-parser.ts:318-344](), [src/source-parser.test.ts:9-53]()

## Azure Repos Source Parsing

Azure Repos URLs are parsed by `parseAzureReposSource()` [src/source-parser.ts:144-194](). This function specifically looks for the `/_git/{repo}` marker in the URL path. It extracts the repository URL, and can derive the Git `ref` from a `version` query parameter (e.g., `GBbranch`, `GTtag`) and `subpath` from a `path` query parameter. Azure Repos sources are categorized as `git` type.

**Azure Repos URL Patterns:**
- `https://dev.azure.com/fabrikam/FabrikamFiber/_git/skills` → `type: git`, `url: https://dev.azure.com/fabrikam/FabrikamFiber/_git/skills` [tests/source-parser.test.ts:150-155]()
- `https://dev.azure.com/fabrikam/FabrikamFiber/_git/skills?version=GBmain&path=src/my-skill` → `type: git`, `url: https://dev.azure.com/fabrikam/FabrikamFiber/_git/skills`, `ref: main`, `subpath: src/my-skill` [tests/source-parser.test.ts:166-173]()
- Azure DevOps Server with port and `/tfs/`: `http://ado.example.com:8080/tfs/DefaultCollection/MyProject/_git/skills` → `type: git`, `url: http://ado.example.com:8080/tfs/DefaultCollection/MyProject/_git/skills` [src/source-parser.test.ts:60-67]()

Sources: [src/source-parser.ts:128-194](), [tests/source-parser.test.ts:148-173](), [src/source-parser.test.ts:55-68]()

## Direct Download Parsing

The parser identifies direct download links for hosted artifacts (e.g., `.tgz`, `.zip`, `SKILL.md` raw files). These are assigned the `download` type [src/source-parser.ts:255-263]().

**Supported Patterns:**
- `raw.githubusercontent.com/.../SKILL.md` [src/source-parser.test.ts:86-89]()
- `github.com/.../releases/download/.../skills.tgz` [tests/source-parser.test.ts:157-157]()
- `gitlab.com/.../-/archive/.../skills.tar.gz` [tests/source-parser.test.ts:159-159]()

Sources: [src/source-parser.ts:255-263](), [tests/source-parser.test.ts:148-165](), [src/source-parser.test.ts:86-89]()

## Local Path Parsing

Local paths are detected by `isLocalPath()` [src/source-parser.ts:199-209](). When detected, the parser resolves the input to an absolute path using `path.resolve()` [src/source-parser.ts:242]().

```
./my-skills
→ { type: 'local', url: '/abs/path/my-skills', localPath: '/abs/path/my-skills' }
```

Sources: [src/source-parser.ts:199-209](), [src/source-parser.ts:241-249]()

## Generic Git Source Parsing

Any URL that doesn't match specific GitHub, GitLab, Azure Repos, or download patterns, but is a valid HTTP(S) or SSH Git URL, is categorized as a `git` source [src/source-parser.ts:350-362](). This includes custom Git server domains.

**Examples:**
- `git@github.com:owner/repo.git#feature/install` → `type: git`, `url: git@github.com:owner/repo.git`, `ref: feature/install` [src/source-parser.test.ts:148-154]()
- `https://git.mycompany.com/my-group/my-repo.git` → `type: git`, `url: https://git.mycompany.com/my-group/my-repo.git` [src/source-parser.test.ts:71-76]()

Sources: [src/source-parser.ts:350-362](), [src/source-parser.test.ts:71-76](), [src/source-parser.test.ts:148-154]()

## Well-Known Source Parsing

If an input is a valid HTTP(S) URL but does not match any Git repository or direct download patterns, it is classified as a `well-known` source [src/source-parser.ts:346-348](). This type is typically handled by the `WellKnownProvider` for RFC 8615 endpoints.

**Example:**
- `https://google.com/search/result` → `type: well-known`, `url: https://google.com/search/result` [src/source-parser.test.ts:80-83]()

Sources: [src/source-parser.ts:346-348](), [src/source-parser.test.ts:80-83]()

## Security and Validation

### Path Traversal Prevention
`sanitizeSubpath()` rejects any `subpath` containing `..` segments to prevent directory traversal attacks when cloning or downloading skills [src/source-parser.ts:106-122](). This is enforced for GitHub tree URLs [src/source-parser.ts:301](), GitLab tree URLs [src/source-parser.ts:330](), Azure Repos `path` query parameters [src/source-parser.ts:185](), and shorthand paths [src/source-parser.ts:340]().

### URL Integrity
The `getOwnerRepo()` function extracts `owner/repo` strings from Git URLs (SSH and HTTP) for tracking purposes. It ensures the extracted path contains at least one `/` to be considered a valid repository identifier [src/source-parser.ts:11-65]().

Sources: [src/source-parser.ts:11-65](), [src/source-parser.ts:106-122](), [tests/subpath-traversal.test.ts:14-125]()

---

# Page: Installation Engine

# Installation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/archive.ts](src/archive.ts)
- [src/installer.ts](src/installer.ts)
- [tests/archive.test.ts](tests/archive.test.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/fixtures/zip.ts](tests/fixtures/zip.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)
- [tests/root-level-disk-install.test.ts](tests/root-level-disk-install.test.ts)
- [tests/root-level-lock-hash.test.ts](tests/root-level-lock-hash.test.ts)

</details>



The Installation Engine is the core subsystem responsible for placing skill files into agent-specific directories on the user's filesystem. It supports two installation modes (symlink and copy), manages path security, handles cross-platform symlink differences, and maintains a canonical storage location to enable efficient updates and multi-agent support.

For information about how agents are configured and detected, see [5.4 Agent Registry](). For details on how the system tracks installed skills for updates, see [5.9 Skill Lock File System](). For the skill discovery process that precedes installation, see [5.5 Skill Discovery Mechanism]().

## Installation Modes

The system supports two distinct installation modes, defined by the `InstallMode` type [[src/installer.ts:33]]():

| Mode | Description | Storage Pattern | Update Behavior | Use Case |
|------|-------------|-----------------|-----------------|----------|
| **symlink** (Default) | Creates a single canonical copy in `.agents/skills/` and symlinks from agent directories | One canonical source → multiple symlinks | Update once, affects all agents | Default for most installations; enables single-source-of-truth |
| **copy** | Creates independent copies in each agent directory | Multiple independent copies | Must update each copy separately | Fallback when symlinks fail; useful for manual agent-specific tweaks |

Sources: [[src/installer.ts:33-42]]()

## Directory Structure and Path Resolution

The installation system uses a two-tier directory structure to separate canonical storage from agent-specific access points.

### Canonical vs Agent Paths
- **Canonical Skills Directory**: Managed by `getCanonicalSkillsDir()`. It returns `join(baseDir, AGENTS_DIR, SKILLS_SUBDIR)`, where `AGENTS_DIR` is `.agents` and `SKILLS_SUBDIR` is `skills` [[src/installer.ts:128-131]]().
- **Agent Base Directory**: Managed by `getAgentBaseDir()`. For "Universal Agents" (like `amp` or `opencode`), this resolves directly to the canonical directory to prevent redundant symlinks and double-listing [[src/installer.ts:151-153]]().
- **Eve Subagents**: Specialized handling for Eve subagents places skills in `agent/subagents/<name>/skills`, managed by `getEveSubagentSkillsDir()` [[src/installer.ts:138-141]]().

### Natural Language to Code Entity Space: Path Mapping
This diagram maps the conceptual "where do skills go" to the specific functions and constants that determine those locations.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        GlobalScope["'Global' (-g)"]
        ProjectScope["'Project' (local)"]
        Universal["Universal Agent"]
        Specific["Agent-Specific"]
        EveSub["Eve Subagent"]
    end

    subgraph "Code Entity Space"
        Homedir["homedir()"]
        CWD["process.cwd()"]
        
        GetCanonical["getCanonicalSkillsDir()"]
        GetAgentBase["getAgentBaseDir()"]
        GetEveSub["getEveSubagentSkillsDir()"]
        
        AGENTS_DIR[".agents"]
        SKILLS_SUBDIR["skills"]
        EVE_SUBAGENTS_DIR["agent/subagents"]
        
        IsUniversal["isUniversalAgent()"]
    end

    GlobalScope --> Homedir
    ProjectScope --> CWD
    
    Homedir --> GetCanonical
    CWD --> GetCanonical
    
    GetCanonical --> AGENTS_DIR
    GetCanonical --> SKILLS_SUBDIR
    
    Universal --> IsUniversal
    IsUniversal --> GetAgentBase
    GetAgentBase -- "If True" --> GetCanonical
    
    EveSub --> GetEveSub
    GetEveSub --> EVE_SUBAGENTS_DIR
    GetAgentBase -- "If Eve Subagent" --> GetEveSub
    
    GetAgentBase -- "If Specific" --> AgentConfig["agent.skillsDir"]
```
Sources: [[src/installer.ts:128-179]](), [[src/agents.ts:22-27]](), [[src/constants.ts:28]]()

## Installation Workflow

The primary entry point is `installSkillForAgent()`. It orchestrates the flow from a discovered `Skill` object to a physical installation on disk [[src/installer.ts:251]]().

```mermaid
stateDiagram-v2
    [*] --> Sanitize: "installSkillForAgent()"
    Sanitize --> PathCalculation: "sanitizeName()"
    PathCalculation --> SecurityCheck: "isPathSafe()"
    
    SecurityCheck --> ModeSelection: "Validation Passed"
    SecurityCheck --> [*]: "Validation Failed (Error)"

    state ModeSelection <<choice>>
    ModeSelection --> SymlinkFlow: "mode === 'symlink'"
    ModeSelection --> CopyFlow: "mode === 'copy'"

    state SymlinkFlow {
        [*] --> CanonicalPrep: "cleanAndCreateDirectory(canonical)"
        CanonicalPrep --> CopyToCanonical: "copyDirectory()"
        CopyToCanonical --> CreateLink: "createSymlink(canonical, agentPath)"
        CreateLink --> [*]
    }

    state CopyFlow {
        [*] --> AgentPrep: "cleanAndCreateDirectory(agentPath)"
        AgentPrep --> CopyToAgent: "copyDirectory()"
        CopyToAgent --> [*]
    }

    SymlinkFlow --> Success
    CopyFlow --> Success
    Success --> [*]: "Return InstallResult"
```
Sources: [[src/installer.ts:251-370]](), [[src/installer.ts:193-199]]()

### Symlink Creation and Fallback Logic
The `createSymlink()` function handles cross-platform complexities and recursive symlink issues:
1.  **Self-Loop Prevention**: It resolves paths using `realpath()` and `resolveParentSymlinks()` to ensure the target and link path aren't physically the same location [[src/installer.ts:202-204]](). This handles cases where an agent directory (e.g., `~/.claude/skills`) is already a symlink to the canonical location [[tests/installer-symlink.test.ts:129-185]]().
2.  **Circular Link Cleanup**: It catches `ELOOP` errors and attempts to remove broken symlinks before retrying [[src/installer.ts:220-236]]().
3.  **Windows Junctions**: On Windows, it uses the `junction` type for directory links to avoid requiring administrative privileges [[src/installer.ts:238-240]]().
4.  **Copy Fallback**: If `symlink()` fails (e.g., cross-device link errors), it returns `false`, triggering a fallback to `copy` mode in the caller [[src/installer.ts:243-246]]().

Sources: [[src/installer.ts:202-246]](), [[tests/installer-symlink.test.ts:129-185]]()

## Path Security and Validation

The installer implements defense-in-depth measures to prevent path traversal attacks.

### Name Sanitization
The `sanitizeName()` function ensures skill names are safe for the filesystem:
- Converts to lowercase [[src/installer.ts:61]]().
- Replaces non-alphanumeric characters (except `.` and `_`) with hyphens [[src/installer.ts:65]]().
- Removes leading/trailing dots and hyphens to prevent hidden files or relative path segments [[src/installer.ts:69]]().
- Truncates to 255 characters [[src/installer.ts:72]]().

### Path Safety Check
`isPathSafe()` validates that a target path is strictly contained within a base directory by resolving both paths and checking the prefix [[src/installer.ts:84-89]](). Additionally, `pathsOverlap()` checks if two paths are nested within each other to prevent recursive deletion or overwriting of source directories during installation [[src/installer.ts:91-93]]() [[tests/installer-symlink.test.ts:60-95]]().

Sources: [[src/installer.ts:61-93]](), [[tests/installer-symlink.test.ts:60-95]]()

## File Copying and Exclusions

The `copyDirectory()` function recursively transfers files from the source to the destination [[src/installer.ts:401-422]](). A critical fix (Issue #1603) ensures that when a skill is located at the root of a repository, all supporting directories (like `scripts/` or `references/`) are preserved during the copy process [[tests/root-level-disk-install.test.ts:134-157]]().

### Exclusion Rules
The `isExcluded()` helper filters out metadata and internal files that shouldn't be part of the installed skill:
- **Specific Files**: `README.md`, `metadata.json`, `package.json`, `package-lock.json`, `node_modules` [[src/installer.ts:395-397]]().
- **Patterns**: Files starting with `_` (underscore) [[src/installer.ts:399]]().
- **Dotfiles**: Dotfiles (like `.prettierrc`) are preserved while explicit exclusions (like `.git`) are kept [[tests/installer-copy.test.ts:15-46]]().
- **Executable Bits**: The engine preserves executable mode bits when copying files [[tests/installer-copy.test.ts:48-76]]().

Sources: [[src/installer.ts:391-422]](), [[tests/root-level-disk-install.test.ts:134-157]](), [[tests/installer-copy.test.ts:15-76]]()

## Natural Language to Code Entity Space: The Installer API
This diagram maps the high-level installation actions to the specific exported functions in `src/installer.ts`.

```mermaid
graph LR
    subgraph "Natural Language Actions"
        Install["'Install a skill for an agent'"]
        Check["'Is this skill already there?'"]
        Locate["'Where should this go?'"]
        Clean["'Wipe the directory before install'"]
    end

    subgraph "Code Entity Space"
        ISFA["installSkillForAgent()"]
        ISI["isSkillInstalled()"]
        GIP["getInstallPath()"]
        CACD["cleanAndCreateDirectory()"]
        CD["copyDirectory()"]
    end

    Install --> ISFA
    ISFA --> CACD
    ISFA --> CD
    
    Check --> ISI
    Locate --> GIP
```
Sources: [[src/installer.ts:251]](), [[src/installer.ts:637]](), [[src/installer.ts:663]](), [[src/installer.ts:193]]()

## Remote and Legacy Support

The engine provides specialized functions for skills that do not originate from a local directory or Git repository:

-   **`installRemoteSkillForAgent`**: Used for skills fetched via Host Providers (e.g., well-known endpoints). It writes the skill content directly to a `SKILL.md` file in the target directory [[src/installer.ts:817-912]]().
-   **`installBlobSkillForAgent`**: Optimized path for fetching single skill files from GitHub without a full repository clone [[src/installer.ts:914-997]](). This function also handles archive extraction for `.zip` files, leveraging `readZipArchive` from `src/archive.ts` [[src/installer.ts:940-942]](). The `readZipArchive` function includes robust validation to prevent path traversal, reject encrypted entries, and handle various zip formats including Zip64 [[src/archive.ts:151-162]](), [[src/archive.ts:198-207]](), [[src/archive.ts:226-234]]().
-   **`installMintlifySkillForAgent`**: (Legacy) Handles skills originally hosted on Mintlify sites [[src/installer.ts:714-809]]().

Sources: [[src/installer.ts:714-997]](), [[src/archive.ts:1-402]](), [[tests/archive.test.ts:1-234]]()

---

# Page: Git Operations

# Git Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git.test.ts](src/git.test.ts)
- [src/git.ts](src/git.ts)
- [tests/git-lfs-clone.test.ts](tests/git-lfs-clone.test.ts)
- [tests/git-transport-allowlist.test.ts](tests/git-transport-allowlist.test.ts)

</details>



## Purpose and Scope

The Git operations subsystem, primarily implemented in [src/git.ts](), provides the infrastructure for acquiring skills from remote repositories. It handles repository cloning, temporary directory management, and robust error classification for network or authentication issues. When a user provides a remote source (GitHub, GitLab, or a generic Git URL), this module is responsible for fetching the content into a transient workspace for processing.

This module is a critical dependency for the installation engine, specifically the installation workflow which orchestrates the transition from a remote URL to a local skill installation. It also includes logic for handling non-Git remote sources like direct archive downloads (ZIP/TAR) via [src/download-source.ts]().

**Sources:** [src/git.ts:1-170](), [src/download-source.ts:1-30]()

---

## System Overview

The Git operations subsystem acts as a bridge between remote hosts and the local skill discovery mechanism. It abstracts the complexities of the `git` CLI using the `simple-git` library while providing automated fallbacks for GitHub-specific authentication issues using the `gh` CLI. It also handles raw HTTP downloads for archives and individual `SKILL.md` files.

### Code Entity Mapping

The following diagram maps high-level concepts to specific code entities within the `skills` codebase, illustrating how natural language requests translate into Git and download-specific functions.

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Installation Layer"
        INSTALL_FLOW["Installation Workflow"]
    end
    
    subgraph "Git Operations Module<br/>src/git.ts"
        CLONE_REPO["cloneRepo(url, ref)"]
        TRY_GH_CLONE["tryGhClone(repo, tempDir, ref)"]
        CREATE_GIT_CLIENT["createGitClient(sshCommand)"]
        GIT_CLONE_ERROR["class GitCloneError"]
    end

    subgraph "Download Module<br/>src/download-source.ts"
        DOWNLOAD_SRC["downloadSource(url)"]
        EXTRACT_ZIP["extractZip(path, dir, limits)"]
        EXTRACT_TAR["extractTar(path, dir, limits)"]
    end
    
    subgraph "External Integration"
        SIMPLE_GIT["simple-git<br/>(Library)"]
        GH_CLI["gh repo clone<br/>(GitHub CLI)"]
        TAR_LIB["tar<br/>(Library)"]
        OS_TMP["os.tmpdir()<br/>(System Temp)"]
    end
    
    INSTALL_FLOW -->|"Git URL, ref"| CLONE_REPO
    INSTALL_FLOW -->|"HTTP Archive/MD"| DOWNLOAD_SRC
    
    CLONE_REPO -->|"1. Primary attempt"| CREATE_GIT_CLIENT
    CREATE_GIT_CLIENT --> SIMPLE_GIT
    CLONE_REPO -->|"2. Auth fallback"| TRY_GH_CLONE
    TRY_GH_CLONE --> GH_CLI
    
    DOWNLOAD_SRC --> EXTRACT_ZIP
    DOWNLOAD_SRC --> EXTRACT_TAR
    EXTRACT_TAR --> TAR_LIB
    
    CLONE_REPO -->|"creates"| OS_TMP
    DOWNLOAD_SRC -->|"creates"| OS_TMP
    
    CLONE_REPO -.->|"throws"| GIT_CLONE_ERROR
```

**Sources:** [src/git.ts:26-38](), [src/git.ts:104-170](), [src/git.ts:177-204](), [src/download-source.ts:134-217]()

---

## Core Components

### GitCloneError Class

`GitCloneError` is a specialized error class used to categorize failures during the cloning process [src/git.ts:86-97](). This allows the CLI to provide specific troubleshooting steps to the user based on the nature of the failure (e.g., suggesting SSH key configuration for SAML SSO errors).

| Property | Type | Description |
|----------|------|-------------|
| `url` | `string` | The Git URL that failed to clone [src/git.ts:92](). |
| `isTimeout` | `boolean` | Set to `true` if the operation exceeded `CLONE_TIMEOUT_MS` [src/git.ts:93](). |
| `isAuthError` | `boolean` | Set to `true` if Git returned authentication or permission errors [src/git.ts:94](). |

**Sources:** [src/git.ts:86-97]()

### cloneRepo Function

The `cloneRepo` function is the primary entry point for fetching remote skills via the local Git binary.

**Implementation Details:**
1. **Directory Creation:** It creates a unique temporary directory using `mkdtemp` within the system's temporary directory [src/git.ts:3](), [src/git.ts:207]().
2. **Primary Clone:** It initializes `simple-git` via `createGitClient` and attempts a shallow clone using `--depth 1` [src/git.ts:220]().
3. **LFS Optimization:** To prevent checkout failures when Git LFS is not installed, `createGitClient` explicitly overrides LFS filters in the git config [src/git.ts:180-185](). It also sets `GIT_LFS_SKIP_SMUDGE: '1'` for environments where LFS is present but assets are not needed [src/git.ts:240]().
4. **GitHub Auth Fallback:** If the primary clone fails with an authentication error on a GitHub URL, it attempts to use the GitHub CLI (`gh repo clone`) via `tryGhClone` [src/git.ts:252-279](). This handles cases where the user has active `gh` sessions but hasn't configured standard git credentials for an organization (e.g., SAML SSO) [src/git.ts:143-150]().
5. **Security:** The system restricts Git protocols to an allowlist: `https:http:ssh:git:file` [src/git.ts:10](). This is enforced by setting the `GIT_ALLOW_PROTOCOL` environment variable [src/git.ts:236]().

**Sources:** [src/git.ts:3](), [src/git.ts:10](), [src/git.ts:143-150](), [src/git.ts:180-185](), [src/git.ts:207](), [src/git.ts:220](), [src/git.ts:236](), [src/git.ts:240](), [src/git.ts:252-279]()

---

## Archive and Source Downloads

For non-Git sources, the system uses `downloadSource` in [src/download-source.ts]().

### Security and Validation
The system implements strict safety checks during archive extraction to prevent path traversal attacks:
- **isPathSafe:** Ensures that extracted files remain within the intended temporary directory [src/download-source.ts:50-54]().
- **validateArchivePath:** Rejects paths containing `..` or absolute path markers [src/download-source.ts:56-62]().
- **Archive Limits:** Protects against "zip bombs" by enforcing limits on total extracted bytes (`SKILLS_EXTRACT_MAX_BYTES`) and file count (`SKILLS_EXTRACT_MAX_FILES`) [src/download-source.ts:10-12](), [src/download-source.ts:64-78]().

### Extraction Flow
The system detects the archive type by reading the first 512 bytes (header) of the file [src/download-source.ts:224-225]():
- **ZIP:** Handled by a custom `readZipArchive` implementation that supports Deflate and Zip64 [src/archive.ts:67-148]().
- **TAR/TGZ:** Handled by the `tar` library with a custom filter for path safety and entry counting [src/download-source.ts:176-212]().

**Sources:** [src/download-source.ts:10-12](), [src/download-source.ts:50-78](), [src/download-source.ts:176-212](), [src/download-source.ts:224-225](), [src/archive.ts:67-148]()

---

## Error Handling and Classification

The system parses raw error messages from the Git process to identify common failure modes.

**Git Error Logic Flow**
```mermaid
graph TD
    subgraph "Error Classification Logic [src/git.ts:143-162]"
        RAW_ERR["Raw Error String"]
        
        IS_AUTH{"isAuthFailure(message)?"}
        IS_SSO{"isGitHubSsoAuthError(message)?"}
        
        RAW_ERR --> IS_AUTH
        IS_AUTH -->|Yes| IS_SSO
        IS_AUTH -->|No| ERR_GENERIC["GitCloneError<br/>(Generic)"]
        
        IS_SSO -->|Yes| MSG_SSO["SAML SSO Failure"]
        IS_SSO -->|No| MSG_AUTH["Standard Auth Failure"]
    end
    
    MSG_SSO -->|Throw| GIT_CLONE_ERROR["GitCloneError"]
    MSG_AUTH -->|Throw| GIT_CLONE_ERROR
```

**Sources:** [src/git.ts:86-97](), [src/git.ts:143-162]()

---

## Temporary Directory Management

### Lifecycle and Cleanup

The lifecycle of a temporary directory is managed to prevent disk clutter.

| Phase | Responsibility | Code Location |
|-------|----------------|---------------|
| **Allocation** | Create `skills-XXXXXX` in `os.tmpdir()` | [src/git.ts:3](), [src/git.ts:207](), [src/download-source.ts:2]() |
| **Utilization** | `git clone` or archive extraction target | [src/git.ts:210](), [src/download-source.ts:134]() |
| **Reset** | Clear directory between fallback attempts via `resetTempDir` | [src/git.ts:247-250]() |
| **Cleanup** | Recursive removal via `rm` | [src/git.ts:3](), [src/git.ts:300](), [src/download-source.ts:2]() |

**Sources:** [src/git.ts:3](), [src/git.ts:207](), [src/git.ts:210](), [src/git.ts:247-250](), [src/git.ts:300](), [src/download-source.ts:2](), [src/download-source.ts:134]()

---

## Configuration Constants

| Constant | Default Value | Purpose |
|----------|-------|---------|
| `DEFAULT_CLONE_TIMEOUT_MS` | `300,000` (5m) | Default limit for cloning operations [src/git.ts:9](). |
| `CLONE_TIMEOUT_MS` | Env or Default | Resolved timeout value via `SKILLS_CLONE_TIMEOUT_MS` [src/git.ts:11-16](). |
| `ALLOWED_GIT_PROTOCOLS` | `'https:http:ssh:git:file'` | Protocols allowed for Git operations [src/git.ts:10](). |
| `DEFAULT_EXTRACT_MAX_FILES` | `1000` | Maximum number of files allowed in an archive [src/download-source.ts:12](). |
| `FETCH_TIMEOUT_MS` | `30,000` (30s) | Timeout for archive/file downloads [src/download-source.ts:13](). |
| `GIT_TERMINAL_PROMPT` | `'0'` | Disables interactive credential prompts [src/git.ts:238](). |

**Sources:** [src/git.ts:9-16](), [src/git.ts:10](), [src/git.ts:238](), [src/download-source.ts:12-13]()

---

# Page: Skill Lock File System

# Skill Lock File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/local-lock.ts](src/local-lock.ts)
- [src/skill-lock.test.ts](src/skill-lock.test.ts)
- [src/skill-lock.ts](src/skill-lock.ts)
- [tests/blob-fetch-tree-auth.test.ts](tests/blob-fetch-tree-auth.test.ts)
- [tests/install.test.ts](tests/install.test.ts)
- [tests/local-lock.test.ts](tests/local-lock.test.ts)

</details>



This document describes the lock file system used to track installed skills, their versions, and metadata. The system manages both a global lock file for user-level installations and a local lock file for project-level tracking and synchronization.

## Overview

The skill lock file system provides persistent state management across CLI sessions and enables version tracking for update detection and project restoration.

- **Global lock file**: Located at `~/.agents/.skill-lock.json` (or `$XDG_STATE_HOME/skills/.skill-lock.json`), tracks skills installed at the user level. [src/skill-lock.ts:67-73]()
- **Local lock file**: Located at `skills-lock.json` in the project directory, tracks project-specific skills and is intended to be checked into version control. [src/local-lock.ts:5-6]()

The lock files use versioned schemas to manage migrations and ensure compatibility as the CLI evolves. If a lock file with an older version is detected, the system wipes the existing file and starts fresh to ensure data integrity with the current schema. [src/skill-lock.ts:94-96](), [src/local-lock.ts:86-88]()

Sources: [src/skill-lock.ts:8-9](), [src/skill-lock.ts:67-73](), [src/local-lock.ts:5-6](), [src/local-lock.ts:74-100]()

## Global Lock File (User Scope)

The global lock file tracks all skills installed with the `--global` flag. It primarily supports update detection for remote sources like GitHub by storing a `skillFolderHash`.

### Global Schema and Versioning
The global lock is currently at **Version 3**, which introduced `skillFolderHash` support using GitHub tree SHAs. [src/skill-lock.ts:8]()

**Global Lock Structure**
```mermaid
classDiagram
    class "SkillLockFile" {
        +number version
        +Record~string, SkillLockEntry~ skills
        +DismissedPrompts dismissed
        +string[] lastSelectedAgents
    }
    class "SkillLockEntry" {
        +string source
        +string sourceType
        +string sourceUrl
        +string ref
        +string skillPath
        +string skillFolderHash
        +string installedAt
        +string updatedAt
        +string pluginName
        +string sourceBaseUrl
        +string wellKnownDigest
    }
    class "DismissedPrompts" {
        +boolean findSkillsPrompt
    }
    "SkillLockFile" "1" *-- "n" "SkillLockEntry" : "contains"
    "SkillLockFile" "1" *-- "1" "DismissedPrompts" : "tracks"
```

**SkillLockEntry Fields:**
| Field | Description |
|-------|-------------|
| `source` | Normalized identifier (e.g., "owner/repo"). [src/skill-lock.ts:15]() |
| `sourceType` | The provider (e.g., "github", "local"). [src/skill-lock.ts:17]() |
| `skillFolderHash` | GitHub tree SHA for the skill folder. Changes if any file inside changes. [src/skill-lock.ts:29]() |
| `installedAt` / `updatedAt` | ISO timestamps for lifecycle tracking. [src/skill-lock.ts:31-33]() |

Sources: [src/skill-lock.ts:13-60]()

### GitHub Tree SHA Integration
For GitHub-sourced skills, the CLI uses the GitHub Trees API to fetch a recursive tree of the repository. It extracts the SHA for the specific skill folder to detect updates without downloading the entire repository. [src/skill-lock.ts:162-172]()

1. **Token Resolution**: `getGitHubToken()` checks `GITHUB_TOKEN` or `GH_TOKEN`. [src/skill-lock.ts:139-148]()
2. **API Call**: `fetchSkillFolderHash` uses `fetchRepoTree` (imported from `blob.ts`) to fetch the repository structure recursively. [src/skill-lock.ts:168-169]()
3. **Extraction**: `getSkillFolderHashFromTree` (in `blob.ts`) finds the entry where the path matches the skill folder and extracts its SHA. [src/skill-lock.ts:171]()

Sources: [src/skill-lock.ts:139-148](), [src/skill-lock.ts:162-172]()

## Local Lock File (Project Scope)

The local lock file (`skills-lock.json`) is designed for project-level tracking, specifically for skills synchronized from `node_modules` or local paths, as well as remote skills intended for team sharing.

### Design Principles
The local lock is intentionally minimal to reduce merge conflicts in multi-developer environments:
- **No Timestamps**: Fields like `installedAt` are omitted because they change on every install, causing unnecessary diffs. [src/local-lock.ts:11-14]()
- **Deterministic Output**: Skills are sorted alphabetically by name before being written to disk to ensure consistent file ordering. [src/local-lock.ts:111-112]()
- **Content-Based Hashing**: Uses a SHA-256 hash of actual file contents on disk rather than remote API metadata. [src/local-lock.ts:33-37]()
- **Subagent Support**: Tracks specific subagent targets for Eve installations. [src/local-lock.ts:39-44]()

Sources: [src/local-lock.ts:11-46](), [src/local-lock.ts:106-123]()

### Local Content Hashing
The `computeSkillFolderHash(skillDir)` function generates a unique fingerprint for a local skill:
1. Recursively collects all files in the skill directory via `collectFiles`. [src/local-lock.ts:146-147]()
2. Skips `.git` and `node_modules` directories within skill folders. [src/local-lock.ts:175]()
3. Sorts files by relative path for determinism. [src/local-lock.ts:150]()
4. Updates a SHA-256 hash with both the **relative path** (to detect renames) and the **file content**. [src/local-lock.ts:152-157]()

Sources: [src/local-lock.ts:145-184]()

## Implementation and Data Flow

The following diagrams map the Natural Language concepts of "Project Restoration" and "Update Checking" to the internal Code Entities that handle the lock files.

**Project Restoration and Sync Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["Restore project skills"]
        ["Sync from node_modules"]
    end

    subgraph "CodeEntitySpace"
        "runInstallFromLock() in src/install.ts"
        "readLocalLock() in src/local-lock.ts"
        "computeSkillFolderHash() in src/local-lock.ts"
        "addSkillToLocalLock() in src/local-lock.ts"
    end

    ["Restore project skills"] --> "runInstallFromLock() in src/install.ts"
    "runInstallFromLock() in src/install.ts" --> "readLocalLock() in src/local-lock.ts"
    ["Sync from node_modules"] --> "computeSkillFolderHash() in src/local-lock.ts"
    "computeSkillFolderHash() in src/local-lock.ts" --> "addSkillToLocalLock() in src/local-lock.ts"
```

**Update Detection Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["Check for remote updates"]
        ["Update installed skill"]
    end

    subgraph "CodeEntitySpace"
        "runCheck() in src/check.ts"
        "readSkillLock() in src/skill-lock.ts"
        "fetchSkillFolderHash() in src/skill-lock.ts"
        "addSkillToLock() in src/skill-lock.ts"
    end

    ["Check for remote updates"] --> "runCheck() in src/check.ts"
    "runCheck() in src/check.ts" --> "readSkillLock() in src/skill-lock.ts"
    "runCheck() in src/check.ts" --> "fetchSkillFolderHash() in src/skill-lock.ts"
    ["Update installed skill"] --> "addSkillToLock() in src/skill-lock.ts"
```

Sources: [src/skill-lock.ts:80-103](), [src/skill-lock.ts:162-172](), [src/local-lock.ts:74-100](), [src/local-lock.ts:145-160]()

### Interaction between Commands and Lock Files

| Command | Primary Lock File | Key Logic |
|---------|-------------------|-----------|
| `add` | Global or Local | Adds/updates entries via `addSkillToLock` or `addSkillToLocalLock`. [src/skill-lock.ts:177-193](), [src/local-lock.ts:189-197]() |
| `check` | Global | Compares `skillFolderHash` in lock with fresh hash from `fetchSkillFolderHash`. [src/skill-lock.ts:162-172]() |
| `experimental_install` | Local | Reads `skills-lock.json` via `readLocalLock` to restore environment. [src/local-lock.ts:74-100]() |
| `experimental_sync` | Local | Scans `node_modules`, computes local hashes via `computeSkillFolderHash`, and updates the local lock. [src/local-lock.ts:145-160]() |
| `remove` | Global or Local | Deletes keys from the skills record via `removeSkillFromLock` or `removeSkillFromLocalLock`. [src/skill-lock.ts:198-208](), [src/local-lock.ts:202-212]() |

Sources: [src/skill-lock.ts:162-208](), [src/local-lock.ts:145-212]()

## XDG Base Directory Compliance

The global lock file follows the XDG Base Directory specification for cross-platform consistency. It prefers `$XDG_STATE_HOME` if defined, otherwise falling back to the standard `.agents` directory in the user's home. [src/skill-lock.ts:67-73]()

This ensures that the lock file remains aligned with the directory structure used by modern agents and CLI tools that respect XDG conventions.

Sources: [src/skill-lock.ts:67-73]()

---

# Page: Interactive Prompts

# Interactive Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/add-prompt.test.ts](src/add-prompt.test.ts)
- [src/prompts/search-multiselect.ts](src/prompts/search-multiselect.ts)
- [src/sync.ts](src/sync.ts)
- [tests/search-multiselect-render.test.ts](tests/search-multiselect-render.test.ts)
- [tests/search-multiselect-visual-rows.test.ts](tests/search-multiselect-visual-rows.test.ts)

</details>



This document covers the interactive prompt system that provides user input interfaces throughout the skills CLI. The system enables searchable multi-select prompts with keyboard navigation, filtering, and visual feedback.

For information about the CLI command dispatch mechanism, see [5.3 CLI Dispatcher](). For details on the add command workflow, see [4.1 add / install]().

## Overview and Purpose

The interactive prompt system provides rich terminal-based user interfaces for selecting agents, skills, and other options during CLI operations. The core implementation is `searchMultiselect`, a reusable prompt component that combines search filtering with multi-selection capabilities.

The system handles:
- Real-time search filtering of long item lists [src/prompts/search-multiselect.ts:277-290]()
- Multi-item selection with keyboard navigation [src/prompts/search-multiselect.ts:247-275]()
- Locked sections for always-selected items (e.g., universal agents) [src/prompts/search-multiselect.ts:36-37]()
- Terminal rendering with colored output and visual indicators [src/prompts/search-multiselect.ts:54-62]()
- Grouped item navigation with collapsible headings [src/prompts/search-multiselect.ts:199-204]()
- Smart visual row counting to handle soft-wrapping in various terminal widths [src/prompts/search-multiselect.ts:128-146]()
- Fixed-height detail panes for displaying item descriptions without UI jumping [src/prompts/search-multiselect.ts:162-197]()

Sources: [src/prompts/search-multiselect.ts:1-291]()

## Core Type System

The prompt system defines interfaces for configuration and data flow:

| Interface | Purpose | Key Fields |
|-----------|---------|------------|
| `SearchItem<T>` | Individual selectable item | `value: T`, `label: string`, `group?: string`, `detail?: string` [src/prompts/search-multiselect.ts:13-21]() |
| `LockedSection<T>` | Always-selected items section | `title: string`, `items: SearchItem<T>[]`, `hiddenCount?` [src/prompts/search-multiselect.ts:23-27]() |
| `SearchMultiselectOptions<T>` | Prompt configuration | `message`, `items`, `maxVisible`, `initialSelected`, `selectGroups`, `showDetail` [src/prompts/search-multiselect.ts:29-50]() |
| `SearchEntry<T>` | Internal representation of a row | `type: 'item'` or `type: 'group'` [src/prompts/search-multiselect.ts:52-55]() |

The generic type `T` allows type-safe values (typically `AgentType` or skill identifiers) while maintaining flexible display labels.

**Return Type**: The `searchMultiselect` function returns `Promise<T[] | symbol>`, where the symbol represents cancellation via `cancelSymbol` [src/prompts/search-multiselect.ts:66]().

Sources: [src/prompts/search-multiselect.ts:13-66]()

## Function Architecture

The following diagram illustrates the interaction between the prompt components and the CLI's agent selection logic.

### "Prompt System and Agent Selection Flow"
```mermaid
graph TD
    subgraph "Public API"
        SM["searchMultiselect&lt;T&gt;()<br/>src/prompts/search-multiselect.ts"]
        PFA["promptForAgents()<br/>src/add.ts"]
    end
    
    subgraph "Internal State"
        STATE["State Variables<br/>query: string<br/>cursor: number<br/>selected: Set&lt;T&gt;<br/>collapsedGroups: Set&lt;string&gt;"]
        LOCKED["lockedValues: T[]<br/>Always included"]
    end
    
    subgraph "Helper Functions"
        FILTER["filter()<br/>Match query against items"]
        BSE["buildSearchEntries()<br/>src/prompts/search-multiselect.ts<br/>Flatten groups and items"]
        TSE["toggleSearchEntry()<br/>src/prompts/search-multiselect.ts<br/>Handle group/item selection"]
        RENDER["render(state)<br/>Draw UI to stdout"]
        FDL["formatDetailLines()<br/>src/prompts/search-multiselect.ts<br/>Wrap and truncate detail pane"]
    end
    
    subgraph "Event Handling"
        KPH["keypressHandler()<br/>Process keyboard input"]
        RL["readline.Interface<br/>Terminal input"]
    end
    
    SM --> STATE
    SM --> RL
    SM --> RENDER
    
    RL --> KPH
    
    KPH --> FILTER
    KPH --> TSE
    KPH --> RENDER
    
    RENDER --> BSE
    RENDER --> FDL
    
    PFA --> SM
    PFA --> |"getLastSelectedAgents"<br/>src/skill-lock.ts|LOCK["Skill Lock File System"]
    PFA --> |"saveSelectedAgents"<br/>src/skill-lock.ts|LOCK
```

Sources: [src/prompts/search-multiselect.ts:199-291](), [src/add-prompt.test.ts:17-103]()

## Terminal Interface Management

The prompt system interacts directly with the terminal using Node.js `readline` and raw mode input handling.

### Visual Row Counting and Wrapping
To prevent UI flickering and ensure the terminal is cleared correctly, the system calculates physical rows occupied by text:
- `approxStringWidth`: Estimates display cells by checking Unicode code points, handling CJK double-width characters [src/prompts/search-multiselect.ts:70-123]().
- `visualRowsForLine`: Calculates physical rows after soft-wrapping using `stripVTControlCharacters` to ignore ANSI codes [src/prompts/search-multiselect.ts:128-133]().
- `countVisualRowsForLines`: Sums physical rows for a block of text based on `process.stdout.columns` [src/prompts/search-multiselect.ts:138-146]().

### Detail Pane Formatting
The `formatDetailLines` function ensures that item descriptions fit within a fixed-height pane [src/prompts/search-multiselect.ts:162-197](). It wraps text to the terminal width and truncates with an ellipsis if the description exceeds `maxLines` [src/prompts/search-multiselect.ts:190-193]().

Sources: [src/prompts/search-multiselect.ts:70-197](), [tests/search-multiselect-visual-rows.test.ts:13-58]()

## Search and Filtering System

### "Filtering Logic and Input Propagation"
```mermaid
flowchart LR
    subgraph "User Input"
        KEYS["Keyboard Input<br/>Character keys"]
        QUERY["query variable<br/>Accumulated string"]
    end
    
    subgraph "Filter Logic"
        FILTFN["filter(item, q)<br/>Case-insensitive matching"]
    end
    
    subgraph "Matching Targets"
        LABEL["SearchItem.label"]
        HINT["SearchItem.hint"]
        GROUP["SearchItem.group"]
    end
    
    subgraph "Display Update"
        CURSOR["cursor = 0<br/>Reset to top"]
        RENDER["render()<br/>Redraw UI"]
    end
    
    KEYS --> QUERY
    QUERY --> FILTFN
    
    FILTFN --> LABEL
    FILTFN --> HINT
    FILTFN --> GROUP
    
    QUERY --> CURSOR
    CURSOR --> RENDER
```

The filtering mechanism performs case-insensitive substring matching against `label`, `hint`, and `group` fields. The filter is applied reactively as the user types, with the cursor resetting to position 0 after each filter update [src/prompts/search-multiselect.ts:279](), [src/prompts/search-multiselect.ts:287]().

Sources: [src/prompts/search-multiselect.ts:277-290]()

## Group Navigation and Selection

The prompt supports hierarchical display through `SearchEntry`. Items with the same `group` property are clustered together [src/prompts/search-multiselect.ts:200-205]().

- **Collapsible Groups**: Groups can be collapsed to hide member items while keeping the heading visible [src/prompts/search-multiselect.ts:203](), [tests/search-multiselect-visual-rows.test.ts:94-113]().
- **Group Selection**: If `selectGroups` is enabled, toggling a group heading selects or deselects all items within that group [src/prompts/search-multiselect.ts:219-228](), [tests/search-multiselect-visual-rows.test.ts:115-130]().

Sources: [src/prompts/search-multiselect.ts:199-232](), [tests/search-multiselect-visual-rows.test.ts:59-131]()

## Rendering System

### Visual Symbol Definitions

The prompt uses `picocolors` for styled output with consistent visual indicators:

| Symbol | Constant | Unicode | Usage |
|--------|----------|---------|-------|
| Active step | `S_STEP_ACTIVE` | ◆ (green) | Active prompt state [src/prompts/search-multiselect.ts:56]() |
| Submit step | `S_STEP_SUBMIT` | ◇ (green) | Successful submission [src/prompts/search-multiselect.ts:58]() |
| Cancel step | `S_STEP_CANCEL` | ■ (red) | Cancelled prompt [src/prompts/search-multiselect.ts:57]() |
| Radio active | `S_RADIO_ACTIVE` | ● (green) | Selected item [src/prompts/search-multiselect.ts:59]() |
| Radio inactive | `S_RADIO_INACTIVE` | ○ (dim) | Unselected item [src/prompts/search-multiselect.ts:60]() |
| Locked checkbox| `S_CHECKBOX_LOCKED`| ✓ (green) | Locked item prefix [src/prompts/search-multiselect.ts:61]() |
| Bar | `S_BAR` | │ (dim) | Left margin [src/prompts/search-multiselect.ts:63]() |
| Bar horizontal | `S_BAR_H` | ─ (dim) | Section separator [src/prompts/search-multiselect.ts:64]() |

Sources: [src/prompts/search-multiselect.ts:56-64]()

## Integration with Add Command

### Agent Selection Workflow

The `promptForAgents` function (tested in `add-prompt.test.ts`) wraps `searchMultiselect` for agent selection during skill installation.

**Default Selection Logic**:
1. Attempt to load `lastSelectedAgents` from history via `skillLock.getLastSelectedAgents()` [src/add-prompt.test.ts:30]().
2. If history exists, filter out invalid agents [src/add-prompt.test.ts:56-67]().
3. If no history exists or all historical agents are invalid, fall back to defaults (e.g., `claude-code`, `opencode`) [src/add-prompt.test.ts:29-41](), [src/add-prompt.test.ts:69-82]().
4. Upon successful selection, the choices are persisted via `skillLock.saveSelectedAgents()` [src/add-prompt.test.ts:84-91]().

Sources: [src/add-prompt.test.ts:1-103]()

---

# Page: Update and Version Tracking

# Update and Version Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/update-source.test.ts](src/update-source.test.ts)
- [src/update-source.ts](src/update-source.ts)
- [src/update.ts](src/update.ts)
- [tests/update.test.ts](tests/update.test.ts)
- [tests/wellknown-update.test.ts](tests/wellknown-update.test.ts)

</details>



The Update Management System enables detection and application of skill updates using content-addressable version tracking. The system uses GitHub tree SHAs (folder hashes) for Git-based sources and cryptographic digests for well-known endpoints to identify when skill content changes.

## Purpose and Scope

This document covers:
- Version tracking mechanism using GitHub tree SHAs and Well-Known digests.
- Lock file integration for update management via `SkillLockEntry` and `LocalSkillLockEntry`.
- The `check` command workflow for detecting available updates.
- The `update` command workflow for applying updates via re-installation.
- Source string construction for updates using `buildUpdateInstallSource` and `buildLocalUpdateSource`.
- Cleanup of orphaned skills during the update process.

## Architecture Overview

The update management system interacts with the global lock file (`.skill-lock.json`), the project lock file (`skills-lock.json`), the GitHub Trees API, and Well-Known skill providers.

### Update System Data Flow

```mermaid
graph TB
    subgraph "CLI Commands"
        CheckCmd["runCheck()<br/>(src/cli.ts)"]
        UpdateCmd["runUpdate()<br/>(src/update.ts)"]
    end
    
    subgraph "Lock File Layer"
        ReadLock["readSkillLock()<br/>(src/skill-lock.ts:80-103)"]
        WriteLock["writeSkillLock()<br/>(src/skill-lock.ts:109-118)"]
        LockFile[".skill-lock.json"]
        LocalLock["readLocalLock()<br/>(src/local-lock.ts:27-46)"]
    end
    
    subgraph "Version Tracking"
        FetchHash["fetchSkillFolderHash()<br/>(src/skill-lock.ts:192-202)"]
        WKDigest["computeWellKnownSkillDigest()<br/>(src/providers/index.ts:72-115)"]
        GitHubAPI["GitHub Trees API"]
        BlobModule["blob.ts<br/>(fetchRepoTree)"]
    end
    
    subgraph "Update Application"
        SourceBuilder["buildUpdateInstallSource()<br/>(src/update-source.ts:115-132)"]
        LocalSourceBuilder["buildLocalUpdateSource()<br/>(src/update-source.ts:140-149)"]
        Reinstall["spawnSync('npx skills add')<br/>(src/update.ts:311-311)"]
    end
    
    CheckCmd --> ReadLock
    CheckCmd --> LocalLock
    UpdateCmd --> ReadLock
    UpdateCmd --> LocalLock
    
    UpdateCmd --> SourceBuilder
    UpdateCmd --> LocalSourceBuilder
    SourceBuilder --> Reinstall
    LocalSourceBuilder --> Reinstall
    
    FetchHash --> BlobModule
    BlobModule --> GitHubAPI
    WKDigest --> WKProvider["WellKnownProvider"]
```

**Sources:** [src/skill-lock.ts:80-118](), [src/skill-lock.ts:192-202](), [src/update-source.ts:115-149](), [src/update.ts:311-311](), [src/local-lock.ts:27-46](), [src/providers/index.ts:17]()

## Version Tracking Mechanisms

### GitHub Tree SHAs
For GitHub-based skills, the system uses the Git Trees API to obtain folder-level content hashes. A tree SHA changes when any file within the skill folder changes [src/skill-lock.ts:27-31](). The `fetchSkillFolderHash()` function uses `fetchRepoTree` to get the repo structure and `getSkillFolderHashFromTree` to extract the specific folder SHA [src/skill-lock.ts:192-202]().

### Well-Known Digests
For skills served via RFC 8615 well-known endpoints, versioning is handled by `computeWellKnownSkillDigest()` [src/providers/index.ts:17]().
- **v2 Index**: Uses the `digest` field provided in the `indexEntry` [tests/wellknown-update.test.ts:83-95]().
- **v1 Index**: Computes a deterministic SHA256 hash of all file contents associated with the skill [tests/wellknown-update.test.ts:97-115]().

**Sources:** [src/skill-lock.ts:27-31](), [src/skill-lock.ts:192-202](), [src/providers/index.ts:17](), [tests/wellknown-update.test.ts:83-115]()

## Lock File Integration

The update system relies on metadata stored in lock files. Each entry tracks version information through hash fields.

### Global Lock Entry (`SkillLockEntry`)

| Field | Type | Purpose |
|-------|------|---------|
| `source` | `string` | Normalized source identifier (e.g., "owner/repo") [src/skill-lock.ts:16-17]() |
| `sourceType` | `string` | Provider type ("github", "local", "git", "well-known") [src/skill-lock.ts:18-19]() |
| `skillFolderHash` | `string` | GitHub tree SHA or Well-known digest [src/skill-lock.ts:27-31]() |

### Code Entity Association: Update Logic

```mermaid
graph LR
    subgraph "Update Source Logic (src/update-source.ts)"
        InstallSrc["buildUpdateInstallSource()<br/>(src/update-source.ts:115-132)"]
        LocalSrc["buildLocalUpdateSource()<br/>(src/update-source.ts:140-149)"]
        CloneSrc["buildLocalCloneSource()<br/>(src/update-source.ts:82-91)"]
    end
    
    subgraph "Detection (src/update.ts)"
        Scope["resolveUpdateScope()<br/>(src/update.ts:122-170)"]
        ProjectCheck["hasProjectSkills()<br/>(src/update.ts:91-117)"]
        WKCheck["checkWellKnownForUpdates()<br/>(src/update.ts:600-600)"]
    end
    
    Scope --> ProjectCheck
    InstallSrc --> Reinstall["spawnSync('npx skills add')"]
    LocalSrc --> Reinstall
```

**Sources:** [src/update-source.ts:82-149](), [src/update.ts:91-170](), [src/update.ts:600-600]()

## Update Command Workflow

The `update` command applies updates by reinstalling skills using `npx skills add`.

### Source Construction
The system must reconstruct a valid source string to pass to the `add` command.
- **Global Updates**: Uses `buildUpdateInstallSource()` [src/update-source.ts:115-132](). It appends subpaths only for supported hosts (GitHub/GitLab) to avoid producing unclonable SSH/Git URLs [src/update-source.ts:49-61]().
- **Project Updates**: Uses `buildLocalUpdateSource()` for `skills-lock.json` entries [src/update-source.ts:140-149]().

### Interactive Deletion Handling
During project updates, the system detects if a skill exists in the local lock file but is no longer present in the remote repository.
1. **Detection**: The system clones the remote repository using `buildLocalCloneSource()` [src/update-source.ts:82-91]() and runs `discoverSkills()` [tests/update.test.ts:112-115]().
2. **Prompt**: In interactive TTY sessions, the user is prompted to confirm removal of the orphaned skill [tests/update.test.ts:89-131]().
3. **Cleanup**: If confirmed, the system invokes `removeCommand()` for that specific skill [src/remove.ts:1-1](), [tests/update.test.ts:127-130]().

**Sources:** [src/update-source.ts:49-149](), [src/remove.ts:1-1](), [tests/update.test.ts:89-131]()

## Scope Resolution
The `resolveUpdateScope()` function determines whether to update project-level skills, global skills, or both [src/update.ts:122-170]().
- If `--global` or `--project` flags are provided, they are respected [src/update.ts:127-132]().
- In non-interactive modes, it defaults to `project` if project skills are detected via `hasProjectSkills()`, otherwise `global` [src/update.ts:134-136]().
- `hasProjectSkills()` checks for the existence of `skills-lock.json` or the `.agents/skills/` directory [src/update.ts:91-117]().

**Sources:** [src/update.ts:91-170]()

---

# Page: Security and Path Validation

# Security and Path Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/installer.ts](src/installer.ts)
- [src/sanitize.ts](src/sanitize.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)
- [tests/private-repo-add-security.test.ts](tests/private-repo-add-security.test.ts)
- [tests/sanitize-terminal.test.ts](tests/sanitize-terminal.test.ts)

</details>



This document describes the security mechanisms that protect against malicious skill installations and ensure safe file system operations. The skills CLI implements multiple layers of defense against path traversal attacks, validates user input, prevents terminal escape injection, and enforces privacy controls for telemetry.

For information about the overall installation workflow, see [Installation Engine](5.7). For telemetry privacy controls, see [Telemetry System](5.13).

---

## Overview of Security Architecture

The security system operates at four distinct layers:

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Input Validation** | `sanitizeName()`, `sanitizeSubpath()` | Prevent path traversal in skill names and repository subpaths |
| **Path Safety** | `isPathSafe()`, `isSubpathSafe()` | Verify resolved paths stay within expected boundaries |
| **Output Sanitization** | `stripTerminalEscapes()`, `sanitizeMetadata()` | Prevent CWE-150 (Terminal Escape Injection) from untrusted metadata |
| **Frontmatter Validation** | `parseSkillMd()` | Rejects non-string types for sensitive metadata fields |

All file system operations that accept user input go through these validation layers before execution, creating defense in depth against directory traversal and other file system attacks.

Sources: [src/installer.ts:50-65](), [src/sanitize.ts:44-65]()

---

## Path Traversal Prevention

### Filename Sanitization

The `sanitizeName()` function [src/installer.ts:61-76]() transforms potentially malicious skill names into safe filesystem identifiers:

**Natural Language to Code Entity: Sanitization Logic**
```mermaid
flowchart LR
    INPUT["User Input<br/>'../../etc/passwd'<br/>'My Skill!'<br/>'__proto__'"]
    
    LOWERCASE["toLowerCase()<br/>src/installer.ts:63"]
    
    REPLACE["Regex Replace [^a-z0-9._]+<br/>src/installer.ts:66-67"]
    
    TRIM["Trim leading/trailing<br/>dots and hyphens<br/>src/installer.ts:69-72"]
    
    LIMIT["substring(0, 255)<br/>src/installer.ts:74"]
    
    SAFE["Safe Output<br/>'etc-passwd'<br/>'my-skill'<br/>'proto'"]
    
    INPUT --> LOWERCASE
    LOWERCASE --> REPLACE
    REPLACE --> TRIM
    TRIM --> LIMIT
    LIMIT --> SAFE
```

**Sanitization Rules:**

1.  **Case normalization**: Convert to lowercase for consistency [src/installer.ts:63]().
2.  **Character whitelist**: Replace any character sequence that is NOT lowercase letters, digits, dots, or underscores with a single hyphen [src/installer.ts:66-67](). This effectively converts `../` sequences into hyphens.
3.  **Boundary cleaning**: Remove leading/trailing dots (prevents hidden files) and hyphens to ensure clean directory names [src/installer.ts:69-72]().
4.  **Length limit**: Enforce 255 character maximum (common filesystem limit) [src/installer.ts:74]().
5.  **Empty fallback**: Use `'unnamed-skill'` if sanitization produces an empty string [src/installer.ts:74]().

Sources: [src/installer.ts:61-76]()

---

### Base Directory Validation

The `isPathSafe()` function [src/installer.ts:84-89]() verifies that resolved paths remain within expected boundaries:

**Natural Language to Code Entity: Path Safety Validation**
```mermaid
flowchart TD
    INPUT["isPathSafe(basePath, targetPath)<br/>src/installer.ts:84"]
    
    NORMALIZE["normalize(resolve(path))<br/>src/installer.ts:85-86"]
    
    CHECK{"normalizedTarget.startsWith(normalizedBase + sep)<br/>OR<br/>normalizedTarget === normalizedBase<br/>src/installer.ts:88"}
    
    SAFE["return true<br/>Path is safe"]
    
    UNSAFE["return false<br/>Path traversal detected"]
    
    INPUT --> NORMALIZE
    NORMALIZE --> CHECK
    CHECK -->|Yes| SAFE
    CHECK -->|No| UNSAFE
```

**Validation Logic:**

1.  **Absolute resolution**: Both paths are resolved to absolute paths using `resolve()` [src/installer.ts:85-86]().
2.  **Normalization**: Paths are normalized to handle `..`, `.`, and redundant separators [src/installer.ts:85-86]().
3.  **Prefix check**: Target must be a child of the base directory or exactly equal to the base [src/installer.ts:88]().
4.  **Separator enforcement**: Uses platform-specific `sep` to prevent false positives where one directory name is a prefix of another [src/installer.ts:88]().

Sources: [src/installer.ts:84-89]()

---

## Terminal Escape Sanitization (CWE-150)

The CLI implements strict sanitization for all untrusted metadata (skill names, descriptions) before rendering them to the terminal. This prevents malicious `SKILL.md` files from injecting terminal escape sequences that could clear the screen, move the cursor, or hide malicious commands.

### Sanitization Logic

The `stripTerminalEscapes()` function [src/sanitize.ts:44-52]() uses several regular expressions to remove:
*   **CSI sequences**: `ESC[` sequences used for colors, cursor movement, and screen clearing [src/sanitize.ts:19]().
*   **OSC sequences**: `ESC]` sequences used for window titles and hyperlinks [src/sanitize.ts:22]().
*   **Simple escapes**: Two-byte sequences like `ESC 7` (save cursor) [src/sanitize.ts:29]().
*   **Control characters**: Raw bytes like `BEL` (\x07) or `CR` (\x0d), while preserving safe characters like `\t` and `\n` [src/sanitize.ts:36]().

The `sanitizeMetadata()` wrapper [src/sanitize.ts:61-65]() further cleans strings by collapsing newlines into spaces, ensuring that skill names and descriptions are displayed as safe, single-line text [src/sanitize.ts:63]().

Sources: [src/sanitize.ts:1-65](), [tests/sanitize-terminal.test.ts:15-150]()

---

## Subpath Validation

The `sanitizeName()` function [src/installer.ts:61-76]() is also used to sanitize subagent names for Eve, preventing path traversal when constructing the subagent's skills directory. For example, `getEveSubagentSkillsDir()` [src/installer.ts:143-146]() uses `sanitizeName()` to ensure the subagent name is safe.

```mermaid
flowchart TD
    INPUT["getEveSubagentSkillsDir(subagentName, cwd)<br/>src/installer.ts:143"]
    
    SANITIZE["sanitizeName(subagentName)<br/>src/installer.ts:145"]
    
    JOIN["join(baseDir, EVE_SUBAGENTS_DIR, sanitizedName, 'skills')<br/>src/installer.ts:145"]
    
    OUTPUT["Safe Subagent Skills Directory Path"]
    
    INPUT --> SANITIZE
    SANITIZE --> JOIN
    JOIN --> OUTPUT
```

**Validation Rules:**

1.  **Sanitization**: The `subagent` name is passed through `sanitizeName()` [src/installer.ts:145]() to remove any `../` or other malicious characters.
2.  **Path Construction**: The sanitized name is then used to construct the path within the `agent/subagents/` directory [src/installer.ts:145]().

Sources: [src/installer.ts:61-76](), [src/installer.ts:143-146](), [tests/eve-agent.test.ts:156-161]()

---

## Metadata Type Validation

The `parseSkillMd` function performs strict type checking on frontmatter values to prevent exploitation through unexpected YAML types (e.g., passing an array or object where a string is expected).

| Field | Requirement | Behavior on Failure |
|-------|-------------|---------------------|
| `name` | Must be a `string` | Returns `null` (skill ignored) |
| `description` | Must be a `string` | Returns `null` (skill ignored) |

This prevents attacks where numeric or boolean values might bypass string-based sanitization logic later in the pipeline.

Sources: [src/installer.ts:31]()

---

## Privacy and Telemetry Controls

### Private Repository Detection

To protect sensitive information, the system attempts to detect if a GitHub repository is private before sending telemetry data.

**Privacy Logic:**

1.  **API check**: Queries the GitHub API via the `gh` CLI or `fetch` to determine repository visibility.
2.  **Telemetry Opt-out**: If a repository is detected as private, or if its visibility is unknown, the CLI suppresses sensitive identifiers in telemetry requests [tests/private-repo-add-security.test.ts:130-154]().
3.  **Environment Variables**: Respects `DISABLE_TELEMETRY` and `DO_NOT_TRACK` to completely disable external pings [tests/private-repo-add-security.test.ts:84-85]().

Sources: [tests/private-repo-add-security.test.ts:109-179]()

---

## Symlink Safety Considerations

### Circular Symlink Prevention

The `cleanAndCreateDirectory()` function [src/installer.ts:193-200]() and related logic handle security and safety edge cases, specifically preventing circular references and broken links when parent directories are themselves symlinks.

**Safety Mechanisms:**

1.  **Identity check**: The `pathsOverlap()` function [src/installer.ts:91-93]() uses `isPathSafe()` to detect if two paths (e.g., canonical and agent-specific skill directories) resolve to the same physical location. This is crucial to prevent self-referential symlinks.
2.  **Pre-existing symlink cleanup**: Before creating a new directory or symlink, `cleanAndCreateDirectory()` attempts to remove any existing directory or symlink at the target path [src/installer.ts:193-200](). This ensures that if a previous installation created a problematic symlink (like a self-loop), it is removed before a new, correct installation proceeds [tests/installer-symlink.test.ts:97-126]().
3.  **Symlink target resolution**: The `resolveSymlinkTarget()` function [src/installer.ts:181-183]() correctly resolves the absolute path of a symlink's target, which is important for accurate path comparisons.

Sources: [src/installer.ts:84-93](), [src/installer.ts:181-183](), [src/installer.ts:193-200](), [tests/installer-symlink.test.ts:29-58](), [tests/installer-symlink.test.ts:97-126]()

---

## Security Best Practices

The security implementation follows these principles:

| Principle | Implementation |
|-----------|----------------|
| **Defense in Depth** | Multiple validation layers (sanitization + path safety + output cleaning). |
| **Fail Secure** | Invalid paths or unsafe subpaths throw errors immediately. |
| **Safe Defaults** | If repository privacy cannot be determined, telemetry is suppressed [tests/private-repo-add-security.test.ts:142-154](). |
| **Output Protection** | All metadata is stripped of terminal escape sequences before display [src/sanitize.ts:62](). |
| **Path Normalization** | All safety checks resolve and normalize paths to prevent `..` bypasses [src/installer.ts:85-86](). |

Sources: [src/installer.ts:61-89](), [src/sanitize.ts:44-65](), [tests/private-repo-add-security.test.ts:142-154]()

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/telemetry.ts](src/telemetry.ts)
- [tests/direct-download-add.test.ts](tests/direct-download-add.test.ts)

</details>



The Telemetry System provides anonymous usage tracking for the skills CLI to understand adoption patterns and improve the tool. It tracks installation, removal, update, and discovery operations while respecting user privacy by honoring standard opt-out environment variables and implementing non-blocking, silent failure mechanisms.

## Architecture Overview

The telemetry system operates as a non-blocking background service that collects usage metrics and security audit data. All telemetry functions are designed to fail silently to ensure user operations are never interrupted by tracking failures.

```mermaid
graph TB
    subgraph "CLI Entry Points"
        ADD["src/add.ts:runAdd"]
        REMOVE["src/remove.ts"]
        UPDATE["src/cli.ts (update logic)"]
        FIND["src/find.ts"]
        SYNC["src/sync.ts"]
    end
    
    subgraph "Telemetry Module [src/telemetry.ts]"
        TRACK["track(data: TelemetryData)"]
        SETVER["setVersion(version: string)"]
        SETAGENT["setDetectedAgent(agentName: string)"]
        AUDIT["fetchAuditData()"]
        IS_ENABLED["isEnabled()"]
        IS_CI["isCI()"]
    end
    
    subgraph "Privacy & Environment"
        ENV_VARS["DISABLE_TELEMETRY<br/>DO_NOT_TRACK"]
        CI_VARS["CI / GITHUB_ACTIONS<br/>GITLAB_CI / etc."]
    end
    
    subgraph "External Services"
        ENDPOINT["TELEMETRY_URL<br/>https://add-skill.vercel.sh/t"]
        AUDITAPI["AUDIT_URL<br/>https://add-skill.vercel.sh/audit"]
    end
    
    ADD --> TRACK
    ADD --> AUDIT
    REMOVE --> TRACK
    UPDATE --> TRACK
    FIND --> TRACK
    SYNC --> TRACK
    
    TRACK --> IS_ENABLED
    IS_ENABLED --> ENV_VARS
    TRACK --> IS_CI
    IS_CI --> CI_VARS
    
    TRACK --> ENDPOINT
    AUDIT --> AUDITAPI
    
    SETVER -.-> TRACK
    SETAGENT -.-> TRACK
```

**Sources:** [src/telemetry.ts:1-2](), [src/telemetry.ts:69-71](), [src/telemetry.ts:86-88](), [src/telemetry.ts:143-180](), [AGENTS.md:47]()

## Telemetry Events

The system defines several data structures for different event types, consolidated into the `TelemetryData` union type [src/telemetry.ts:55-60]().

| Event Type | Interface | Key Fields |
|------------|-----------|------------|
| `install` | `InstallTelemetryData` | `source`, `skills`, `agents`, `global`, `skillFiles`, `sourceType`, `metadata`, `installUrl` |
| `remove` | `RemoveTelemetryData` | `source`, `skills`, `agents`, `global`, `sourceType` |
| `update` | `UpdateTelemetryData` | `skillCount`, `successCount`, `failCount`, `scope` |
| `find` | `FindTelemetryData` | `query`, `resultCount`, `interactive` |
| `experimental_sync` | `SyncTelemetryData` | `skillCount`, `successCount`, `agents` |

```mermaid
classDiagram
    class TelemetryData {
        <<union>>
    }
    class InstallTelemetryData {
        +string event: 'install'
        +string source
        +string skills
        +string agents
        +string global?
        +string skillFiles?
        +string installUrl?
        +string metadata?
        +string sourceType?
    }
    class RemoveTelemetryData {
        +string event: 'remove'
        +string source?
        +string skills
        +string agents
        +string global?
        +string sourceType?
    }
    class UpdateTelemetryData {
        +string event: 'update'
        +string skillCount
        +string successCount
        +string failCount
        +string scope?
    }
    class FindTelemetryData {
        +string event: 'find'
        +string query
        +string resultCount
        +string interactive?
    }
    class SyncTelemetryData {
        +string event: 'experimental_sync'
        +string skillCount
        +string successCount
        +string agents
    }
    TelemetryData <|-- InstallTelemetryData
    TelemetryData <|-- RemoveTelemetryData
    TelemetryData <|-- UpdateTelemetryData
    TelemetryData <|-- FindTelemetryData
    TelemetryData <|-- SyncTelemetryData
```

**Sources:** [src/telemetry.ts:4-60]()

## Privacy and Opt-out

The system implements strict privacy controls through the `isEnabled()` function [src/telemetry.ts:86-88]().

1.  **Environment Variables**: Telemetry is disabled if `DISABLE_TELEMETRY` or `DO_NOT_TRACK` are set in the environment [src/telemetry.ts:87]().
2.  **CI Detection**: The `isCI()` function checks for common CI environment variables (e.g., `GITHUB_ACTIONS`, `GITLAB_CI`, `CIRCLECI`, `TRAVIS`, `BUILDKITE`, `JENKINS_URL`, `TEAMCITY_VERSION`) [src/telemetry.ts:73-84](). If detected, a `ci=1` flag is appended to the telemetry request [src/telemetry.ts:155-157]().

**Sources:** [src/telemetry.ts:73-88](), [src/telemetry.ts:155-157]()

## Security Audit System

The `fetchAuditData` function allows the CLI to retrieve security assessments for skills from the audit API before or during installation [src/telemetry.ts:110-137]().

### Audit Data Flow

```mermaid
sequenceDiagram
    participant CLI as "src/add.ts:runAdd"
    participant Tel as "src/telemetry.ts:fetchAuditData"
    participant API as "AUDIT_URL"

    CLI->>Tel: Request audit for (source, skillSlugs)
    Note over Tel: Start 3000ms timeout
    Tel->>API: GET /audit?source=...&skills=...
    API-->>Tel: JSON AuditResponse
    Tel-->>CLI: AuditResponse | null
```

### Implementation Details
-   **Non-blocking**: The function is designed to never block installation. It returns `null` on any error, non-ok response, or timeout [src/telemetry.ts:132-136]().
-   **Timeout**: It uses an `AbortController` to enforce a default 3000ms timeout [src/telemetry.ts:124-130]().
-   **Risk Levels**: The `PartnerAudit` interface tracks security risks categorized as `safe`, `low`, `medium`, `high`, `critical`, or `unknown` [src/telemetry.ts:96-101]().
-   **Response Structure**: The API returns an `AuditResponse` which is a record of source strings mapping to `SkillAuditData` (which itself maps skill names to `PartnerAudit` objects) [src/telemetry.ts:103-104]().

**Sources:** [src/telemetry.ts:96-137]()

## Event Dispatching

The `track()` function is the central entry point for all usage tracking [src/telemetry.ts:143-180]().

1.  **Check Enabled**: It first verifies `isEnabled()` [src/telemetry.ts:144]().
2.  **Context Enrichment**: 
    -   Appends CLI version (if set via `setVersion`) [src/telemetry.ts:150-152]().
    -   Appends detected AI agent name (if set via `setDetectedAgent`) [src/telemetry.ts:160-162]().
    -   Appends the CI flag [src/telemetry.ts:155-157]().
3.  **Parameter Serialization**: It converts the `TelemetryData` object into `URLSearchParams`, ensuring null or undefined values are excluded [src/telemetry.ts:165-169]().
4.  **Fire and Forget**: It uses a standard `fetch` call but does not `await` the result immediately. Instead, it pushes the promise to `pendingTelemetry` [src/telemetry.ts:173-176]().
5.  **Flush Mechanism**: Before the process exits, `flushTelemetry()` is called to wait for all in-flight requests to settle, with a 5000ms safety timeout [src/telemetry.ts:187-191]().

**Sources:** [src/telemetry.ts:143-191]()

## Agent Detection Integration

Telemetry is closely integrated with the agent detection system to attribute CLI usage to specific AI environments.

1.  **Automatic Detection**: During `detectAgent()`, if an agent is found, `setDetectedAgent()` is called with the agent's name [src/telemetry.ts:69-71]().
2.  **Usage in Events**: The `detectedAgentName` is included as an `agent` parameter in every outgoing telemetry request [src/telemetry.ts:160-162]().
3.  **Strong Signals**: For environments like Cursor, the system requires stronger execution signals (e.g., `CURSOR_AGENT` or `CURSOR_EXTENSION_HOST_ROLE === 'agent-exec'`) before identifying as an agent to avoid tracking regular terminal usage as agent usage.

**Sources:** [src/telemetry.ts:69-71](), [src/telemetry.ts:160-162]()

## Installation Metadata Tracking

During installation, the CLI tracks specific metadata to help maintain the ecosystem:
-   **skillFiles**: A JSON-stringified mapping of skill names to their relative paths within the source repository [src/telemetry.ts:10]().
-   **installUrl**: The user-facing URL that can be passed back to `skills add` [src/telemetry.ts:12](). This is particularly useful for well-known providers where the artifact URL might differ from the canonical installation URL [tests/direct-download-add.test.ts:199-207]().
-   **sourceType**: Identifies the origin type of the skill [src/telemetry.ts:16-21]().
    -   `github`: Standard GitHub repository sources.
    -   `raw`: Generic direct URLs to `SKILL.md` files.
    -   Provider IDs: Identifiers for specific host providers like `mintlify` or `huggingface`.
    -   `well-known`: For skills installed from well-known endpoints [tests/direct-download-add.test.ts:206]().
-   **metadata**: Caller-provided JSON attached to install events [src/telemetry.ts:14]().

**Sources:** [src/telemetry.ts:4-22](), [tests/direct-download-add.test.ts:199-207]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/registry.ts](src/providers/registry.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/providers/wellknown.ts](src/providers/wellknown.ts)
- [tests/wellknown-provider.test.ts](tests/wellknown-provider.test.ts)

</details>



The Provider System is an extensible architecture designed to handle the discovery and retrieval of skills from various remote hosts. It abstracts the complexities of different hosting platforms (e.g., GitHub, GitLab, or custom HTTP endpoints) behind a unified interface, allowing the CLI to treat all remote skill sources consistently.

## Core Interfaces

The system is built around three primary types defined in `src/providers/types.ts`.

### HostProvider
The `HostProvider` interface is the central contract for any skill source. It defines how to identify a URL, fetch content, and generate stable identifiers for telemetry [src/providers/types.ts:38-75]().

| Property / Method | Description |
| :--- | :--- |
| `id` | Unique identifier for the provider (e.g., `"github"`, `"well-known"`) [src/providers/types.ts:40-40](). |
| `displayName` | Human-readable name for the provider [src/providers/types.ts:43-43](). |
| `match(url)` | Determines if a given URL belongs to this provider [src/providers/types.ts:50-50](). |
| `fetchSkill(url)` | Fetches and parses a `SKILL.md` file into a `RemoteSkill` object [src/providers/types.ts:57-57](). |
| `toRawUrl(url)` | Converts a user-facing URL (like a UI blob page) to a direct content URL [src/providers/types.ts:65-65](). |
| `getSourceIdentifier(url)` | Returns a stable string used for grouping skills in telemetry and storage [src/providers/types.ts:74-74](). |

### RemoteSkill
This interface represents a skill that has been successfully fetched but not yet installed. It contains the parsed markdown content and metadata extracted from the frontmatter [src/providers/types.ts:5-18]().

**Sources:** [src/providers/types.ts:1-75]()

---

## Provider Registry

The `ProviderRegistry` manages the lifecycle and selection of providers. It is implemented as a singleton `registry` in `src/providers/registry.ts` [src/providers/registry.ts:3-30]().

### Registry Workflow
1.  **Registration**: Providers are added to the internal list using `register()`. The registry prevents duplicate provider IDs [src/providers/registry.ts:6-12]().
2.  **Matching**: When a user provides a URL, `findProvider(url)` iterates through registered providers and calls their `match()` method [src/providers/registry.ts:14-22]().
3.  **Dispatch**: The first provider to return `matches: true` is selected to handle the request [src/providers/registry.ts:17-19]().

### Provider Selection Sequence
This diagram illustrates how the system interacts with the `ProviderRegistry` to resolve a skill source.

**Provider Discovery Flow**
```mermaid
sequenceDiagram
    participant CLI as "src/source-parser.ts"
    participant Reg as "ProviderRegistryImpl"
    participant GH as "GitHubProvider"
    participant WK as "WellKnownProvider"

    CLI->>Reg: "findProvider(url)"
    Reg->>GH: "match(url)"
    Note over GH: "Check if hostname is github.com"
    GH-->>Reg: { "matches": false }
    
    Reg->>WK: "match(url)"
    Note over WK: "Check if HTTP(S) and not excluded"
    WK-->>Reg: { "matches": true, "sourceIdentifier": "wellknown/..." }
    
    Reg-->>CLI: "WellKnownProvider Instance"
```
**Sources:** [src/providers/registry.ts:1-51](), [src/providers/wellknown.ts:112-131](), [src/providers/types.ts:80-97]()

---

## Well-Known Provider (RFC 8615)

The `WellKnownProvider` implements a standardized way for organizations to host skills on their own domains using RFC 8615 well-known URIs [src/providers/wellknown.ts:117-131]().

### Discovery Mechanism
The provider looks for an `index.json` file at specific locations to discover available skills. It follows a fallback logic, checking preferred paths before legacy ones:
1.  **Preferred**: `.well-known/agent-skills` [src/providers/wellknown.ts:135-135]().
2.  **Legacy Fallback**: `.well-known/skills` [src/providers/wellknown.ts:135-135]().

For each path, it attempts a path-relative lookup (e.g., `https://example.com/docs/.well-known/agent-skills/index.json`) followed by a root-relative lookup if a path was present [src/providers/wellknown.ts:207-210]().

### Data Structures
The provider supports two versions of the discovery index:

| Version | Interface | Key Features |
| :--- | :--- | :--- |
| **v0.2.0** | `WellKnownIndexV2` | Uses `$schema`, supports `archive` types, and includes content `digest` for verification [src/providers/wellknown.ts:37-40](). |
| **v0.1.0** | `WellKnownIndexV1` | Legacy directory model listing explicit `files` arrays [src/providers/wellknown.ts:18-20](). |

### Security and Validation
The provider enforces strict rules during the discovery and fetch process:
*   **Hostname Exclusion**: Prevents matching known major hosts like `github.com`, `gitlab.com`, or `huggingface.co` to avoid conflict with specialized providers [src/providers/wellknown.ts:150-151]().
*   **Archive Limits**: When handling compressed artifacts, it enforces `MAX_ARCHIVE_UNPACKED_BYTES` (50MB) and `MAX_ARCHIVE_FILES` (1000) to prevent decompression bombs [src/providers/wellknown.ts:10-11]().
*   **Digest Verification**: For v0.2.0 entries, it verifies the SHA-256 digest of fetched artifacts [src/providers/wellknown.ts:50-50]().

### Update Detection
The system includes specialized logic for checking updates on well-known endpoints. `checkWellKnownForUpdates` fetches the latest index and compares skill digests [src/providers/wellknown.ts:600-600]().

*   **v2 Updates**: Direct comparison of the `digest` field in the index [src/providers/wellknown.ts:600-600]().
*   **v1 Updates**: Computed via `computeWellKnownSkillDigest`, which hashes file contents deterministically [src/providers/wellknown.ts:600-600]().

**Well-Known Provider Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        URL["Remote URL"]
        Index["Skill Index"]
        Entry["Skill Metadata"]
        Artifact["Compressed Skill"]
    end

    subgraph "Code Entity Space"
        WK_Class["WellKnownProvider"]
        WK_I2["WellKnownIndexV2"]
        WK_E2["WellKnownSkillEntryV2"]
        Match["match(url: string)"]
        Fetch["fetchIndex(baseUrl: string)"]
        Norm["normalizeIndex(rawIndex: unknown)"]
    end

    URL --> Match
    Match --> WK_Class
    Index --> WK_I2
    Entry --> WK_E2
    WK_Class --> Fetch
    Fetch --> Norm
    Norm --> WK_I2
    WK_I2 -- "contains" --> WK_E2
    WK_E2 -- "points to" --> Artifact
```

**Sources:** [src/providers/wellknown.ts:1-224](), [src/providers/types.ts:1-18](), [tests/wellknown-provider.test.ts:1-551]()

---

## Implementation Details

### Source Identifier Generation
The `getSourceIdentifier` method ensures that telemetry remains consistent. For the `WellKnownProvider`, it extracts the hostname and strips the `www.` prefix [tests/wellknown-provider.test.ts:89-112]().

### URL to Raw Conversion
Providers must implement `toRawUrl` to resolve UI-friendly links to fetchable content.
*   For `WellKnownProvider`, it defaults to the `index.json` path for the base URL [tests/wellknown-provider.test.ts:122-125]().
*   If the URL already points to a `SKILL.md`, it returns it directly [tests/wellknown-provider.test.ts:132-135]().
*   Legacy `.well-known/skills` paths are automatically converted to the preferred `agent-skills` path [tests/wellknown-provider.test.ts:142-145]().

### Registry Singleton
The system uses a singleton registry instance exported from `src/providers/registry.ts` to maintain state across the application [src/providers/registry.ts:29-30](). This registry is populated during initialization with providers like `WellKnownProvider` [src/providers/index.ts:1-17]().

**Sources:** [src/providers/wellknown.ts:100-148](), [tests/wellknown-provider.test.ts:53-160](), [src/providers/registry.ts:1-51](), [src/providers/index.ts:1-17]()

---

# Page: Blob Fast-Path

# Blob Fast-Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blob.ts](src/blob.ts)
- [tests/blob-fallback-output.test.ts](tests/blob-fallback-output.test.ts)
- [tests/blob-root-skill.test.ts](tests/blob-root-skill.test.ts)

</details>



The **Blob Fast-Path** is an optimization in the skills CLI designed to facilitate rapid skill installation from trusted repositories without requiring a full `git clone` operation [src/blob.ts:1-5](). By leveraging the GitHub Trees API and a specialized download service, the CLI can fetch only the necessary skill files and metadata, significantly reducing latency and bandwidth usage during the `add` or `install` workflows.

## Overview

The fast-path follows a tiered resolution strategy to minimize network overhead:
1.  **Discovery**: Use the GitHub Trees API to locate `SKILL.md` locations within a repository [src/blob.ts:8]().
2.  **Metadata Extraction**: Fetch the frontmatter of discovered skills via `raw.githubusercontent.com` to resolve skill names and descriptions [src/blob.ts:9]().
3.  **Content Retrieval**: Fetch a full file contents snapshot from a cached blob via the download API [src/blob.ts:10-11]().

### Trusted Owners and Repositories

The system distinguishes between repositories that use the central `skills.sh` proxy and those that self-host their blob snapshots.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `BLOB_ALLOWED_OWNERS` | A list of GitHub organizations (e.g., `vercel`, `vercel-labs`) whose repositories are permitted to use the `skills.sh` fast-path. | [src/blob.ts:444-448]() |
| `BLOB_ALLOWED_REPOS` | Specific repositories that provide their own download URLs (e.g., `zapier/connectors`). | [src/blob.ts:51-56]() |

## Data Structures

### BlobSkill
The `BlobSkill` interface extends the standard `Skill` type. Unlike a standard skill which points to a local directory, a `BlobSkill` carries its file contents in memory [src/blob.ts:37-44]().

```typescript
export interface BlobSkill extends Skill {
  /** Files from the blob snapshot */
  files: SkillSnapshotFile[];
  /** skillsComputedHash from the blob snapshot */
  snapshotHash: string;
  /** Path of the SKILL.md within the repo (e.g., "skills/react-best-practices/SKILL.md") */
  repoPath: string;
}
```
Sources: [src/blob.ts:37-44]()

## Implementation Logic

### tryBlobInstall
The primary entry point for the fast-path is `tryBlobInstall` [src/blob.ts:384](). It determines if a source is eligible for the fast-path and coordinates the fetching process.

1.  **Validation**: Checks if the repository owner is in `BLOB_ALLOWED_OWNERS` or if the repo is in `BLOB_ALLOWED_REPOS` [src/blob.ts:391-404]().
2.  **Ref-Agnostic Check**: If a specific Git `ref` (commit hash, tag, or branch) is requested, `tryBlobInstall` bypasses the blob fast-path, as blob snapshots are ref-agnostic [tests/blob-root-skill.test.ts:40-47]().
3.  **Tree Fetching**: Calls `fetchRepoTree` to get the recursive file list [src/blob.ts:407]().
4.  **Path Identification**: Uses `findSkillMdPaths` to locate all `SKILL.md` files, supporting nested structures up to a default container depth [src/blob.ts:411](), [src/blob.ts:19]()
5.  **Metadata Fetching**: For each path, it fetches the raw file content to parse the skill name and frontmatter [src/blob.ts:414-418]().
6.  **Snapshot Download**: If a skill is selected for installation, it fetches the full snapshot via `fetchSkillSnapshot` [src/blob.ts:430]().

Sources: [src/blob.ts:1-450](), [tests/blob-root-skill.test.ts:40-47]()

### GitHub Tree Auth Fallback
To avoid hitting GitHub API rate limits (60 requests/hour for unauthenticated IPs), `fetchRepoTree` implements a "lazy auth" strategy [src/blob.ts:221-228]().

1.  **Unauthenticated Attempt**: The CLI first tries to fetch the tree without a token [src/blob.ts:128-132]().
2.  **Rate Limit Detection**: If it receives a `403` with `x-ratelimit-remaining: 0`, it sets a session flag `_rateLimitedThisSession` [src/blob.ts:147-148](), [src/blob.ts:97]().
3.  **Private Repo Detection**: If it receives a `401` or `404` (GitHub's way of hiding private repos), it marks the request as `authRetryable` [src/blob.ts:151-152]().
4.  **Authenticated Retry**: Only if one of the above occurs does the CLI invoke the `getToken` callback (usually checking `process.env.GITHUB_TOKEN`) or fallback to the GitHub CLI `gh api` to retry the request [src/blob.ts:209-219]().

Sources: [src/blob.ts:97-228](), [src/skill-lock.ts:139-148]()

## System Flow Diagrams

### Natural Language to Code Entity Space: Installation Flow
This diagram maps the conceptual "Fast Installation" steps to the specific functions and API endpoints used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'skills add'"]
        CheckAuth["Check for rate limits/auth"]
        FetchMeta["Get Skill Frontmatter"]
        Download["Download File Snapshot"]
    end

    subgraph "Code Entity Space (src/blob.ts)"
        TryBlob["tryBlobInstall()"]
        FetchTree["fetchRepoTree()"]
        FindPaths["findSkillMdPaths()"]
        ToSlug["toSkillSlug()"]
        GetSnap["fetchSkillSnapshot()"]
    end

    subgraph "External APIs"
        GHTrees["api.github.com/repos/.../git/trees"]
        GHRaw["raw.githubusercontent.com"]
        BlobAPI["skills.sh/api/download"]
        GHCli["gh api (Fallback)"]
    end

    User --> TryBlob
    TryBlob --> FetchTree
    FetchTree -- "HTTP GET" --> GHTrees
    FetchTree -- "Fallback" --> GHCli
    TryBlob --> FindPaths
    FindPaths --> FetchMeta
    FetchMeta -- "HTTP GET" --> GHRaw
    TryBlob --> GetSnap
    GetSnap --> ToSlug
    ToSlug --> BlobAPI
```
Sources: [src/blob.ts:8-11](), [src/blob.ts:172-219](), [src/blob.ts:316](), [src/blob.ts:384](), [src/blob.ts:68]()

### Discovery and Depth Logic
This diagram explains how the system handles repository layouts, specifically the "bounded depth" logic.

```mermaid
graph TD
    subgraph "Repo Layouts"
        Root["/SKILL.md"]
        Flat["/skills/my-skill/SKILL.md"]
        Nested["/skills/category/my-skill/SKILL.md"]
        Deep["/skills/a/b/c/d/SKILL.md"]
    end

    subgraph "Logic (src/blob.ts)"
        Scanner["findSkillMdPaths()"]
        Filter["Depth <= DEFAULT_SKILL_CONTAINER_DEPTH Check"]
    end

    Root --> Scanner
    Flat --> Scanner
    Nested --> Scanner
    Deep --> Scanner

    Scanner --> Filter
    Filter -- "Include" --> Root
    Filter -- "Include" --> Flat
    Filter -- "Include" --> Nested
    Filter -- "Exclude (Too Deep)" --> Deep
```
Sources: [src/blob.ts:233-280](), [src/blob.ts:19]()

## Key Functions

| Function | Description |
| :--- | :--- |
| `fetchRepoTree` | Fetches the recursive tree for a GitHub repo with lazy authentication fallback. [src/blob.ts:221]() |
| `findSkillMdPaths` | Identifies `SKILL.md` locations in a `RepoTree`, supporting standard container directories. [src/blob.ts:233]() |
| `toSkillSlug` | Converts a skill name to a URL-safe slug for the download API. [src/blob.ts:68]() |
| `fetchSkillSnapshot` | Fetches the actual file contents and the `skillsComputedHash` from the blob provider. [src/blob.ts:316]() |
| `fetchSkillFolderHash` | Fetches the tree SHA for a skill folder using GitHub's Trees API for lockfile tracking. [src/skill-lock.ts:162]() |

## Root-Level Skill Handling
When a `SKILL.md` is found at the root of a repository, the system avoids downloading the entire repository snapshot. Instead, it creates a minimal `BlobSkill` containing only the root `SKILL.md` to prevent accidental installation of non-skill project files (like source code or documentation) into the agent's skills directory [tests/blob-root-skill.test.ts:40-70](). This is handled by ensuring that for root skills, the `files` array in the `BlobSkill` only contains the `SKILL.md` itself [tests/blob-root-skill.test.ts:68]().

Sources: [src/blob.ts:1-450](), [src/skill-lock.ts:151-172](), [tests/blob-root-skill.test.ts:25-107]()

## Blob Fast-Path Fallback Output
If `tryBlobInstall` fails or is unavailable (e.g., due to a specific Git ref being requested), the system silently falls back to the traditional `git clone` method [tests/blob-fallback-output.test.ts:99-104](). The user interface does not explicitly notify the user about the fallback from blob to clone. Instead, the spinner message transitions directly from "Cloning repository…" to "Repository cloned" [tests/blob-fallback-output.test.ts:109-111](). This ensures a smooth user experience without unnecessary technical details about the internal installation mechanism.

Sources: [tests/blob-fallback-output.test.ts:99-112]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



This guide provides information for developers who want to contribute to or modify the skills CLI. It covers local development setup, the build system, testing, code quality tools, and the development workflow.

For architectural details about how the system works internally, see [Architecture and Implementation](#5). For information about using the CLI as an end user, see [Getting Started](#2).

---

## Prerequisites

The skills CLI requires the following development environment:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | >= 22.20.0 | Runtime environment [package.json:144-146]() |
| pnpm | 10.17.1 | Package manager [package.json:147]() |
| Git | Any recent version | Version control and skill cloning [package.json:120-122]() |

**Sources:** [package.json:120-122](), [package.json:144-147]()

---

## Initial Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/vercel-labs/skills.git
cd skills
pnpm install
```

The `pnpm install` command will:
1. Install all dependencies listed in `package.json` [package.json:129-151]()
2. Trigger the `prepare` script via the `husky` hook setup [package.json:24]()
3. Configure Git hooks for pre-commit formatting [package.json:29-33]()

**Sources:** [package.json:24](), [package.json:29-33](), [package.json:129-151]()

---

## Development Workflow Overview

The following diagram illustrates the typical development workflow from code changes through testing to publication:

"Development Workflow"
```mermaid
flowchart TD
    subgraph "LocalDevelopment"
        ["Edit TypeScript files"] --> ["Run: pnpm dev"]
        ["Run: pnpm dev"] --> ["Execute src/cli.ts"]
        ["Edit TypeScript files"] --> ["Run: pnpm format"]
    end
    
    subgraph "PreCommit"
        ["git add files"] --> ["Husky pre-commit hook"]
        ["Husky pre-commit hook"] --> ["lint-staged"]
        ["lint-staged"] --> ["prettier --write"]
    end
    
    subgraph "TestingValidation"
        ["Run: pnpm type-check"] --> ["tsc --noEmit"]
        ["Run: pnpm test"] --> ["vitest"]
        ["Run: pnpm format:check"] --> ["prettier --check"]
    end
    
    subgraph "BuildProcess"
        ["scripts/generate-licenses.ts"] --> ["Create ThirdPartyNoticeText.txt"]
        ["obuild"] --> ["Bundle TypeScript"]
        ["Bundle TypeScript"] --> ["Output: dist/"]
        ["Bundle TypeScript"] --> ["Output: bin/cli.mjs"]
    end
    
    subgraph "Publishing"
        ["prepublishOnly hook"] --> ["pnpm build"]
        ["pnpm build"] --> ["npm publish"]
        ["pnpm build"] --> ["pnpm publish:snapshot"]
    end
```

**Sources:** [package.json:16-28](), [package.json:29-33]()

---

## Key NPM Scripts

The project defines several npm scripts for common development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `node src/cli.ts` | Execute CLI directly from source [package.json:19]() |
| `build` | `node scripts/generate-licenses.ts && obuild` | Generate licenses and bundle with `obuild` [package.json:17]() |
| `test` | `vitest` | Run test suite with `vitest` [package.json:25]() |
| `type-check` | `tsc --noEmit` | Validate TypeScript types [package.json:26]() |
| `format` | `prettier --write ...` | Format all TypeScript files [package.json:22]() |
| `format:check` | `prettier --check ...` | Check if files are formatted correctly [package.json:23]() |
| `generate-licenses` | `node scripts/generate-licenses.ts` | Generate third-party license notices [package.json:18]() |
| `prepublishOnly` | `npm run build` | Automatically build before publishing [package.json:21]() |
| `publish:snapshot` | `npm version prerelease ...` | Publish snapshot prerelease version [package.json:27]() |
| `prepare` | `husky` | Install Git hooks via `husky` [package.json:24]() |
| `exec:test` | `node scripts/execute-tests.ts` | Execute specific test runners [package.json:20]() |

**Sources:** [package.json:16-28]()

---

## Running the CLI in Development Mode

During development, use `pnpm dev` to execute the CLI directly from TypeScript source files without building:

```bash
pnpm dev add vercel-labs/agent-skills --list
pnpm dev list
pnpm dev check
```

The `dev` script targets `src/cli.ts` [package.json:19](). This approach uses Node.js to execute the source directly, bypassing the build step for faster iteration.

**Sources:** [package.json:19]()

---

## Build System Architecture

The following diagram shows how the build system transforms source files into the distributable package:

"Build Pipeline"
```mermaid
flowchart LR
    subgraph "SourceFiles"
        ["src/cli.ts"]
        ["scripts/generate-licenses.ts"]
        ["package.json"]
    end
    
    subgraph "BuildTools"
        ["scripts/generate-licenses.ts"]
        ["obuild"]
        ["tsc --noEmit"]
    end
    
    subgraph "BuildOutputs"
        ["dist/"]
        ["bin/cli.mjs"]
        ["ThirdPartyNoticeText.txt"]
    end
    
    subgraph "PackageContents"
        ["dist/"]
        ["bin/"]
        ["README.md"]
        ["ThirdPartyNoticeText.txt"]
    end

    ["src/cli.ts"] --> ["obuild"]
    ["package.json"] --> ["scripts/generate-licenses.ts"]
    ["scripts/generate-licenses.ts"] --> ["ThirdPartyNoticeText.txt"]
    ["obuild"] --> ["dist/"]
    ["obuild"] --> ["bin/cli.mjs"]
    ["src/cli.ts"] --> ["tsc --noEmit"]
```

The build process consists of two main steps:

1.  **License Generation**: The `scripts/generate-licenses.ts` script aggregates third-party license texts into `ThirdPartyNoticeText.txt` [package.json:14, 18]().
2.  **Code Bundling**: `obuild` compiles and bundles TypeScript source files into JavaScript output in `dist/` and `bin/` [package.json:17](). The binary entry point is mapped to `./bin/cli.mjs` [package.json:7-8]().

For detailed configuration, see [Build System](#6.2).

**Sources:** [package.json:6-18]()

---

## Code Quality and Pre-Commit Hooks

The project uses automated code quality tools integrated into the Git workflow:

"Pre-Commit Workflow"
```mermaid
flowchart TD
    subgraph "DeveloperActions"
        ["Edit files"] --> ["git add files"]
        ["git add files"] --> ["git commit"]
    end
    
    subgraph "HuskyHookSystem"
        ["git commit"] --> [".husky/pre-commit"]
    end
    
    subgraph "LintStaged"
        [".husky/pre-commit"] --> ["Filter staged files"]
        ["Filter staged files"] --> ["src/**/*.ts"]
        ["Filter staged files"] --> ["scripts/**/*.ts"]
        ["Filter staged files"] --> ["tests/**/*.ts"]
    end
    
    subgraph "PrettierExecution"
        ["src/**/*.ts"] --> ["prettier --write"]
        ["scripts/**/*.ts"] --> ["prettier --write"]
        ["tests/**/*.ts"] --> ["prettier --write"]
        ["prettier --write"] --> ["git add"]
    end
    
    subgraph "CommitOutcome"
        ["git add"] --> ["Commit succeeds"]
    end
```

### Husky Configuration

The `prepare` script installs Git hooks via `husky` when dependencies are installed [package.json:24](). The pre-commit hook runs `lint-staged` to format only staged files [package.json:29-33]().

### Lint-Staged Configuration

The `lint-staged` configuration in `package.json` defines which files are formatted on commit:

```json
{
  "lint-staged": {
    "src/**/*.ts": "prettier --write",
    "scripts/**/*.ts": "prettier --write",
    "tests/**/*.ts": "prettier --write"
  }
}
```

**Sources:** [package.json:29-33]()

For more details on code quality tools, see [Code Quality and Formatting](#6.4).

---

## Testing

The project uses `vitest` as its primary test runner [package.json:140]().

```bash
# Run all tests
pnpm test

# Run a specific test file
pnpm test src/test-utils.test.ts
```

The `test` script triggers `vitest` [package.json:25](). Developers can also run `type-check` to ensure type safety without full compilation using `tsc --noEmit` [package.json:26]().

### Test Utilities

The codebase provides `src/test-utils.ts` for integration testing of the CLI. Key utilities include:

*   `runCli`: Executes the CLI in an isolated environment with a temporary home directory [src/test-utils.ts:99-125]().
*   `runCliWithInput`: Similar to `runCli` but allows providing standard input for interactive prompts [src/test-utils.ts:132-156]().
*   `createIsolatedTestEnvironment`: Sets up environment variables to prevent tests from leaking into the developer's real agent configuration [src/test-utils.ts:82-97]().

The test environment specifically scrubs `AGENT_DETECTION_ENV_VARS` such as `CLAUDE_CODE`, `CURSOR_AGENT`, and `GEMINI_CLI` to ensure deterministic behavior [src/test-utils.ts:13-44]().

"CLI Testing Integration"
```mermaid
flowchart TD
    subgraph "TestRunner"
        ["vitest"] --> ["src/test-utils.test.ts"]
    end
    
    subgraph "TestUtilities"
        ["src/test-utils.test.ts"] --> ["runCli"]
        ["runCli"] --> ["createIsolatedTestEnvironment"]
        ["createIsolatedTestEnvironment"] --> ["mkdtempSync"]
        ["createIsolatedTestEnvironment"] --> ["createTestHomeEnvironment"]
    end
    
    subgraph "CLIExecution"
        ["runCli"] --> ["execFileSync"]
        ["execFileSync"] --> ["src/cli.ts"]
    end
```

For detailed testing information, see [Testing](#6.3).

**Sources:** [package.json:25-26](), [package.json:140](), [src/test-utils.ts:13-44](), [src/test-utils.ts:82-156](), [src/test-utils.test.ts:1-37]()

---

## Agent Sync Scripts

The project includes utility scripts for maintaining the consistency of the agent registry. These scripts ensure that the `package.json` keywords [package.json:34-117]() remain in sync with the agents supported by the CLI.

For details, see [Agent Sync Scripts](#6.6).

**Sources:** [package.json:34-117]()

---

## License Management

The project includes a custom license generation script to ensure compliance for bundled dependencies. It scans the project and aggregates licenses into `ThirdPartyNoticeText.txt` [package.json:14-18]().

For details, see [License Management](#6.5).

**Sources:** [package.json:14-18]()

---

## Publishing and Releases

Releases are handled via standard npm workflows, with a special snapshot script for prereleases.

```bash
# Snapshot release
pnpm publish:snapshot
```

This increments the version with a `snapshot` suffix and publishes to the snapshot tag [package.json:27](). All builds are triggered automatically via `prepublishOnly` [package.json:21]().

For detailed publishing information, see [Publishing and Releases](#6.7).

**Sources:** [package.json:21](), [package.json:27]()

---

## Project Structure and Contributing

For information on the repository layout and module organization, see [Project Structure](#6.1). Guidelines for contributing to the project, including agent requests and bug reports, can be found in [Contributing](#6.8).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)

</details>



This document describes the physical organization of the skills CLI repository, including directory layout, module organization, build artifacts, and entry points. It focuses on the file system structure and how code is organized into modules.

For information about the logical architecture and data flow between components, see [System Overview](5.1). For details on the build and compilation process, see [Build System](6.2).

---

## Overview

The repository follows a standard TypeScript CLI project structure with source files in `src/`, build scripts in `scripts/`, and compiled output in `dist/`. The project is published to npm as the `skills` package with two binary entry points: `skills` and `add-skill` [package.json:6-9]().

| Aspect | Details |
|--------|---------|
| Package Name | `skills` [package.json:2]() |
| Version | `1.7.0` [package.json:3]() |
| Language | TypeScript (compiled to ES modules) [package.json:5]() |
| Module System | ES modules (`"type": "module"`) [package.json:5]() |
| Build Tool | obuild [package.json:136]() |
| Test Framework | vitest [package.json:141]() |
| Node Version | >= 22.20.0 [package.json:145]() |
| Package Manager | pnpm@10.17.1 [package.json:147]() |

**Sources:** [package.json:1-151]()

---

## Repository Directory Structure

The repository contains several top-level directories and configuration files that define the build and development environment.

```mermaid
graph TB
    subgraph "Repository_Root"
        SRC["src/<br/>TypeScript source code"]
        SCRIPTS["scripts/<br/>Build & Utility scripts"]
        DIST["dist/<br/>Compiled output<br/>(generated)"]
        BIN["bin/<br/>Binary entry points"]
        README["README.md<br/>Documentation"]
        PKG["package.json<br/>Project manifest"]
        THIRD["ThirdPartyNoticeText.txt<br/>(generated)"]
        HUSKY[".husky/<br/>Git hooks"]
        TESTS["tests/<br/>Integration tests"]
    end
    
    SRC --> DIST
    SCRIPTS --> THIRD
    PKG --> SRC
    
    style DIST stroke-dasharray: 5 5
    style THIRD stroke-dasharray: 5 5
```

**Diagram: Repository Directory Layout**

**Sources:** [package.json:10-15](), [package.json:16-28](), [.gitignore:4-7]()

---

## Source Directory Structure

The `src/` directory contains the core logic of the CLI. It is organized into a command dispatcher (`cli.ts`), specific command handlers, and internal logic modules for skill management and agent integration.

```mermaid
graph LR
    subgraph "src_Directory"
        CLI["cli.ts<br/>Command dispatcher"]
        
        subgraph "Command_Handlers"
            ADD["add.ts<br/>Add skill logic"]
            REMOVE["remove.ts<br/>Remove skill logic"]
            LIST["list.ts<br/>List skills logic"]
            FIND["find.ts<br/>Search logic"]
            SYNC["sync.ts<br/>Sync node_modules"]
            USE["use.ts<br/>Single-use skill"]
        end
        
        subgraph "Core_Services"
            INSTALLER["installer.ts<br/>Symlink/Copy engine"]
            AGENTS_REG["agents.ts<br/>Agent definitions"]
            SKILLS_DISC["skills.ts<br/>Discovery & Parsing"]
            SOURCE_PARSER["source-parser.ts<br/>URL/Path parsing"]
            LOCK_GLOBAL["skill-lock.ts<br/>Global lock file"]
            LOCK_LOCAL["local-lock.ts<br/>Project lock file"]
        end
        
        subgraph "External_Integration"
            PROVIDERS["providers/<br/>Remote skill sources"]
            GIT["git.ts<br/>Git operations"]
            TELEMETRY["telemetry.ts<br/>Usage tracking"]
        end
    end
    
    CLI --> ADD
    CLI --> REMOVE
    CLI --> LIST
    CLI --> FIND
    CLI --> SYNC
    CLI --> USE
    
    ADD --> SOURCE_PARSER
    ADD --> INSTALLER
    LIST --> INSTALLER
    INSTALLER --> AGENTS_REG
```

**Diagram: Source Module Organization**

**Sources:** [package.json:19](), [tsconfig.json:29]()

---

## Module Categorization

The source modules are categorized by their functional role in the CLI lifecycle:

### Entry Point
| File | Purpose | Key Exports |
|------|---------|-------------|
| `src/cli.ts` | Command line argument parsing and routing to command handlers | Main execution entry point [package.json:19]() |

### Command Handlers
| File | Purpose | Key Implementation |
|------|---------|---------------|
| `src/add.ts` | Implements skill installation workflow | `runAdd()` |
| `src/remove.ts` | Implements skill removal workflow | `removeCommand()` |
| `src/list.ts` | Displays installed skills across agents | `runList()` |
| `src/find.ts` | Interactive skill search and discovery | `runFind()` |
| `src/sync.ts` | Syncs skills from `node_modules` into agent directories | `runSync()` |
| `src/use.ts` | Generate prompt for single-use skill usage | `runUse()` |

### Core Logic and Utilities
| File | Purpose | Key Components |
|------|---------|-------------|
| `src/agents.ts` | Agent definitions and detection logic | `AgentType`, `detectInstalledAgents` |
| `src/installer.ts` | Skill installation logic (symlink/copy) and discovery | `installSkillForAgent`, `listInstalledSkills` |
| `src/skills.ts` | Skill discovery and `SKILL.md` parsing | `discoverSkills`, `parseSkill` |
| `src/skill-lock.ts` | Global lock file management (`~/.agents/.skill-lock.json`) | `fetchSkillFolderHash` |
| `src/local-lock.ts` | Local project lock file management (`skills-lock.json`) | `readLocalLock`, `writeLocalLock` |
| `src/source-parser.ts` | Parse git URLs, GitHub shorthand, and local paths | `parseSource` |
| `src/providers/` | Remote skill providers (GitHub, WellKnown, etc.) | `WellKnownProvider`, `ProviderRegistry` |

**Sources:** [package.json:1-151](), [tsconfig.json:29]()

---

## Build Output Structure

The `dist/` directory is generated by `obuild` and contains the compiled JavaScript modules. The binary entry points in `bin/` wrap the compiled output.

```mermaid
graph TB
    subgraph "dist_Directory_Generated"
        INDEX["index.mjs<br/>Main bundle"]
        CHUNKS["_chunks/<br/>Code-split chunks"]
    end
    
    subgraph "bin_Directory"
        CLI_BIN["cli.mjs<br/>Node entry point"]
    end
    
    CLI_BIN --> INDEX
    INDEX --> CHUNKS
```

**Diagram: Build Output Structure**

The build process is configured to produce ES modules, and the binary entry points in `bin/` wrap the compiled output [package.json:6-11]().

**Sources:** [package.json:6-17](), [.gitignore:51-53]()

---

## Scripts Directory

The `scripts/` directory contains build-time, testing, and maintenance utilities:

| File | Purpose | When Executed |
|------|---------|---------------|
| `scripts/generate-licenses.ts` | Generates `ThirdPartyNoticeText.txt` [package.json:18]() | Pre-build, via `npm run build` [package.json:17]() |
| `scripts/execute-tests.ts` | Custom test execution utility [package.json:20]() | Via `npm run exec:test` |
| `scripts/sync-agents.ts` | Updates README and package keywords | Developer maintenance |
| `scripts/validate-agents.ts` | Validates agent definitions | Developer maintenance |

**Sources:** [package.json:17-20]()

---

## Entry Points and Binaries

The package provides two binary entry points, both mapping to the same execution logic:

```mermaid
graph LR
    CMD1["npx skills"]
    CMD2["npx add-skill"]
    
    BIN["bin/cli.mjs<br/>Node entry point"]
    
    SRC_CLI["src/cli.ts<br/>Original source"]
    
    CMD1 --> BIN
    CMD2 --> BIN
    BIN --> SRC_CLI
```

**Diagram: Binary Entry Point Resolution**

**Sources:** [package.json:6-9](), [package.json:19]()

---

## Configuration Files

### Package Metadata
The `package.json` contains a comprehensive list of keywords for agent discoverability, covering over 70 different AI agents including `aider-desk`, `claude-code`, `cursor`, `windsurf`, and `universal` [package.json:34-117]().

### TypeScript Configuration
The project uses a modern TypeScript configuration targeting `ESNext` with `bundler` module resolution and strict type checking [tsconfig.json:4-23]().

**Sources:** [package.json:34-117](), [tsconfig.json:1-31]()

---

## Git Hooks and Pre-Commit Workflow

The project uses `husky` and `lint-staged` to ensure code quality before commits are finalized.

```mermaid
graph LR
    COMMIT["git commit"]
    HUSKY[".husky/pre-commit"]
    LINT_STAGED["lint-staged"]
    
    PRETTIER["prettier --write"]
    
    COMMIT --> HUSKY
    HUSKY --> LINT_STAGED
    LINT_STAGED --> PRETTIER
```

**Diagram: Pre-Commit Workflow**

**Sources:** [package.json:24](), [package.json:29-33]()

---

## Scripts and Automation

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node scripts/generate-licenses.ts && obuild` | Full build pipeline [package.json:17]() |
| `dev` | `node src/cli.ts` | Direct execution from source [package.json:19]() |
| `test` | `vitest` | Run unit and integration tests [package.json:25]() |
| `type-check` | `tsc --noEmit` | Validate types without compiling [package.json:26]() |
| `publish:snapshot` | `npm version prerelease ... && npm publish` | CI/CD snapshot release [package.json:27]() |

**Sources:** [package.json:16-28]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.config.mjs](build.config.mjs)
- [tests/dist.test.ts](tests/dist.test.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the build system infrastructure for the skills CLI, including TypeScript compilation, bundling with `obuild`, license generation, and artifact verification. For information about testing the build output, see [6.3 Testing](). For information about code quality checks that run before build, see [6.4 Code Quality and Formatting]().

## Overview

The skills CLI uses a modern TypeScript build pipeline that transforms source code into a distributable Node.js CLI package. The build system handles license generation, TypeScript compilation, dependency bundling, and artifact verification.

*   **Build Tool**: `obuild` — A zero-config bundler for TypeScript libraries.
*   **Entry Point**: `src/cli.ts` [build.config.mjs:5-5]().
*   **Output**: `dist/` directory, specifically `bin/cli.mjs` for the executable entry.
*   **Package Manager**: pnpm.

Sources: [build.config.mjs:1-6](), [tests/dist.test.ts:10-10]()

## Build Pipeline

The build process is defined in the `package.json` scripts and involves a pre-compilation license generation step followed by the `obuild` bundling process.

### Pipeline Diagram

```mermaid
flowchart TB
    START["npm run build"]
    
    subgraph "Pre-Build Phase"
        GEN_LIC["node scripts/generate-licenses.ts"]
        LICENSE_FILE["ThirdPartyNoticeText.txt"]
    end

    subgraph "Build Phase (obuild)"
        CONFIG["Load build.config.mjs"]
        RESOLVE["Resolve entry: ./src/cli.ts"]
        BUNDLE["Bundle dependencies"]
        TRANSFORM["Transform TS to ESM"]
        OUTPUT["Output dist/"]
    end
    
    subgraph "Validation Phase (Vitest)"
        TEST["tests/dist.test.ts"]
        EXEC["execSync('pnpm build')"]
        VERIFY["Verify 'skills' in --help output"]
    end
    
    START --> GEN_LIC
    GEN_LIC --> LICENSE_FILE
    LICENSE_FILE --> CONFIG
    CONFIG --> RESOLVE
    RESOLVE --> BUNDLE
    BUNDLE --> TRANSFORM
    TRANSFORM --> OUTPUT
    
    OUTPUT --> TEST
    TEST --> EXEC
    EXEC --> VERIFY
```

**Build Pipeline Execution Flow**
The build pipeline is triggered by the `build` script. It first runs the license generation script before invoking `obuild`. The project uses `obuild` to bundle the source code starting from the CLI entry point [build.config.mjs:4-6]().

Sources: [build.config.mjs:4-6](), [tests/dist.test.ts:7-21]()

## obuild Configuration

The build configuration uses `obuild`'s `defineBuildConfig` to specify a single bundle entry point.

| Configuration Key | Value | Purpose |
| :--- | :--- | :--- |
| `entries[0].type` | `"bundle"` | Create a single bundled output file [build.config.mjs:5-5]() |
| `entries[0].input` | `"./src/cli.ts"` | Entry point for the CLI application [build.config.mjs:5-5]() |

Sources: [build.config.mjs:1-6]()

## TypeScript Compilation

The project uses TypeScript. While `obuild` handles the transformation of TS to JS during the build, the project provides a `type-check` script for manual or CI-based verification.

### TypeScript Compiler Options

The `tsconfig.json` file defines the TypeScript compilation settings. Key options include:

*   `lib`: `["ESNext"]` [tsconfig.json:4-4]() - Specifies the library files to be included in the compilation.
*   `target`: `"ESNext"` [tsconfig.json:5-5]() - Specifies the ECMAScript target version.
*   `module`: `"ESNext"` [tsconfig.json:6-6]() - Specifies the module code generation.
*   `moduleResolution`: `"bundler"` [tsconfig.json:12-12]() - Configures module resolution strategy for bundlers.
*   `noEmit`: `true` [tsconfig.json:15-15]() - Prevents TypeScript from emitting JavaScript files, as bundling is handled by `obuild`.
*   `strict`: `true` [tsconfig.json:19-19]() - Enables all strict type-checking options.
*   `skipLibCheck`: `true` [tsconfig.json:20-20]() - Skips type checking of declaration files.

Sources: [tsconfig.json:1-31]()

### Build-to-Code Entity Mapping

```mermaid
flowchart LR
    subgraph "Source Space"
        CLI_TS["src/cli.ts"]
        TSCONFIG["tsconfig.json"]
        GEN_LIC_SCRIPT["scripts/generate-licenses.ts"]
    end

    subgraph "Build System Space"
        OBUILD_BIN["obuild (binary)"]
        BUILD_CONF["build.config.mjs"]
        TSC_CHECK["tsc --noEmit"]
    end

    subgraph "Artifact Space"
        CLI_MJS["bin/cli.mjs"]
        LICENSE_NOTICE["ThirdPartyNoticeText.txt"]
    end

    CLI_TS -- "input" --> OBUILD_BIN
    TSCONFIG -- "configures" --> TSC_CHECK
    GEN_LIC_SCRIPT -- "generates" --> LICENSE_NOTICE
    BUILD_CONF -- "configures" --> OBUILD_BIN
    OBUILD_BIN -- "emits to" --> CLI_MJS
```

Sources: [build.config.mjs:1-6](), [tsconfig.json:1-31]()

## Build Validation

The build output is validated by a dedicated test suite `tests/dist.test.ts` to ensure the bundled artifact is functional and correctly exposed via the binary path.

### Validation Logic

| Step | Implementation | Purpose |
| :--- | :--- | :--- |
| **Build** | `execSync('pnpm build', { cwd: rootDir, stdio: 'pipe' })` [tests/dist.test.ts:10-10]() | Verifies the full build pipeline completes successfully. |
| **Execution** | `node bin/cli.mjs --help` [tests/dist.test.ts:13-17]() | Verifies the bundled CLI can be executed by Node.js. |
| **Verification** | `expect(result).toContain('skills')` [tests/dist.test.ts:19-19]() | Confirms the CLI produces expected output, indicating successful execution. |

Sources: [tests/dist.test.ts:1-21]()

## Dependency Management

The project uses **pnpm**.

### Core Build Dependencies

*   **obuild**: The primary bundler.
*   **typescript**: Used for type definitions and static analysis.
*   **@types/node**: Provides types for Node.js APIs.

### License Management
The build system incorporates third-party material. A `ThirdPartyNoticeText.txt` file is generated and maintained to document licenses for components. This is updated via `npm run generate-licenses`.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/execute-tests.ts](scripts/execute-tests.ts)
- [src/add.test.ts](src/add.test.ts)
- [src/test-utils.test.ts](src/test-utils.test.ts)
- [src/test-utils.ts](src/test-utils.ts)

</details>



This page documents the test suite for the skills CLI, including the test framework configuration, test organization, test execution, and coverage areas. The test suite uses **vitest** to verify CLI commands, URL parsing logic, installation behavior, and path calculation correctness.

For information about the build system and compilation, see [6.2 Build System](). For information about code quality tooling, see [6.4 Code Quality and Formatting]().

---

## Test Framework

The skills CLI uses **vitest** as its primary testing framework [src/add.test.ts:1](). Vitest is configured to provide a fast testing environment with native TypeScript support. The project also utilizes GitHub Actions for Continuous Integration, running tests across multiple Operating Systems (Ubuntu, Windows) and Node.js versions (22, 24, 26) [.github/workflows/ci.yml:12-19]().

**Key Configuration:**

| Aspect | Value | Location |
|--------|-------|----------|
| Test Runner | vitest | [src/add.test.ts:1]() |
| CI Pipeline | GitHub Actions | [.github/workflows/ci.yml:1]() |
| Agent Validation | scripts/validate-agents.ts | [.github/workflows/agents.yml:36]() |

**Sources:** [src/add.test.ts:1](), [.github/workflows/ci.yml:1-45](), [.github/workflows/agents.yml:36]()

---

## Test Organization

Tests are organized into two main categories: unit/integration tests located in `src/` (alongside the code) and system/path tests in the `tests/` directory.

### Test Structure and Mapping

```mermaid
graph TB
    subgraph "Test Files"
        ADD_TEST["src/add.test.ts<br/>Installation & Local Path logic"]
        TEST_UTILS_TEST["src/test-utils.test.ts<br/>Env isolation verification"]
    end

    subgraph "Code Entities Space"
        CLI_TS["src/cli.ts<br/>Entry point"]
        ADD_TS["src/add.ts<br/>addCommand()"]
        TEST_UTILS["src/test-utils.ts<br/>runCli()"]
    end

    ADD_TEST -. "tests" .-> ADD_TS
    ADD_TEST -. "imports" .-> TEST_UTILS
    TEST_UTILS -. "spawns" .-> CLI_TS
    TEST_UTILS_TEST -. "verifies" .-> TEST_UTILS
```

**Sources:** [src/add.test.ts:1-12](), [src/test-utils.ts:1-9](), [src/test-utils.test.ts:1-5]()

---

## CLI Integration Testing

The codebase utilizes a robust set of utilities in `src/test-utils.ts` to perform integration testing by spawning the CLI as a child process.

### Environment Isolation
To ensure tests are deterministic, `createIsolatedTestEnvironment` creates a temporary directory for `HOME` and `XDG` base directories [src/test-utils.ts:82-97](). It also strips existing agent-related environment variables (like `CLAUDE_CODE` or `CURSOR_AGENT`) to prevent the host machine's environment from leaking into the test [src/test-utils.ts:13-44]().

### Key Test Utilities
- `runCli(args, cwd, env, timeout)`: Executes the CLI using `spawnSync` against the entry point at `src/cli.ts` [src/test-utils.ts:99-125]().
- `runCliWithInput(args, input, cwd)`: Allows testing interactive prompts by providing `stdin` input [src/test-utils.ts:130-156]().
- `stripAnsi(str)`: Removes ANSI escape codes for clean assertions [src/test-utils.ts:46-48]().
- `stripLogo(str)`: Removes the ASCII art banner from output [src/test-utils.ts:50-56]().

### Command Coverage (Add Command)
The `add.test.ts` file covers various scenarios for the `add` command:
- **Validation**: Verifies errors when missing arguments [src/add.test.ts:56-61]() or providing non-existent local paths [src/add.test.ts:63-67]().
- **Special Cases**: Tests specific handling for "notion" source, requiring the `ntn` CLI [src/add.test.ts:69-84]().
- **Discovery**: Tests the `--list` functionality for local paths [src/add.test.ts:86-107]() and scenarios where no skills are found [src/add.test.ts:109-114]().
- **Local Installation**: Verifies local path installation with the `-y` flag and specific agents like `claude-code` [src/add.test.ts:116-141]().
- **Symlink Creation**: Ensures correct project symlink creation for explicitly selected non-universal agents [src/add.test.ts:143-173]().
- **Skipped Symlinks**: Reports skipped project symlinks for automatically selected agents when the project directory is not found [src/add.test.ts:175-205]().
- **JSON Output**: Verifies that automatically skipped agents are omitted from JSON install results [src/add.test.ts:207-214]().

**Sources:** [src/test-utils.ts:1-156](), [src/add.test.ts:34-214](), [src/test-utils.test.ts:4-37]()

---

## Custom Test Runner

The project includes a specialized test execution script `scripts/execute-tests.ts`. This script provides a way to run tests outside of the standard `vitest` environment, specifically for `.test.ts` files that are intended to be executed directly by `node`.

### Key Features
- **Test Discovery**: Recursively searches the `tests/` directory for any file ending in `.test.ts` [scripts/execute-tests.ts:46-62]().
- **Filtering**: Supports a `--filter` or `-f` flag to run a subset of tests matching a regex pattern [scripts/execute-tests.ts:27-33]().
- **Process Isolation**: Each test file is executed in its own process via `spawn`, ensuring that global state in one test does not affect others [scripts/execute-tests.ts:64-74]().

**Sources:** [scripts/execute-tests.ts:1-116]()

---

# Page: Code Quality and Formatting

# Code Quality and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.prettierrc](.prettierrc)
- [package.json](package.json)

</details>



## Purpose and Scope

This document describes the code quality and formatting infrastructure used in the `skills` CLI project. It covers the specific Prettier configuration for automatic code formatting, the Husky-based pre-commit workflow that enforces standards, and the `lint-staged` configuration for incremental file checking. This system ensures that all contributions maintain a consistent style and pass basic quality gates before entering the version control history.

---

## Formatting Tools Overview

The project utilizes a standard modern JavaScript toolchain to automate code style enforcement. The project explicitly defines its formatting rules to ensure consistency across the distributed agent skills ecosystem.

### Tool Configuration

| Tool | Version | Purpose | Configuration Location |
|------|---------|---------|------------------------|
| `prettier` | `^3.8.1` | Code formatting | [.prettierrc:1-7]() |
| `husky` | `^9.1.7` | Git hooks management | [package.json:24](), [package.json:134]() |
| `lint-staged` | `^16.2.7` | Staged file processing | [package.json:29-33](), [package.json:135]() |

**Sources:** [package.json:24](), [package.json:29-33](), [package.json:134-138](), [.prettierrc:1-7](), [.husky/pre-commit:1]()

---

## Prettier Configuration

The project uses a dedicated `.prettierrc` file to define specific formatting rules. This ensures that all developers, regardless of their local editor settings, produce identical code structures.

### Formatting Rules

The following rules are enforced across the codebase:

| Rule | Value | Description |
|------|-------|-------------|
| `semi` | `true` | Print semicolons at the ends of statements. |
| `singleQuote` | `true` | Use single quotes instead of double quotes. |
| `trailingComma` | `"es5"` | Trailing commas where valid in ES5 (objects, arrays, etc.). |
| `printWidth` | `100` | The line length that the printer will wrap on. |
| `tabWidth` | `2` | Number of spaces per indentation level. |

**Sources:** [.prettierrc:1-7]()

### Manual Formatting Commands

The `package.json` provides scripts for manual execution and verification:

| Script | Command | Purpose |
|--------|---------|---------|
| `format` | `prettier --write "src/**/*.ts" "scripts/**/*.ts"` | Reformat all source and script files. |
| `format:check` | `prettier --check "src/**/*.ts" "scripts/**/*.ts"` | Verify formatting without modifying files. |

**Sources:** [package.json:22-23]()

---

## Pre-commit Workflow Architecture

The pre-commit workflow is designed to be "invisible" to the developer until a commit is attempted. It intercepts the `git commit` command to ensure only "clean" code is committed.

### Workflow Logic: From Command to Code

The following diagram maps the natural language "Pre-commit Workflow" to the specific code entities and files that implement it.

Title: Pre-commit Workflow Execution
```mermaid
flowchart TD
    subgraph "Git_Lifecycle"
        COMMIT["git commit"]
    end

    subgraph "Husky_Layer"
        HOOK[".husky/pre-commit"]
        PREPARE["'prepare': 'husky'"]
    end

    subgraph "Lint-Staged_Layer"
        LINT_STAGED_EXEC["pnpm lint-staged"]
        CONFIG["package.json: 'lint-staged' section"]
    end

    subgraph "Formatting_Engine"
        PRETTIER_BIN["prettier --write"]
        RULES[".prettierrc"]
    end

    COMMIT --> HOOK
    HOOK --> LINT_STAGED_EXEC
    LINT_STAGED_EXEC --> CONFIG
    CONFIG -->|"matches src/**/*.ts"| PRETTIER_BIN
    PRETTIER_BIN --> RULES
    PREPARE -.->|"installs"| HOOK
```

**Sources:** [.husky/pre-commit:1](), [package.json:24](), [package.json:29-33](), [.prettierrc:1-7]()

---

## Husky and lint-staged Implementation

### Husky Hook
The Husky configuration is minimal. The pre-commit hook simply delegates the work to `lint-staged` using `pnpm`.

*   **File**: `.husky/pre-commit`
*   **Command**: `pnpm lint-staged` [[.husky/pre-commit:1]()]

The hook is initialized via the `prepare` script in `package.json` [[package.json:24]()].

### lint-staged Configuration
The `lint-staged` block in `package.json` maps file patterns to the Prettier execution. It is configured to target three specific areas of the repository:

1.  `src/**/*.ts`: Core logic and CLI implementation [[package.json:30]()].
2.  `scripts/**/*.ts`: Build scripts and utility tools [[package.json:31]()].
3.  `tests/**/*.ts`: The test suite [[package.json:32]()].

For each match, it runs `prettier --write`, which automatically fixes formatting issues and re-stages the files.

**Sources:** [package.json:29-33]()

---

## Code Quality Enforcement Flow

The quality gate ensures that code is not only formatted but also type-safe before it reaches a production-ready state (like publishing).

### System Quality Gates

This diagram bridges the conceptual "Quality Gates" to the actual `scripts` defined in `package.json`.

Title: Code Quality Pipeline
```mermaid
flowchart LR
    subgraph "Gate_1_Formatting_Pre-commit"
        direction TB
        LS["lint-staged"]
        P["prettier --write"]
        LS --> P
    end

    subgraph "Gate_2_Type_Safety_Manual_CI"
        TC["'type-check'"]
        TSC["tsc --noEmit"]
        TC --> TSC
    end

    subgraph "Gate_3_Production_Pre-publish"
        PP["'prepublishOnly'"]
        BUILD["'build'"]
        PP --> BUILD
    end

    P -.->|"Passes to"| TC
    TSC -.->|"Required for"| PP
```

### TypeScript Verification
The `type-check` script [[package.json:26]()] runs `tsc --noEmit`. This is a critical quality check that performs full static analysis of the TypeScript code without generating output files, ensuring that refactors haven't introduced type regressions.

### Build Verification
The `prepublishOnly` script [[package.json:21]()] triggers the `build` script [[package.json:17]()]. This build process includes running `scripts/generate-licenses.ts` and `obuild` to ensure the package is valid and includes all necessary legal notices (like `ThirdPartyNoticeText.txt`) before distribution [[package.json:14-17]()].

**Sources:** [package.json:14-17](), [package.json:21-27](), [package.json:29-33]()

---

## Developer Workflow Integration

### Standard Cycle
1.  **Preparation**: On initial `pnpm install`, the `prepare` script [[package.json:24]()] sets up Husky.
2.  **Development**: Developer writes code in `src/`.
3.  **Staging**: Developer runs `git add src/cli.ts`.
4.  **Commit**: Developer runs `git commit -m "feat: update cli dispatcher"`.
5.  **Execution**: 
    *   Husky triggers `.husky/pre-commit` [[.husky/pre-commit:1]()].
    *   `lint-staged` identifies `src/cli.ts` as a match [[package.json:30]()].
    *   `prettier --write` is executed on the file using rules from `.prettierrc`.
    *   The file is re-added to the git index.
6.  **Completion**: The commit is created with perfectly formatted code.

### Bypassing Checks
While discouraged, the check can be bypassed using the `--no-verify` flag:
`git commit -m "quick fix" --no-verify`

**Sources:** [.husky/pre-commit:1](), [package.json:24](), [package.json:29-33]()

---

# Page: License Management

# License Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [ThirdPartyNoticeText.txt](ThirdPartyNoticeText.txt)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/generate-licenses.ts](scripts/generate-licenses.ts)
- [src/frontmatter.ts](src/frontmatter.ts)

</details>



This document describes the automated license management system that ensures compliance with third-party dependency licenses. The system generates `ThirdPartyNoticeText.txt` containing license notices for all bundled dependencies included in the distributed CLI package.

---

## Overview

The skills CLI bundles several third-party dependencies directly into the distributed binary to ensure a self-contained executable. To comply with open-source licenses, the project includes an automated system that:

1.  Identifies all bundled dependencies at build time.
2.  Extracts their license information and text from `node_modules`.
3.  Generates a consolidated `ThirdPartyNoticeText.txt` file.
4.  Provides fallback license text for standard MIT and ISC licenses if the source file is missing.

The license generation script `scripts/generate-licenses.ts` runs to ensure the notice file is always up-to-date with the current dependency tree.

**Sources:** [scripts/generate-licenses.ts:1-147](), [ThirdPartyNoticeText.txt:1-117]()

---

## License Generation Pipeline

The following diagram illustrates the flow from dependency discovery via `license-checker` to the final notice file generation.

### Pipeline Flow: Code to Artifact
```mermaid
flowchart TD
    subgraph "Execution Context"
        START["main()"]
        CMD["npx license-checker --json"]
    end
    
    subgraph "Logic: scripts/generate-licenses.ts"
        BUNDLED["BUNDLED_PACKAGES Array"]
        PARSE["JSON.parse(output)"]
        FILTER{"isBundled?"}
        GET_TEXT["getLicenseText(pkgPath)"]
        FALLBACK{"Text Found?"}
        GEN_MIT["Generate MIT Fallback"]
        GEN_ISC["Generate ISC Fallback"]
    end
    
    subgraph "FileSystem"
        NODE_MODS["/node_modules/"]
        NOTICE["ThirdPartyNoticeText.txt"]
    end

    START --> CMD
    CMD --> PARSE
    PARSE --> FILTER
    BUNDLED -.-> FILTER
    FILTER -- "Match" --> GET_TEXT
    GET_TEXT -- "Read from" --> NODE_MODS
    GET_TEXT --> FALLBACK
    FALLBACK -- "No" --> GEN_MIT
    FALLBACK -- "No" --> GEN_ISC
    FALLBACK -- "Yes" --> BUILD["Build Lines Array"]
    GEN_MIT --> BUILD
    GEN_ISC --> BUILD
    BUILD --> NOTICE
```

**Sources:** [scripts/generate-licenses.ts:41-147](), [scripts/generate-licenses.ts:30-39]()

---

## Bundled Dependencies

The `BUNDLED_PACKAGES` constant in `scripts/generate-licenses.ts` defines which dependencies are compiled into the final CLI binary and therefore require inclusion in the third-party notice.

| Package | Purpose | License |
|---------|---------|---------|
| `@clack/prompts` | Interactive CLI prompts | MIT |
| `@clack/core` | Core prompt functionality | MIT |
| `picocolors` | Terminal color output | ISC |
| `yaml` | YAML parsing and frontmatter | ISC |
| `simple-git` | Git operations | MIT |
| `xdg-basedir` | XDG directory paths | MIT |
| `sisteransi` | ANSI terminal codes | MIT |
| `is-unicode-supported` | Unicode detection | MIT |

**Sources:** [scripts/generate-licenses.ts:12-21](), [ThirdPartyNoticeText.txt:11-116](), [src/frontmatter.ts:1-16](), [pnpm-lock.yaml:15-53]()

---

## Implementation Details

### Dependency Data Structures

The script utilizes a `LicenseInfo` interface to map the JSON output from the `license-checker` tool to internal logic.

```typescript
interface LicenseInfo {
  licenses: string;
  repository?: string;
  publisher?: string;
  licenseFile?: string;
}
```

**Sources:** [scripts/generate-licenses.ts:23-28]()

### Key Functions

#### `getLicenseText(pkgPath: string): string`
Defined at [scripts/generate-licenses.ts:30-39](), this function performs a case-insensitive search for common license filenames within a package's directory in `node_modules`. It checks for:
- `LICENSE`
- `LICENSE.md`
- `LICENSE.txt`
- `license`
- `license.md`

#### `main()`
The execution logic at [scripts/generate-licenses.ts:41-147]() follows these steps:
1.  **CWD Validation**: Skips generation if no `package.json` is found in the current working directory to avoid errors during certain `npx` execution contexts [scripts/generate-licenses.ts:45-51]().
2.  **Data Acquisition**: Calls `execSync('npx license-checker --json')` to retrieve metadata for every dependency in the tree [scripts/generate-licenses.ts:54]().
3.  **Filtering**: Iterates through the results and matches package names against `BUNDLED_PACKAGES` using regex to strip version strings [scripts/generate-licenses.ts:72-79]().
4.  **Content Extraction**: Attempts to read the file from disk using `getLicenseText` [scripts/generate-licenses.ts:83]().
5.  **Fallback Logic**: If `licenseText` is empty, the script checks the `info.licenses` string. If it matches "MIT" or "ISC", it appends a hardcoded template of the respective license [scripts/generate-licenses.ts:97-133]().
6.  **Persistence**: Joins the accumulated lines and writes to `ThirdPartyNoticeText.txt` [scripts/generate-licenses.ts:142-143]().

**Sources:** [scripts/generate-licenses.ts:30-147]()

---

## Output Format

The generated `ThirdPartyNoticeText.txt` file uses a specific visual structure to separate package entries, as seen in the final artifact.

### Artifact Structure Diagram
```mermaid
graph TD
    subgraph "ThirdPartyNoticeText.txt Structure"
        HEADER["File Header: Skills CLI ThirdPartyNotices"]
        SEP1["Separator: ================ (80 chars)"]
        PKG["Package: name@version"]
        LIC_TYPE["License: SPDX Identifier"]
        REPO["Repository: URL"]
        SEP2["Separator: ---------------- (80 chars)"]
        BODY["Full License Text / Fallback Text"]
        FOOTER["File Footer: */"]
    end

    HEADER --> SEP1
    SEP1 --> PKG
    PKG --> LIC_TYPE
    LIC_TYPE --> REPO
    REPO --> SEP2
    SEP2 --> BODY
    BODY --> FOOTER
```

**Sources:** [scripts/generate-licenses.ts:57-140](), [ThirdPartyNoticeText.txt:1-117]()

### Example Entry
```text
================================================================================
Package: picocolors@1.1.1
License: ISC
Repository: https://github.com/alexeyraspopov/picocolors
--------------------------------------------------------------------------------

ISC License

Copyright (c) 2021-2024 Oleksii Raspopov, Kostiantyn Denysov, Anton Verinov
...
```

**Sources:** [ThirdPartyNoticeText.txt:28-48]()

---

# Page: Agent Sync Scripts

# Agent Sync Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agents.yml](.github/workflows/agents.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/sync-agents.ts](scripts/sync-agents.ts)
- [scripts/validate-agents.ts](scripts/validate-agents.ts)
- [tests/skill-path.test.ts](tests/skill-path.test.ts)

</details>



The skills repository utilizes developer utilities to maintain consistency between the source code's agent registry and the project's documentation and metadata. These scripts ensure that when a new agent is added to the system, the `README.md`, `package.json`, and internal validations are updated automatically.

## 1. Sync Agents Script (`sync-agents.ts`)

The `scripts/sync-agents.ts` utility is a maintenance script that synchronizes the state of the `agents` registry defined in the source code with external files. It acts as a bridge between the **Code Entity Space** (the `AgentConfig` objects) and the **Documentation Space** (Markdown files).

### Implementation Details
The script reads the central agent registry from `src/agents.ts` [scripts/sync-agents.ts:6-6]() and performs the following transformations:

*   **README Update**: It identifies specific HTML comment markers (e.g., `<!-- agent-list:start -->`) in `README.md` and replaces the content between them with dynamically generated text [scripts/sync-agents.ts:86-97]().
*   **Agent Table Generation**: It groups agents by their installation paths to create a comprehensive "Supported Agents" table. It uses a `Map` where the key is a combination of `skillsDir` and `globalSkillsDir` to ensure agents sharing the same configuration are grouped together [scripts/sync-agents.ts:22-62]().
*   **Skill Discovery Paths**: It generates a list of directories the CLI searches for skills, including standard paths like `skills/`, `.curated/`, and `.experimental/`, as well as unique agent-specific directories [scripts/sync-agents.ts:64-78]().
*   **Package Metadata**: It extracts agent keys to populate the `keywords` field in `package.json`, improving searchability and SEO for the published package [scripts/sync-agents.ts:110-113]().

### Data Flow: Code to Documentation
The following diagram illustrates how the `agents` object in the source code propagates through the sync script to update various project artifacts.

**Registry Synchronization Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["src/agents.ts: agents registry"]
    end

    subgraph "Script Logic (sync-agents.ts)"
        B["generateAgentList()"]
        C["generateAvailableAgentsTable()"]
        D["generateKeywords()"]
        E["generateSkillDiscoveryPaths()"]
    end

    subgraph "Project Artifacts"
        F["README.md"]
        G["package.json"]
    end

    A --> B
    A --> C
    A --> D
    A --> E

    B -->|"replaceSection('agent-list')"| F
    C -->|"replaceSection('supported-agents')"| F
    E -->|"replaceSection('skill-discovery')"| F
    D -->|"pkg.keywords"| G
```
**Sources:** [scripts/sync-agents.ts:6-16](), [scripts/sync-agents.ts:22-62](), [scripts/sync-agents.ts:80-84](), [scripts/sync-agents.ts:100-113]()

---

## 2. Validate Agents Script (`validate-agents.ts`)

The `scripts/validate-agents.ts` utility serves as a CI-gate to ensure that the agent registry does not contain conflicting or redundant configurations.

### Key Validation Logic
*   **Duplicate Display Names**: The script iterates through the registry and ensures that every `displayName` is unique (case-insensitive) [scripts/validate-agents.ts:23-39](). This prevents user confusion in interactive CLI prompts where agents are selected by name.
*   **Duplicate Skill Directories**: It contains logic to check if multiple agents are targeting the same `skillsDir` or `globalSkillsDir` [scripts/validate-agents.ts:55-85](). While currently disabled in the main execution flow [scripts/validate-agents.ts:90-91](), the implementation remains available for manual auditing. It normalizes global paths by replacing the user's home directory with `~` to ensure consistent comparison across environments [scripts/validate-agents.ts:65-65]().

### Validation Workflow
This diagram maps the validation functions to the specific properties of the `AgentConfig` they verify.

**Agent Validation Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Registry["agents registry (src/agents.ts)"]
        Config["AgentConfig object"]
    end

    subgraph "Validation Logic (validate-agents.ts)"
        V1["checkDuplicateDisplayNames()"]
        V2["checkDuplicateSkillsDirs()"]
    end

    Registry -->|"Iterates keys"| Config
    Config -->|"Validates .displayName"| V1
    Config -->|"Validates .skillsDir"| V2
    Config -->|"Validates .globalSkillsDir"| V2

    V1 -->|"process.exit(1) if fails"| Exit["CLI Result"]
    V2 -.->|"Currently Optional"| Exit
```
**Sources:** [scripts/validate-agents.ts:4-6](), [scripts/validate-agents.ts:23-39](), [scripts/validate-agents.ts:55-85](), [scripts/validate-agents.ts:93-98]()

---

## 3. Automation and CI Integration

The synchronization and validation processes are automated via GitHub Actions to ensure the repository remains in a valid state.

*   **Validation**: The `Agents CI` workflow runs `scripts/validate-agents.ts` on every pull request that modifies `src/agents.ts` [.github/workflows/agents.yml:3-10]().
*   **Synchronization**: If the validation passes and the changes are pushed to the `main` branch, the `sync-agents` job executes `scripts/sync-agents.ts` [.github/workflows/agents.yml:38-59]().
*   **Auto-Commit**: The workflow automatically commits and pushes updates to `README.md` and `package.json` using a `github-actions[bot]` identity if changes are detected [.github/workflows/agents.yml:61-68]().

**Sources:** [.github/workflows/agents.yml:1-68]()

---

## 4. Key Functions Reference

### sync-agents.ts

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `generateAvailableAgentsTable` | Creates the Markdown table for the README. | Groups agents by path keys (`skillsDir\|globalSkillsDir`) to avoid redundant rows [scripts/sync-agents.ts:22-62](). |
| `generateSkillDiscoveryPaths` | Lists directories where the CLI looks for skills. | Combines standard paths (e.g., `skills/`) with agent-specific directories [scripts/sync-agents.ts:64-78](). |
| `replaceSection` | Injects content into Markdown. | Uses Regex to find `<!-- marker:start -->` and `<!-- marker:end -->` [scripts/sync-agents.ts:86-97](). |
| `generateKeywords` | Extracts SEO keywords for `package.json`. | Combines base keywords like `cli` and `ai-agents` with all keys from the `agents` registry [scripts/sync-agents.ts:80-84](). |

### validate-agents.ts

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `checkDuplicateDisplayNames` | Ensures UX consistency. | Maps lowercased names to arrays of keys; errors if any array length > 1 [scripts/validate-agents.ts:23-39](). |
| `checkDuplicateSkillsDirs` | Detects path collisions. | Normalizes global paths by replacing the home directory with `~` before comparison [scripts/validate-agents.ts:65-71](). |

**Sources:** [scripts/sync-agents.ts:22-97](), [scripts/validate-agents.ts:23-85]()

---

# Page: Publishing and Releases

# Publishing and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/RELEASE_TEMPLATE.md](.github/RELEASE_TEMPLATE.md)
- [.github/workflows/agents.yml](.github/workflows/agents.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [scripts/sync-agents.ts](scripts/sync-agents.ts)
- [scripts/validate-agents.ts](scripts/validate-agents.ts)
- [tests/skill-path.test.ts](tests/skill-path.test.ts)

</details>



This document describes the automated publishing and release process for the skills CLI. It covers the GitHub Actions workflows, CI/CD pipeline, security measures such as GPG signing, and the automated synchronization of agent metadata.

---

## Release Pipeline Overview

The release process is fully automated via GitHub Actions. It handles build verification, version bumping, GPG-signed commits, npm publication with provenance, and GitHub Release creation.

### Code to Release Flow

The following diagram illustrates the relationship between code changes and the automated release entities, specifically highlighting the interaction between GitHub Actions and the repository's configuration files.

"Release Pipeline Architecture"
```mermaid
graph TD
    subgraph "Development_Space"
        PR["Pull_Request"]
        MERGE["Merge_to_main"]
    end

    subgraph "CI_CD_Pipeline_[.github/workflows/publish.yml]"
        CHECK["Checkout_&_Build"]
        BUMP_TYPE{"workflow_dispatch[bump]"}
        GPG["GPG_Signing_[quuu/ghaction-import-gpg]"]
        VERSION["npm_version_bump"]
        NPM_PUB["npm_publish_--provenance"]
        GH_REL["gh_release_create"]
    end

    subgraph "Metadata_Sync_[.github/workflows/agents.yml]"
        VAL["scripts/validate-agents.ts"]
        SYNC["scripts/sync-agents.ts"]
        COMMIT["Commit_README_&_package.json"]
    end

    PR -->|triggers| VAL
    MERGE -->|triggers| CHECK
    CHECK --> BUMP_TYPE
    BUMP_TYPE -->|patch/minor| GPG
    GPG --> VERSION
    VERSION --> NPM_PUB
    NPM_PUB --> GH_REL
    MERGE -->|triggers| SYNC
    SYNC --> COMMIT
```

**Sources:** [.github/workflows/publish.yml:1-13](), [.github/workflows/agents.yml:1-11](), [.github/workflows/ci.yml:1-11]()

---

## Continuous Integration (CI)

Every pull request and push to the `main` branch triggers a comprehensive suite of checks to ensure code quality before any release can occur.

### Automated Checks
The `CI` workflow runs on both `ubuntu-latest` and `windows-latest` to ensure cross-platform compatibility [[.github/workflows/ci.yml:17-19]]().

1.  **Build & Type Check**: Runs `pnpm build` which verifies TypeScript compilation and build integrity [[.github/workflows/ci.yml:37-38]](). A dedicated `typecheck` job also runs `pnpm type-check` [[.github/workflows/ci.yml:47-67]]().
2.  **Linting**: Runs `pnpm format:check` (Prettier) on Linux to ensure code style consistency [[.github/workflows/ci.yml:40-42]]().
3.  **Unit Tests**: Executes the full test suite via `pnpm test` [[.github/workflows/ci.yml:44-45]]().

### Path Logic Testing
Specialized tests verify cross-platform path handling, which is critical for telemetry and release integrity. The `calculateRelativePath` function is tested against both Unix and Windows path styles to ensure that skill file paths are correctly normalized relative to the repository root [[tests/skill-path.test.ts:15-36]]().

**Sources:** [.github/workflows/ci.yml:13-67](), [tests/skill-path.test.ts:38-138]()

---

## Automated Versioning and Publishing

The `Publish` workflow [[.github/workflows/publish.yml:1-1]]() is a manual trigger process (`workflow_dispatch`) that manages the transition from code to a live npm package.

### Manual Version Control
Unlike fully automated systems, this pipeline requires a maintainer to specify the bump type via the GitHub Actions UI [[.github/workflows/publish.yml:4-13]]().

| Option | Description | Result |
| :--- | :--- | :--- |
| `patch` | Bug fixes and minor changes | Bumps the third digit (e.g., 1.5.11) |
| `minor` | New features or agent additions | Bumps the second digit (e.g., 1.6.0) |

### Security and Publication Steps
1.  **GPG Signing**: The workflow imports a private GPG key to sign the version bump commits and tags, ensuring the authenticity of the release [[.github/workflows/publish.yml:45-57]]().
2.  **Reset Generated Files**: It explicitly resets `ThirdPartyNoticeText.txt` before bumping to ensure the commit only contains version changes [[.github/workflows/publish.yml:58-60]]().
3.  **Version Bump**: Executes `npm version ${{ inputs.bump }}` which updates `package.json` and creates a signed git tag [[.github/workflows/publish.yml:62-64]]().
4.  **NPM Publish**: Publishes to the registry using `--provenance` (linking the package to the source CI run) and `--access public` [[.github/workflows/publish.yml:71-73]]().

**Sources:** [.github/workflows/publish.yml:4-73]()

---

## Release Generation

Once the package is published to npm, the workflow automatically generates a GitHub Release with a dynamic changelog [[.github/workflows/publish.yml:75-76]]().

### Changelog Construction
The release notes are dynamically built using the GitHub CLI (`gh`):
1.  **Tag Discovery**: Identifies the previous tag to determine the range of changes [[.github/workflows/publish.yml:81-86]]().
2.  **PR Aggregation**: Fetches merged Pull Requests since the last release, including titles, numbers, and authors [[.github/workflows/publish.yml:89-93]]().
3.  **Template Injection**: Formats the PRs and contributors and injects them into `.github/RELEASE_TEMPLATE.md` using `envsubst` [[.github/workflows/publish.yml:95-100]]().
4.  **Release Creation**: Creates the GitHub release using the generated notes file [[.github/workflows/publish.yml:102-102]]().

**Sources:** [.github/workflows/publish.yml:78-104](), [.github/RELEASE_TEMPLATE.md:1-7]()

---

## Agent Metadata Synchronization

The CLI maintains a list of supported agents in `src/agents.ts`. The documentation and package keywords must stay in sync with this registry.

### Validation and Sync Workflow
The `Agents CI` workflow monitors changes specifically to `src/agents.ts` [[.github/workflows/agents.yml:3-10]]().

1.  **Validation**: Runs `node scripts/validate-agents.ts` to ensure registry integrity [[.github/workflows/agents.yml:35-36]](). The `scripts/validate-agents.ts` script checks for duplicate `displayName` values among agents [[scripts/validate-agents.ts:23-39]](). It also contains commented-out logic for checking duplicate `skillsDir` and `globalSkillsDir` values [[scripts/validate-agents.ts:55-85]]().
2.  **Synchronization**: Runs `pnpm exec node scripts/sync-agents.ts` to update external metadata [[.github/workflows/agents.yml:58-59]]().
    *   **README Update**: The `scripts/sync-agents.ts` script updates sections in `README.md` such as the agent list, agent names, supported agents table, and skill discovery paths [[scripts/sync-agents.ts:102-105]]().
    *   **Package Keywords**: It also updates the `keywords` array in `package.json` by calling `generateKeywords()` [[scripts/sync-agents.ts:80-84](), [scripts/sync-agents.ts:111-112]]().
3.  **Automated Commit**: If changes are detected in `README.md` or `package.json`, the `github-actions[bot]` commits and pushes them back to `main` [[.github/workflows/agents.yml:61-66]]().

### Metadata Sync Logic

"Code Entities for Metadata Sync"
```mermaid
classDiagram
    class SyncScript["scripts/sync-agents.ts"] {
        +generateAgentList()
        +generateAgentNames()
        +generateAvailableAgentsTable()
        +generateSkillDiscoveryPaths()
        +generateKeywords()
        +replaceSection()
        +main()
    }
    class ValidateScript["scripts/validate-agents.ts"] {
        +checkDuplicateDisplayNames()
        +checkDuplicateSkillsDirs()
    }
    class AgentsRegistry["src/agents.ts"] {
        +agents: Record~string, AgentConfig~
    }

    SyncScript --> AgentsRegistry : "imports from"
    ValidateScript --> AgentsRegistry : "imports from"
    SyncScript ..> README_md : "writes to"
    SyncScript ..> package_json : "updates keywords"
```

**Sources:** [.github/workflows/agents.yml:17-68](), [scripts/sync-agents.ts:1-116](), [scripts/validate-agents.ts:1-98]()

---

## Snapshot Releases

The repository supports snapshot versions for rapid testing and verification of new features.

### Snapshot Workflow Implementation
Snapshots are triggered manually using the `publish:snapshot` script defined in `package.json` [[package.json:27-27]]().

| Step | Command | Description |
| :--- | :--- | :--- |
| **Version Update** | `npm version prerelease --preid=snapshot --no-git-tag-version` | Updates version to a snapshot format (e.g., `1.5.22-snapshot.0`) without creating a git tag [[package.json:27-27]](). |
| **Publish** | `npm publish --tag snapshot` | Publishes the package to npm under the `snapshot` dist-tag [[package.json:27-27]](). |

This allows users to install the latest unreleased changes via `npm install skills@snapshot`.

**Sources:** [package.json:27-27]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent-request.yml](.github/ISSUE_TEMPLATE/agent-request.yml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [AGENTS.md](AGENTS.md)
- [src/telemetry.ts](src/telemetry.ts)
- [tests/direct-download-add.test.ts](tests/direct-download-add.test.ts)

</details>



This document provides guidelines for contributing to the `skills` CLI project. It covers the contribution process, development environment setup, code standards, testing requirements, and the specific workflows for submitting bug reports, feature requests, and new agent support.

The `skills` CLI is the central tool for the open agent skills ecosystem, and community contributions are essential for expanding its compatibility with new AI coding agents and skill providers.

---

## Getting Started

### Fork and Clone

Fork the repository at [https://github.com/vercel-labs/skills](https://github.com/vercel-labs/skills) and clone your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/skills.git
cd skills
```

### Install Dependencies

The project uses **pnpm** as its package manager. Install dependencies:

```bash
pnpm install
```

### Verify Setup

Test that your environment is working:

```bash
# Run type checking
pnpm type-check

# Run tests
pnpm test

# Run the CLI in development mode
pnpm dev --help
```

The `pnpm dev` command allows you to run the CLI directly from TypeScript source files [AGENTS.md:117-121]().

---

## Development Workflow

The following diagram illustrates the lifecycle of a contribution, from local development to pull request submission.

"Contribution Lifecycle"
```mermaid
flowchart TB
    subgraph "LocalDevelopment"
        [FORK]["Fork Repository"] --> [CLONE]["git clone"]
        [CLONE] --> [INSTALL]["pnpm install"]
        [INSTALL] --> [BRANCH]["git checkout -b feature/..."]
    end
    
    subgraph "DevelopmentCycle"
        [EDIT]["Edit src/*.ts"] --> [DEV]["pnpm dev"]
        [DEV] --> [TEST]["pnpm test"]
        [TEST] --> [FORMAT]["pnpm format"]
        [FORMAT] --> [TYPECHECK]["pnpm type-check"]
        [TYPECHECK] --> [EDIT]
    end
    
    subgraph "Pre-Commit"
        [STAGE]["git add"] --> [PRECOMMIT]["Husky Hook"]
        [PRECOMMIT] --> [LINTSTAGED]["lint-staged"]
        [LINTSTAGED] --> [COMMIT]["git commit"]
    end
    
    subgraph "Submission"
        [PUSH]["git push"] --> [PR]["Create Pull Request"]
    end
    
    [BRANCH] --> [EDIT]
    [TYPECHECK] --> [STAGE]
    [COMMIT] --> [PUSH]
```

### Making Changes

When modifying the codebase:

1. **Edit source files** in the `src/` directory [AGENTS.md:27-63]().
2. **Test locally** using `pnpm dev <command>` (e.g., `pnpm dev add vercel-labs/agent-skills`) [AGENTS.md:117-121]().
3. **Add tests** for new functionality in the `tests/` or `src/` directory [AGENTS.md:65-79]().
4. **Run test suite** with `pnpm test` [AGENTS.md:124]().
5. **Format code** with `pnpm format` [AGENTS.md:134]().
6. **Type check** with `pnpm type-check` [AGENTS.md:131]().

---

## Issue Guidelines

The project uses structured issue templates to ensure all necessary technical information is captured.

### Bug Reports
If you encounter unexpected behavior, use the Bug Report template [[.github/ISSUE_TEMPLATE/bug-report.yml:1-4]]().

**Required Information:**
- **Description**: Clear explanation of the bug [[.github/ISSUE_TEMPLATE/bug-report.yml:12-19]]().
- **Steps to Reproduce**: Sequential steps, e.g., `npx add-skill ...` [[.github/ISSUE_TEMPLATE/bug-report.yml:21-30]]().
- **Expected vs. Actual Behavior**: Contrast what you expected with what occurred [[.github/ISSUE_TEMPLATE/bug-report.yml:32-46]]().
- **Environment**: Node.js version, OS, and CLI version [[.github/ISSUE_TEMPLATE/bug-report.yml:48-77]]().

### Feature Requests
To suggest improvements or new CLI commands, use the Feature Request template [[.github/ISSUE_TEMPLATE/feature-request.yml:1-4]]().

**Required Information:**
- **Problem**: What frustration or limitation does this solve? [[.github/ISSUE_TEMPLATE/feature-request.yml:12-18]]().
- **Proposed Solution**: Detailed description of the ideal behavior [[.github/ISSUE_TEMPLATE/feature-request.yml:20-27]]().

### Requesting New Agent Support
To add support for a new AI coding agent, use the Agent Request template [[.github/ISSUE_TEMPLATE/agent-request.yml:1-4]]().

**Technical Data Required:**
- **Agent Name**: The display name of the coding agent [[.github/ISSUE_TEMPLATE/agent-request.yml:12-18]]().
- **Skills Documentation**: Official link to the agent's skills/tools documentation [[.github/ISSUE_TEMPLATE/agent-request.yml:21-27]]().
- **Project Skills Directory**: Path where skills are stored at the project level (e.g., `.cursor/skills`) [[.github/ISSUE_TEMPLATE/agent-request.yml:30-36]]().
- **Global Skills Directory**: Path for user-wide skills (e.g., `~/.cursor/skills`) [[.github/ISSUE_TEMPLATE/agent-request.yml:39-45]]().
- **Detection Path**: Path to check if the agent is installed (usually a config directory) [[.github/ISSUE_TEMPLATE/agent-request.yml:48-54]]().

Sources: [[.github/ISSUE_TEMPLATE/bug-report.yml:1-86]](), [[.github/ISSUE_TEMPLATE/feature-request.yml:1-44]](), [[.github/ISSUE_TEMPLATE/agent-request.yml:1-55]]()

---

## Code Standards

### Code Style and Formatting

The project uses **Prettier** for code formatting [AGENTS.md:144-146](). You **must** run `pnpm format` before committing changes.

"Code Quality and Verification Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [REQ_UserRequirement] -- "Bug/Feature" --> [ISSUE_GitHubIssueTemplate]
    end

    subgraph "CodeEntitySpace"
        [ISSUE_GitHubIssueTemplate] --> [SRC_Files]
        [SRC_Files] --> [FMT_Prettier]
        [FMT_Prettier] --> [TSC_TypeCheck]
        [TSC_TypeCheck] --> [VITEST_Tests]
    end
```

### Telemetry and Security
The CLI includes anonymous usage tracking and security auditing.
- **`track`**: Dispatches telemetry events for `install`, `remove`, `update`, etc. [src/telemetry.ts:143-180]().
- **`fetchAuditData`**: Checks skill safety by calling the audit API [src/telemetry.ts:110-137]().
- **`flushTelemetry`**: Ensures all events are sent before the process exits [src/telemetry.ts:187-191]().

### Adding a New Agent

To implement support for a new agent in the code:
1. Add the agent definition (paths, display names, etc.) to `src/agents.ts` [AGENTS.md:166]().
2. Run `pnpm run -C scripts validate-agents.ts` to validate the new configuration [AGENTS.md:167]().
3. Run `pnpm run -C scripts sync-agents.ts` to update the documentation and package metadata automatically [AGENTS.md:168]().

"Agent Metadata Synchronization Flow"
```mermaid
flowchart LR
    agents_ts["src/agents.ts"] -- "Read agents Object" --> sync_agents_ts["scripts/sync-agents.ts"]
    sync_agents_ts -- "Update package.json keywords" --> package_json["package.json"]
    sync_agents_ts -- "Update README.md table" --> README_md["README.md"]
    agents_ts -- "Validate Config" --> validate_agents_ts["scripts/validate-agents.ts"]

    subgraph "src_dir"
        agents_ts
    end
    subgraph "scripts_dir"
        sync_agents_ts
        validate_agents_ts
    end
```

Sources: [[AGENTS.md:144-168]](), [[src/telemetry.ts:1-191]]()

---

## Testing Requirements

### Running Tests

The project uses **Vitest** for testing [AGENTS.md:124]().

```bash
# Run all tests
pnpm test
```

Specific test files cover core logic:
- `src/add.test.ts`: Installation logic [AGENTS.md:32]().
- `src/remove.test.ts`: Uninstallation logic [AGENTS.md:38]().
- `tests/sanitize-name.test.ts`: Path traversal prevention [AGENTS.md:70]().
- `tests/direct-download-add.test.ts`: Tests for direct URL downloads and telemetry reporting [tests/direct-download-add.test.ts:111-208]().

Sources: [[AGENTS.md:124]](), [[AGENTS.md:32]](), [[AGENTS.md:38]](), [[AGENTS.md:70]](), [[tests/direct-download-add.test.ts:111-208]]()

---

## Submitting Changes

### Pull Request Process

1. **Push your branch** to your fork.
2. **Create a pull request** on GitHub targeting the `main` branch.
3. **Write a clear PR description** including a summary of changes and related issue numbers.

### Before Submitting

Ensure your PR passes these checks:

```bash
# 1. All tests pass
pnpm test

# 2. Code is properly formatted
pnpm format:check

# 3. TypeScript compiles without errors
pnpm type-check

# 4. Agent metadata is synced
pnpm run -C scripts sync-agents.ts

# 5. Agent configuration is valid
pnpm run -C scripts validate-agents.ts
```

Sources: [[AGENTS.md:109-156]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents.ts](src/agents.ts)
- [src/installer.ts](src/installer.ts)
- [src/types.ts](src/types.ts)
- [tests/eve-agent.test.ts](tests/eve-agent.test.ts)
- [tests/installer-copy.test.ts](tests/installer-copy.test.ts)
- [tests/installer-symlink.test.ts](tests/installer-symlink.test.ts)

</details>



This page defines codebase-specific terminology, jargon, and technical abbreviations used within the `skills` CLI project. It serves as a reference for onboarding engineers to understand the internal mental model and data structures of the system.

## Core Domain Terms

### Skill
The primary unit of the ecosystem. A "skill" is a directory containing a `SKILL.md` file with specific YAML frontmatter (name and description).
*   **Implementation**: Represented by the `Skill` interface [src/types.ts:82-91]().
*   **Discovery**: Found via the `discoverSkills` function which scans directories and handles plugin manifests [src/skills.ts:175-179]().
*   **Validation**: Skills must have a valid name and description in their frontmatter to be parsed [src/skills.ts:97-103]().
*   **Internal Skills**: Skills marked as `internal: true` in metadata are hidden by default unless `INSTALL_INTERNAL_SKILLS=1` is set or explicitly requested [src/skills.ts:58-61](), [src/skills.ts:114-121]().

### Agent
An external AI tool (e.g., Claude Code, Cursor, OpenCode) that consumes skills. The CLI manages the delivery of skill files into directories where these agents can find them.
*   **AgentType**: A union type of all supported agent identifiers [src/types.ts:1-80]().
*   **AgentConfig**: Configuration defining how to detect an agent and where its skill directories reside [src/types.ts:93-106]().
*   **Detection**: Agents are identified on the system via `detectInstalled` functions that check for specific configuration directories or binaries [src/agents.ts:80-202]().

### Universal Agent
A category of agents that share a common, standardized directory structure rather than using unique, hidden folders for every individual tool.
*   **Canonical Path**: Universal agents default to using the canonical directory (e.g., `.agents/skills`) [src/installer.ts:157-159]().
*   **Logic**: Managed via `isUniversalAgent` in `src/agents.ts` to prevent redundant symlinking and double-listing of skills [src/installer.ts:24-24]().

### Canonical Skills Directory
The "Source of Truth" directory where skills are stored or symlinked from.
*   **Project**: `./.agents/skills/` [src/installer.ts:128-131]().
*   **Global**: `~/.agents/skills/` [src/installer.ts:128-131]().

## Technical Concepts

### Installation Modes
The CLI supports two ways of placing skills into agent directories:
1.  **Symlink**: Creates a symbolic link from the agent's specific directory to the **Canonical Skills Directory**. This allows for single-source updates [src/installer.ts:33-33]().
2.  **Copy**: Physically copies the skill files. Used when symlinks aren't supported or when specifically requested via `--copy` [src/installer.ts:33-33]().

### Source Types
The system parses various input strings into a `ParsedSource` object [src/types.ts:108-116]().
*   **GitHub/GitLab**: Remote git repositories [src/types.ts:109-109]().
*   **Local**: Filesystem paths [src/types.ts:109-109]().
*   **Well-Known**: Skills hosted at RFC 8615 well-known endpoints [src/types.ts:109-109]().
*   **Download**: Direct artifact downloads [src/types.ts:109-109]().

### Skill Lock File
A JSON file used to track installed skills, their versions (hashes), and metadata.
*   **Global Lock**: `.skill-lock.json` tracks global installations and update hashes [src/skill-lock.ts:67-73]().
*   **Local Lock**: `skills-lock.json` tracks project-level dependencies [src/skills.ts:183-183]().
*   **Folder Hash**: Uses a `skillFolderHash` (GitHub Tree SHA) to detect changes in remote skills without full clones [src/skill-lock.ts:24-29]().

### Blob Fast-Path
A performance optimization for GitHub-based skills that avoids full `git clone` operations by using the GitHub Trees API and a specialized download API.
*   **Implementation**: Managed in `src/blob.ts`.
*   **BlobSkill**: A specialized skill type carrying file contents in memory [src/blob.ts:37-44]().
*   **Allowed Repos**: A whitelist of repositories permitted to use the blob fast-path [src/blob.ts:51-56]().

### XDG Compliance
The CLI follows the XDG Base Directory Specification for config and state.
*   **Implementation**: Uses `xdgConfig` for global configuration paths [src/agents.ts:4-9]().
*   **Lock File**: Can use `$XDG_STATE_HOME/skills/.skill-lock.json` if available [src/skill-lock.ts:67-73]().

### Eve Subagents
A feature specific to the `eve` agent, allowing skills to be installed into sub-directories within the `agent/subagents/<name>/skills` structure. This enables more granular skill management for different sub-agents within Eve.
*   **Detection**: `getEveSubagents` discovers subagent directories [src/agents.ts:26-26](), [tests/eve-agent.test.ts:123-136]().
*   **Path Resolution**: `getEveSubagentSkillsDir` resolves the specific skills directory for a given subagent, sanitizing the name to prevent path traversal [src/installer.ts:137-141](), [tests/eve-agent.test.ts:147-151](), [tests/eve-agent.test.ts:156-161]().
*   **Installation**: Skills can be installed directly into a subagent's skills directory using the `eveSubagent` option in `installSkillForAgent` [src/installer.ts:39-40](), [tests/eve-agent.test.ts:163-186]().

## Architecture Diagrams

### From Natural Language to Code Entities
This diagram illustrates how user concepts (like "Installing a GitHub skill") map to specific code functions and types.

**Skill Installation Data Flow**
```mermaid
graph TD
    User["User Input: 'npx skills add vercel-labs/agent-skills'"] -- "1. Parse Input" --> PS["parseSource() in src/source-parser.ts"]
    PS -- "Returns ParsedSource" --> Dispatcher["cli.ts Dispatcher"]
    
    Dispatcher -- "2. Download/Locate" --> GitOps["cloneRepo() / tryBlobInstall()"]
    GitOps -- "3. Discover" --> Disc["discoverSkills() in src/skills.ts"]
    
    Disc -- "Returns Skill[]" --> Installer["installSkillForAgent() in src/installer.ts"]
    
    subgraph "Code Entity Space"
        Installer -- "4. Save Metadata" --> LockFile["addSkillToLock() in src/skill-lock.ts"]
        Installer -- "5. File Ops" --> Symlink["createSymlink() / cp()"]
    end
    
    Symlink -- "Result" --> AgentDir["Agent Directory (e.g. .claude/skills)"]
```
**Sources**: [src/types.ts:108-116](), [src/skills.ts:175-179](), [src/installer.ts:197-202](), [src/skill-lock.ts:177-193]()

### Path Resolution and Safety
The system must bridge the gap between abstract agent names and physical filesystem paths while maintaining security.

**Path Validation and Resolution Logic**
```mermaid
graph LR
    subgraph "Logic Layer"
        AN["Agent Name (e.g. 'amp')"] --> AC["AgentConfig in src/agents.ts"]
        AC --> ABD["getAgentBaseDir() in src/installer.ts"]
    end

    subgraph "Security Layer"
        ABD --> SN["sanitizeName() in src/installer.ts"]
        SN --> IPS["isPathSafe() in src/installer.ts"]
        IPS --> ISS["isSubpathSafe() in src/skills.ts"]
    end

    subgraph "Filesystem Space"
        ISS --> FinalPath["/Users/name/.config/agents/skills/skill-name"]
    end
```
**Sources**: [src/agents.ts:80-88](), [src/installer.ts:61-76](), [src/installer.ts:80-89](), [src/installer.ts:151-179](), [src/skills.ts:168-173]()

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `AgentType` | String literal union of all supported agents. | [src/types.ts:1-80]() |
| `ParsedSource` | Interface representing a resolved installation source. | [src/types.ts:108-116]() |
| `configHome` | Path derived from `xdgConfig` to find global config paths. | [src/agents.ts:9-9]() |
| `RemoteSkill` | Represents a skill fetched from a remote host provider. | [src/types.ts:121-138]() |
| `SkillLockEntry` | A single record in the lock file tracking a skill's source and hash. | [src/skill-lock.ts:13-38]() |
| `sanitizeName` | Function to convert strings into safe kebab-case filenames. | [src/installer.ts:61-76]() |
| `discoverSkills` | The engine that scans directories for `SKILL.md` files. | [src/skills.ts:175-212]() |
| `skillFolderHash` | GitHub tree SHA for tracking remote changes. | [src/skill-lock.ts:29-29]() |
| `isPathSafe` | Validates that a target path is within an expected base directory. | [src/installer.ts:80-89]() |
| `EVE_SUBAGENTS_DIR` | Directory where subagents for the 'eve' agent are stored. | [src/agents.ts:26-26]() |
| `WellKnownProvider` | Provider for skills hosted via RFC 8615 endpoints. | [src/providers/wellknown.ts:102-105]() |
| `toSkillSlug` | Converts a skill name to a URL-safe slug for blob downloads. | [src/blob.ts:68-75]() |
| `getEveSubagentSkillsDir` | Resolves the skills directory for a specific Eve subagent. | [src/installer.ts:137-141]() |

**Sources**: [src/types.ts:1-138](), [src/agents.ts:9-26](), [src/skill-lock.ts:13-38](), [src/installer.ts:61-76](), [src/skills.ts:175-212](), [src/providers/wellknown.ts:102-105](), [src/blob.ts:68-75](), [src/installer.ts:137-141]()