<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Installing via npm CLI · fetched 2026-11-19 -->

# Installing via npm CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [docs/npm-package-ux-mockup.html](docs/npm-package-ux-mockup.html)
- [packages/ai-research-skills/.gitignore](packages/ai-research-skills/.gitignore)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/bin/cli.js](packages/ai-research-skills/bin/cli.js)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/index.js](packages/ai-research-skills/src/index.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)

</details>



## Purpose and Scope

This document details the installation of AI Research Skills using the npm CLI package `@orchestra-research/ai-research-skills`. The CLI supports two distinct installation modes: **Global installation** (via a canonical storage pattern with symlinks across system agent directories) and **Project-Local installation** (via direct file copies into project-level agent directories for version control and team sharing).

For Claude-native installation via the plugin marketplace, see [Installing via Claude Code Plugin](#2.1.1). For manual setup without the CLI, see [Manual Installation](#2.1.3).

Sources: [packages/ai-research-skills/README.md:1-16](), [packages/ai-research-skills/src/installer.js:1-12]()

---

## Prerequisites

The npm CLI requires:
- **Node.js** ≥ 18.0.0 (enforced via `engines` in [packages/ai-research-skills/package.json:41-43]())
- **git** (for cloning the skills repository from GitHub)
- At least one supported coding agent installed on the system or target project

Sources: [packages/ai-research-skills/package.json:41-43](), [packages/ai-research-skills/README.md:140-153]()

---

## Global vs. Project-Local Installation Architecture

The CLI accommodates two architectural patterns for managing agent skill directories:

1. **Global Installation (Default)**: Skills are downloaded once into a canonical storage directory at `~/.orchestra/skills/`. The installer (`installSkills` in [packages/ai-research-skills/src/installer.js:272]()) creates symbolic links from each detected agent's global skills directory (`~/.{agent}/skills/`) to the canonical copy. On platforms where symlinks fail (e.g., Windows without Developer Mode), it falls back to a direct directory copy (`cpSync` in [packages/ai-research-skills/src/installer.js:160-166]()). Installation state is tracked in `~/.orchestra/.lock.json` (`LOCK_FILE` in [packages/ai-research-skills/src/installer.js:10]()).

2. **Project-Local Installation (`--local`)**: Skills are copied directly into agent directories within the current project root (e.g., `./.claude/skills/`, `./.cursor/skills/`). This allows projects to maintain isolated skill sets, commit them to git version control, and share them across teams. Local state is tracked in a project-root lock file named `.orchestra-skills.json` (`LOCAL_LOCK_FILENAME` in [packages/ai-research-skills/src/installer.js:11]()).

Sources: [packages/ai-research-skills/README.md:103-139](), [packages/ai-research-skills/src/installer.js:8-12]()

---

## Agent Detection System

### Supported Agents and Configuration Paths

The CLI detects agents by scanning configuration directories. The `SUPPORTED_AGENTS` array defines global config directories, global skill subpaths, local config directories, and local skill subpaths:

| Agent ID | Display Name | Global Config Directory | Global Skills Path | Local Config Dir | Local Skills Dir |
|----------|-------------|-------------------------|--------------------|------------------|------------------|
| `claude` | Claude Code | `~/.claude` | `~/.claude/skills` | `.claude` | `skills` |
| `cursor` | Cursor | `~/.cursor` | `~/.cursor/skills` | `.cursor` | `skills` |
| `codex` | Codex | `~/.codex` | `~/.codex/skills` | `.codex` | `skills` |
| `gemini` | Gemini CLI | `~/.gemini` | `~/.gemini/skills` | `.gemini` | `skills` |
| `qwen` | Qwen Code | `~/.qwen` | `~/.qwen/skills` | `.qwen` | `skills` |
| `opencode` | OpenCode | `~/.config/opencode` | `~/.config/opencode/skills` | `.opencode` | `skills` |
| `openclaw` | OpenClaw | `~/.openclaw` | `~/.openclaw/skills` | `.` | `skills` |
| `agents` | Shared Agents | `~/.agents` | `~/.agents/skills` | `.agents` | `skills` |
| `hermes` | Hermes Agent | `~/.hermes` | `~/.hermes/skills` | `.hermes` | `skills` |
| `qoder` | Qoder | `~/.qoder` | `~/.qoder/skills` | `.qoder` | `skills` |

Sources: [packages/ai-research-skills/src/agents.js:14-95]()

### Detection Flow

```mermaid
graph TB
    Entry["main() entry point<br/>[bin/cli.js:1-8]"]
    Interactive["interactiveFlow()<br/>[src/index.js:55]"]
    ShowWelcome["showWelcome()<br/>[src/ascii.js:18]"]
    Spinner["ora spinner: 'Detecting coding agents...'<br/>[src/index.js:60-64]"]
    Detect["detectAgents()<br/>[src/agents.js:101]"]
    
    CheckHome["homedir() → user home path<br/>[src/agents.js:102]"]
    IterateAgents["Iterate SUPPORTED_AGENTS array<br/>[src/agents.js:105]"]
    CheckPath["existsSync(configPath)<br/>[src/agents.js:108]"]
    AddDetected["Push to detected array<br/>[src/agents.js:109-114]"]
    
    ShowDetected["showAgentsDetected(agents)<br/>[src/ascii.js:36]"]
    NoAgents{"agents.length === 0"}
    ShowNoAgents["showNoAgents()<br/>[src/ascii.js:143]"]
    MainMenu["askMainMenuAction()<br/>[src/prompts.js:110]"]
    
    Entry --> Interactive
    Interactive --> ShowWelcome
    ShowWelcome --> Spinner
    Spinner --> Detect
    
    Detect --> CheckHome
    CheckHome --> IterateAgents
    IterateAgents --> CheckPath
    CheckPath -->|exists| AddDetected
    CheckPath -->|not exists| IterateAgents
    AddDetected --> IterateAgents
    
    IterateAgents --> ShowDetected
    ShowDetected --> NoAgents
    NoAgents -->|yes| ShowNoAgents
    NoAgents -->|no| MainMenu
```

Sources: [packages/ai-research-skills/src/agents.js:101-119](), [packages/ai-research-skills/src/index.js:55-75](), [packages/ai-research-skills/src/ascii.js:18-52]()

---

## Interactive Installation Flow

When running `npx @orchestra-research/ai-research-skills` without arguments, the CLI initiates an interactive wizard.

### State Machine

```mermaid
stateDiagram-v2
    [*] --> Welcome: npx command
    Welcome --> Detecting: showWelcome()
    Detecting --> AgentsFound: detectAgents()
    Detecting --> NoAgents: 0 agents
    NoAgents --> [*]: Exit
    
    AgentsFound --> MainMenu: showAgentsDetected()
    
    MainMenu --> Install: action = 'install'
    MainMenu --> InstallLocal: action = 'install-local'
    MainMenu --> View: action = 'view'
    MainMenu --> Update: action = 'update'
    MainMenu --> Uninstall: action = 'uninstall'
    MainMenu --> Exit: action = 'exit'
    
    Install --> ChoiceMenu: askInstallChoice()
    InstallLocal --> LocalChoiceMenu: askInstallChoice()
    
    ChoiceMenu --> AgentSelect: askSelectAgents()
    LocalChoiceMenu --> LocalInstallExec: installSkillsLocal()
    
    AgentSelect --> Confirmation: askConfirmation()
    Confirmation --> InstallExec: installSkills() / installSpecificSkills()
    
    InstallExec --> Success: showSuccess()
    LocalInstallExec --> LocalSuccess: showLocalSuccess()
    
    Success --> [*]
    LocalSuccess --> [*]
```

Sources: [packages/ai-research-skills/src/index.js:55-250](), [packages/ai-research-skills/src/prompts.js:110-250]()

---

## Installation Execution (Global vs Local)

### Global Execution Flow

```mermaid
graph TB
    Start["installSkills(categories, agents)<br/>[src/installer.js:272]"]
    EnsureCanonical["ensureCanonicalDir()<br/>[src/installer.js:28]"]
    Download["downloadSkills(categories, spinner)<br/>[src/installer.js:62]"]
    Clone["git clone --depth 1 REPO_URL<br/>[src/installer.js:74]"]
    CopyCanonical["Copy categories/skills to ~/.orchestra/skills/<br/>[src/installer.js:81-114]"]
    Link["createSymlinks(agent, skills)<br/>[src/installer.js:132]"]
    SymlinkSync["symlinkSync(sourcePath, linkPath)<br/>[src/installer.js:156]"]
    FallbackCopy["cpSync(sourcePath, linkPath)<br/>[src/installer.js:161]"]
    WriteLock["writeLock(lockData)<br/>[src/installer.js:55]"]
    
    Start --> EnsureCanonical
    EnsureCanonical --> Download
    Download --> Clone
    Clone --> CopyCanonical
    CopyCanonical --> Link
    Link --> SymlinkSync
    SymlinkSync -.->|fails on Windows| FallbackCopy
    SymlinkSync --> WriteLock
    FallbackCopy --> WriteLock
```

Sources: [packages/ai-research-skills/src/installer.js:28-170](), [packages/ai-research-skills/src/installer.js:272-300]()

### Local Execution Flow

```mermaid
graph TB
    StartLocal["installSkillsLocal(categories, agents, projectDir)<br/>[src/installer.js:305]"]
    EnsureCanonical["ensureCanonicalDir()<br/>[src/installer.js:28]"]
    Download["downloadSkills(categories, spinner)<br/>[src/installer.js:62]"]
    BuildLocal["buildLocalAgentTargets(agents, projectDir)<br/>[src/agents.js:127]"]
    CopyLocal["Copy skills to project agent skillsPath<br/>[src/installer.js:330-360]"]
    WriteLocalLock["Write .orchestra-skills.json<br/>[src/installer.js:365]"]
    
    StartLocal --> EnsureCanonical
    EnsureCanonical --> Download
    Download --> BuildLocal
    BuildLocal --> CopyLocal
    CopyLocal --> WriteLocalLock
```

Sources: [packages/ai-research-skills/src/installer.js:305-375](), [packages/ai-research-skills/src/agents.js:127-135]()

---

## Lock File and State Management

### Global Lock File (`~/.orchestra/.lock.json`)
Tracks globally installed skills, versions, and target agents:
```json
{
  "version": "1.7.2",
  "installedAt": "2026-03-30T00:00:00.000Z",
  "skills": [
    {
      "category": "06-post-training",
      "skill": "verl",
      "standalone": false
    }
  ],
  "agents": ["claude", "cursor"]
}
```

### Local Lock File (`.orchestra-skills.json`)
Placed in the project root directory when running local installations, enabling reproducible team sharing via version control.

Sources: [packages/ai-research-skills/src/installer.js:8-12](), [packages/ai-research-skills/README.md:85-89]()

---

## Command-Line Options

The CLI accepts arguments for both global and local usage:

| Command | Description |
|---|---|
| `npx @orchestra-research/ai-research-skills` | Interactive mode (global) |
| `npx @orchestra-research/ai-research-skills install --all` | Install all categories globally |
| `npx @orchestra-research/ai-research-skills install --category post-training` | Install specific category globally |
| `npx @orchestra-research/ai-research-skills install --all --local` | Install all categories locally to current project |
| `npx @orchestra-research/ai-research-skills list` | List globally installed skills |
| `npx @orchestra-research/ai-research-skills list --local` | List locally installed project skills |
| `npx @orchestra-research/ai-research-skills update` | Update global skills |
| `npx @orchestra-research/ai-research-skills update --local` | Update local project skills |
| `npx @orchestra-research/ai-research-skills uninstall --local` | Uninstall local project skills |

Sources: [packages/ai-research-skills/README.md:31-69]()

---

## Troubleshooting and Publishing Pipeline

### Common Issues
- **Permission Errors on Windows Symlinks**: If `symlinkSync` fails due to missing Windows Developer Mode privileges, the installer automatically falls back to copying directories (`cpSync` in [packages/ai-research-skills/src/installer.js:160-162]()).
- **Missing Agents**: If no agents are detected, ensure agent configuration folders (e.g., `~/.claude`) are initialized.

### Publishing Pipeline
Releases to npm are automated via GitHub Actions when version changes are pushed to `main`.

```mermaid
graph LR
    Push["git push origin main"]
    Workflow[".github/workflows/publish-npm.yml"]
    CheckVersion["Check if package.json version changed<br/>[publish-npm.yml:26-38]"]
    Publish["npm publish --access public --provenance<br/>[publish-npm.yml:63-69]"]
    
    Push --> Workflow
    Workflow --> CheckVersion
    CheckVersion -->|Changed| Publish
```

Sources: [.github/workflows/publish-npm.yml:1-73](), [packages/ai-research-skills/src/installer.js:154-165]()

---

