<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 1 Introduction · fetched 2026-11-19 -->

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

