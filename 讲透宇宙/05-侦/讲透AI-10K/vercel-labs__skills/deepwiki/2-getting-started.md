<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 2 Getting Started · fetched 2026-11-19 -->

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

