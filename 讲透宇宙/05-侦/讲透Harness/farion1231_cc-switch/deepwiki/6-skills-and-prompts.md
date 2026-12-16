<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 6 Skills and Prompts · fetched 2026-11-13 -->

# Skills and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/skill.rs](src-tauri/src/commands/skill.rs)
- [src/components/skills/SkillsPage.tsx](src/components/skills/SkillsPage.tsx)
- [src/components/skills/UnifiedSkillsPanel.tsx](src/components/skills/UnifiedSkillsPanel.tsx)
- [tailwind.config.cjs](tailwind.config.cjs)

</details>



## Purpose and Scope

The Skills and Prompts subsystems provide a unified framework for managing, synchronizing, and deploying AI agent skills and system prompts across multiple CLI applications (including Claude, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, Pi, and MiniMax Code) [src-tauri/src/services/skill.rs:4-5](), [src/lib/api/skills.ts:5-15](). Instead of duplicating configuration across disparate tool directories, CC Switch utilizes a Single Source of Truth (SSOT) architecture for centralized storage in `~/.cc-switch/skills/` and database storage for prompts, deploying them on-demand to live configuration files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, etc.) [src-tauri/src/services/skill.rs:3-6]().

This page serves as a high-level overview of the skills and prompts subsystems. For detailed technical specifications, refer to the child pages:
- [Skills Discovery and Installation](#6.1) — Document skill installation from GitHub repos, ZIP files, deep links, and repository management
- [Skills SSOT and Lifecycle Management](#6.2) — Explain centralized skills storage in `~/.cc-switch/skills/`, unified skill directory mode, backup, reconciliation, and symlink/copy sync across apps
- [Prompts Management](#6.3) — Document the prompts system: database storage, Markdown editor, activation to live files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`), Pi native prompt resources, and backfill protection

Sources:
- [src-tauri/src/services/skill.rs:3-6]()
- [src/lib/api/skills.ts:5-15]()

---

## Subsystems Architecture Overview

The architecture bridges the React frontend interface components (`UnifiedSkillsPanel`, `SkillsPage`) with Rust backend execution (`SkillService`, `commands/skill.rs`) and persistent storage (`AppState::db`, `~/.cc-switch/skills/`) [src/components/skills/UnifiedSkillsPanel.tsx:115-122](), [src/components/skills/SkillsPage.tsx:157-167](), [src-tauri/src/services/skill.rs:4-6](), [src-tauri/src/commands/skill.rs:30-34]().

Title: "Skills and Prompts Subsystems Architecture"
```mermaid
graph TB
    subgraph "Frontend Code Space"
        UPS["UnifiedSkillsPanel.tsx"]
        SP["SkillsPage.tsx"]
        HOOKS["useSkills.ts"]
    end

    subgraph "Backend Code Space"
        CMD["commands/skill.rs"]
        SVC["SkillService (services/skill.rs)"]
    end

    subgraph "Persistence & FS Space"
        DB["Database (SQLite)"]
        SSOT["MasterDir (~/.cc-switch/skills/)"]
        APPS["Per-App Dirs (Claude, Codex, Gemini, etc.)"]
    end

    UPS -->|calls| HOOKS
    SP -->|calls| HOOKS
    HOOKS -->|invoke()| CMD
    CMD -->|delegates to| SVC
    SVC -->|reads/writes| DB
    SVC -->|manages files| SSOT
    SVC -->|symlink / copy| APPS
```

Sources:
- [src/components/skills/UnifiedSkillsPanel.tsx:115-122]()
- [src/components/skills/SkillsPage.tsx:157-167]()
- [src-tauri/src/commands/skill.rs:30-34]()
- [src-tauri/src/services/skill.rs:4-6]()

---

## Skills Subsystem Summary

The skills subsystem handles discovery from repositories and `skills.sh`, atomic installation, version updates, multi-app enablement toggles, and synchronization across supported CLI tools [src-tauri/src/services/skill.rs:128-191](), [src/lib/api/skills.ts:137-140]().

For detailed technical guides, see:
- [Skills Discovery and Installation](#6.1)
- [Skills SSOT and Lifecycle Management](#6.2)

Sources:
- [src-tauri/src/services/skill.rs:128-191]()
- [src/lib/api/skills.ts:137-140]()

---

## Prompts Management Summary

The prompts subsystem manages system prompts and guidelines via database persistence, a Markdown editor, and deployment to live activation targets (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) with backfill protection and Pi native prompt integration [src-tauri/src/services/skill.rs:3-6]().

For detailed implementation details, see [Prompts Management](#6.3).

Sources:
- [src-tauri/src/services/skill.rs:3-6]()

---

