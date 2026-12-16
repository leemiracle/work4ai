<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



The Claude Skills repository (`https://github.com/alirezarezvani/claude-skills`) is a modular, production-ready library containing **388 agent skills** organized across **20 domains**, backed by **727 stdlib-only Python automation tools**, **842 reference guides**, and **118 agents**. Designed for interoperability, the library integrates natively with **13 AI coding tools**—including Claude Code, OpenAI Codex, Gemini CLI, Cursor, Aider, Windsurf, OpenClaw, and Hermes Agent—through standardized `SKILL.md` packages and automated conversion pipelines.

Sources: [README.md:1-11](), [.claude-plugin/marketplace.json:1-13](), [CLAUDE.md:5-12]()

---

## High-Level Architecture and Design

The repository relies on a clean separation of concerns between distribution manifests, agent orchestration frameworks, self-contained skill packages, governance standards, and automation scripts. Each skill package adheres to a uniform file structure containing master playbooks (`SKILL.md`), executable Python CLI tools (`scripts/`), curated domain knowledge (`references/`), and user-facing templates (`assets/`). 

For comprehensive details on the layered architecture, distribution manifests (`plugin.json`), skill package internal layouts, and the precise distinctions between **skills**, **agents**, and **personas**, refer to [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["User Prompt: 'Audit security & check code'"]
        NL2["User Prompt: 'Run C-level boardroom advisory'"]
    end

    subgraph "CodeEntitySpace"
        M1[".claude-plugin/marketplace.json"]
        M2[".codex-plugin/plugin.json"]
        S1["engineering-team/skills/skill-security-auditor/SKILL.md"]
        S2["engineering-team/skills/skill-security-auditor/scripts/audit_tool.py"]
        A1["c-level-agents/agents/cs-ceo-advisor.md"]
    end

    NL1 --> S1
    NL2 --> A1
    M1 -.register.-> S1
    M2 -.register.-> S1
    S1 --> S2
```
*Diagram 1: Bridging natural language requests to marketplace manifests (`.claude-plugin/marketplace.json`), skill execution paths (`SKILL.md`), and Python tools (`scripts/audit_tool.py`).*

Sources: [README.md:24-44](), [.claude-plugin/marketplace.json:1-14](), [CLAUDE.md:5-12]()

---

## Installation and Multi-Tool Support

Installing skills takes minutes across supported runtimes. Native integrations are provided for Claude Code via marketplace additions (`/plugin marketplace add`), OpenAI Codex via `npx agent-skills-cli`, Gemini CLI via `./scripts/gemini-install.sh`, and OpenClaw via bootstrap scripts. For other environments like Cursor, Aider, Windsurf, Kilo Code, OpenCode, Augment, and Antigravity, conversion scripts translate the canonical skill base into native editor rules and markdown instructions.

For step-by-step installation walkthroughs across all 13 platforms, manual installation notes, and Windows-specific configuration requirements (such as enabling symlinks and `PYTHONUTF8=1`), refer to [Quick Start and Installation](#1.2).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        U1["User Command: './scripts/install.sh --tool cursor'"]
        U2["User Command: '/plugin marketplace add alirezarezvani/claude-skills'"]
    end

    subgraph "CodeEntitySpace"
        SCRIPTS["scripts/convert.sh"]
        INSTALL["scripts/install.sh"]
        MARKET[" .claude-plugin/marketplace.json "]
        TARGET1[".cursor/rules/"]
        TARGET2["~/.claude/skills/"]
    end

    U1 --> SCRIPTS
    SCRIPTS --> INSTALL
    INSTALL --> TARGET1
    U2 --> MARKET
    MARKET --> TARGET2
```
*Diagram 2: Mapping user installation commands to repository conversion scripts (`scripts/convert.sh`), marketplace registers (`.claude-plugin/marketplace.json`), and target runtime directories (`.cursor/rules/` and `~/.claude/skills/`).*

Sources: [README.md:47-123](), [docs/getting-started.md:1-180]()

---

## Child Pages

- [Architecture Overview](#1.1) — Detailed breakdown of the 5-layer architecture, skill package directory conventions, plugin manifests, and the difference between skills, agents, and personas.
- [Quick Start and Installation](#1.2) — Complete installation guides for Claude Code, Codex, Gemini CLI, OpenClaw, Cursor, Aider, and auxiliary platforms, including Windows prerequisites.

Sources: [README.md:1-150](), [CLAUDE.md:1-25]()

---

