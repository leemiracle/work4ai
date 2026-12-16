<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/assets/hero.png](docs/assets/hero.png)
- [docs/assets/how-it-works.png](docs/assets/how-it-works.png)

</details>



## Purpose and Scope
The `mcode-stack` repository provides runnable agent skills, workflows, and operational checklists used by the MiniMax Code team to build and maintain MiniMax Code [README.md:14-22](). Rather than acting as a static collection of prompts or theoretical best practices, the repository contains production-tested configurations, modular skills, and execution pipelines designed to run directly inside agent runtimes like Claude Code, Codex, and MiniMax Code [README.md:16-22](). 

This parent page introduces the core primitives of the repository—**Stacks**, **Skills**, **Notes**, and the **Marketplace**—and outlines how they integrate. For detailed execution steps, see [Installation and Getting Started](#1.1). For a structural breakdown of the directory hierarchy, see [Repository Layout and Documentation Assets](#1.2).

Sources: `README.md:14-22`

---

## Core Primitives and Architecture

The codebase organizes agent capabilities into discrete, versioned packages. Understanding how these entities map from conceptual operations to concrete filesystem paths clarifies the architecture:

| Primitive | Description | Code Entity / Path |
| --- | --- | --- |
| **Stack** | A cohesive bundle of skills, workflows, and manifests representing an engineering domain. | `stacks/ronny/`, `stacks/jiachen/`, `stacks/req-tpm/` [README.md:121-123]() |
| **Skill** | An atomic, capability-defining unit containing behavioral instructions and rules. | `SKILL.md` inside subdirectories like `stacks/ronny/skills/subagent-split-check/` [README.md:20-22](), [README.md:127]() |
| **Workflow** | High-level role definitions and day-to-day execution patterns for engineering teams. | `WORKFLOW.md` within respective stack directories |
| **Notes** | Engineering articles detailing the rationale behind specific harness and context optimizations. | `notes/` |
| **Marketplace** | Configuration registries distributing stacks as installable agent plugins. | `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` |

### Ecosystem Overview
The following diagram maps the high-level user and agent interaction space to concrete code directories and module assets within the repository:

```mermaid
graph TD
    UserSpace["User Intent / Agent Runtime"] --> MarketplaceReg["Marketplace Registry (.claude-plugin/marketplace.json)"]
    MarketplaceReg --> RonnyStack["stacks/ronny/ (R&D Lead Stack)"]
    MarketplaceReg --> JiachenStack["stacks/jiachen/ (Loop-Lifting & Content)"]
    MarketplaceReg --> ReqTpmStack["stacks/req-tpm/ (Requirement Management)"]
    
    RonnyStack --> RonnySkill["SKILL.md (subagent-split-check, long-session-check)"]
    JiachenStack --> JiachenSkill["SKILL.md (lifting-loops, making-content)"]
    ReqTpmStack --> ReqSkill["SKILL.md (req-intake, req-track)"]
    
    RonnySkill --> Runtime["~/.agents/skills/ or Runtime Plugin Engine"]
    JiachenSkill --> Runtime
    ReqSkill --> Runtime
```
*Diagram: Relationship between agent runtimes, marketplace registries, and stack execution paths.*

Sources: `README.md:20-22`, `README.md:121-123`

---

## Skill Installation and Discovery

Skills can be installed via CLI marketplace commands, automated installation scripts, or direct local file copying. The runtime environment scans specific fallback directories for `SKILL.md` bundles [README.md:103-110]().

### Installation Flow
The execution path for setting up skills through the installation utility is modeled below:

```mermaid
graph LR
    UserCLI["User executes scripts/install.sh"] --> PathCheck{"Which CLI is on PATH?"}
    PathCheck -->|claude or codex| PluginRun["Execute runtime plugin install command"]
    PathCheck -->|fallback / none| LocalCopy["Copy stack folder to ~/.agents/skills/"]
    LocalCopy --> Discovery["MiniMax Code / Codex skill scanner detects SKILL.md"]
    PluginRun --> Discovery
```
*Diagram: Mapping installation commands to local agent runtime discovery directories.*

Sources: `README.md:46-50`, `README.md:103-110`

---

## Child Pages Reference

This wiki is organized into the following child sections for deep technical dives:
- **[Installation and Getting Started](#1.1)** — Detailed instructions on installing stacks via marketplace commands, executing `scripts/install.sh`, and managing manual skill search paths [README.md:33-69]().
- **[Repository Layout and Documentation Assets](#1.2)** — Comprehensive tour of top-level directories (`stacks/`, `notes/`, `community/`, `templates/`, `docs/`, `scripts/`, `.github/`) and documentation architecture.

Sources: `README.md:33-69`

---

