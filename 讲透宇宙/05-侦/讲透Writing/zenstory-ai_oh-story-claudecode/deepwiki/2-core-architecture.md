<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .zcode-plugin/plugin.json
- CHANGELOG.md
- README.md
- README_EN.md
- marketplace.json
- reasonix-plugin.json
- scripts/check-shared-files.sh
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-write/references/writing-workflow.md
- skills/story/VERSION

</details>



The **oh-story-claudecode** system is built on a "State-First, Outline-Enforced" philosophy. It treats creative writing as a structured engineering process, utilizing a hierarchical file-based state machine to ensure long-term narrative consistency and commercial viability across thousands of chapters.

## Foundational Design Principles

The architecture revolves around four primary pillars:
1.  **File-System State Management**: Using the local file system as the canonical source of truth for story progress, character states, and plot tracking.
2.  **Multi-Agent Orchestration**: Deploying specialized sub-agents for distinct tasks (e.g., writing, consistency checking, research) to prevent model degeneration during long-form tasks.
3.  **Outline-First Enforcement**: A mandatory gatekeeping model where prose generation is blocked unless the underlying tracking state and hierarchical outlines are synchronized.
4.  **Tracking Transaction System**: A structured `_tracking-state.json` file that acts as a ledger for all narrative changes, preventing "AI amnesia."

### System Interaction Map
The following diagram illustrates how user intent flows through the architectural layers into the final prose output.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Router["/story Router Skill [skills/story]"]
    
    subgraph "Orchestration Layer"
        Router --> LongWrite["/story-long-write [skills/story-long-write]"]
        Router --> Review["/story-review [skills/story-review]"]
        Router --> Setup["/story-setup [skills/story-setup]"]
    end

    subgraph "State & Guard Layer"
        LongWrite --> TrackingGuard["guard-outline-before-prose.sh"]
        TrackingGuard --> StateJSON["_tracking-state.json"]
        StateJSON --> ContextCard["上下文.md"]
    end

    subgraph "Execution Layer (Agents)"
        LongWrite --> Architect["story-architect (Agent)"]
        LongWrite --> Writer["narrative-writer (Agent)"]
        Writer --> Deslop["check-ai-patterns.js"]
    end

    Writer --> Prose["正文/第N章.md"]
```
Sources: [README.md:29-82](), [README.md:133-150](), [CHANGELOG.md:25-26](), [skills/story-long-write/references/artifact-protocols.md:1-28]()

---

## 2.1 File-System State & Project Structure
The codebase enforces a canonical directory layout that separates static settings from dynamic tracking. The `.active-book` pointer allows the system to manage multiple projects within a single workspace.

*   **设定/ (Settings)**: Static world-building and character profiles.
*   **大纲/ (Outlines)**: Hierarchical plans (Volume -> Unit -> Chapter).
*   **正文/ (Prose)**: The final manuscript.
*   **追踪/ (Tracking)**: The dynamic ledger of character states, plot threads, and foreshadowing.

For details, see [File-System State & Project Structure](#2.1).

Sources: [skills/story-long-write/references/artifact-protocols.md:1-28](), [CHANGELOG.md:27-28]()

---

## 2.2 Multi-Agent Architecture
To maintain high-quality prose, the system offloads specific cognitive tasks to seven specialized agents. This "mixture of experts" approach ensures that the `narrative-writer` is not distracted by world-building details or formatting rules, which are instead handled by the `story-architect` and `consistency-checker`.

| Agent Name | Primary Responsibility | File Pointer |
| :--- | :--- | :--- |
| `story-architect` | High-level plot and structural design | `.claude/agents/story-architect.json` |
| `narrative-writer` | Prose generation and scene expansion | `.claude/agents/narrative-writer.json` |
| `consistency-checker`| Cross-chapter logic and state validation | `.claude/agents/consistency-checker.json` |

For details, see [Multi-Agent Architecture](#2.2).

Sources: [README.md:127-128](), [CHANGELOG.md:19-22]()

---

## 2.3 Automation Hooks & Lifecycle Scripts
The system uses a robust hook system to intercept CLI actions. These scripts act as "Guardians" that prevent the AI from writing prose if the outline is missing or if the character tracking state is out of date.

**Execution Flow: Writing a Chapter**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Environment (Claude Code/Codex)"
    participant Hook as "guard-outline-before-prose.sh"
    participant Agent as "narrative-writer"
    participant QA as "check-prose-after-write.sh"

    User->>CLI: /story-long-write 写第10章
    CLI->>Hook: Execute Pre-Write Hook
    Hook->>Hook: Check _tracking-state.json
    Note over Hook: Block if outline < 90% target
    Hook-->>CLI: Validation Passed
    CLI->>Agent: Spawn Writer Agent
    Agent-->>CLI: Return Chapter Prose
    CLI->>QA: Execute Post-Write Hook
    QA->>QA: check-ai-patterns.js
    QA-->>User: Prose Committed to 正文/
```
Sources: [CHANGELOG.md:25-26](), [CHANGELOG.md:71-72](), [README.md:19-21]()

For details, see [Automation Hooks & Lifecycle Scripts](#2.3).

---

## 2.4 Cross-Platform Adapter System
The core logic is written in a platform-agnostic way (mostly Node.js and Bash), then wrapped in adapters for various AI CLI tools. The `story-setup` skill detects the environment and deploys the appropriate manifest files (e.g., `.codex/hooks.json` or `.claude-plugin/marketplace.json`).

*   **Supported Platforms**: Claude Code, OpenCode, Codex, ZCode, OpenClaw, Reasonix.
*   **Sync Logic**: `sync-shared-assets.py` ensures that core scripts remain byte-identical across all skill directories.

For details, see [Cross-Platform Adapter System](#2.4).

Sources: [README.md:106-123](), [scripts/check-shared-files.sh:1-56](), [.claude-plugin/marketplace.json:1-142]()

---

