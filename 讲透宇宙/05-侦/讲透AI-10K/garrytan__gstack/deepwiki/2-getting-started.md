<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 2 Getting Started · fetched 2026-11-19 -->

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

