<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [README.md](README.md)
- [VERSIONS.md](VERSIONS.md)
- [scripts/claude-web-descriptions.json](scripts/claude-web-descriptions.json)

</details>



This page guides you through installing the Marketing Skills system and executing your first skill or CLI tool. It covers essential setup steps, directory structures, and basic invocation patterns required to deploy marketing skills with AI agents like Claude Code, Codex, and Cursor [README.md:1-4]().

The repository contains over 50 marketing skills and 60+ zero-dependency CLI tools [README.md:1-4](). 

For comprehensive installation paths and trade-offs, see [Installation Methods](#2.1). For in-depth invocation patterns and trigger mechanics, see [Using Your First Skill](#2.2). For direct execution of the CLI tools system, see [Using CLI Tools](#2.3).

**Sources:** [README.md:1-10](), [.claude-plugin/marketplace.json:1-19]()

---

## Prerequisites

Before installing the marketing skills and tools, ensure your environment satisfies the following requirements:

| Requirement | Purpose | Verification / Path |
|------------|---------|---------------------|
| AI Agent Runtime | Execution environment supporting the [Agent Skills spec](https://agentskills.io) (Claude Code, Codex, Cursor) [README.md:1-4]() | IDE extension or CLI agent check |
| Target Directory | Local workspace initialization | `.agents/` directory [README.md:1-10]() |
| Node.js 18+ | Runtime for zero-dependency CLI tools | Run `node --version` |
| API Credentials | Environment variables for CLI integrations | See configuration in `tools/SETUP.md` [README.md:1-10]() |

The core skills require no build or compilation steps as they are written as structured markdown modules (`SKILL.md`) [README.md:31-34]().

**Sources:** [README.md:1-10](), [README.md:31-34]()

---

## Quick Start Workflow

The following diagram bridges natural language prompt inputs in the user space to specific code entities and execution paths within `skills/` and `tools/clis/`.

**Diagram: Natural Language to Code Entity Execution Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["User Prompt: 'Optimize this page conversion rate'"]
        NL2["User Prompt: 'Send a test email via Resend'"]
    end

    subgraph "Agent & Skill Routing Space"
        S1["Agent detects intent matching `skills/cro/SKILL.md`"]
        S2["Agent detects tool intent matching `tools/clis/resend.js`"]
    end

    subgraph "Code Entity Space"
        CE1[".agents/product-marketing.md"]
        CE2["skills/cro/SKILL.md"]
        CE3["tools/clis/resend.js"]
    end

    NL1 --> S1
    NL2 --> S2
    S1 --> CE1
    CE1 --> CE2
    S2 --> CE3
```

**Sources:** [README.md:31-68](), [.claude-plugin/plugin.json:1-12]()

---

## Installation Overview

The system supports multiple distribution paths, ensuring compatibility with Claude Code marketplace plugins, Codex plugins, manual clones, and git submodules [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12]().

### Installation Options

| Method | Target Location | Primary Artifact |
|--------|----------------|------------------|
| **npx skills CLI** | `.agents/skills/` | Remote package extraction |
| **Claude Code Plugin** | `.agents/` | Market registration via `marketplace.json` [.claude-plugin/marketplace.json:1-19]() |
| **Codex Plugin** | Workspace root | `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:1-12]() |
| **Manual Clone** | Repository root | Full source tree (`skills/`, `tools/`) |

For detailed instructions on every install path—including SkillKit, ZIP archives, and forking—see [Installation Methods](#2.1).

**Sources:** [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12]()

---

## Directory Structure

The repository architecture links distribution files, markdown knowledge modules under `.agents/skills/`, and zero-dependency execution scripts under `tools/clis/`.

**Diagram: System Architecture and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Distribution Tier"
        M1[".claude-plugin/marketplace.json"]
        M2[".claude-plugin/plugin.json"]
        M3["VERSIONS.md"]
    end

    subgraph "Skills Tier (Code Entities)"
        SK1["skills/product-marketing/SKILL.md"]
        SK2["skills/cro/SKILL.md"]
        SK3["skills/ai-seo/SKILL.md"]
    end

    subgraph "Tools Tier (Code Entities)"
        T1["tools/clis/ga4.js"]
        T2["tools/clis/resend.js"]
        T3["tools/REGISTRY.md"]
    end

    M1 --> SK1
    M2 --> SK1
    SK1 --> SK2
    SK1 --> SK3
    SK2 --> T1
    SK3 --> T2
    T1 --> T3
    T2 --> T3
```

For detailed specifications on the file format and validation scripts, see [Skill File Format](#3.2).

**Sources:** [VERSIONS.md:1-60](), [.claude-plugin/plugin.json:1-12](), [README.md:31-68]()

---

## Using Your First Skill

Skills can be invoked via implicit natural language triggers or explicit command execution [README.md:31-38](). Before executing any drafting or optimization tasks, skills automatically read the positioning and brand voice context defined in `.agents/product-marketing.md` [README.md:35-38]().

For step-by-step invocation walkthroughs and examples, see [Using Your First Skill](#2.2).

**Sources:** [README.md:31-38]()

---

## Using CLI Tools

The `tools/` directory contains 60+ zero-dependency Node.js CLI tools designed for direct execution, symlinking into `PATH`, and environment-variable authentication [README.md:1-4](). Scripts support dry-run preview execution with masked credentials.

For execution flags, wrapper patterns, and API integrations, see [Using CLI Tools](#2.3).

**Sources:** [README.md:1-4]()

---

## Verification Steps

After installation, verify your environment:
1. Confirm that `.agents/skills/` contains target `SKILL.md` files [README.md:31-38]().
2. Check tool execution by running `node --check tools/clis/ga4.js`.
3. Verify that `.agents/product-marketing.md` is populated with your product and audience data [README.md:35-38]().
4. Cross-reference versions against `VERSIONS.md` [VERSIONS.md:1-10]().

**Sources:** [README.md:31-38](), [VERSIONS.md:1-10]()

---

