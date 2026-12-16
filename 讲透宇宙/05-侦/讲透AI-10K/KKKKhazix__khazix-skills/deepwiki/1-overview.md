<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The `khazix-skills` repository is a collection of structured instruction sets and methodologies designed for modern AI agents. These "skills" are built to solve specific workflow bottlenecks, such as documentation rot, deep research exhaustion, and the loss of personal voice in AI-generated content [README.md:21-24]().

The project is maintained by Khazix (Digital Life Khazix), focusing on practical, production-tested tools rather than experimental concepts [README.md:232-236]().

## System Architecture: Natural Language to Code Entity

The following diagrams illustrate how high-level user intents (Natural Language Space) map to specific technical implementations and file structures within the repository (Code Entity Space).

### Skill Execution Mapping
This diagram shows how a user's natural language request is routed through the agent to the specific skill definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'整理一下' / '/neat'"]
        B["'今天 AI 圈有什么新东西'"]
        C["'帮我调研这个产品'"]
    end

    subgraph "Code Entity Space"
        A --> D["neat-freak/SKILL.md"]
        B --> E["aihot/SKILL.md"]
        C --> F["hv-analysis/SKILL.md"]
        
        D --> G["neat-freak/references/sync-matrix.md"]
        E --> H["aihot/install.sh"]
        F --> I["hv-analysis/md_to_pdf.py"]
    end
```
Sources: [README.md:88-93](), [README.md:187-193](), [README.md:100](), [README.md:132](), [README.md:203]()

### Knowledge Layer Integration
This diagram shows how the `neat-freak` skill bridges the gap between the user's intent to "clean up" and the three distinct documentation layers defined in the codebase.

```mermaid
graph TD
    subgraph "User Intent"
        UI["'Sync my project docs'"]
    end

    subgraph "Code Entities (Target Layers)"
        UI --> L1["CLAUDE.md / AGENTS.md<br/>(Project Root)"]
        UI --> L2["docs/ / README.md<br/>(Project Documentation)"]
        UI --> L3["Agent Memory System<br/>(Platform Specific)"]
    end

    subgraph "Implementation Logic"
        L1 --- CFG[".gitignore exclusions"]
        L2 --- SMatrix["neat-freak/references/sync-matrix.md"]
    end
```
Sources: [README.md:78-82](), [README.md:70-70](), [.gitignore:17-17]()

## Core Skills

The repository currently hosts four primary skills, each serving a distinct purpose in the AI-assisted development and research lifecycle:

| Skill | Purpose | Key Feature |
|---|---|---|
| **neat-freak** | Documentation Synchronization | Reconciles code changes with `CLAUDE.md`, `README`, and Agent memory [README.md:70-70](). |
| **hv-analysis** | Deep Research | Generates 10k-30k word PDF reports using horizontal/vertical methodology [README.md:112-116](). |
| **khazix-writer** | Long-form Writing | Produces content in a specific personal voice, avoiding "AI-isms" [README.md:144-154](). |
| **aihot** | News Retrieval | Real-time AI news fetching from aihot.virxact.com without API keys [README.md:175-183](). |

## Getting Started & Installation

Skills in this repository follow the [Agent Skills](https://agentskills.io) open standard [README.md:12-12](). They are compatible with several agents, including Claude Code, Codex, OpenCode, and OpenClaw [README.md:23-23]().

Installation is typically handled via a direct URL command:
`帮我安装这个 skill：https://github.com/KKKKhazix/khazix-skills/tree/main/<skill-name>` [README.md:52-52]().

For detailed setup instructions, including platform-specific requirements and distribution channels like Tessl or ClawHub, see **[Getting Started & Installation](#1.1)**.

## Repository Structure & Conventions

The repository is organized into self-contained directories for each skill. Each directory contains a `SKILL.md` manifest which acts as the entry point for the AI agent [README.md:100]().

Key conventions include:
*   **Skill Manifests**: Every skill must have a `SKILL.md` [README.md:100]().
*   **Prompts**: Standalone, non-installable prompts are located in the `prompts/` directory [README.md:225]().
*   **Ignored Files**: Local settings and internal instructions are excluded via `.gitignore` (e.g., `tile.json`, `CLAUDE.md`) [.gitignore:11-17]().

For a full breakdown of the directory layout and file formats, see **[Repository Structure & Conventions](#1.2)**.

Sources: [README.md:21-37](), [README.md:47-55](), [README.md:210-225](), [.gitignore:1-18]()

---

