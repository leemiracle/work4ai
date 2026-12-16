<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



**Claude Code Game Studios** (CCGS) is a comprehensive agent architecture designed to transform a single Claude Code session into a structured, professional game development environment. It addresses the common pitfalls of AI-assisted development—such as "spaghetti code," lack of design documentation, and scope creep—by implementing a **49-agent studio hierarchy**, **72 specialized skills**, and **12 automated quality gates**.

Instead of interacting with a single general-purpose assistant, you collaborate with a team of specialized agents (Directors, Leads, and Specialists) who enforce separation of concerns and maintain project integrity from initial brainstorm to final launch [README.md:23-30]().

### Core Components

The system is organized into several key functional areas that work in tandem to manage your project:

| Category | Count | Description |
| :--- | :--- | :--- |
| **Agents** | 49 | Specialized roles across design, programming, art, audio, narrative, QA, and production [README.md:55](). |
| **Skills** | 72 | Slash commands for automated workflows like `/sprint-plan`, `/design-system`, or `/team-combat` [README.md:56](). |
| **Hooks** | 12 | Lifecycle scripts for validation, auditing, and gap detection [README.md:57](). |
| **Rules** | 11 | Path-scoped standards for gameplay, engine, UI, and network code [README.md:58](). |
| **Templates** | 39 | Standardized documents for GDDs, ADRs, and technical specs [README.md:59](). |

Sources: [README.md:51-60](), [.claude/docs/quick-start.md:1-12]()

---

### System Organization and Hierarchy

The studio operates on a three-tier hierarchy that mirrors real-world development teams. This structure ensures that high-level vision is guarded by Directors, while technical execution is handled by Specialists.

**Studio Hierarchy Map**
```mermaid
graph TD
    subgraph Tier1 ["Tier 1: Directors (Opus)"]
        CD["creative-director"]
        TD["technical-director"]
        P["producer"]
    end

    subgraph Tier2 ["Tier 2: Department Leads (Sonnet)"]
        GD["game-designer"]
        LP["lead-programmer"]
        AD["art-director"]
        QA["qa-lead"]
        RM["release-manager"]
    end

    subgraph Tier3 ["Tier 3: Specialists (Sonnet/Haiku)"]
        GP["gameplay-programmer"]
        EP["engine-programmer"]
        SD["systems-designer"]
        LD["level-designer"]
        TA["technical-artist"]
        UX["ux-designer"]
    end

    CD --> GD
    TD --> LP
    P --> QA
    GD --> SD
    GD --> LD
    LP --> GP
    LP --> EP
    AD --> TA
    GD --> UX
```
Sources: [README.md:61-83](), [.claude/docs/quick-start.md:16-31]()

---

### Collaborative Protocol

A foundational principle of the system is **user-driven collaboration, not autonomous execution**. Agents are prohibited from making destructive changes or commits without explicit user approval. Every task follows a strict communication loop: **Question → Options → Decision → Draft → Approval**.

**Entity-to-Code Mapping: Protocol Enforcement**
```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent [".claude/agents/"]
    participant S as Skill [".claude/skills/"]
    participant H as Hook [".claude/hooks/"]
    participant FS as Filesystem

    U->>S: Executes Slash Command (e.g., /design-system)
    S->>A: Invokes Specialist Agent
    A->>U: Presents 3 Design Options (MDA/SDT aligned)
    U->>A: Selects Option & Gives Approval
    A->>H: Triggers log-agent.sh [".claude/hooks/log-agent.sh"]
    A->>FS: Writes to Template [".claude/docs/templates/"]
    H->>FS: validate-commit.sh checks JSON/Markdown [".claude/hooks/validate-commit.sh"]
    FS-->>U: Final Document Produced in "design/gdd/"
```
Sources: [.claude/agents/godot-csharp-specialist.md:10-59](), [.claude/docs/quick-start.md:74-114](), [README.md:143-145]()

---

### Navigation Guide

To explore the full capabilities of the studio, follow the links below to specific child pages:

#### [1.1 Getting Started](#)
Step-by-step guide for new users. Learn how to meet prerequisites like `jq` and `Python 3`, and run the `/start` command to choose your project path (Path A–D) [README.md:135-159]().

#### [1.2 Upgrading the Template](#)
Instructions for maintaining your project as the Studio Template evolves. Covers the three upgrade strategies (Remote Merge, Cherry-pick, Manual Copy) for preserving your game-specific configurations [UPGRADING.md:1-82]().

#### [2. Core Architecture](#)
Deep dive into the 49-agent roster, the 11 path-scoped rules in `.claude/rules/`, and the directory layout that triggers specific coding standards [docs/WORKFLOW-GUIDE.md:95-140]().

#### [3. Skills (Slash Commands)](#)
Detailed reference for all 72 commands, including onboarding (`/setup-engine`), design (`/map-systems`), and multi-agent team orchestration (`/team-combat`) [README.md:95-134]().

#### [4. Automation Hooks](#)
Technical documentation for the 12 lifecycle hooks defined in `.claude/settings.json`, including commit validation and session lifecycle management [README.md:57]().

#### [5. Engine Reference System](#)
How to use the version-pinned documentation in `docs/engine-reference/` for Godot 4, Unity, and Unreal Engine 5. Covers specialized agents like `godot-csharp-specialist` [.claude/skills/setup-engine/SKILL.md:1-101]().

#### [6. Document Templates](#)
Guide to the 39 Markdown templates for GDDs, ADRs, and UX specs located in `.claude/docs/templates/` [README.md:59]().

Sources: [README.md:33-47](), [docs/WORKFLOW-GUIDE.md:1-94](), [.claude/docs/skills-reference.md:1-128]()

---

