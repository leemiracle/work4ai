<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the AI Research Skills system architecture. The system is designed to bridge natural language spaces in AI coding agents with expert engineering knowledge through a structured content, distribution, and consumption model.

For detailed technical breakdowns, see the following child pages:
- [Architecture Overview](#3.1) — High-level three-tier design: content layer, distribution layer, consumption layer
- [Skills Structure and Format](#3.2) — Skill directory structure, SKILL.md format, YAML frontmatter, references/, and the progressive disclosure pattern
- [Distribution System](#3.3) — Overview of the three parallel distribution mechanisms and how they work together
- [Canonical Storage Pattern](#3.4) — How `~/.orchestra-skills/` eliminates duplication through symlinks, and how local copy mode differs
- [Multi-Agent Support](#3.5) — How the system supports multiple agents (Claude Code, Cursor, Codex, OpenClaw, ...) via standardized format and agent detection

Sources: [README.md:1-79](), [CLAUDE.md:1-119]()

---

## 3.1. Architecture Overview

The AI Research Skills repository is structured around a three-tier architecture that cleanly separates content creation, multi-channel distribution, and target agent consumption. 

```mermaid
graph TB
    subgraph "Content Layer"
        Repo["GitHub Repository<br/>orchestra-research/AI-research-SKILLs"]
        Categories["23 Numbered Categories"]
        Skills["98 Skills"]
        Repo --> Categories
        Categories --> Skills
    end
    
    subgraph "Distribution Layer"
        NPM["npm CLI Package<br/>@orchestra-research/ai-research-skills"]
        Claude["Claude Plugin Marketplace<br/>.claude-plugin/marketplace.json"]
        Orchestra["Orchestra Sync Workflow<br/>sync-skills.yml"]
        
        Skills --> NPM
        Skills --> Claude
        Skills --> Orchestra
    end
    
    subgraph "Consumption Layer"
        Agents["AI Coding Agents<br/>Claude Code, Cursor, OpenClaw, ..."]
        Custom["Custom RAG / Agent Systems"]
        
        NPM --> Agents
        Claude --> Agents
        Orchestra --> Agents
        Orchestra --> Custom
    end
```

For complete technical specifications, see [Architecture Overview](#3.1).

Sources: [README.md:1-154](), [.claude-plugin/marketplace.json:1-172](), [.github/workflows/sync-skills.yml:1-64]()

---

## 3.2. Skills Structure and Format

Skills follow a rigorous authoring standard based on progressive disclosure. Each skill is encapsulated in a dedicated directory containing a core `SKILL.md` file (restricted to 200–500 lines for optimal context window performance) and an optional `references/` directory holding deep documentation (`api.md`, `tutorials.md`, `issues.md`, etc.).

```mermaid
graph LR
    SkillDir["skill-name/"]
    
    SkillDir --> SKILL["SKILL.md<br/>200-500 lines<br/>YAML frontmatter"]
    SkillDir --> Refs["references/"]
    SkillDir --> Scripts["scripts/<br/>(optional)"]
    SkillDir --> Assets["assets/<br/>(optional)"]
    
    SKILL --> Frontmatter["YAML Frontmatter<br/>name, version, author, tags"]
    SKILL --> QuickStart["Core Workflows & Checklists"]
    Refs --> DeepDocs["Deep Documentation (1 level deep)"]
```

For detailed specifications on YAML frontmatter requirements, directory structures, and quality standards, see [Skills Structure and Format](#3.2).

Sources: [CLAUDE.md:37-119](), [packages/ai-research-skills/README.md:1-156]()

---

## 3.3. Distribution System

The system provides three parallel distribution mechanisms to ensure that researchers can consume skills regardless of their preferred toolchain: the `@orchestra-research/ai-research-skills` npm CLI package, the native Claude Code plugin marketplace configuration (`.claude-plugin/marketplace.json`), and the automated GitHub Actions sync workflow (`sync-skills.yml`) that publishes zip bundles to the Orchestra backend.

```mermaid
graph TB
    Source["GitHub Repository Main Branch"]
    
    Source --> NPM["packages/ai-research-skills/<br/>npx @orchestra-research/ai-research-skills"]
    Source --> Plugin[".claude-plugin/marketplace.json<br/>Claude Marketplace"]
    Source --> Sync[".github/workflows/sync-skills.yml<br/>Orchestra API Sync"]
    
    NPM --> CLIExec["Interactive Installer & Symlinks"]
    Plugin --> MarketplaceExec["/plugin install category@ai-research-skills"]
    Sync --> CloudAPI["Supabase & Orchestra Platform"]
```

For deep dives into installer logic, marketplace schemas, and CI/CD pipelines, see [Distribution System](#3.3).

Sources: [packages/ai-research-skills/package.json:1-49](), [.claude-plugin/marketplace.json:1-172](), [.github/workflows/sync-skills.yml:1-164]()

---

## 3.4. Canonical Storage Pattern

To prevent disk bloat and ensure consistency across multiple coding agents on a single machine, the npm CLI installer employs a canonical storage pattern rooted at `~/.orchestra/skills/`. Rather than duplicating skill files for every agent, the installer downloads skills once into the canonical directory and provisions symbolic links inside each detected agent's configuration directory (`~/.claude/skills/`, `~/.cursor/skills/`, etc.). When running in local project mode (`--local`), the system falls back to a direct copy pattern accompanied by a `.orchestra-skills.json` lock file for version-controlled team sharing.

```mermaid
graph TB
    Remote["GitHub Repository"] --> CLI["packages/ai-research-skills/src/installer.js"]
    
    CLI --> Canonical["~/.orchestra/skills/<br/>Canonical Storage"]
    
    Canonical --> Symlink1["Symlink"]
    Canonical --> Symlink2["Symlink"]
    Canonical --> Symlink3["Symlink"]
    
    Symlink1 --> Claude["~/.claude/skills/"]
    Symlink2 --> Cursor["~/.cursor/skills/"]
    Symlink3 --> OpenClaw["~/.openclaw/skills/"]
```

For implementation details on symlinking, fallback copy routines, and lock file management, see [Canonical Storage Pattern](#3.4).

Sources: [packages/ai-research-skills/src/installer.js:1-211](), [packages/ai-research-skills/README.md:103-138]()

---

## 3.5. Multi-Agent Support

The library is agent-agnostic by design, supporting a wide array of AI coding assistants through standard file placement and agent auto-detection. The CLI scans standard home directories for known agent config paths (`.claude`, `.cursor`, `.codex`, `.gemini`, `.qwen`, `.config/opencode`, `.openclaw`, `.agents`, `.hermes`, `.qoder`) defined in `packages/ai-research-skills/src/agents.js`, enabling seamless skill integration across multi-agent environments.

```mermaid
graph TB
    Detector["detectAgents()<br/>packages/ai-research-skills/src/agents.js"]
    
    Detector --> Claude["Claude Code<br/>~/.claude"]
    Detector --> Cursor["Cursor<br/>~/.cursor"]
    Detector --> OpenClaw["OpenClaw<br/>~/.openclaw"]
    Detector --> Others["Other Supported Agents<br/>Codex, Gemini, Qwen, Hermes, ..."]
    
    Claude --> Target["skillsPath: ~/.claude/skills/"]
    Cursor --> Target2["skillsPath: ~/.cursor/skills/"]
    OpenClaw --> Target3["skillsPath: ~/.openclaw/skills/"]
    Others --> TargetN["skillsPath: ~/.{agent}/skills/"]
```

For complete lists of supported agents, configuration path specifications, and instructions for adding new agents, see [Multi-Agent Support](#3.5).

Sources: [packages/ai-research-skills/src/agents.js:1-179](), [packages/ai-research-skills/README.md:140-153]()

---

