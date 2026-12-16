<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 5 Architecture and Implementation · fetched 2026-11-19 -->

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

