<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 2 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)

</details>



This guide serves as the entry point for end users on how to install, manage, and use the AI Research Skills library across various AI coding agents. It provides a high-level overview of the ecosystem, while detailed technical instructions and deep dives are maintained in child pages:
- [Installation](#2.1) — Detailed instructions for Claude Code plugin, npm CLI, and manual download methods.
- [Using Skills with AI Agents](#2.2) — Workflows and patterns for leveraging skills within AI coding agents.
- [Skills Catalog Overview](#2.3) — High-level navigation guide for the 98 skills organized across 23 categories.
- [Demos and Promo Assets](#2.4) — Walkthrough of `demos/` and the Remotion-based video promo assets.

**Scope**: This guide targets researchers, ML engineers, and students seeking to empower their coding agents with expert-level knowledge spanning 98 specialized AI research frameworks.

Sources: [README.md:1-80](), [packages/ai-research-skills/package.json:1-10]()

---

## 1. Overview: What Are AI Research Skills?

AI Research Skills are structured, production-grade knowledge modules that enable AI coding agents to assist with or autonomously execute complex AI research tasks. The repository contains **98 skills** spanning **23 categories** from model foundation and training to deployment and paper writing [README.md:20-40]().

Each skill is structured around a core `SKILL.md` file featuring YAML frontmatter metadata, accompanied by deep reference documentation, optional helper scripts, and templates [README.md:52-58]().

### Diagram: Natural Language Space to Code Entity Space — Skill Resolution

The diagram below bridges user intent expressed in natural language to the underlying code entities and files responsible for skill resolution and storage.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Intent1["User asks: 'How do I set up GRPO with verl?'"]
        Intent2["User asks: 'Configure vLLM inference serving'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CLIEntry["bin/cli.js<br/>(CLI Entry Point)"]
        PromptsMod["packages/ai-research-skills/src/prompts.js<br/>(CATEGORIES & INDIVIDUAL_SKILLS)"]
        InstallerMod["packages/ai-research-skills/src/installer.js<br/>(downloadSkills & createSymlinks)"]
        CanonicalStore["~/.orchestra/skills/<br/>(Canonical Storage Directory)"]
        SkillTarget["06-post-training/verl/SKILL.md<br/>12-inference-serving/vllm/SKILL.md"]
    end

    Intent1 --> CLIEntry
    Intent2 --> CLIEntry
    CLIEntry --> PromptsMod
    PromptsMod --> InstallerMod
    InstallerMod --> CanonicalStore
    CanonicalStore --> SkillTarget
```

Sources: [README.md:20-58](), [packages/ai-research-skills/bin/cli.js:1-8](), [packages/ai-research-skills/src/prompts.js:7-31](), [packages/ai-research-skills/src/installer.js:9-36]()

---

## 2. Installation Overview

The AI Research Skills ecosystem supports three parallel distribution workflows managed via the npm CLI, native Claude Code plugin marketplaces, or manual downloads [README.md:84-142](). 

For comprehensive step-by-step instructions, troubleshooting, and advanced configuration options (such as global symlinks vs. project-local `--local` copies), see [Installation](#2.1).

### Diagram: Natural Language Space to Code Entity Space — Installation Pipeline

This diagram maps high-level user commands to the corresponding execution functions and detection routines within the CLI package.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        InstallCmd["User command: 'npx @orchestra-research/ai-research-skills'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BinScript["packages/ai-research-skills/bin/cli.js"]
        AgentDetect["packages/ai-research-skills/src/agents.js<br/>detectAgents() / SUPPORTED_AGENTS"]
        MenuPrompt["packages/ai-research-skills/src/prompts.js<br/>askMainMenuAction()"]
        InstallerCore["packages/ai-research-skills/src/installer.js<br/>downloadSkills() & createSymlinks()"]
        LockMgmt["packages/ai-research-skills/src/installer.js<br/>readLock() / writeLock()"]
    end

    InstallCmd --> BinScript
    BinScript --> AgentDetect
    AgentDetect --> MenuPrompt
    MenuPrompt --> InstallerCore
    InstallerCore --> LockMgmt
```

Sources: [packages/ai-research-skills/package.json:1-10](), [packages/ai-research-skills/src/agents.js:14-119](), [packages/ai-research-skills/src/prompts.js:110-125](), [packages/ai-research-skills/src/installer.js:40-57]()

---

## 3. Using Skills with AI Agents

Once installed, AI coding agents (such as Claude Code, Cursor, Codex, OpenCode, and others) automatically discover and activate skills based on context [README.md:103-110](). Agents interact with the skills through three primary consumption patterns:
1. **Quick Lookup** — Reading the concise `SKILL.md` (200–500 lines) for immediate CLI commands or configurations.
2. **Deep Dive** — Traversing links from `SKILL.md` into the `references/` directory for exhaustive technical documentation.
3. **Code Generation** — Utilizing production-ready code snippets and templates from `scripts/` and `assets/`.

For complete workflows, multi-agent configuration details, and usage examples across different coding assistants, see [Using Skills with AI Agents](#2.2).

Sources: [README.md:103-110](), [packages/ai-research-skills/README.md:103-124]()

---

## 4. Skills Catalog Overview

The library features **98 skills** organized into **23 numbered categories** following the machine learning lifecycle—ranging from foundation architecture and post-training to evaluation, RAG, and paper writing [README.md:20-40]().

| Category Group | Representative Categories & Skills |
|---|---|
| **Foundation & Training** | Autoresearch (1), Ideation (2), Model Architecture (6), Tokenization (2), Fine-Tuning (5), Post-Training (8), Distributed Training (6) |
| **Optimization & Serving** | Optimization (6), Inference Serving (4), Evaluation (3), Safety & Alignment (4) |
| **Applications & Infra** | Data Processing (2), Infrastructure (3), MLOps (3), Agents (4), RAG (5), Prompt Engineering (4), Observability (2), Multimodal (7), Emerging Techniques (6) |
| **Artifacts & Writing** | ML Paper Writing (1), Research Ideation (2), Agent-Native Research Artifact (3) |

For a complete catalog with individual skill descriptions and usage highlights, see [Skills Catalog Overview](#2.3).

Sources: [README.md:24-42](), [packages/ai-research-skills/src/prompts.js:7-31]()

---

## 5. Demos and Promo Assets

The repository includes demonstration assets, autoresearch case studies, scientific plotting examples, and a Remotion-based video promotion project used for marketing and visual verification [README.md:5-7]().

For a complete walkthrough of the demo suite and promotional tooling, see [Demos and Promo Assets](#2.4).

Sources: [README.md:5-7](), [README.md:51]()

---

