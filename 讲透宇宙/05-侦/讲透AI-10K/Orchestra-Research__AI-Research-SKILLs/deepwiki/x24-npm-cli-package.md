<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page npm CLI Package · fetched 2026-11-19 -->

# npm CLI Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [docs/npm-package-ux-mockup.html](docs/npm-package-ux-mockup.html)
- [package.json](package.json)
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

This page documents the architecture of the `@orchestra-research/ai-research-skills` npm package ([packages/ai-research-skills/package.json:2]()), which provides cross-agent installation of 98 AI research skills across 23 categories through an interactive CLI ([packages/ai-research-skills/README.md:11]()). It covers package structure, agent detection, installation flows (both global symlinked and local project-level copy modes), command handling, lock-file management, and ASCII visual components.

For other distribution channels, see [Claude Plugin Marketplace](#3.3.2) and [Orchestra Marketplace Sync](#3.3.3). For details on the canonical storage pattern, see [Canonical Storage Pattern](#3.4).

Sources: [packages/ai-research-skills/package.json:1-49](), [packages/ai-research-skills/README.md:1-16](), [packages/ai-research-skills/src/prompts.js:7-31]()

---

## Package Structure and Entry Points

The npm package is implemented as an ES module ([packages/ai-research-skills/package.json:9]()) with an executable entry point mapped via `bin` ([packages/ai-research-skills/package.json:6-8]()).

```mermaid
graph TB
    subgraph "Code Entity Space: Package Configuration"
        PackageJSON["packages/ai-research-skills/package.json<br/>- name: '@orchestra-research/ai-research-skills'<br/>- bin: ai-research-skills -> ./bin/cli.js<br/>- type: 'module'"]
        BinCLI["packages/ai-research-skills/bin/cli.js<br/>- Shebang: #!/usr/bin/env node<br/>- Invokes import('./src/index.js')"]
    end

    subgraph "Code Entity Space: Core Modules (src/)"
        IndexJS["packages/ai-research-skills/src/index.js<br/>- interactiveFlow()<br/>- commandMode()"]
        AgentsJS["packages/ai-research-skills/src/agents.js<br/>- SUPPORTED_AGENTS[]<br/>- detectAgents()<br/>- buildLocalAgentTargets()<br/>- detectLocalAgents()"]
        InstallerJS["packages/ai-research-skills/src/installer.js<br/>- installSkills()<br/>- installSkillsLocal()<br/>- downloadSkills()<br/>- createSymlinks()"]
        PromptsJS["packages/ai-research-skills/src/prompts.js<br/>- CATEGORIES[]<br/>- askMainMenuAction()<br/>- askInstallChoice()"]
        AsciiJS["packages/ai-research-skills/src/ascii.js<br/>- showWelcome()<br/>- showAgentsDetected()<br/>- showSuccess()<br/>- showLocalSuccess()"]
    end

    subgraph "Natural Language Space: Execution Flow"
        UserCommand["npx @orchestra-research/ai-research-skills"]
        AgentDetection["Agent Detection & Probing"]
        InteractiveWizard["Inquirer Interactive Wizard"]
        SymlinkOrCopy["Global Symlink / Local Copy"]
    end

    PackageJSON -->|"bin configuration"| BinCLI
    UserCommand --> BinCLI
    BinCLI --> IndexJS
    IndexJS --> AgentsJS
    IndexJS --> PromptsJS
    IndexJS --> InstallerJS
    IndexJS --> AsciiJS

    AgentsJS --> AgentDetection
    PromptsJS --> InteractiveWizard
    InstallerJS --> SymlinkOrCopy
```

**Metadata**: The [packages/ai-research-skills/package.json:1-49]() configuration establishes dependencies on `chalk` ([packages/ai-research-skills/package.json:45]()), `inquirer` ([packages/ai-research-skills/package.json:46]()), and `ora` ([packages/ai-research-skills/package.json:47]()), enforcing Node.js `>=18.0.0` ([packages/ai-research-skills/package.json:41-43]()).

Sources: [packages/ai-research-skills/package.json:1-49](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/index.js:1-44]()

---

## Agent Detection System

The CLI probes the environment to locate installed AI coding agents across ten supported configuration targets ([packages/ai-research-skills/src/agents.js:14-95]()).

```mermaid
graph TB
    subgraph "Code Entity Space: agents.js"
        SupportedAgents["SUPPORTED_AGENTS[]<br/>- claude (.claude)<br/>- cursor (.cursor)<br/>- codex (.codex)<br/>- gemini (.gemini)<br/>- qwen (.qwen)<br/>- opencode (.config/opencode)<br/>- openclaw (.openclaw)<br/>- agents (.agents)<br/>- hermes (.hermes)<br/>- qoder (.qoder)"]
        DetectFn["detectAgents()<br/>- homedir()<br/>- existsSync(configPath)<br/>- Returns detected[]"]
        LocalDetectFn["detectLocalAgents(projectDir)<br/>- Probes ./<localConfigDir>/<skillsDir><br/>- Returns detected[]"]
    end

    subgraph "Natural Language Space: Filesystem Probing"
        HomeDir["User Home Directory (~/)"]
        ProjectDir["Project Root Directory (./)"]
    end

    HomeDir --> DetectFn
    ProjectDir --> LocalDetectFn
    SupportedAgents --> DetectFn
    SupportedAgents --> LocalDetectFn
```

**SUPPORTED_AGENTS Array**: Defined at [packages/ai-research-skills/src/agents.js:14-95](), each object contains `id`, `name`, `configDir`, `skillsDir`, `localConfigDir`, and `localSkillsDir`.

**Detection Functions**: 
- `detectAgents()` at [packages/ai-research-skills/src/agents.js:101-119]() checks global paths under `homedir()`.
- `detectLocalAgents(projectDir)` at [packages/ai-research-skills/src/agents.js:142-162]() inspects project-local directories.
- `buildLocalAgentTargets(agents, projectDir)` at [packages/ai-research-skills/src/agents.js:127-135]() constructs paths for local installations.

Sources: [packages/ai-research-skills/src/agents.js:1-179]()

---

## Installation Flow Architecture (Global & Local)

The package supports both global symlinked installations and project-local copy installations ([packages/ai-research-skills/README.md:14]()).

```mermaid
graph TB
    subgraph "Code Entity Space: Execution Entry & Routing"
        CliMain["bin/cli.js"]
        IndexMain["src/index.js: interactiveFlow() / commandMode()"]
        AgentsDetect["src/agents.js: detectAgents()"]
    end

    subgraph "Code Entity Space: Installation Modes"
        GlobalFlow["Global Mode<br/>- Canonical: ~/.orchestra/skills/<br/>- Symlinks in ~/.{agent}/skills/"]
        LocalFlow["Local Mode (--local)<br/>- Copied to ./{agent}/skills/<br/>- Lock file: .orchestra-skills.json"]
    end

    CliMain --> IndexMain
    IndexMain --> AgentsDetect
    AgentsDetect -->|"Global detected"| GlobalFlow
    AgentsDetect -->|"Local target"| LocalFlow
```

**Global Install**: Skills download to `~/.orchestra/skills/` [packages/ai-research-skills/src/installer.js:9]() and are symlinked into each detected agent's `skills/` folder [packages/ai-research-skills/src/installer.js:131-170]().
**Local Install**: Skills are copied directly into project-level agent directories (e.g., `.claude/skills/`) and tracked via `.orchestra-skills.json` [packages/ai-research-skills/README.md:71-89]().

Sources: [packages/ai-research-skills/src/index.js:55-223](), [packages/ai-research-skills/src/installer.js:1-170](), [packages/ai-research-skills/README.md:103-138]()

---

## Download and Symlink / Copy Creation

```mermaid
graph TB
    subgraph "Code Entity Space: installer.js"
        DownloadFn["downloadSkills(categories, spinner)<br/>- Clones REPO_URL to tempDir<br/>- Copies category/skill directories"]
        SymlinkFn["createSymlinks(agent, skills, spinner)<br/>- symlinkSync(sourcePath, linkPath)<br/>- Fallback to cpSync() on failure"]
        LocalInstallFn["installSkillsLocal(categories, projectDir, spinner)<br/>- cpSync() direct copy to project"]
    end

    subgraph "Filesystem Targets"
        Canonical["~/.orchestra/skills/"]
        AgentSkills["~/.{agent}/skills/"]
        LocalProjectDir["<project-root>/.{agent}/skills/"]
    end

    DownloadFn --> Canonical
    Canonical --> SymlinkFn
    SymlinkFn --> AgentSkills
    DownloadFn --> LocalInstallFn
    LocalInstallFn --> LocalProjectDir
```

**Download Process**: `downloadSkills()` [packages/ai-research-skills/src/installer.js:61-127]() clones `AI-research-SKILLs.git` [packages/ai-research-skills/src/installer.js:8]() shallowly (`--depth 1`) into `~/.orchestra/.temp-clone`, copies selected standalone or nested skill directories into `~/.orchestra/skills/`, and cleans up the temporary clone.

**Symlink & Copy Robustness**: `createSymlinks()` [packages/ai-research-skills/src/installer.js:131-170]() attempts symbolic linking and falls back to directory copying (`cpSync`) if symlinks fail (e.g., Windows environments without developer mode) [packages/ai-research-skills/src/installer.js:159-166]().

Sources: [packages/ai-research-skills/src/installer.js:1-211]()

---

## Lock File and State Management

The CLI maintains state persistence via lock files:
- **Global Lock File**: `~/.orchestra/.lock.json` managed by `readLock()` and `writeLock()` [packages/ai-research-skills/src/installer.js:40-57]().
- **Local Lock File**: `.orchestra-skills.json` [packages/ai-research-skills/src/installer.js:11]() tracked at the project root for local installations.

These lock files record installed versions, timestamps, and active skill lists to facilitate selective updates and clean uninstalls.

Sources: [packages/ai-research-skills/src/installer.js:9-57](), [packages/ai-research-skills/README.md:81-88]()

---

## Interactive Prompts System

Powered by `inquirer` [packages/ai-research-skills/package.json:46](), prompts are defined in `src/prompts.js` [packages/ai-research-skills/src/prompts.js:1-125]() to gather user intent:
- `CATEGORIES` array listing 23 skill categories with metadata [packages/ai-research-skills/src/prompts.js:7-31]().
- `INDIVIDUAL_SKILLS` array for granular selection [packages/ai-research-skills/src/prompts.js:36-77]().
- `QUICK_START_SKILLS` bundle array [packages/ai-research-skills/src/prompts.js:82-98]().
- `askMainMenuAction()` for interactive menu navigation [packages/ai-research-skills/src/prompts.js:110-125]().

Sources: [packages/ai-research-skills/src/prompts.js:1-105]()

---

## Command Parsing and Routing

The package handles both interactive prompts and direct CLI execution flags:
- `parseArgs()` extracts arguments and flags (`--all`, `--local`, `--category`, `--skill`) [packages/ai-research-skills/src/prompts.js:499-529]().
- `commandMode()` handles direct commands like `list`, `update`, `install`, and `uninstall` [packages/ai-research-skills/src/index.js:288-342]().

Sources: [packages/ai-research-skills/src/index.js:288-342](), [packages/ai-research-skills/src/prompts.js:499-529]()

---

## Listing and Viewing Installed Skills

`listInstalledSkills()` scans `~/.orchestra/skills/` directly rather than relying solely on lock files, printing hierarchical categories and indented skill bullets with `chalk` styling [packages/ai-research-skills/src/installer.js:310-375](). `getInstalledSkillPaths()` extracts installed paths for update and removal operations [packages/ai-research-skills/src/installer.js:409-439]().

Sources: [packages/ai-research-skills/src/installer.js:310-439]()

---

## Visual Design System

Centralized in `src/ascii.js` [packages/ai-research-skills/src/ascii.js:1-165](), terminal visuals include:
- `showWelcome()` displaying ASCII art branding and totals (98 skills, 23 categories, 10 agents) [packages/ai-research-skills/src/ascii.js:18-31]().
- `showAgentsDetected()` listing detected coding agents [packages/ai-research-skills/src/ascii.js:36-52]().
- `showSuccess()` and `showLocalSuccess()` rendering completion dashboards with example agent prompts [packages/ai-research-skills/src/ascii.js:69-138]().

Sources: [packages/ai-research-skills/src/ascii.js:1-165]()

---

## Update and Uninstall Operations

- `updateInstalledSkills()` re-downloads only installed skills using `getInstalledSkillPaths()` and updates symlinks [packages/ai-research-skills/src/installer.js:444-482]().
- `uninstallAllSkills()` and `uninstallSpecificSkills()` inspect symlinks via `lstatSync().isSymbolicLink()` safety checks before removing files from canonical storage [packages/ai-research-skills/src/installer.js:487-605]().

Sources: [packages/ai-research-skills/src/installer.js:444-605]()

---

## Key Constants and Configuration

- `REPO_URL`: `'https://github.com/Orchestra-Research/AI-research-SKILLs'` [packages/ai-research-skills/src/installer.js:8]()
- `CANONICAL_DIR`: `~/.orchestra/skills` [packages/ai-research-skills/src/installer.js:9]()
- `SUPPORTED_AGENTS`: Array containing 10 agent definitions [packages/ai-research-skills/src/agents.js:14-95]()

Sources: [packages/ai-research-skills/src/installer.js:8-10](), [packages/ai-research-skills/src/agents.js:14-95]()

---

## Dependencies and Requirements

- **Node.js**: `>=18.0.0` [packages/ai-research-skills/package.json:41-43]()
- **Dependencies**: `chalk` (5.6.2), `inquirer` (9.3.8), `ora` (8.2.0) [packages/ai-research-skills/package.json:44-48]()
- **System Tool**: `git` required in `PATH` for repository cloning [packages/ai-research-skills/src/installer.js:74-76]()

Sources: [packages/ai-research-skills/package.json:41-48](), [packages/ai-research-skills/src/installer.js:74-76]()

---

