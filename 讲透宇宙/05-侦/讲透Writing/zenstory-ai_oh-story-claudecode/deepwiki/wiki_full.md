# Page: Overview: oh-story-claudecode

# Overview: oh-story-claudecode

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
- skills/story/SKILL.md
- skills/story/VERSION

</details>



The `oh-story-claudecode` system is a professional-grade web novel writing toolkit designed for the Chinese web novel market. It provides a comprehensive pipeline covering trend scanning, novel deconstruction, structured writing, quality assurance (anti-AI "desloping"), and cover generation [README.md:3-7]().

The core methodology follows a three-step professional author workflow:
1.  **Scan**: Analyze trending charts to identify viable genres and character archetypes [README.md:13-15]().
2.  **Deconstruct**: Break down plot pacing and narrative beats to build modular libraries [README.md:13-15]().
3.  **Commercialize**: Apply specific narrative hooks and "payoff" (爽感) techniques to meet market expectations [README.md:13-15]().

The system is built on four architectural pillars: reverse-engineering successful hits, modular plot reconstruction, layered state management, and human-AI collaboration [README.md:17-19]().

### System Workflow
The following diagram illustrates the transition from market research to the final polished prose, mapping high-level phases to their corresponding skill implementations.

**High-Level Pipeline Mapping**
```mermaid
flowchart LR
    subgraph "Natural Language Space (User Intent)"
        A["Research Trends"]
        B["Learn Techniques"]
        C["Write Chapters"]
        D["Refine Style"]
    end

    subgraph "Code Entity Space (Skills & Commands)"
        direction TB
        S1["/story-long-scan"]
        S2["/story-long-analyze"]
        S3["/story-long-write"]
        S4["/story-deslop"]
    end

    A -.-> S1
    B -.-> S2
    C -.-> S3
    D -.-> S4

    S1 -- "Identifies Genre" --> S2
    S2 -- "Provides Modules" --> S3
    S3 -- "Generates Draft" --> S4
```
**Sources:** [README.md:27-82](), [skills/story/SKILL.md:10-35]()

---

## 1.1 Getting Started & Installation
The toolkit is designed to be cross-platform, supporting environments such as Claude Code, OpenCode, Codex, ZCode, OpenClaw, and Reasonix [README.md:5-7](). 

Installation is typically handled via `npx skills add zenstory-ai/oh-story-claudecode` [README.md:96-98](). Once installed, the `/story-setup` command initializes the local project environment, deploying necessary hooks, specialized agents, and a `.story-deployed` sentinel file to track the current `agents_version` [README.md:19-23](), [skills/story/SKILL.md:87-94]().

For details, see [Getting Started & Installation](#1.1).

**Sources:** [README.md:84-131](), [skills/story/SKILL.md:87-94]()

---

## 1.2 Skill Routing & the /story Dashboard
The `/story` skill acts as the primary router and entry point for the entire system [skills/story/SKILL.md:6-9](). It dispatches user intents to specialized sub-skills (e.g., routing "I want to write a long novel" to `/story-long-write`) [skills/story/SKILL.md:14-35]().

Beyond routing, this layer manages:
*   **Author Memory**: A persistence layer in `.story/作者记忆/` that tracks writing preferences across sessions [skills/story/SKILL.md:40-45]().
*   **Multi-Book Management**: Handling the `.active-book` pointer to switch between different novel projects in the same workspace [skills/story/SKILL.md:103-111]().
*   **Dashboard**: A local web UI launched via `scripts/dashboard-server.mjs` for browsing the deconstruction library and managing project files [skills/story/SKILL.md:46-76]().

For details, see [Skill Routing & the /story Dashboard](#1.2).

**Sources:** [skills/story/SKILL.md:6-123](), [README.md:131-133]()

---

## Multi-Agent Architecture Overview
The system bridges creative intent with structured output by employing seven specialized agents. These agents are deployed to local directories (e.g., `.claude/agents/`) during the setup phase [README.md:127-128]().

**Agent Orchestration Diagram**
```mermaid
graph TD
    subgraph "User Interface"
        U["User Input"]
        R["/story (Router)"]
    end

    subgraph "Specialized Agents (Code Entities)"
        SW["narrative-writer"]
        SA["story-architect"]
        CC["consistency-checker"]
        SE["story-explorer"]
        SR["story-researcher"]
    end

    subgraph "Project State (Filesystem)"
        T["_tracking-state.json"]
        O["大纲/ (Outline)"]
        S["设定/ (Settings)"]
    end

    U --> R
    R -- "Writing Task" --> SW
    R -- "Structural Design" --> SA
    R -- "Context Retrieval" --> SE
    
    SW -- "Updates" --> T
    SA -- "Writes" --> O
    SE -- "Reads" --> S
    CC -- "Validates" --> T
```
**Sources:** [README.md:19-21](), [README.md:127-128](), [skills/story/SKILL.md:87-93]()

---

## Navigation Guide
This wiki is organized to follow the author's journey from environment setup to final publication:

*   **Core Architecture (Section 2)**: Deep dive into the file-based state management (`_tracking-state.json`), the multi-agent system, and the cross-platform adapter logic.
*   **Writing Skills (Section 3)**: Detailed workflows for `/story-long-write` (novel-length) and `/story-short-write`, including the "7-Gate" de-slopping framework.
*   **Analysis & Research (Section 4)**: How the system deconstructs existing hits and scans market platforms like Qidian and Fanqie.
*   **Quality & Infrastructure (Sections 5-7)**: Information on adversarial reviews, CI/CD pipelines, and platform-specific synchronization scripts.

**Sources:** [README.md:27-82](), [.claude-plugin/marketplace.json:1-142]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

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
- scripts/check-story-setup-deployment.sh
- skills/story-review/SKILL.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story/VERSION

</details>



This page provides technical documentation for the installation, deployment, and initial configuration of the `oh-story-claudecode` skill pack. It covers the transition from a standard CLI environment to a specialized web-novel writing workspace.

## 1. Installation Overview

The skill pack supports multiple execution environments through a unified installation interface. It can be installed as a global CLI tool or imported directly into supported Agent platforms.

### Supported Environments
*   **Claude Code / OpenCode**: Full support for custom agents, hooks, and path-scoped rules.
*   **Codex CLI**: Support via `.codex/` configuration and Python-based hooks.
*   **ZCode**: Support via marketplace plugin, utilizing `AGENTS.md` and Node-based hooks.
*   **OpenClaw / Reasonix**: Support via local `skills/` directory and native plugin manifests.
*   **Generic Web AI**: Support via standard `AGENTS.md` and file-based skill discovery.

### Installation Methods
1.  **CLI Installation**: Use `npx skills add zenstory-ai/oh-story-claudecode -y -g` for global availability [README.md:96-102]().
2.  **Natural Language Import**: In supported environments, providing the GitHub URL (`https://github.com/zenstory-ai/oh-story-claudecode`) triggers the platform's native skill ingestion [README.md:86-92]().

---

## 2. The `/story-setup` Deployment Engine

The `story-setup` skill is the infrastructure orchestrator. Its primary role is to deploy platform-specific "sentinels," hooks, and specialized agents into the user's project directory [skills/story-setup/SKILL.md:7-9]().

### Phase 1: Environment Detection
The engine performs a multi-step detection to identify the target CLI and project state:
1.  **Sentinel Check**: Looks for `.story-deployed` to determine the current `agents_version` and `target_cli` [skills/story-setup/SKILL.md:21-25]().
2.  **Platform Probing**: Scans for signature files (e.g., `opencode.json`, `.codex/`, `.zcode/`, `reasonix-plugin.json`) to auto-select the deployment strategy [skills/story-setup/SKILL.md:35-54]().
3.  **Project Identification**: Detects existing book structures by looking for `追踪/` (Tracking) directories and the `.active-book` pointer [skills/story-setup/SKILL.md:26-34]().

### Phase 2: Infrastructure Deployment
The deployment follows a "Merge over Replace" philosophy [skills/story-setup/SKILL.md:11]().

| Target Component | Source Path | Logic |
| :--- | :--- | :--- |
| **Sentinels** | Generated | Writes `.story-deployed` with versioning metadata. |
| **Hooks** | `references/templates/hooks/` | Recursive replacement of `.claude/hooks/` [skills/story-setup/SKILL.md:82](). |
| **Agents** | `references/templates/agents/` | Deploys `.md` (Claude) or `.toml` (Codex) agent definitions [skills/story-setup/SKILL.md:84](). |
| **Rules** | `references/templates/rules/` | Deploys path-scoped `.md` rules [skills/story-setup/SKILL.md:83](). |
| **Settings** | `references/templates/settings-hooks.json` | Merges hook registrations into `.claude/settings.local.json` [skills/story-setup/SKILL.md:86](). |

**Sources:** [skills/story-setup/SKILL.md:15-90](), [README.md:104-123]()

---

## 3. Data Flow: Installation to Execution

The following diagram illustrates how the `story-setup` skill bridges the gap between the global repository and the local project workspace.

### System Initialization Flow
```mermaid
graph TD
    subgraph "Global/NPM Space"
        [GlobalPackage] --> |"npx skills add"| [LocalStore]
    end

    subgraph "Project Space"
        [UserProject] --> |"/story-setup"| [SetupSkill]
        [SetupSkill] --> [Phase1_Detect]
        [Phase1_Detect] --> |"Check .story-deployed"| [SentinelData]
        
        [SetupSkill] --> [Phase2_Deploy]
        [Phase2_Deploy] --> |"merge-claude-settings.py"| [ClaudeSettings]
        [Phase2_Deploy] --> |"copy-path-safety.py"| [FileSystem]
        
        [FileSystem] --> |"Deploy"| [HooksDir]
        [FileSystem] --> |"Deploy"| [AgentsDir]
        [FileSystem] --> |"Write"| [SentinelFile]
    end

    subgraph "Runtime Space"
        [ClaudeCodeSession] --> |"SessionStart Hook"| [SentinelFile]
        [SentinelFile] --> |"Verify Version"| [SessionStart]
        [SessionStart] --> |"Load"| [AgentsDir]
    end

    style SentinelFile stroke-dasharray: 5 5
```
**Sources:** [skills/story-setup/SKILL.md:15-90](), [skills/story-setup/references/templates/hooks/session-start.sh:42-79]()

---

## 4. The `.story-deployed` Sentinel

The `.story-deployed` file serves as the single source of truth for the deployment state. It prevents version drift and ensures that all hooks and agents are compatible with the current skill pack version.

### Key Metadata Fields
*   **`agents_version`**: The current contract version for specialized agents (e.g., `25`). If this is lower than the skill pack's requirement, a redeploy is forced [skills/story-setup/SKILL.md:22-24]().
*   **`target_cli`**: A comma-separated list of environments the project is configured for (e.g., `claude-code,codex`) [skills/story-setup/SKILL.md:25]().
*   **`references_dir`**: Pointer to the local copy of the reference bundle used by agents [skills/story-setup/SKILL.md:89]().

**Sources:** [skills/story-setup/SKILL.md:89](), [skills/story-setup/references/templates/hooks/session-start.sh:64-89]()

---

## 5. First-Run Workflow

Upon the first session start after deployment, the system executes a series of "Guards" and "Detectors" via the `session-start.sh` hook.

### Hook Execution Sequence
1.  **Library Check**: Verifies `lib/common.sh` and `lib/sentinel.sh` exist [skills/story-setup/references/templates/hooks/session-start.sh:13-20]().
2.  **Environment Validation**:
    *   Detects `node` runtime availability (required for prose guards and commit validation) [skills/story-setup/references/templates/hooks/session-start.sh:58-62]().
    *   Checks for missing hook files against a hardcoded manifest [skills/story-setup/references/templates/hooks/session-start.sh:44-53]().
3.  **Context Injection**:
    *   Reads the `.active-book` pointer to locate the current writing project [skills/story-setup/references/templates/hooks/session-start.sh:131]().
    *   Extracts the first 18 lines of `追踪/上下文.md` (Context Card) to provide the LLM with immediate situational awareness [skills/story-setup/references/templates/hooks/session-start.sh:132-139]().
4.  **Update Notification**: Performs a throttled (24h) check against GitHub for new releases [skills/story-setup/references/templates/hooks/session-start.sh:155-177]().

### Deployment & Runtime Relationship
```mermaid
graph LR
    subgraph "Code Entity Space"
        [SKILL_MD] -- "Defines" --> [story-setup]
        [story-setup] -- "Deploys" --> [session-start_sh]
        [session-start_sh] -- "Calls" --> [sentinel_sh]
        [session-start_sh] -- "Calls" --> [common_sh]
        [session-start_sh] -- "Reads" --> [SENTINEL_FILE]
    end

    subgraph "Natural Language Space"
        [UserCommand] -- "/story-setup" --> [story-setup]
        [CLI_Startup] -- "Event" --> [session-start_sh]
        [SENTINEL_FILE] -- "Identifies" --> [ProjectState]
        [ProjectState] -- "Status" --> [UserUI]
    end

    [SENTINEL_FILE] -.-> [".story-deployed"]
    [SKILL_MD] -.-> ["skills/story-setup/SKILL.md"]
    [session-start_sh] -.-> [".claude/hooks/session-start.sh"]
```
**Sources:** [skills/story-setup/SKILL.md:82](), [skills/story-setup/references/templates/hooks/session-start.sh:1-115](), [scripts/check-story-setup-deployment.sh:119-159]()

---

## 6. Technical Safeguards

### Recursive Copy Safety
The deployment uses `scripts/copy-path-safety.py` to prevent "self-nesting" errors (e.g., copying `skills/` into `skills/story-setup/skills/`). It uses `realpath` and `samefile` semantics to resolve symlinks and ensure the target directory is not a descendant of the source [skills/story-setup/SKILL.md:73-75]().

### Node.js Bridge (`story_hook_cli.js`)
Most complex validations (JSON parsing for tracking state, word counting, and AI pattern detection) are implemented in `story_hook_core.js`. The Bash hooks act as lightweight wrappers that delegate to `story_hook_cli.js` [scripts/check-story-setup-deployment.sh:137-155](). If `node` is missing, the system provides a "fail-open" warning while maintaining basic Bash-based outline guards [skills/story-setup/references/templates/hooks/session-start.sh:58-62]().

**Sources:** [skills/story-setup/SKILL.md:73-75](), [scripts/check-story-setup-deployment.sh:137-155](), [skills/story-setup/references/templates/hooks/session-start.sh:58-62]()

---

# Page: Skill Routing & the /story Dashboard

# Skill Routing & the /story Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story/SKILL.md
- skills/story/assets/app.js
- skills/story/assets/styles.css
- skills/story/references/author-memory.md
- skills/story/scripts/dashboard-server.mjs
- tests/dashboard-server.test.mjs
- tests/e2e/dashboard.spec.mjs

</details>



The `/story` skill serves as the primary gateway and intelligent router for the entire `oh-story-claudecode` skill pack. It is responsible for interpreting natural language intent, dispatching tasks to specialized sub-skills, managing multi-book project states, and hosting the local web-based Dashboard UI for project management.

[skills/story/SKILL.md:1-6]()

## 1. Intent Routing & Dispatch

The router analyzes user input to match keywords against a predefined routing table. When a match is found, it dispatches the request to the specific skill using the platform's native skill execution mechanism (e.g., `Skill()` calls in Claude Code, `$command` in Codex, or `/skill` in OpenClaw).

### Routing Table Summary
| Intent | Keywords | Target Skill |
|---|---|---|
| Long-form Writing | "Start book", "Outline", "Serial" | `/story-long-write` |
| Short-form Writing | "Short story", "10k words" | `/story-short-write` |
| Analysis/Deconstruction | "Analyze this book", "Golden 3 chapters" | `/story-long-analyze` / `/story-short-analyze` |
| Market Scanning | "What's popular", "Qidian/Fanqie rankings" | `/story-long-scan` / `/story-short-scan` |
| Refinement | "De-slop", "Too AI-ish" | `/story-deslop` |
| Quality Review | "Consistency check", "Review manuscript" | `/story-review` |
| Setup/Environment | "Setup", "Initialize" | `/story-setup` |
| Infrastructure | "Browser", "CDP", "Import" | `/browser-cdp` / `/story-import` |

[skills/story/SKILL.md:10-35]()

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language requests are mapped to specific system components and scripts.

```mermaid
graph TD
    User["User Request ('I want to write a novel')"] --> Router["/story Router (SKILL.md)"]
    Router -->|Match Intent| Dispatcher["Platform Dispatcher"]
    
    subgraph "Skill Entity Space"
        Dispatcher -->|/story-long-write| LongWrite["Long-Form Skill"]
        Dispatcher -->|/story-deslop| Deslop["Deslop Skill"]
        Dispatcher -->|/story-setup| Setup["Setup Skill"]
    end

    subgraph "Specialized Agents"
        Router -->|'Search character'| Explorer["story-explorer agent"]
        Router -->|'Research topic'| Researcher["story-researcher agent"]
    end

    subgraph "Fallback Mechanism"
        Explorer -->|Missing Agent| DirectLookup["Direct Grep/Read (scripts/story_hook_core.js)"]
    end
```
**Sources:** [skills/story/SKILL.md:7-35](), [skills/story/SKILL.md:85-93]()

## 2. Multi-Book Management

The system supports multiple books within a single workspace. The router manages this via the `.active-book` sentinel file located at the project root.

- **Discovery:** The router identifies project directories by looking for subdirectories containing `追踪/` (Tracking) or `设定/` (Settings) folders [skills/story/SKILL.md:107-108]().
- **Switching:** When a user requests to "switch books," the router lists all discovered projects, identifies the current one via `.active-book`, and updates the sentinel file with the relative path of the new selection [skills/story/SKILL.md:109-110]().
- **State Perception:** Before routing, the system checks for the existence of `.story-deployed`. If missing, it prompts the user to run `/story-setup` [skills/story/SKILL.md:95-102]().

**Sources:** [skills/story/SKILL.md:95-111]()

## 3. Author Memory System

The Author Memory system persists creative preferences across sessions without storing plot-specific facts. It utilizes a structured pipeline managed by `scripts/author_memory_commit.py`.

### Memory Architecture
- **Storage:** Data is stored in `{workspace}/.story/作者记忆/` [skills/story/references/author-memory.md:20-23]().
- **Primary State:** `_author-memory-state.json` is the single source of truth [skills/story/references/author-memory.md:24]().
- **Human Views:** `作者画像.md` (Portrait) and `待确认.md` (Pending) are generated from the JSON state and should not be edited manually [skills/story/references/author-memory.md:25-30]().

### Data Flow for Memory Commitment
```mermaid
sequenceDiagram
    participant U as User
    participant R as /story Router
    participant S as author_memory_commit.py
    participant F as _author-memory-state.json

    U->>R: "Remember my style: short dialogue"
    R->>S: record --input {event.json}
    S->>S: Validate Schema & Revision
    S->>F: Update JSON State
    S->>S: Regenerate Markdown Views (作者画像.md)
    S-->>R: Author Memory Receipt (rN)
    R-->>U: "Preference saved (Receipt: rN)"
```
**Sources:** [skills/story/SKILL.md:40-45](), [skills/story/references/author-memory.md:88-103]()

## 4. The /story Dashboard

The Dashboard is a local web-based IDE designed for novel management, deconstruction library browsing, and file editing. It is launched via `node scripts/dashboard-server.mjs`.

### Technical Implementation
- **Server:** A Node.js HTTP server that listens strictly on `127.0.0.1` for security [skills/story/scripts/dashboard-server.mjs:5-63]().
- **Project Identification:** 
    - **Long-form:** Directories containing `正文` (Prose), `大纲` (Outline), `设定` (Settings), or `追踪` (Tracking) [skills/story/scripts/dashboard-server.mjs:25]().
    - **Short-form:** Directories with `正文.md` plus either `小节大纲.md` or `设定.md` [skills/story/scripts/dashboard-server.mjs:26-27]().
- **File Safety:** Implements `withSerializedFileMutation` to prevent race conditions during saves and uses SHA-256 `fileVersion` hashes to detect external modifications [skills/story/scripts/dashboard-server.mjs:81-102]().
- **Search:** Server-side scanning with a depth limit of 20 and a budget of 5000 nodes to ensure performance in large workspaces [skills/story/scripts/dashboard-server.mjs:45-47]().

### Frontend Components
The frontend (`assets/app.js`) maintains a complex state including `expandedDirs` and `collapsedDirs` to preserve the user's tree view across refreshes [skills/story/assets/app.js:1-20](). It handles EOL (End of Line) normalization, ensuring that files with `CRLF` or `LF` are preserved correctly without creating unnecessary git diffs [skills/story/assets/app.js:125-155]().

**Sources:** [skills/story/scripts/dashboard-server.mjs:1-177](), [skills/story/assets/app.js:1-200](), [tests/dashboard-server.test.mjs:150-162]()

---

# Page: Core Architecture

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

# Page: File-System State & Project Structure

# File-System State & Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- skills/story-import/SKILL.md
- skills/story-import/references/tracking-transaction.md
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-long-write/references/state-tracking.md
- skills/story-long-write/references/tracking-transaction.md
- skills/story-long-write/references/workflow-daily.md
- skills/story-long-write/references/workflow-revision.md
- skills/story-review/references/quality-checklist.md
- skills/story-review/references/tracking-transaction.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-write/references/writing-workflow.md

</details>



This page details the technical implementation of the oh-story-claudecode file-system architecture. The system employs a **File-Based State Machine** design where the directory structure acts as the primary database, and a centralized JSON file serves as the transactional single source of truth.

## 1. Canonical Directory Layout

The project structure is strictly enforced to ensure cross-agent compatibility and reliable state tracking. Each novel project resides in its own directory (the "Book Root"), identified by the `.active-book` pointer at the repository root.

### 1.1 Directory Definitions

| Directory | Purpose | Key Files |
|:---|:---|:---|
| `设定/` | Static project foundations and world-building. | `题材定位.md`, `角色/{名}.md`, `关系.md` |
| `大纲/` | Hierarchical narrative planning. | `大纲.md`, `卷纲_第X卷.md`, `细纲_第N章.md` |
| `正文/` | The generated manuscript. | `第NNN章_标题.md` |
| `追踪/` | Dynamic state management (The "Database"). | `_tracking-state.json`, `上下文.md`, `伏笔.md` |
| `对标/` | Reference materials for style and rhythm. | `{书名}/拆文报告.md`, `{书名}/原文/` |
| `拆文库/` | Source data for reverse-engineering and imports. | `_meta.json`, `剧情/`, `人物/` |

### 1.2 State Flow Diagram
The following diagram illustrates how intent flows from planning (`大纲/`) to execution (`正文/`) and is finally persisted in the state layer (`追踪/`).

```mermaid
graph TD
    subgraph Planning ["Planning Space (大纲/)"]
        A["大纲.md (Series)"] --> B["卷纲 (Volume)"]
        B --> C["细纲 (Chapter Plan)"]
    end

    subgraph Execution ["Execution Space (正文/)"]
        D["narrative-writer"] --> E["正文/第N章.md"]
    end

    subgraph Tracking ["State Space (追踪/)"]
        F["_tracking-state.json (SSOT)"]
        G["上下文.md (Context Card)"]
        H["角色状态/ (Snapshots)"]
        I["逐章记录/ (Deltas)"]
    end

    C --> D
    E --> J["scripts/tracking_commit.py"]
    J --> F
    F -- "Deterministically Derived" --> G
    F -- "Deterministically Derived" --> H
    F -- "Deterministically Derived" --> I
```

**Sources:** [skills/story-long-write/references/artifact-protocols.md:1-28](), [skills/story-long-write/references/workflow-daily.md:23-40]()

---

## 2. The Tracking System (SSOT)

The `追踪/` (Tracking) directory implements a **Single Source of Truth (SSOT)** pattern. The system distinguishes between the **Authority Layer** (JSON) and the **Projection Layer** (Markdown).

### 2.1 `_tracking-state.json`
This is the unique structured authority for the project. It contains the complete current state of the story world, including character attributes, unresolved foreshadowing, and the timeline.

*   **Implementation**: Managed via `scripts/tracking_commit.py`.
*   **Version Control**: Uses `state_revision` to prevent stale transactions.
*   **Data Structure**: Includes `last_chapter`, `imported_through_chapter`, and the full `context` object.

### 2.2 `追踪/上下文.md` (The Context Card)
A strictly formatted Markdown file derived from the JSON state. It is designed to be the primary "Hot Context" for LLM agents, limited to ~12KB to save tokens while maintaining continuity.

**Fixed 7-Section Schema:**
1.  `## 当前位置` (Current Position)
2.  `## 长期约束` (Long-term Constraints)
3.  `## 核心角色状态` (Active Character States - Max 6)
4.  `## 活跃伏笔` (Active Foreshadowing - Max 8)
5.  `## 近三章速记` (Last 3 Chapters Summary)
6.  `## 下一章承诺` (Commitments for Next Chapter)
7.  `## 连贯性风险` (Continuity Risks)

**Sources:** [skills/story-long-write/references/tracking-transaction.md:1-15](), [skills/story-long-write/references/workflow-daily.md:42-60]()

---

## 3. Data Flow & Transaction Logic

Writing a chapter is treated as a database transaction. Agents cannot directly modify Markdown files in `追踪/`; they must submit a `Transaction JSON` to the `tracking_commit.py` tool.

### 3.1 Transaction Execution Diagram
This diagram bridges the Natural Language Space (Agent output) to the Code Entity Space (`tracking_commit.py` logic).

```mermaid
sequenceDiagram
    participant Agent as "narrative-writer (Agent)"
    participant Tool as "scripts/tracking_commit.py"
    participant SSOT as "_tracking-state.json"
    participant View as "Markdown Views (e.g., 上下文.md)"

    Note over Agent: Completes Chapter N
    Agent->>Tool: commit(Transaction_JSON)
    Note right of Tool: Validates expected_state_revision
    Tool->>SSOT: Read current state
    Tool->>Tool: Apply delta (Result, CharacterChanges, etc.)
    Tool->>SSOT: Atomic Update (Write new JSON)
    par Render Projections
        Tool->>View: Update 上下文.md
        Tool->>View: Update 角色状态/{名}.md
        Tool->>View: Update 伏笔.md
        Tool->>View: Write 逐章记录/第N章.md
    end
    Tool-->>Agent: Success (New state_revision)
```

### 3.2 Key Functions & Commands
*   `tracking_commit.py init`: Initializes a new book. Sets `last_chapter=0` or `N` (if importing). [skills/story-long-write/references/tracking-transaction.md:21-26]()
*   `tracking_commit.py commit`: Executes an `append` or `revision` mode transaction. Enforces schema validation and volume limits. [skills/story-long-write/references/tracking-transaction.md:22-30]()
*   `tracking_commit.py check`: Performs a parity check between the JSON authority and Markdown projections. If they differ, the system enters a "fail-fast" state until a `revision` transaction fixes the views. [skills/story-long-write/references/workflow-daily.md:31-36]()

**Sources:** [skills/story-long-write/references/tracking-transaction.md:16-37](), [skills/story-long-write/references/workflow-daily.md:50-63]()

---

## 4. Project Pointers & Active State

The repository manages multiple books simultaneously using a pointer system.

*   **`.active-book`**: A file at the repository root containing the relative path to the currently active project directory.
*   **`.story-deployed`**: A sentinel file generated by `/story-setup` that indicates the environment is ready (hooks and agents installed). It tracks `agents_version` to ensure compatibility. [skills/story-import/SKILL.md:15-18]()
*   **`设定/题材定位.md`**: Contains the `主对标书` (Primary Benchmark) field, which routes the `story-explorer` agent to the correct `对标/` sub-directory for style recall. [skills/story-long-write/references/workflow-daily.md:9-10]()

### 4.1 Import & Reverse Engineering
When an existing novel is imported via `/story-import`, the system uses the `chapter-extractor` agent to populate the `拆文库/` and then migrates those assets into the canonical `设定/`, `大纲/`, and `正文/` structure. The `last_chapter` in `_tracking-state.json` is set to the final imported chapter, allowing the `narrative-writer` to resume from `N+1`.

**Sources:** [skills/story-import/SKILL.md:28-35](), [skills/story-import/SKILL.md:51-61]()

---

# Page: Multi-Agent Architecture

# Multi-Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-import/references/structure-mapping-long.md
- skills/story-long-write/references/workflow-setup.md
- skills/story-setup/references/codex/agents/consistency-checker.toml
- skills/story-setup/references/codex/agents/narrative-writer.toml
- skills/story-setup/references/codex/agents/story-architect.toml
- skills/story-setup/references/codex/agents/story-explorer.toml
- skills/story-setup/references/opencode/agents/consistency-checker.md
- skills/story-setup/references/opencode/agents/narrative-writer.md
- skills/story-setup/references/opencode/agents/story-architect.md
- skills/story-setup/references/opencode/agents/story-explorer.md
- skills/story-setup/references/templates/agents/character-designer.md
- skills/story-setup/references/templates/agents/consistency-checker.md
- skills/story-setup/references/templates/agents/narrative-writer.md
- skills/story-setup/references/templates/agents/story-architect.md
- skills/story-setup/references/templates/agents/story-explorer.md
- skills/story-setup/references/templates/agents/story-researcher.md
- skills/story-setup/references/templates/rules/story-outline.md

</details>



The **oh-story-claudecode** system utilizes a specialized multi-agent orchestration layer to handle the complex, hierarchical nature of novel writing. By decomposing the creative process into seven distinct roles, the system ensures high-quality prose, structural integrity, and long-term narrative consistency. These agents are deployed as platform-specific sub-agents across supported environments (Claude Code, OpenCode, Codex, etc.) and follow strict role boundaries to prevent "AI-slop" and logical drift.

## Agent Taxonomy and Role Definitions

The architecture defines seven specialized agents, each with unique model assignments, tool access, and domain expertise.

### 1. Story Architect (`story-architect`)
*   **Role**: Macro-level structural design. Responsible for genre positioning, world-building, outline arrangement, and narrative engineering (hooks, suspense, reversals) [skills/story-setup/references/templates/agents/story-architect.md:2-5]().
*   **Model**: Claude 3.5 Opus (for deep reasoning) [skills/story-setup/references/templates/agents/story-architect.md:9]().
*   **Key Function**: Enforces the "Outline-First" model, ensuring every chapter serves a specific structural purpose (e.g., Pressure, Power Reveal, Cognitive Subversion) [skills/story-setup/references/templates/agents/story-architect.md:76-77]().

### 2. Narrative Writer (`narrative-writer`)
*   **Role**: Prose generation and "de-slopping." Focuses on scene execution using the "Three-Dimension Integration" (Action, Perception, Reaction) and adheres to the 7-Gate Anti-AI framework [skills/story-setup/references/templates/agents/narrative-writer.md:3-7]().
*   **Model**: Claude 3.5 Sonnet (for stylistic fluidity) [skills/story-setup/references/templates/agents/narrative-writer.md:10]().
*   **Constraint**: Strictly forbidden from inventing new plot points not found in the chapter outline [skills/story-setup/references/narrative-writer.md:32-33]().

### 3. Consistency Checker (`consistency-checker`)
*   **Role**: Read-only logical validation. Detects contradictions in character attributes, timeline drift, and world-rule violations [skills/story-setup/references/templates/agents/consistency-checker.md:3-5]().
*   **Model**: Claude 3.5 Haiku (for fast retrieval/logic) [skills/story-setup/references/templates/agents/consistency-checker.md:10]().
*   **Workflow**: Uses a `grep-first` approach to build a dynamic terminology list before performing reasoning-based conflict detection [skills/story-setup/references/templates/agents/consistency-checker.md:20-21]().

### 4. Story Explorer (`story-explorer`)
*   **Role**: Project-wide structural query engine. Responds to requests regarding character status, foreshadowing progress, and timeline nodes [skills/story-setup/references/templates/agents/story-explorer.md:3-6]().
*   **Key Function**: Loads context for the writing pipeline, including benchmark style data and reader-known vs. author-truth timelines [skills/story-explorer.md:131-137]().

### 5. Character Designer (`character-designer`)
*   **Role**: Character depth and dialogue mastery. Manages character files, motivation chains, and unique linguistic profiles (7-dimension differentiation) [skills/story-setup/references/templates/agents/character-designer.md:4-6]().

### 6. Chapter Extractor (`chapter-extractor`)
*   **Role**: Deconstruction specialist. Analyzes existing text to reverse-engineer outlines and character states for the `拆文库/` (Analysis Library) [skills/story-import/references/structure-mapping-long.md:25-31]().

### 7. Story Researcher (`story-researcher`)
*   **Role**: Market intelligence and factual research. Scans platforms (Qidian, Fanqie, etc.) and provides domain-specific knowledge to the architect [skills/story-long-write/references/workflow-setup.md:13-14]().

---

## Data Flow & Agent Interaction

The following diagram illustrates how the main writing skill orchestrates sub-agents during a standard chapter production cycle.

**Diagram: Chapter Generation Orchestration**
```mermaid
graph TD
    Main["/story-long-write (Phase 4)"] -->|1. Load Context| Explorer["Agent: story-explorer"]
    Explorer -->|Read| Tracking["追踪/_tracking-state.json"]
    Explorer -->|Read| Context["追踪/上下文.md"]
    
    Main -->|2. Refine Outline| Architect["Agent: story-architect"]
    Architect -->|Read| RefRhythm["agent-references/outline-rhythm.md"]
    Architect -->|Write| ChapterOutline["大纲/细纲_第N章.md"]
    
    Main -->|3. Generate Prose| Writer["Agent: narrative-writer"]
    Writer -->|Read| ChapterOutline
    Writer -->|Read| Craft["agent-references/writing-craft.md"]
    Writer -->|Write| Prose["正文/第N章.md"]
    
    Main -->|4. Validate| Checker["Agent: consistency-checker"]
    Checker -->|Grep| Setting["设定/世界观/"]
    Checker -->|Report| ConflictReport["S1-S4 Conflicts"]
```
**Sources**: [skills/story-setup/references/templates/agents/story-architect.md:6-7](), [skills/story-setup/references/templates/agents/narrative-writer.md:6-7](), [skills/story-setup/references/templates/agents/story-explorer.md:7-8](), [skills/story-setup/references/templates/agents/consistency-checker.md:6]().

---

## Platform-Specific Deployment

Agents are defined in a platform-agnostic template format and then synchronized into platform-specific configurations (Claude Code, OpenCode, Codex, ZCode) via lifecycle scripts.

### Model & Turn Assignments

| Agent | Model Assignment | Max Turns | Primary Platform Hook |
| :--- | :--- | :--- | :--- |
| `story-architect` | `opus` | 30 | `.claude/agents/story-architect.md` |
| `narrative-writer` | `sonnet` | 30 | `.claude/agents/narrative-writer.md` |
| `consistency-checker` | `haiku` | 15 | `.claude/agents/consistency-checker.md` |
| `story-explorer` | `haiku` | 15 | `.claude/agents/story-explorer.md` |
| `character-designer` | `sonnet` | 25 | `.claude/agents/character-designer.md` |

**Sources**: [skills/story-setup/references/templates/agents/story-architect.md:9-10](), [skills/story-setup/references/templates/agents/narrative-writer.md:10-11](), [skills/story-setup/references/templates/agents/consistency-checker.md:10-13](), [skills/story-setup/references/templates/agents/character-designer.md:8-10]().

### Cross-Platform Entity Mapping

This diagram bridges the conceptual "Agent Roles" to the actual filesystem entities and model behaviors defined in the codebase.

**Diagram: Entity Mapping Space**
```mermaid
graph LR
    subgraph "Natural Language Space (Roles)"
        ArchitectRole["Story Architect"]
        WriterRole["Narrative Writer"]
        CheckerRole["Consistency Checker"]
    end

    subgraph "Code Entity Space (Files & Models)"
        ArchitectFile[".claude/agents/story-architect.md"]
        WriterFile[".claude/agents/narrative-writer.md"]
        CheckerFile[".claude/agents/consistency-checker.md"]
        
        OpusModel["Model: opus"]
        SonnetModel["Model: sonnet"]
        HaikuModel["Model: haiku"]
    end

    ArchitectRole -.-> ArchitectFile
    ArchitectFile --> OpusModel
    
    WriterRole -.-> WriterFile
    WriterFile --> SonnetModel
    
    CheckerRole -.-> CheckerFile
    CheckerFile --> HaikuModel
```
**Sources**: [skills/story-setup/references/templates/agents/story-architect.md:1-14](), [skills/story-setup/references/templates/agents/narrative-writer.md:1-18](), [skills/story-setup/references/templates/agents/consistency-checker.md:1-14]().

---

## Operational Safeguards

### Read-Only vs. Write-Access
To prevent accidental state corruption, agents are strictly partitioned by tool access:
*   **Read-Only Agents**: `story-explorer` and `consistency-checker` are explicitly disallowed from using `Write`, `Edit`, or `Bash` tools [skills/story-setup/references/templates/agents/story-explorer.md:11](), [skills/story-setup/references/templates/agents/consistency-checker.md:9]().
*   **Write-Access Agents**: `story-architect`, `narrative-writer`, and `character-designer` possess `Write` and `Edit` permissions to generate outlines, prose, and character profiles [skills/story-setup/references/templates/agents/story-architect.md:8](), [skills/story-setup/references/templates/agents/narrative-writer.md:8]().

### Hierarchy and Nesting
The system follows a flat "Spawn" architecture. **Sub-agents are not permitted to spawn other sub-agents.** For example, the `narrative-writer` cannot call `story-review`, as this would lead to silent downgrades in Claude Code's execution environment [skills/story-setup/references/templates/agents/narrative-writer.md:14-16](). Instead, all agent orchestration is handled by the parent Skill (e.g., `story-long-write`).

**Sources**: [skills/story-setup/references/templates/agents/narrative-writer.md:8-16](), [skills/story-setup/references/templates/agents/story-explorer.md:11](), [skills/story-setup/references/templates/agents/consistency-checker.md:9-12]().

---

# Page: Automation Hooks & Lifecycle Scripts

# Automation Hooks & Lifecycle Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-hook-locale-safety.sh
- scripts/check-hook-regex-sync.sh
- scripts/check-python-invocation.sh
- scripts/check-story-setup-deployment.sh
- scripts/test-hook-encoding-portable.sh
- scripts/test-prose-net-parity.sh
- skills/story-review/SKILL.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/codex/hooks/story_codex_hook.py
- skills/story-setup/references/opencode/story_hook_core.js
- skills/story-setup/references/templates/hooks/check-prose-after-write.sh
- skills/story-setup/references/templates/hooks/detect-story-gaps.sh
- skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh
- skills/story-setup/references/templates/hooks/lib/common.sh
- skills/story-setup/references/templates/hooks/post-compact.sh
- skills/story-setup/references/templates/hooks/pre-compact.sh
- skills/story-setup/references/templates/hooks/session-end.sh
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-setup/references/templates/hooks/story_hook_cli.js
- skills/story-setup/references/templates/hooks/story_hook_core.js
- skills/story-setup/references/templates/hooks/validate-story-commit.sh
- skills/story-setup/references/zcode/hooks/story_hook_core.js

</details>



The `oh-story-claudecode` system employs a multi-layered automation architecture to enforce narrative consistency, validate project state, and prevent AI-generated "slop" from entering the codebase. These hooks are deployed during the `/story-setup` process and integrated into the host CLI's lifecycle (e.g., `PreToolUse`, `PostToolUse`, `session-start`).

## Core Architecture & Shared Logic

To ensure behavior parity across different platforms (Claude Code, Codex, ZCode, OpenCode), the system utilizes a shared core library and a CLI bridge.

### Shared Library: `story_hook_core.js`
The `story_hook_core.js` file is the "single source of truth" for logic regarding project structure discovery, tracking state validation, and prose filtering. It is deployed as byte-identical copies across all platforms to ensure consistent enforcement [skills/story-setup/references/templates/hooks/session-start.sh:82-82]().

Key functions include:
- `discoverActiveBook(root)`: Locates the currently active book directory by checking `.active-book` or searching for `追踪/` and `正文/` directories within a 4-level depth limit [skills/story-setup/references/templates/hooks/story_hook_core.js:62-81]().
- `trackingCheckpointIssue(book, ...)`: Validates that `_tracking-state.json` exists, uses `schema_version: 4`, and that the `state_revision` matches the `上下文.md` file [skills/story-setup/references/templates/hooks/story_hook_core.js:108-149]().
- `proseNetFindings(text)`: Implements the "Lightweight Deterministic Net" to detect AI self-references, placeholders (e.g., "TODO"), and English AI refusal patterns [skills/story-setup/references/templates/hooks/story_hook_core.js:255-320]().

### The CLI Bridge: `story_hook_cli.js`
Bash-based hooks (like `session-start.sh`) delegate complex JSON parsing and narrative logic to `story_hook_cli.js`, which wraps the core library for command-line usage [scripts/check-story-setup-deployment.sh:137-143]().

### Data Flow: Hook Execution
The following diagram illustrates how a Bash hook interacts with the shared Node.js core to validate a prose write operation.

**Prose Validation Data Flow**
```mermaid
graph TD
    subgraph "Shell Space"
        A["guard-outline-before-prose.sh"] -- "exec" --> B["story_hook_cli.js"]
    end

    subgraph "Node.js Entity Space"
        B -- "calls" --> C["story_hook_core.js"]
        C -- "fs.readFileSync" --> D["_tracking-state.json"]
        C -- "proseNetFindings()" --> E["Prose Content"]
    end

    subgraph "Outcome"
        E -- "Violation Found" --> F["Exit 2 (Blocking)"]
        D -- "Schema Mismatch" --> F
        E -- "Clean" --> G["Exit 0 (Pass)"]
    end
```
Sources: [skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh:40-45](), [skills/story-setup/references/templates/hooks/story_hook_core.js:108-123]().

---

## Session Lifecycle Hooks

### `session-start.sh`
Executed at the start of every Claude Code session. It performs environment self-checks and provides a context summary to the LLM.
- **Environment Validation**: Checks for missing hook files, verifies `agents_version` (minimum v25), and ensures the `references/` bundle is intact [skills/story-setup/references/templates/hooks/session-start.sh:42-88]().
- **Context Injection**: Reads the first 18 lines of `追踪/上下文.md` to provide the agent with the current story location and status [skills/story-setup/references/templates/hooks/session-start.sh:131-139]().
- **Update Check**: Performs a throttled (once per 24h) check against the GitHub repository for new versions [skills/story-setup/references/templates/hooks/session-start.sh:155-185]().

### `detect-story-gaps.sh`
Invoked by `session-start.sh` to identify structural weaknesses in the project.
- **Setting-to-Prose Ratio**: Warns if there are >10 chapters but <3 setting files [skills/story-setup/references/templates/hooks/detect-story-gaps.sh:38-55]().
- **Foreshadowing Audit**: Uses `awk` to scan `追踪/伏笔.md` for entries marked with abnormal statuses [skills/story-setup/references/templates/hooks/detect-story-gaps.sh:57-78]().
- **Continuity Check**: Compares the `mtime` of prose files against `上下文.md`. If prose is newer, it suggests a `tracking_commit.py` transaction to sync state [skills/story-setup/references/templates/hooks/story_hook_core.js:167-176]().

---

## Writing & Guardrail Hooks

### `guard-outline-before-prose.sh`
A **Blocking Hook** (Exit 2) that prevents the agent from writing prose without a corresponding outline.
- **Logic**: For long-form projects, it extracts the chapter number from the target filename (e.g., `第005章`) and verifies that `大纲/细纲_第5章.md` exists [skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh:125-162]().
- **Tracking Gate**: Blocks writing if the previous chapter's tracking transaction has not been committed to `_tracking-state.json` [skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh:163-178]().

### `check-prose-after-write.sh`
A post-write hook that runs the "Prose Net" against newly created text.
- **AI Pattern Detection**: Scans for "AI Slop" patterns such as "As an AI language model..." or "The gears of fate began to turn" [skills/story-setup/references/templates/hooks/story_hook_core.js:275-300]().
- **Placeholder Detection**: Flags `(此处省略...)` or `TODO` markers [skills/story-setup/references/templates/hooks/story_hook_core.js:268-270]().

---

## Commit & Maintenance Hooks

### `validate-story-commit.sh`
An advisory hook triggered during `git commit` (via Bash tool usage) to prevent common data entry errors.
- **Character Attribute Check**: Warns if hardcoded attributes (Height, Weight, Age) are found in prose instead of being referenced from settings [skills/story-setup/references/templates/hooks/validate-story-commit.sh:64-71]().
- **Character Sheet Validation**: Ensures files in `设定/角色/` contain a `name` or `名字` field [skills/story-setup/references/templates/hooks/validate-story-commit.sh:87-105]().

### `pre-compact.sh` / `post-compact.sh`
These hooks manage state during Claude Code's context compaction (forgetting old messages). They ensure that critical narrative memory (like the current active book and tracking revision) is preserved across compaction boundaries.

---

## Implementation Matrix

| Hook File | Event Trigger | Language | Enforcement Level |
| :--- | :--- | :--- | :--- |
| `session-start.sh` | Session Start | Bash | Informational |
| `guard-outline-before-prose.sh` | `PreToolUse` | Bash + Node | **Blocking (Exit 2)** |
| `check-prose-after-write.sh` | `PostToolUse` | Bash + Node | Warning |
| `validate-story-commit.sh` | `git commit` | Bash | Warning |
| `detect-story-gaps.sh` | Session Start | Bash + Node | Informational |

**Hook Logic Parity Map**
```mermaid
graph LR
    subgraph "Platform Adapters"
        CL["Claude (Bash Hooks)"]
        CX["Codex (Python Hooks)"]
        ZC["ZCode (JS Hooks)"]
    end

    subgraph "Shared Enforcement Core"
        JS_CORE["story_hook_core.js"]
        PY_CORE["story_codex_hook.py"]
    end

    CL -- "story_hook_cli.js" --> JS_CORE
    ZC -- "require()" --> JS_CORE
    CX -- "Functional Parity" --> PY_CORE
    
    JS_CORE -- "Parity Test" --- PY_CORE
```
Sources: [scripts/test-prose-net-parity.sh:3-17](), [skills/story-setup/references/codex/hooks/story_codex_hook.py:170-172]().

### Technical Notes
- **Locale Safety**: All shell hooks export `LC_ALL=C` to ensure that UTF-8 character matching in Chinese paths remains stable regardless of the host system's regional settings [skills/story-setup/references/templates/hooks/session-start.sh:25-25](), [skills/story-setup/references/templates/hooks/detect-story-gaps.sh:14-14]().
- **Node.js Dependency**: While `guard-outline-before-prose.sh` has a pure Bash fallback for basic path extraction, advanced tracking and prose-net features require a working `node` runtime [skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh:35-45]().

Sources:
- `skills/story-setup/references/templates/hooks/session-start.sh`
- `skills/story-setup/references/templates/hooks/guard-outline-before-prose.sh`
- `skills/story-setup/references/templates/hooks/detect-story-gaps.sh`
- `skills/story-setup/references/templates/hooks/validate-story-commit.sh`
- `skills/story-setup/references/templates/hooks/story_hook_core.js`
- `skills/story-setup/references/codex/hooks/story_codex_hook.py`
- `scripts/test-prose-net-parity.sh`
- `scripts/check-story-setup-deployment.sh`

---

# Page: Cross-Platform Adapter System

# Cross-Platform Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/cross-platform.yml
- .github/workflows/sync-opencode.yml
- CONTRIBUTING.md
- scripts/README.md
- scripts/check-codex-adapter.sh
- scripts/check-openclaw-skills.sh
- scripts/check-opencode-adapter.sh
- scripts/check-reasonix-adapter.sh
- scripts/doc-budget.json
- scripts/generate-codex-agents.py
- scripts/sync-opencode.py
- scripts/test-opencode-cli-e2e.sh
- skills/story-long-write/references/workflow-chapter.md
- skills/story-setup/references/generic/AGENTS.md.tmpl
- skills/story-setup/references/opencode/plugin.ts
- skills/story-setup/references/reasonix/AGENTS.md.tmpl
- skills/story-setup/references/zcode/AGENTS.md.tmpl

</details>



The Cross-Platform Adapter System ensures that the `oh-story-claudecode` skill pack functions consistently across multiple AI CLI environments, including Claude Code, OpenCode, Codex, ZCode, OpenClaw, and Reasonix. It handles platform detection, permission mapping, and automated synchronization of agent definitions and runtime hooks.

## Platform Support Matrix

The system adapts to the varying capabilities of each host CLI, from full multi-agent orchestration to solo-agent fallbacks.

| Platform | Manifest / Discovery | Agent Support | Hook System |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `CLAUDE.md` | Custom Agents (native) | `hooks/` (native) |
| **OpenCode** | `opencode.json.patch` | Subagents (converted) | `plugin.ts` (TypeScript) |
| **Codex** | `.agents/skills` (symlink) | `.toml` Agents | `hooks.json` (Python) |
| **ZCode** | `zcode.json` | Custom Agents | JSON-based Hooks |
| **OpenClaw** | Single-line Frontmatter | Solo Fallback | Script-based |
| **Reasonix** | `reasonix-plugin.json` | Solo Fallback | Phase 1 (Manual) |

Sources: [CONTRIBUTING.md:179-181](), [scripts/README.md:22-27](), [scripts/check-reasonix-adapter.sh:21-38]()

## Adapter Generation & Synchronization

To prevent configuration drift, the system uses "Source of Truth" templates (primarily for Claude Code) and generates platform-specific adapters using Python scripts.

### OpenCode Synchronization (`sync-opencode.py`)
The `sync-opencode.py` script transforms Claude Code agent templates into the OpenCode format.
- **Frontmatter Conversion**: Maps `tools` (e.g., Read, Write, Bash) to OpenCode's `permission` schema (allow/deny/ask) [scripts/sync-opencode.py:97-156]().
- **Path Rewriting**: Replaces `.claude/` path references with `.opencode/` equivalents [scripts/sync-opencode.py:194-204]().
- **Command Extraction**: Scans agent bodies for `执行` (execute) or `运行` (run) patterns to automatically populate permission allow-lists, preventing unauthorized shell access [scripts/sync-opencode.py:22-43]().

### Codex Adapter (`generate-codex-agents.py`)
Codex uses TOML-based agent definitions. The generation script ensures:
- **Deterministic Output**: CI validates that generated `.toml` files match the current templates [scripts/check-codex-adapter.sh:124-127]().
- **Platform Wording**: Replaces Claude-specific terminology with Codex `$story*` invocation syntax [scripts/check-codex-adapter.sh:128-130]().

Sources: [scripts/sync-opencode.py:1-6](), [scripts/check-codex-adapter.sh:1-8](), [scripts/README.md:59-61]()

## Runtime Hook Architecture

Hooks provide "Hard Interception" for quality control, such as blocking prose writes if an outline is missing.

### Data Flow: Platform Hook to Core Logic
The system uses a shared core (`story_hook_core.js`) to ensure parity across different language implementations (TypeScript for OpenCode, Python for Codex, Bash for Claude).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: /story-long-write"]
        AgentAction["Agent: write(正文/第1章.md)"]
    end

    subgraph "Code Entity Space"
        direction TB
        OC_Plugin["opencode/plugin.ts"]
        CX_Hook["codex/hooks/story_codex_hook.py"]
        SharedCore["lib/story_hook_core.js"]
        
        OC_Plugin -- calls --> SharedCore
        CX_Hook -- calls --> SharedCore
        
        SharedCore -- "proseBlockReason()" --> BlockResult["Block/Allow Decision"]
        SharedCore -- "proseAfterWrite()" --> QA_Check["De-slop/QA Feedback"]
    end

    AgentAction --> OC_Plugin
    AgentAction --> CX_Hook
    BlockResult --> AgentAction
```
Sources: [skills/story-setup/references/opencode/plugin.ts:14-20](), [scripts/check-codex-adapter.sh:101-107]()

### Implementation Details
- **OpenCode**: The plugin常驻 (resides) in the service process, intercepting `tool.execute.before` and `tool.execute.after` [skills/story-setup/references/opencode/plugin.ts:108-182]().
- **Codex**: Implements a `Stop` sweep that checks `git-changed` prose files and a `SessionStart` continuity check [scripts/check-codex-adapter.sh:101-107]().
- **Windows Portability**: Hooks are guarded against ANSI encoding hazards by forcing UTF-8 byte streams for `stdin`/`stdout` [scripts/check-codex-adapter.sh:54-97]().

## Solo and Direct Fallback Mode

For platforms like Reasonix or OpenClaw that lack native multi-agent orchestration, the system falls back to a "Solo" mode.

### Logic Flow for Solo Fallback
When a platform does not support `subagent_type` spawning, the primary agent must assume all roles.

```mermaid
graph LR
    subgraph "Multi-Agent Mode (Claude/OpenCode)"
        MainAgent["Main Agent"] -- "spawn(narrative-writer)" --> SubAgent["narrative-writer"]
        SubAgent -- "Result" --> MainAgent
    end

    subgraph "Solo Fallback (Reasonix/OpenClaw)"
        SoloAgent["Solo Agent"] -- "Read SKILL.md" --> Instructions["Workflow Instructions"]
        Instructions -- "Direct Execution" --> Output["Prose/Analysis"]
    end
    
    MainAgent -- "Check for .claude/agents/" --> MultiCheck{Agent Exists?}
    MultiCheck -- "No" --> SoloAgent
```
Sources: [skills/story-setup/references/generic/AGENTS.md.tmpl:3-4](), [skills/story-setup/references/reasonix/AGENTS.md.tmpl:28-29](), [skills/story-long-write/references/workflow-chapter.md:60-61]()

### De-slop Self-Locking
In solo mode, the "Hard Hook" is replaced by a "Self-Locking" requirement. The agent is instructed to run `check-ai-patterns.js` immediately after any prose write within the same turn [skills/story-setup/references/generic/AGENTS.md.tmpl:41]().

## Deployment and CI Validation

The `cross-platform.yml` workflow enforces adapter integrity through a series of specialized checks.

| Script | Purpose |
| :--- | :--- |
| `check-claude-adapter.sh` | Validates 1:1 mapping between marketplace skills and repo directories [scripts/README.md:22](). |
| `check-opencode-adapter.sh` | Verifies `plugin.ts` and command structure [scripts/README.md:23](). |
| `check-codex-adapter.sh` | Ensures symlink-based discovery and TOML determinism [scripts/README.md:25](). |
| `check-reasonix-adapter.sh` | Validates `reasonix-plugin.json` schema and version sync [scripts/README.md:27](). |
| `test-prose-net-parity.sh` | Ensures the "Lightweight Prose Net" behaves identically across all 3 CLI types [scripts/README.md:35](). |

Sources: [.github/workflows/cross-platform.yml:66-77](), [scripts/README.md:12-27]()

---

# Page: Writing Skills

# Writing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .zcode-plugin/plugin.json
- CHANGELOG.md
- marketplace.json
- reasonix-plugin.json
- skills/story-deslop/SKILL.md
- skills/story-long-write/SKILL.md
- skills/story-short-write/SKILL.md
- skills/story/VERSION

</details>



The `oh-story-claudecode` system provides a specialized creative writing pipeline designed to bridge the gap between AI generation and professional web-novel standards. This pipeline is divided into three primary functional areas: **Long-Form Novel Writing**, **Short-Form Story Writing**, and a dedicated **De-Slopping (Anti-AI)** refinement system.

The system prioritizes an **outline-first enforcement model** [skills/story-long-write/SKILL.md:17-27](), ensuring that prose generation is always anchored to structural intent, emotional targets, and verified narrative patterns rather than random AI inspiration.

## Creative Pipeline Overview

The writing skills operate as a coordinated ecosystem where intent is routed to specific workflows based on the project type and current state.

### System Mapping: Intent to Code Entity

The following diagram illustrates how user natural language intents are mapped to specific skill files and sub-agents within the codebase.

**Intent Routing to Skill Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        IntentA["'Write a 2000-chapter cultivation novel'"]
        IntentB["'Write a short twist story for Zhihu'"]
        IntentC["'This text sounds too much like an AI'"]
    end

    subgraph "Code Entity Space (Skills & Agents)"
        SkillLong["skills/story-long-write/SKILL.md"]
        SkillShort["skills/story-short-write/SKILL.md"]
        SkillDeslop["skills/story-deslop/SKILL.md"]
        
        AgentArchitect["story-architect (Agent)"]
        AgentWriter["narrative-writer (Agent)"]
        AgentDesigner["character-designer (Agent)"]
    end

    IntentA -->|Routes to| SkillLong
    IntentB -->|Routes to| SkillShort
    IntentC -->|Routes to| SkillDeslop

    SkillLong --> AgentArchitect
    SkillLong --> AgentWriter
    SkillShort --> AgentArchitect
    SkillShort --> AgentWriter
    SkillShort --> AgentDesigner
    SkillDeslop --> AgentWriter
```
Sources: [skills/story-long-write/SKILL.md:44-51](), [skills/story-short-write/SKILL.md:130-133](), [skills/story-deslop/SKILL.md:168-175]()

---

## Core Writing Workflows

### 1. Long-Form Novel Writing (/story-long-write)
This skill manages the lifecycle of full-length web novels (often 500,000+ words). It enforces a five-phase lifecycle: **Topic Selection** → **Settings** → **Outline** → **Prose** → **QA** [skills/story-long-write/SKILL.md:80-105](). 

Key features include:
*   **Outline-First Enforcement**: Prevents prose generation until a detailed "fine-grained outline" (细纲) exists [skills/story-long-write/SKILL.md:62-63]().
*   **Daily Update Workflow**: Optimized for the "serial" nature of web novels, managing state across thousands of chapters [skills/story-long-write/SKILL.md:49-50]().
*   **Context Management**: Uses a `_tracking-state.json` file as the single source of truth for plot threads and character states [skills/story-long-write/SKILL.md:154-160]().

For details, see [Long-Form Novel Writing (/story-long-write)](#3.1).

### 2. Short-Form Story Writing (/story-short-write)
Focused on high-impact stories between 8,000 and 20,000 words, typically for platforms like Zhihu (Salt Stories) or Fanqie Short Stories [skills/story-short-write/SKILL.md:4-25]().

Key features include:
*   **Emotional Targeting**: Every story begins by defining a specific reader emotion (e.g., "regret," "shock," "satisfaction") [skills/story-short-write/SKILL.md:48-64]().
*   **Twist-Centric Design**: Prioritizes a single core reversal over complex world-building [skills/story-short-write/SKILL.md:22-24]().
*   **Platform-Specific Formulas**: Adapts tone and pacing for different submission requirements [skills/story-short-write/SKILL.md:172-175]().

For details, see [Short-Form Story Writing (/story-short-write)](#3.2).

### 3. De-Slopping: Anti-AI Refinement (/story-deslop)
A specialized system for removing "AI Slop"—the predictable, overly polished, and formulaic patterns common in LLM outputs [skills/story-deslop/SKILL.md:7-12]().

Key features include:
*   **7-Gate Framework**: A rigorous checklist (Gates A through G) covering banned words, formulaic rhythms, internalizations, and narrator intrusions [skills/story-deslop/SKILL.md:98-107]().
*   **Natural Text Benchmarks**: Uses a comparative density model to match human-written web novel rhythms (e.g., comma placement every 8-12 words) [skills/story-deslop/SKILL.md:59-71]().
*   **Automated Detection**: Integrates `scripts/check-ai-patterns.js` to identify blocking patterns before human review [skills/story-deslop/SKILL.md:114-123]().

For details, see [De-Slopping: Removing AI Writing Patterns (/story-deslop)](#3.3).

---

## Technical Integration

The writing skills share a common infrastructure for managing author preferences and ensuring quality.

**Writing Skill Shared Infrastructure**
```mermaid
graph LR
    subgraph "Shared Scripts"
        AM["scripts/author_memory_commit.py"]
        CAP["scripts/check-ai-patterns.js"]
        COC["scripts/check-outline-copy.js"]
    end

    subgraph "Writing Skills"
        LW["story-long-write"]
        SW["story-short-write"]
        DS["story-deslop"]
    end

    LW --> AM
    SW --> AM
    LW --> COC
    LW --> CAP
    SW --> CAP
    DS --> CAP
```
Sources: [skills/story-long-write/SKILL.md:26-27](), [skills/story-short-write/SKILL.md:42-43](), [skills/story-deslop/SKILL.md:50-52](), [CHANGELOG.md:37-38]()

### Key Shared Components
*   **Author Memory**: Persists writing style and design preferences across sessions using `author_memory_commit.py` [skills/story-long-write/SKILL.md:26-27]().
*   **Quality Guards**: Scripts like `check-outline-copy.js` prevent the model from simply "copy-pasting" the outline into the prose [CHANGELOG.md:37-38]().
*   **Formatting Normalization**: Ensures consistent punctuation and paragraph structure across all skills via `normalize-punctuation.js` [skills/story-short-write/SKILL.md:31-31]().

Sources: [skills/story-long-write/SKILL.md:1-175](), [skills/story-short-write/SKILL.md:1-192](), [skills/story-deslop/SKILL.md:1-176](), [CHANGELOG.md:7-53]()

---

# Page: Long-Form Novel Writing (/story-long-write)

# Long-Form Novel Writing (/story-long-write)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-current-skill-contracts.py
- scripts/check-shared-files.sh
- scripts/test-current-skill-contracts.py
- scripts/test-scan-runtime.js
- skills/story-deslop/SKILL.md
- skills/story-import/SKILL.md
- skills/story-import/references/format-and-structure.md
- skills/story-long-write/SKILL.md
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/format-and-structure.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-long-write/references/workflow-daily.md
- skills/story-long-write/references/workflow-revision.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/references/agent-references/format-and-structure.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-write/SKILL.md
- skills/story-short-write/references/writing-workflow.md

</details>



The `story-long-write` skill is designed to assist authors in the creation of long-form web novels from initial conception to daily serialization. It enforces a rigorous **outline-first model**, ensuring narrative consistency through a five-phase lifecycle and a file-system-based state management system [skills/story-long-write/SKILL.md:7-10]().

## 1. Five-Phase Writing Lifecycle

The long-form writing process is divided into five distinct phases to ensure logical progression and emotional resonance.

| Phase | Title | Purpose | Key Outputs |
| :--- | :--- | :--- | :--- |
| **Phase 1** | **Topic Selection** | Confirm genre, core emotional hook, and benchmarks. | `选题决策.md` |
| **Phase 2** | **Core Settings** | Establish world-building, character profiles, and relationships. | `设定/题材定位.md`, `设定/关系.md` |
| **Phase 3** | **Outline Construction** | Build the hierarchical structure from full book to chapter level. | `大纲.md`, `卷纲_第一卷.md`, `细纲_第001章.md` |
| **Phase 4** | **Prose Generation** | Execute chapter writing using the `narrative-writer` agent. | `正文/第NNN章_章名.md` |
| **Phase 5** | **Quality Assurance** | Perform AI-pattern detection and consistency checks. | `追踪/逐章记录/` |

Sources: [skills/story-long-write/SKILL.md:80-105]()

## 2. The Outline-First Enforcement Model

The system operates on an "Outline-First" principle. It is designed to stop at "Stop Points" to prevent AI hallucinations or narrative drift [skills/story-long-write/SKILL.md:54-62]().

*   **Mandatory Outlining**: The system will not generate prose unless a corresponding `细纲` (Chapter Outline) exists [skills/story-long-write/references/workflow-daily.md:33]().
*   **Hierarchical Structure**: Narrative flows from the high-level `大纲.md` down to specific `剧情单元` (Story Units) within the `卷纲` (Volume Outline) [skills/story-long-write/references/artifact-protocols.md:19-27]().
*   **Reader Contract**: Every chapter must adhere to the `reader-contract-and-progression.md` to ensure the "Endgame Reserve" (powers, secrets, enemies) is not prematurely exhausted [skills/story-long-write/SKILL.md:25](), [skills/story-long-write/references/artifact-protocols.md:127-130]().

For details on the structural hierarchy, see [Outline & Narrative Structure (#3.1.1)]().

## 3. Daily Update Workflow

The daily update workflow (`/story-long-write 日更`) is a serialized process that maintains state across thousands of chapters [skills/story-long-write/references/workflow-daily.md:1-5]().

### 3.1. Context Management
Before writing, the system performs a "Context Load." It uses `scripts/tracking_commit.py` to verify the `_tracking-state.json` (Single Source of Truth) and generates a compact `追踪/上下文.md` (Context Card) limited to ~12KB [skills/story-long-write/references/workflow-daily.md:23-47]().

### 3.2. Benchmark Recall
The system retrieves emotional modules and rhythm references from the `对标/` (Benchmark) directory to ensure the prose matches the intended genre patterns [skills/story-long-write/references/workflow-daily.md:79-86]().

### 3.3. Transactional Commits
Each chapter written results in a "Tracking Transaction." This updates:
1.  **Character States**: Current location, status, and knowledge of characters [skills/story-long-write/references/artifact-protocols.md:14]().
2.  **Foreshadowing**: Tracks active and resolved plot points in `追踪/伏笔.md` [skills/story-long-write/references/artifact-protocols.md:12]().
3.  **Timelines**: Distinguishes between "Author Truth" and "Reader Knowledge" [skills/story-long-write/references/artifact-protocols.md:13]().

### Narrative State Data Flow
The following diagram illustrates how natural language intent transitions into structured code entities during a writing session.

Title: Long-Form Writing Data Flow
```mermaid
graph TD
    UserIntent["User Intent: /story-long-write 日更"] -- "triggers" --> Router["SKILL.md Router"]
    Router -- "calls" --> WorkflowDaily["workflow-daily.md"]
    
    subgraph "Code Entity Space"
        WorkflowDaily -- "executes" --> TrackingCheck["scripts/tracking_commit.py check"]
        TrackingCheck -- "reads" --> StateJSON["追踪/_tracking-state.json"]
        StateJSON -- "generates" --> ContextMD["追踪/上下文.md"]
    end
    
    subgraph "Natural Language Space"
        ContextMD -- "informs" --> NarrativeAgent["Agent: narrative-writer"]
        NarrativeAgent -- "produces" --> ProseMD["正文/第NNN章.md"]
    end
    
    ProseMD -- "finalized by" --> TrackingCommit["scripts/tracking_commit.py append"]
    TrackingCommit -- "updates" --> StateJSON
```
Sources: [skills/story-long-write/references/workflow-daily.md:23-60](), [skills/story-long-write/references/artifact-protocols.md:10-15]()

## 4. Prose Generation & Revision

Prose generation is handled by the `narrative-writer` agent. It follows strict formatting rules, such as prohibiting the use of em-dashes (`——`) and enforcing specific dialogue styles [skills/story-long-write/references/format-and-structure.md:157-169]().

*   **Revision Workflow**: Triggered by keywords like "Rewrite Chapter X" or "Recast." It uses a `mode=revision` transaction to update the tracking state without creating duplicate chapter entries [skills/story-long-write/references/workflow-daily.md:52]().
*   **De-Slopping**: The `story-deslop` skill is integrated to remove "AI-isms" (e.g., "The gears of fate," "A hint of... flashed in his eyes") [skills/story-deslop/SKILL.md:86-110]().

For details on style enforcement and prose techniques, see [Prose Generation & Writing Craft (#3.1.2)]().

## 5. System Entity Mapping

This diagram maps the logical components of the writing skill to the specific files and agents responsible for them.

Title: Writing Skill Entity Mapping
```mermaid
graph LR
    subgraph "Agents (Logic)"
        Architect["story-architect.md"]
        Writer["narrative-writer.md"]
        Explorer["story-explorer.md"]
    end

    subgraph "Files (State)"
        World["设定/世界观/"]
        Outline["大纲/细纲_*.md"]
        Tracking["追踪/_tracking-state.json"]
    end

    Architect --> Outline
    Writer --> Tracking
    Explorer --> World
    Explorer --> Tracking

    subgraph "Scripts (Automation)"
        Commit["scripts/tracking_commit.py"]
        CheckAI["scripts/check-ai-patterns.js"]
    end

    Writer -- "validates with" --> CheckAI
    Writer -- "commits via" --> Commit
    Commit -- "updates" --> Tracking
```
Sources: [skills/story-long-write/SKILL.md:165-180](), [skills/story-deslop/SKILL.md:114-122]()

## 6. Project Directory Layout

The long-form writing skill requires a specific directory structure to function.

| Path | Description | Role |
| :--- | :--- | :--- |
| `设定/` | World-building, characters, and relationships. | Static Knowledge Base |
| `大纲/` | Volume and chapter-level plans. | Narrative Blueprint |
| `正文/` | The actual manuscript files. | Final Output |
| `追踪/` | `_tracking-state.json` and derived views. | Dynamic State Management |
| `对标/` | Structural assets imported from analyzed books. | Reference Material |

Sources: [skills/story-long-write/SKILL.md:106-163]()

---

# Page: Outline & Narrative Structure

# Outline & Narrative Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- skills/story-long-scan/references/genre-trends.md
- skills/story-long-scan/references/publishing-guide.md
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/character-basics.md
- skills/story-long-write/references/emotional-arc-design.md
- skills/story-long-write/references/emotional-methods.md
- skills/story-long-write/references/genre-catalog.md
- skills/story-long-write/references/opening-design.md
- skills/story-long-write/references/outline-methods.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/plot-core-methods.md
- skills/story-long-write/references/plot-frameworks.md
- skills/story-long-write/references/plot-special-topics.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-long-write/references/reader-contract-and-progression.md
- skills/story-long-write/references/style-combat-face.md
- skills/story-review/references/plot-core-methods.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/references/agent-references/character-basics.md
- skills/story-setup/references/agent-references/genre-catalog.md
- skills/story-setup/references/agent-references/outline-methods.md
- skills/story-setup/references/agent-references/plot-core-methods.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-write/references/writing-workflow.md

</details>



This section provides a technical deep dive into the hierarchical outline system of `oh-story-claudecode`. The system enforces an "outline-first" model to ensure narrative consistency, emotional resonance, and structural integrity across long-form web novels and short stories.

## 1. Hierarchical Outline System

The codebase manages story structure through a multi-layered hierarchy, moving from high-level vision to granular scene blueprints. This ensures that every chapter serves the overarching narrative goals.

### 1.1. Structural Hierarchy
The system defines five distinct levels of structure:
1.  **大纲.md (Series Outline)**: A bird's-eye view of the entire book, defining phases, total volume, and core emotional curves [skills/story-long-write/references/artifact-protocols.md:20-20]().
2.  **卷纲 (Volume Outline)**: A detailed plan for a single volume (approx. 200k-300k words), containing "Story Unit Cards" and volume-specific reader contracts [skills/story-long-write/references/artifact-protocols.md:21-21]().
3.  **剧情单元 (Story Unit)**: The "First-Level Structure" (一级结构), typically 15k-30k words, representing a complete conflict cycle from inception to resolution [skills/story-long-write/references/artifact-protocols.md:25-25]().
4.  **细纲 (Detailed Chapter Outline)**: A chapter-level blueprint (blueprint, not just a list) defining specific plot points, character goals, and hooks [skills/story-long-write/references/artifact-protocols.md:22-22]().
5.  **情节点 (Plot Points)**: The smallest unit, defined within the chapter outline using a 5-column table including density and word count targets [skills/story-long-write/references/artifact-protocols.md:266-268]().

### 1.2. Data Flow: Outline to Code Entity Space

The following diagram bridges the natural language narrative concepts to the specific file entities and agent roles defined in the system.

**Narrative Hierarchy to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Series["Series Concept"]
        Concept_Volume["Volume Arc"]
        Concept_Unit["Conflict Cycle"]
        Concept_Chapter["Scene Blueprint"]
    end

    subgraph "Code Entity Space (Files & Agents)"
        File_Global["大纲/大纲.md"]
        File_Vol["大纲/卷纲_第X卷.md"]
        File_Detailed["大纲/细纲_第XXX章.md"]
        Agent_Arch["story-architect"]
        Agent_Writer["narrative-writer"]
    end

    Concept_Series -->|Defines| File_Global
    Concept_Volume -->|Hydrates| File_Vol
    Concept_Unit -->|Contained in| File_Vol
    Concept_Chapter -->|Implemented as| File_Detailed

    Agent_Arch -->|Generates| File_Global
    Agent_Arch -->|Refines| File_Vol
    File_Vol -->|Triggers| File_Detailed
    File_Detailed -->|Input for| Agent_Writer
```
**Sources:** [skills/story-long-write/references/artifact-protocols.md:5-22](), [skills/story-long-write/references/outline-structure-theory.md:128-138]()

---

## 2. The Five-Act Model & Narrative Frameworks

The system utilizes specialized narrative frameworks to ensure logical causality and emotional engagement.

### 2.1. The Five-Act (Five-Ring) Causality Chain
For "Face-Slapping" (爽文) and revenge-style narratives, the system mandates a **Five-Act Model** where causality must form a closed loop [skills/story-long-write/references/outline-structure-theory.md:87-97]():
*   **Act 1: Opening**: Seeds of cause are planted.
*   **Act 2: Development**: The seed grows into a cause for the next act.
*   **Act 3: Turning Point**: Qualitative change in conflict.
*   **Act 4: Action**: The sprint toward the climax.
*   **Act 5: Resolution**: Final收束 (closure).

### 2.2. Framework Selection Logic
The system selects frameworks based on the "Reader Contract" defined in `设定/题材定位.md` [skills/story-long-write/references/outline-structure-theory.md:99-103]():
| Model | Trigger Condition | Focus |
| :--- | :--- | :--- |
| **Three-Act** | World conflict > Protagonist drive | Survival, Disaster, Post-apocalyptic |
| **Four-Act** | External force pushing protagonist | Fate, "Crematorium" (追妻火葬场) |
| **Five-Act** | Protagonist active counter-attack | Power fantasy, Revenge, Web-novel standard |

**Sources:** [skills/story-long-write/references/outline-structure-theory.md:87-103](), [skills/story-long-write/references/artifact-protocols.md:120-125]()

---

## 3. Story Unit Cards & Rhythm Migration

The **Story Unit Card** (剧情单元卡) is the primary vehicle for pacing and rhythm control within a volume.

### 3.1. Reference Rhythm Migration
The system allows "migrating" the rhythm of a benchmark novel (对标书) into the current project without copying content [skills/story-long-write/references/outline-structure-theory.md:264-272]():
1.  **Selection**: Extract "Story Units" from the benchmark's `拆文库/`.
2.  **Mapping**: Identify key anchor points at 1/4, Midpoint, and 3/4 positions.
3.  **Substitution**: Keep the emotional chain and functional positions; replace all characters and settings with project-specific assets.
4.  **Correction**: Fix "weak handling" (e.g., overly slow pacing) in the benchmark during migration.

### 3.2. Emotional Engine Design
Each Story Unit must define an **Emotional Engine** (情绪引擎) [skills/story-long-write/references/artifact-protocols.md:211-211]():
*   **Core Emotional Proposition**: The specific feeling (e.g., "regret to relief").
*   **Carrier Object**: Character, relationship, or goal carrying the emotion.
*   **Gap/Trigger**: Why the emotion is currently unfulfilled and what sparks the change.
*   **Protagonist's Irreplaceable Action**: The specific moment where the protagonist ignites the emotional shift.

**Sources:** [skills/story-long-write/references/outline-structure-theory.md:264-280](), [skills/story-long-write/references/artifact-protocols.md:201-222]()

---

## 4. Opening Design: The "Golden Three Chapters"

The system enforces strict validation for the opening of a novel to ensure market viability (Golden Three Chapters/黄金三章) [skills/story-long-write/references/quality-checklist.md:73-82]().

### 4.1. The Three Foundations (三大基点)
An opening must establish three things within the first three chapters [skills/story-long-write/references/opening-design.md:77-83]():
1.  **Character Foundation**: Protagonist's core personality and immediate plight.
2.  **Entry Point Foundation**: The first conflict or opportunity (must be main-line related).
3.  **Cheat/Gold Finger Foundation**: The protagonist's unique advantage.

### 4.2. Opening Strategy Matrix
| Strategy | Implementation | Applicability |
| :--- | :--- | :--- |
| **Crisis Opening** | Start from life-or-death pressure | Systems, Xuanhuan, Urban |
| **Suspense Opening** | Hook curiosity with identity gaps | Mystery, Rebirth |
| **Advantage Opening** | Reveal hidden power in a scene | Overpowered Protagonist, Brain-hole |

**Sources:** [skills/story-long-write/references/opening-design.md:27-33](), [skills/story-long-write/references/opening-design.md:77-103]()

---

## 5. Technical Implementation: The Outline Guard

The `guard-outline-before-prose.sh` script and the `story-architect` agent work together to prevent "prose drift."

**Outline Enforcement Data Flow**
```mermaid
graph LR
    subgraph "Validation Layer"
        Script_Guard["guard-outline-before-prose.sh"]
        JSON_State["_tracking-state.json"]
    end

    subgraph "Decision Logic"
        Check_Contract["Reader Contract Check"]
        Check_Endgame["Endgame Reserve Check"]
    end

    subgraph "Output"
        Prose["narrative-writer prose"]
    end

    Script_Guard -->|Reads| JSON_State
    JSON_State -->|Feeds| Check_Contract
    JSON_State -->|Feeds| Check_Endgame
    Check_Contract -->|If Fail| Trigger_Rewrite["story-architect rewrite outline"]
    Check_Endgame -->|If Pass| Prose
```

### 5.1. Reader Contract & Endgame Reserves
The system tracks two critical constraints to prevent long-term narrative collapse:
1.  **Reader Contract (读者契约)**: Explicit promises made to the reader (e.g., "the protagonist will not lose their core asset") [skills/story-long-write/references/artifact-protocols.md:120-125]().
2.  **Endgame Reserves (终局储备)**: Once-per-book resources (ultimate truths, final enemies, max power level) that **must not** be used before their designated volume [skills/story-long-write/references/artifact-protocols.md:127-130]().

**Sources:** [skills/story-long-write/references/artifact-protocols.md:120-130](), [skills/story-long-write/references/quality-checklist.md:160-168](), [skills/story-long-write/references/outline-structure-theory.md:23-23]()

---

# Page: Prose Generation & Writing Craft

# 3.1.2 Prose Generation & Writing Craft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-long-write/references/cross-book-recall.md
- skills/story-long-write/references/dialogue-mastery.md
- skills/story-long-write/references/plot-emotion-system.md
- skills/story-long-write/references/reversal-toolkit.md
- skills/story-long-write/references/writing-craft.md
- skills/story-review/references/dialogue-mastery.md
- skills/story-setup/references/agent-references/dialogue-mastery.md
- skills/story-setup/references/agent-references/reversal-toolkit.md
- skills/story-setup/references/agent-references/writing-craft.md
- skills/story-setup/references/codex/agents/narrative-writer.toml
- skills/story-setup/references/opencode/agents/narrative-writer.md
- skills/story-setup/references/templates/agents/narrative-writer.md
- skills/story-short-analyze/references/output-contract.md
- skills/story-short-write/references/cross-book-recall.md
- skills/story-short-write/references/dialogue-mastery.md
- skills/story-short-write/references/output-contract.md
- skills/story-short-write/references/reversal-toolkit.md

</details>



This page documents the technical implementation and creative directives of the **narrative-writer** agent. It covers the end-to-end prose generation pipeline, focusing on the transition from structural outlines to immersive narrative text while enforcing strict "anti-AI" writing patterns and genre-specific craft standards.

## 1. Narrative Writer Agent Overview

The `narrative-writer` is a specialized sub-agent (typically powered by Claude 3.5 Sonnet) responsible for Phase 4 (Prose Writing) and Phase 5 (Refinement) of the writing lifecycle [skills/story-setup/references/templates/agents/narrative-writer.md:1-13](). It is designed to be a creative engine that prioritizes narrative craft over simple information summary.

### Key Constraints
*   **Outline Enforcement**: The agent must strictly consume the `大纲/细纲_第N章.md` file as its sole blueprint [skills/story-setup/references/templates/agents/narrative-writer.md:26-31]().
*   **Zero Creative Spawning**: It is forbidden from inventing new plot points, characters, or "golden fingers" not present in the outline [skills/story-setup/references/templates/agents/narrative-writer.md:32-34]().
*   **Meta-Information Isolation**: Technical metadata (e.g., "Chapter X", "Foreshadowing") must never leak into the prose narrative [skills/story-setup/references/templates/agents/narrative-writer.md:70-75]().

**Sources:** [skills/story-setup/references/templates/agents/narrative-writer.md:1-75](), [skills/story-setup/references/opencode/agents/narrative-writer.md:1-32]()

---

## 2. The Prose Generation Pipeline

The pipeline translates abstract plot units into concrete scenes using a "Three-Dimension Integration" method.

### 2.1 Three-Dimension Integration (揉进式)
Rather than sequential reporting (Event -> Perception -> Reaction), the system weaves these into a single continuous paragraph to avoid the "AI list" feel [skills/story-long-write/references/writing-craft.md:277-292]().

| Dimension | Technical Content | Implementation Requirement |
| :--- | :--- | :--- |
| **Occurrence (发生)** | The event itself | 1-2 sentences with one specific concrete detail. |
| **Perception (感知)** | Sensory details from the POV | Focus on 1 specific object or body part. |
| **Reaction (反应)** | Physical/Internal response | Concrete physical movement or a micro-psychological flash. |

### 2.2 Depth-Limited Omniscience (深度限知)
The system locks the "camera" inside the protagonist's body. It forbids:
*   **Camera Panning**: No "the whole room fell silent"; instead, "she heard her own heartbeat" [skills/story-long-write/references/writing-craft.md:260-269]().
*   **Future Spoilers**: No "little did he know"; the reader and character discover information simultaneously [skills/story-long-write/references/writing-craft.md:265]().

**Sources:** [skills/story-long-write/references/writing-craft.md:247-311](), [skills/story-setup/references/agent-references/writing-craft.md:247-311]()

---

## 3. Dialogue Mastery & Power Dynamics

Dialogue is treated as a tactical exchange rather than information delivery. The `dialogue-mastery.md` reference defines specific modes based on power dynamics [skills/story-long-write/references/dialogue-mastery.md:7-18]().

### Dialogue Logic Flow
```mermaid
graph TD
    Start["Input: Outline Dialogue Beat"] --> Route{"Select Mode"}
    Route -- "Crushing/Face-slap" --> Mode1["Suppression Mode: Opponent long vs. Protagonist short"]
    Route -- "Reveal/Reversal" --> Mode2["Reversal Mode: Fact statement -> Silence"]
    Route -- "Relationship Break" --> Mode3["Heart-dead Mode: Progressively shorter replies"]
    
    Mode1 --> Rule["Rule: Power = Inverse of Word Count"]
    Mode2 --> Rule
    Mode3 --> Rule
    
    Rule --> Output["Output: Scripted Dialogue with Beats"]
```

### Power Scaling Rules
*   **Dominant Party**: Dialogue length $\le$ 10 characters; minimal action description [skills/story-long-write/references/dialogue-mastery.md:90]().
*   **Subordinate Party**: Dialogue length $\ge$ 20 characters; heavy action beats (trembling, biting lip) [skills/story-long-write/references/dialogue-mastery.md:91]().

**Sources:** [skills/story-long-write/references/dialogue-mastery.md:7-93](), [skills/story-short-write/references/dialogue-mastery.md:7-93]()

---

## 4. Reversal Toolkit (反转工具箱)

The system utilizes a structured reversal framework aligned with the `_meta.json.reversal_type` schema [skills/story-long-write/references/reversal-toolkit.md:1-5]().

| Reversal Type | Mechanism | Implementation Step |
| :--- | :--- | :--- |
| **Identity** | Character is not who they seem | Bury $\ge$ 3 behavioral clues before reveal [skills/story-long-write/references/reversal-toolkit.md:22-35](). |
| **Perspective** | Truth changes with POV | Narrator believes a partial truth; reveal missing link [skills/story-long-write/references/reversal-toolkit.md:51-74](). |
| **Cognitive** | Emotional flip (Hate to Debt) | Accumulate negative color, then reveal hidden sacrifice [skills/story-long-write/references/reversal-toolkit.md:143-166](). |

### The Red Herring Constraint
Misleading the reader must never involve lying. The system uses "Addition Paths" (overlaying false interpretations on true facts) or "Subtraction Paths" (hiding a crucial segment of information) [skills/story-long-write/references/reversal-toolkit.md:248-262]().

**Sources:** [skills/story-long-write/references/reversal-toolkit.md:1-265](), [skills/story-short-write/references/reversal-toolkit.md:1-200]()

---

## 5. Style Craft & Reader Contract

### 5.1 The 3-Time Object Rule (贯穿道具)
Key narrative units must feature 1-2 recurring objects that evolve in meaning:
1.  **Appearance 1**: Establish initial meaning (e.g., a gift) [skills/story-long-write/references/writing-craft.md:64]().
2.  **Appearance 2**: Meaning is subverted (e.g., the gift is fake) [skills/story-long-write/references/writing-craft.md:65]().
3.  **Appearance 3**: Emotional payoff/strike (e.g., the gift is destroyed) [skills/story-long-write/references/writing-craft.md:66]().

### 5.2 Opening Density
For long-form and short-form starts, the first 100 words must contain $\ge$ 3 distinct events (Event Density $\ge$ 3). Background exposition is strictly prohibited in the opening sentences [skills/story-long-write/references/writing-craft.md:154-165]().

### 5.3 Cross-Book Recall
When writing, the agent can recall stylistic and structural patterns from the `拆文库/` (Deconstruction Library).
*   **Primary Benchmark**: Used for prose style and anchor points [skills/story-long-write/references/cross-book-recall.md:9-16]().
*   **Secondary Benchmarks**: Used for settings/plot modules only, strictly forbidden from influencing prose style to prevent "style pollution" [skills/story-long-write/references/cross-book-recall.md:13-16]().

**Sources:** [skills/story-long-write/references/writing-craft.md:54-165](), [skills/story-long-write/references/cross-book-recall.md:1-50](), [skills/story-short-write/references/cross-book-recall.md:1-50]()

---

## 6. Output Verification & De-Slopping

Post-generation, the prose is passed through the **7-Gate Anti-AI Framework** (detailed in Section 3.3). The `narrative-writer` performs a silent pre-check:
1.  **Gate A**: Banned word replacement (e.g., replacing "fate's gears" or "tears welled up") [skills/story-setup/references/templates/agents/narrative-writer.md:159]().
2.  **Gate B**: Pattern breaking (removing parallel structures and hollow lyricism) [skills/story-setup/references/templates/agents/narrative-writer.md:160]().
3.  **Gate C**: Externalization (replacing emotion words with physical states) [skills/story-setup/references/templates/agents/narrative-writer.md:161]().

**Sources:** [skills/story-setup/references/templates/agents/narrative-writer.md:154-161](), [skills/story-setup/references/opencode/agents/narrative-writer.md:150-157]()

---

# Page: Short-Form Story Writing (/story-short-write)

# Short-Form Story Writing (/story-short-write)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-deslop/SKILL.md
- skills/story-long-write/SKILL.md
- skills/story-long-write/references/genre-writing-formulas.md
- skills/story-short-analyze/references/genre-writing-formulas.md
- skills/story-short-scan/references/real-market-data.md
- skills/story-short-write/SKILL.md
- skills/story-short-write/references/genre-writing-formulas.md
- skills/story-short-write/references/genre-writing-techniques.md
- skills/story-short-write/references/submission-craft.md

</details>



The short-form writing skill facilitates the creation of complete short stories (typically 8,000–20,000 words) with a heavy emphasis on emotional targeting, rapid pacing, and platform-specific submission requirements [skills/story-short-write/SKILL.md:1-4](). Unlike long-form novels, short-form writing focuses on a single core reversal and high emotional density [skills/story-short-write/SKILL.md:21-25]().

## 1. Core Execution Rules

Short-form writing follows a strict "Emotion First" philosophy. Every scene and sentence must serve a specific emotional goal or the central reversal [skills/story-short-write/SKILL.md:21-23]().

| Rule | Description |
| :--- | :--- |
| **Emotion Targets** | Must define a goal (e.g., regret, shock, relief) before drafting [skills/story-short-write/SKILL.md:21](). |
| **Single Reversal** | The entire plot builds toward one major twist; multi-line world-building is prohibited [skills/story-short-write/SKILL.md:22](). |
| **Perspective** | Default to first-person ("I") for maximum immersion unless the genre dictates otherwise [skills/story-short-write/SKILL.md:25](). |
| **Pacing** | Hooks in the first 3 sentences; lingering resonance in the ending [skills/story-short-write/SKILL.md:24](). |

Sources: [skills/story-short-write/SKILL.md:19-26]()

## 2. The Three-Phase Workflow

The skill operates through a structured lifecycle, moving from emotional intent to a detailed scene-by-scene execution.

### Phase 1: Emotional Targeting
The system prompts the user to define the intended reader feeling [skills/story-short-write/SKILL.md:48-50](). Common targets include:
*   **Regret (意难平):** Best for heartbreak or "crematorium" tropes [skills/story-short-write/SKILL.md:58]().
*   **Shock (反转震撼):** Best for suspense or anti-cliché stories [skills/story-short-write/SKILL.md:59]().
*   **Release (爽感释放):** Best for face-slapping or revenge plots [skills/story-short-write/SKILL.md:60]().

### Phase 2: Framework Design
The `story-architect` agent is invoked to design the "Core Framework" [skills/story-short-write/SKILL.md:130-132](). This includes the one-sentence summary, reversal type (identity, perspective, or timeline), and emotional intensity curve [skills/story-short-write/SKILL.md:145-159]().

### Phase 3: Scene-by-Scene Writing
Writing is executed in "beats" or sections. The system loads the `submission-craft.md` to align with specific platform tones (e.g., Zhihu, Fanqie) [skills/story-short-write/SKILL.md:172]().

**Natural Language to Code Mapping: Framework Design**
Title: "Short-Form Framework to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Intent"
        NL_EMO["Emotional Goal"]
        NL_PLOT["Core Reversal"]
        NL_PLAT["Target Platform"]
    end

    subgraph "Code Entity Space"
        SA_AGENT["story-architect agent"]
        CD_AGENT["character-designer agent"]
        SKILL_FILE["skills/story-short-write/SKILL.md"]
        WORKFLOW["references/writing-workflow.md"]
    end

    NL_EMO -->|Defines| SKILL_FILE
    NL_PLOT -->|Analyzed by| SA_AGENT
    NL_PLAT -->|Consults| WORKFLOW
    SA_AGENT -->|Outputs| CD_AGENT
```
Sources: [skills/story-short-write/SKILL.md:46-185](), [skills/story-short-write/references/submission-craft.md:5-13]()

## 3. Genre-Specific Formulas

The system utilizes 21 pre-defined "Formulas" to ensure structural reliability. Each formula dictates the specific beats required for a successful story in that genre [skills/story-short-write/references/genre-writing-formulas.md:1-3]().

| Formula ID | Genre/Type | Key Beat Example |
| :--- | :--- | :--- |
| **Formula 1** | Modern Revenge | Public betrayal → Evidence reveal → Final crowning [skills/story-short-write/references/genre-writing-formulas.md:38-47](). |
| **Formula 3** | Soul Perspective | Death flashback → Observation of malice → Post-mortem revenge [skills/story-short-write/references/genre-writing-formulas.md:74-84](). |
| **Formula 13** | CEO/White Moonlight | 30% Abuse → 15% Awakening → 35% Release → 20% Healing [skills/story-short-write/references/genre-writing-formulas.md:185-195](). |

Sources: [skills/story-short-write/references/genre-writing-formulas.md:10-35](), [skills/story-short-write/references/genre-writing-formulas.md:38-209]()

## 4. Short-Form Deslop & Quality Control

To maintain "natural" writing, the `story-deslop` skill is integrated into the workflow. It uses a "7-Gate" framework to remove AI-isms [skills/story-deslop/SKILL.md:7-9]().

### The 7-Gate Framework
*   **Gate A:** Banned words (e.g., "eyes flashed with a hint of...") [skills/story-deslop/SKILL.md:100]().
*   **Gate B:** Formulaic sentence patterns and parallelisms [skills/story-deslop/SKILL.md:101-102]().
*   **Gate C:** Telling instead of showing (abstract emotions) [skills/story-deslop/SKILL.md:103]().
*   **Gate G:** Narrator intrusion/God-view explanations [skills/story-deslop/SKILL.md:106]().

**Data Flow: Prose Generation and Deslopping**
Title: "Prose Generation & Deslop Data Flow"
```mermaid
graph LR
    subgraph "Generation Phase"
        NW["narrative-writer"]
        MEM["author_memory_commit.py"]
    end

    subgraph "Refinement Phase"
        DS["check-ai-patterns.js"]
        GATES["7-Gate Framework"]
    end

    NW -->|Raw Prose| DS
    MEM -->|Style Preferences| NW
    DS -->|Findings| GATES
    GATES -->|Modified Text| FINAL["正文.md"]
```
Sources: [skills/story-deslop/SKILL.md:109-123](), [skills/story-deslop/SKILL.md:173](), [skills/story-short-write/SKILL.md:42]()

## 5. Submission Craft & Output Contracts

Short stories are optimized for specific platforms using `submission-craft.md`. This determines where the "Paywall Point" (付费点) is placed—usually at a high-tension cliffhanger [skills/story-short-write/references/submission-craft.md:28-32]().

### Project Structure
The short-form project maintains a lean directory structure compared to long-form:
*   `设定.md`: Core characters and platform-specific招式 (techniques) [skills/story-short-write/SKILL.md:85]().
*   `小节大纲.md`: Lightweight beat-map [skills/story-short-write/SKILL.md:86]().
*   `正文.md`: The single output file for the story [skills/story-short-write/SKILL.md:87]().
*   `对标/`: Sub-directory for benchmarked story analysis [skills/story-short-write/SKILL.md:88-92]().

Sources: [skills/story-short-write/SKILL.md:77-93](), [skills/story-short-write/references/submission-craft.md:5-13]()

---

# Page: De-Slopping: Removing AI Writing Patterns (/story-deslop)

# De-Slopping: Removing AI Writing Patterns (/story-deslop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-ai-patterns.sh
- skills/story-deslop/SKILL.md
- skills/story-deslop/references/anti-ai-writing.md
- skills/story-deslop/references/banned-words.md
- skills/story-deslop/scripts/check-ai-patterns.js
- skills/story-deslop/scripts/check-degeneration.js
- skills/story-deslop/scripts/normalize-punctuation.js
- skills/story-long-write/SKILL.md
- skills/story-long-write/references/anti-ai-writing.md
- skills/story-long-write/references/banned-words.md
- skills/story-long-write/scripts/check-ai-patterns.js
- skills/story-long-write/scripts/check-degeneration.js
- skills/story-long-write/scripts/normalize-punctuation.js
- skills/story-review/references/anti-ai-writing.md
- skills/story-review/references/banned-words.md
- skills/story-review/scripts/check-ai-patterns.js
- skills/story-review/scripts/check-degeneration.js
- skills/story-review/scripts/normalize-punctuation.js
- skills/story-setup/references/agent-references/anti-ai-writing.md
- skills/story-setup/references/agent-references/banned-words.md
- skills/story-short-analyze/references/anti-ai-writing.md
- skills/story-short-analyze/references/banned-words.md
- skills/story-short-write/SKILL.md
- skills/story-short-write/references/banned-words.md
- skills/story-short-write/scripts/check-ai-patterns.js
- skills/story-short-write/scripts/check-degeneration.js
- skills/story-short-write/scripts/normalize-punctuation.js

</details>



The `story-deslop` skill is a specialized refinement pipeline designed to identify and eliminate "AI Slop"—formulaic, overly polite, or structurally repetitive writing patterns characteristic of Large Language Models [skills/story-deslop/SKILL.md:4-9](). It transforms clinical, balanced AI prose into natural, "human-like" web novel text by prioritizing specific actions over abstract descriptions and breaking formulaic rhythms [skills/story-deslop/SKILL.md:11-12]().

## 1. The 7-Gate Anti-AI Framework

The de-slopping process is governed by a 7-Gate framework that categorizes AI writing artifacts from word-level issues to high-level narrative intrusions [skills/story-deslop/SKILL.md:97-109]().

| Gate | Focus Area | Detection Logic |
| :--- | :--- | :--- |
| **Gate A** | Banned Words | Scans for high-frequency AI markers like "不禁" (cannot help but), "仿佛" (as if), and clinical descriptions [skills/story-deslop/SKILL.md:100](). |
| **Gate B** | Formulaic Patterns | Identifies "Not-Is" flips (e.g., "Not X, but Y") and excessive parallelisms [skills/story-deslop/SKILL.md:101-102](). |
| **Gate C** | Internalization | Flags "Tell" vs "Show" issues, such as abstract emotional summaries ("He felt nervous") [skills/story-deslop/SKILL.md:103](). |
| **Gate D** | Rhythm | Detects uniform paragraph lengths and "telegraphic" sentence clusters [skills/story-deslop/SKILL.md:104-105](). |
| **Gate E** | Dialogue | Cleans up formulaic dialogue tags (e.g., "he said with a smile") and overly formal speech [skills/story-deslop/SKILL.md:109](). |
| **Gate F** | Ending | Removes AI-style summary/uplifting endings ("In that moment, he finally understood...") [skills/story-deslop/SKILL.md:109](). |
| **Gate G** | Narrator Intrusion | Flags "God-view" spoilers and meta-commentary ("Little did she know...") [skills/story-deslop/SKILL.md:106](). |

**Sources:** [skills/story-deslop/SKILL.md:97-109](), [skills/story-deslop/references/anti-ai-writing.md:271-283]()

## 2. Technical Implementation: Automated Pattern Detection

The system uses `check-ai-patterns.js` to perform deterministic pre-scanning of text files. This script identifies "Blocking" issues (must fix) and "Advisory" issues (human review suggested) [skills/story-deslop/scripts/check-ai-patterns.js:32-34]().

### 2.1 Pattern Scanning Logic
The scanner uses complex Regular Expressions and density thresholds to identify slop:

*   **Micro-Action Tic:** Detects high density of lightweight complements like "了下" or "了一下" which indicate over-compressed, robotic action sequences [skills/story-deslop/scripts/check-ai-patterns.js:53-58]().
*   **Reasoning Chains:** Identifies clusters of "he understood," "this means," and "therefore," which make prose read like a technical report [skills/story-deslop/scripts/check-ai-patterns.js:105-116]().
*   **Negative-Positive Flips:** The `not-is-comparison` logic flags the specific AI habit of negating a concept only to immediately affirm its opposite (e.g., "It wasn't fear, but a strange excitement") [skills/story-deslop/scripts/check-ai-patterns.js:10-13]().

### Data Flow: Detection to Refinement
The following diagram illustrates how the natural language text is processed by the code entities.

**Prose Refinement Data Flow**
```mermaid
graph TD
    User["User Input / Prose File"] --> Router["/story-deslop Skill"]
    Router --> PatternScanner["check-ai-patterns.js"]
    
    subgraph "Detection Phase"
        PatternScanner --> SeverityCheck{"Check Severity"}
        SeverityCheck -- "Blocking" --> GateB["Gate B: Formulaic Patterns"]
        SeverityCheck -- "Advisory" --> Report["AI Detection Report"]
    end
    
    Report --> AgentSpawn["Spawn narrative-writer Agent"]
    
    subgraph "Refinement Phase"
        AgentSpawn --> PuncNorm["normalize-punctuation.js"]
        PuncNorm --> DeslopLogic["Apply 7-Gate Rules"]
        DeslopLogic --> Limits{"Check Deletion Limits"}
        Limits -- "Within Limit" --> FinalProse["Refined Natural Prose"]
        Limits -- "Over Limit" --> ReviewFlag["Mark [Need Review]"]
    end
    
    FinalProse --> User
    ReviewFlag --> User
```
**Sources:** [skills/story-deslop/SKILL.md:114-124](), [skills/story-deslop/scripts/check-ai-patterns.js:7-38](), [skills/story-deslop/SKILL.md:170-174]()

## 3. Safety Constraints: Deletion Limits

To prevent the AI from "over-deslopping" and accidentally deleting plot-critical information, the skill enforces strict character deletion caps based on the detected slop severity [skills/story-deslop/SKILL.md:29-34]().

| Slop Severity | Deletion Limit | Strategy |
| :--- | :--- | :--- |
| **Light** | ≤15% | Word-level replacement in Gates A & B [skills/story-deslop/SKILL.md:133](). |
| **Medium** | ≤25% | Sentence restructuring across Gates A, B, C, D, G [skills/story-deslop/SKILL.md:134](). |
| **Heavy** | ≤35% | Full 7-Gate processing + targeted paragraph rewriting [skills/story-deslop/SKILL.md:135](). |

If a segment requires changes beyond these limits, the agent must use "Low-AI Rewriting" instead of deletion and mark the section with `[需复核]` (Needs Review) [skills/story-deslop/SKILL.md:33-35]().

**Sources:** [skills/story-deslop/SKILL.md:29-35](), [skills/story-deslop/SKILL.md:131-136]()

## 4. Punctuation and Formatting

The `normalize-punctuation.js` script is invoked to ensure the output adheres to web novel standards rather than academic or generic AI standards [skills/story-deslop/SKILL.md:41-44]().

*   **Ellipsis Cleanup:** Removes redundant `……` or `——` used for artificial pauses, replacing them with action descriptions or line breaks [skills/story-deslop/SKILL.md:43]().
*   **Quote De-emphasis:** Removes "quote emphasis" where AI puts single words in quotes to highlight them (e.g., the "opportunity"), which is a common AI fingerprint [skills/story-deslop/references/anti-ai-writing.md:40-47]().

**Entity Mapping: Code to Natural Language Concepts**
```mermaid
classDiagram
    class "check-ai-patterns.js" {
        +ABSTRACT_SUMMARY_PATTERNS
        +CLICHE_PATTERNS
        +METAPHOR_MARKER_PATTERN
        +check(file)
    }
    class "normalize-punctuation.js" {
        +cleanEllipsis()
        +unifyQuotes()
    }
    class "narrative-writer Agent" {
        +applyGateA_B()
        +applyGateC_G()
        +rewriteLowAI()
    }

    "check-ai-patterns.js" ..> "AI Slop Fingerprints" : Detects
    "normalize-punctuation.js" ..> "Visual Rhythm" : Enforces
    "narrative-writer Agent" ..> "Human-like Narrative" : Produces
```
**Sources:** [skills/story-deslop/scripts/check-ai-patterns.js:67-100](), [skills/story-deslop/SKILL.md:41-44](), [skills/story-deslop/SKILL.md:173]()

## 5. Summary of Rules for Developers

1.  **Context Preservation:** Never delete plot hooks, character traits, or foreshadowing even if the "flavor" is AI-like [skills/story-deslop/SKILL.md:31]().
2.  **Minimal Intervention:** If one word can fix the "taste" of a paragraph, do not rewrite the entire section [skills/story-deslop/SKILL.md:27]().
3.  **Show, Don't Tell:** Replace abstract emotion words (e.g., "angry") with physical actions (e.g., "slammed the cup") [skills/story-deslop/references/anti-ai-writing.md:146-161]().
4.  **Rhythm Variation:** Ensure sentence lengths vary; avoid the AI's tendency to produce uniform 20-word sentences [skills/story-deslop/references/anti-ai-writing.md:121-135]().

**Sources:** [skills/story-deslop/SKILL.md:25-31](), [skills/story-deslop/references/anti-ai-writing.md:114-161]()

---

# Page: Analysis & Research Skills

# Analysis & Research Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-cover/SKILL.md
- skills/story-long-analyze/SKILL.md
- skills/story-long-analyze/references/material-decomposition.md
- skills/story-long-analyze/references/output-templates.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-setup/references/codex/agents/chapter-extractor.toml
- skills/story-setup/references/opencode/agents/chapter-extractor.md
- skills/story-setup/references/templates/agents/chapter-extractor.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md

</details>



The Analysis & Research module provides the intelligence layer for the `oh-story-claudecode` system. It enables the deconstruction of existing successful works into reusable structural components, scans competitive markets for emerging trends, and facilitates the ingestion of external text into the system's canonical project structure.

## Overview of Capabilities

The system divides research into three primary domains:
1.  **Deconstruction**: Breaking down long-form novels and short stories into granular plot points, emotional arcs, and style profiles.
2.  **Market Intelligence**: Scanning major platforms (Qidian, Fanqie, Jinjiang, etc.) to identify what is currently "trending."
3.  **Reverse Engineering**: Importing existing prose to reconstruct its underlying outline and character states.

### Analysis Pipeline Architecture

The following diagram bridges the Natural Language intent to the specialized Code Entities that execute the analysis pipeline.

**Analysis Workflow & Code Entity Mapping**

```mermaid
graph TD
    User["User Intent: /story-long-analyze"] --> Router["Skill Router: skills/story-long-analyze/SKILL.md"]
    Router --> P0["Stage 0: Boundary Indexing"]
    P0 --> P1["Stage 1: Golden Three Chapters"]
    P1 --> Stop["Pause: Quick Preview Report"]
    Stop --> P2["Stage 2: Parallel Extraction"]
    
    subgraph "Parallel Execution Space"
        P2 --> Agent1["chapter-extractor"]
        P2 --> Agent2["chapter-extractor"]
        P2 --> AgentN["chapter-extractor"]
    end
    
    Agent1 --> Agg["Stage 3: Aggregation Logic"]
    Agg --> Report["Final Analysis Report"]
    
    subgraph "Code Entities"
        Agent1 -.-> CE_Agent["skills/story-setup/references/templates/agents/chapter-extractor.md"]
        Agg -.-> CE_Method["skills/story-long-analyze/references/material-decomposition.md"]
    end
```
Sources: [skills/story-long-analyze/SKILL.md:4-106](), [skills/story-long-analyze/references/material-decomposition.md:5-76]()

---

## 4.1 Long-Form Novel Analysis (`/story-long-analyze`)

The long-form analysis skill is a 7-stage pipeline designed to deconstruct web novels exceeding 20,000 words. It utilizes a parallelized extraction model where a specialized `chapter-extractor` agent processes individual chapters simultaneously to maintain high detail density (150-200 words per plot point).

*   **7-Stage Pipeline**: Covers boundary indexing, "Golden Three Chapters" deep-dive, parallel extraction, aggregation, relationship mapping, summary reporting, and style profiling [skills/story-long-analyze/SKILL.md:115-123]().
*   **Objective Plain Sketching**: Enforces a "white-label" description standard for plot points, removing AI adjectives to focus on raw cause-and-effect [skills/story-long-analyze/references/material-decomposition.md:41-52]().
*   **The 拆文库 (Deconstruction Library)**: All outputs are stored in a structured directory under `拆文库/{BookName}/` to serve as reference material for future writing tasks [skills/story-long-analyze/SKILL.md:69-104]().

For details, see [Long-Form Novel Analysis (/story-long-analyze)](#4.1).

Sources: [skills/story-long-analyze/SKILL.md:4-106](), [skills/story-long-analyze/references/material-decomposition.md:25-35]()

---

## 4.2 Short-Form Story Analysis (`/story-short-analyze`)

Designed for stories under 20,000 words (Zhihu, Fanqie Short Stories), this pipeline focuses on high-impact elements like emotional reversals and "hook" efficiency.

*   **5-Stage Pipeline**: Analyzes structure, emotional curves, reversal mechanisms, character profiling, and market assessment [skills/story-short-analyze/SKILL.md:134-147]().
*   **State Management**: Uses `_meta.json` to track analysis progress, enabling lightweight resume/crash recovery during long processing tasks [skills/story-short-analyze/SKILL.md:72-84]().
*   **Guardrail Validation**: Automatically checks analysis reports for "AI-style" filler words before finalizing the output [skills/story-short-analyze/SKILL.md:172-186]().

For details, see [Short-Form Story Analysis (/story-short-analyze)](#4.2).

Sources: [skills/story-short-analyze/SKILL.md:4-132]()

---

## 4.3 Market Scanning (`/story-long-scan` & `/story-short-scan`)

The market intelligence suite provides tools to scrape and analyze platform rankings to identify emerging genre trends.

*   **Platform Scrapers**: Dedicated scripts for Qidian (`qidian-rank-scraper.js`), Fanqie (`fanqie-rank-scraper.js`), and Jinjiang (`jjwxc-rank-scraper.js`) [skills/story-long-scan/SKILL.md:67-120]().
*   **Data Quality**: Implements strict validation for scraped data, including title decoding for anti-bot fonts and description truncation [skills/story-long-scan/SKILL.md:126-160]().
*   **Topic Decision Workflow**: Converts raw scan data into actionable "Topic Decision" documents that guide the writing process [skills/story-long-scan/SKILL.md:282-285]().

**Scraper Implementation Mapping**

| Platform | Scraper Script | Technology |
| :--- | :--- | :--- |
| **Qidian** | `scripts/qidian-rank-scraper.js` | Mobile SSR / pageContext [skills/story-long-scan/references/scan-output-format.md:9-12]() |
| **Fanqie** | `scripts/fanqie-rank-scraper.js` | CDP / Detail Page Decoding [skills/story-long-scan/references/scan-output-format.md:90-92]() |
| **Jinjiang** | `scripts/jjwxc-rank-scraper.js` | GB18030 Buffer Decoding [skills/story-long-scan/references/scan-output-format.md:175-180]() |

For details, see [Market Scanning (/story-long-scan & /story-short-scan)](#4.3).

Sources: [skills/story-long-scan/SKILL.md:46-65](), [skills/story-short-scan/SKILL.md:54-76]()

---

## 4.4 Novel Import & Reverse Engineering (`/story-import`)

The import skill serves as the bridge for existing intellectual property. It ingests raw text and routes it through the analysis pipelines to populate the standard `oh-story` project structure.

*   **Project Initialization**: Automatically creates the `设定/`, `大纲/`, and `追踪/` directories based on the analyzed text [skills/story-long-analyze/SKILL.md:69-104]().
*   **Character State Reconstruction**: Extracts character relationships and current status from the text to initialize the `追踪/角色状态/` files.
*   **Routing**: Automatically detects if the imported text should follow the long-form or short-form analysis pipeline based on word count [skills/story-short-analyze/SKILL.md:31-41]().

For details, see [Novel Import & Reverse Engineering (/story-import)](#4.4).

Sources: [skills/story-short-analyze/SKILL.md:31-41](), [skills/story-long-analyze/SKILL.md:45-57]()

---

# Page: Long-Form Novel Analysis (/story-long-analyze)

# Long-Form Novel Analysis (/story-long-analyze)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-long-analyze/SKILL.md
- skills/story-long-analyze/references/deconstruction-notes.md
- skills/story-long-analyze/references/material-decomposition.md
- skills/story-long-analyze/references/output-templates.md
- skills/story-long-analyze/references/pipeline-ops.md
- skills/story-long-analyze/references/style-profile-generator.md
- skills/story-long-analyze/references/style-profile-protocol.md
- skills/story-setup/references/codex/agents/chapter-extractor.toml
- skills/story-setup/references/opencode/agents/chapter-extractor.md
- skills/story-setup/references/templates/agents/chapter-extractor.md

</details>



The Long-Form Novel Analysis skill provides a deep-dive deconstruction pipeline for web novels. It is designed to help authors understand the structural mechanics of successful works, focusing on the "Golden Three Chapters," character architecture, emotional pacing, and stylistic markers [skills/story-long-analyze/SKILL.md:2-12](). The pipeline transforms raw text into a structured library within the `拆文库/` (Deconstruction Library) directory, providing actionable data for the narrative-writer agent during the writing phase [skills/story-long-analyze/SKILL.md:41-44]().

## 1. Analysis Pipeline Architecture

The analysis is executed through a 7-stage linear pipeline (Stage 0 to Stage 6). The system enforces a mandatory "Stop Point" after Stage 1 to present a **Quick Preview Report** before the user commits to a full-book analysis [skills/story-long-analyze/SKILL.md:108-112]().

### Data Flow and Pipeline Stages

The following diagram maps the logical stages of the analysis to the specific file outputs and code-level state management.

**Novel Analysis Pipeline Flow**
```mermaid
graph TD
    subgraph "Stage 0: Indexing"
        S0["Stage 0: Summary & Indexing"] --> P0["_progress.md (Chapter Boundaries)"]
        S0 --> O0["概要.md (Thin Pass)"]
    end

    subgraph "Stage 1: Golden Three"
        P0 --> S1["Stage 1: Golden Three Analysis"]
        S1 --> D1["章节/第1-3章_深度拆解.md"]
        S1 --> QP["快速预览.md (STOP POINT)"]
    end

    subgraph "Stage 2: Extraction"
        QP -- "User Approval" --> S2["Stage 2: Parallel Chapter Extraction"]
        S2 --> CE["chapter-extractor agent"]
        CE --> SUM["章节/*_摘要.md"]
    end

    subgraph "Stage 3-5: Aggregation"
        SUM --> S3["Stage 3: Aggregation & Pacing"]
        S3 --> RHY["剧情/节奏.md"]
        S3 --> EMO["剧情/情绪模块.md"]
        S3 --> S4["Stage 4: Settings & Relationships"]
        S4 --> CHR["角色/*.md"]
        S4 --> SET["设定/*.md"]
        S4 --> S5["Stage 5: Summary Report"]
        S5 --> REP["拆文报告.md"]
    end

    subgraph "Stage 6: Style"
        REP --> S6["Stage 6: Style Profile Generation"]
        S6 --> STY["文风.md"]
    end

    Sources["Sources: [skills/story-long-analyze/SKILL.md:115-123](), [skills/story-long-analyze/references/pipeline-ops.md:9-33]()"]
```

### Key Stages Detail

| Stage | Name | Input | Primary Output | Description |
| :--- | :--- | :--- | :--- | :--- |
| **0** | Indexing | Raw Text | `_progress.md` | Identifies chapter boundaries and creates the authoritative index [skills/story-long-analyze/SKILL.md:117](). |
| **1** | Golden Three | Ch. 1-3 | `快速预览.md` | Deep analysis of the hook, protagonist setup, and initial world-building [skills/story-long-analyze/SKILL.md:118](). |
| **2** | Extraction | All Ch. | `章节/*_摘要.md` | Parallel extraction of plot points and writing formulas via `chapter-extractor` [skills/story-long-analyze/SKILL.md:119](). |
| **3** | Aggregation | Summaries | `剧情/节奏.md` | Identifies story units, emotional arcs, and reusable plot modules [skills/story-long-analyze/SKILL.md:120](). |
| **6** | Style | Full Data | `文风.md` | Generates a style profile with sentence length stats and anchor fragments [skills/story-long-analyze/SKILL.md:123](). |

**Sources:** [skills/story-long-analyze/SKILL.md:115-123](), [skills/story-long-analyze/references/material-decomposition.md:5-239]()

---

## 2. The `chapter-extractor` Agent

The `chapter-extractor` is a specialized sub-agent (typically using a faster model like `haiku`) responsible for the high-volume processing in Stage 2 [skills/story-setup/references/templates/agents/chapter-extractor.md:1-9]().

### Objective Plain Sketching Standard
The agent is strictly forbidden from using "narrative framework words" (e.g., "Through dialogue, it is revealed...") or subjective evaluations [skills/story-setup/references/templates/agents/chapter-extractor.md:54-63](). It must use **Objective Plain Sketching** (白描):
* **Forbidden:** "Shao Yang felt heartbroken and angry."
* **Correct:** "Shao Yang witnessed Song Li embracing another; his expression shifted from pain to coldness." [skills/story-setup/references/templates/agents/chapter-extractor.md:41-52]()

### Extraction Density
The agent dynamically adjusts the number of plot points (P-nodes) based on chapter word count:
* **Formula:** `WordCount / 150` to `WordCount / 200` [skills/story-long-analyze/references/material-decomposition.md:27-34]().
* **Limits:** Minimum 10 nodes, maximum 40 nodes per chapter [skills/story-setup/references/templates/agents/chapter-extractor.md:190-196]().

**Sources:** [skills/story-setup/references/templates/agents/chapter-extractor.md:13-74](), [skills/story-long-analyze/references/material-decomposition.md:25-49]()

---

## 3. Aggregation and Pacing Logic (Stage 3)

Stage 3 uses a "Two-Step Aggregation" method to synthesize the individual chapter data into a cohesive story structure [skills/story-long-analyze/references/material-decomposition.md:122-125]().

1.  **Framework Identification:** Before grouping plot points, the system identifies the core story framework (e.g., Upgrade Flow, Revenge Line, Daily/Unit structure) [skills/story-long-analyze/references/material-decomposition.md:81-94]().
2.  **Plot Point Assignment:** Plot points from Stage 2 are assigned to "Story Units" based on their contribution to specific dramatic goals [skills/story-long-analyze/references/material-decomposition.md:142-150]().

### Authoritative Outputs
*   **`剧情/节奏.md`**: The source of truth for pacing, emotional triggers, and "cool point" (爽点) cycles [skills/story-long-analyze/references/material-decomposition.md:219-223]().
*   **`剧情/情绪模块.md`**: Contains reusable plot modules and the "Emotional Engine" mapping reader needs to specific tropes [skills/story-long-analyze/references/material-decomposition.md:225-229]().

**Sources:** [skills/story-long-analyze/references/material-decomposition.md:77-231]()

---

## 4. Style Profile Generation (Stage 6)

The final stage generates a `文风.md` (Style Profile) file. This is not a subjective summary but a data-driven profile used by the `narrative-writer` agent to mimic the target book's voice [skills/story-long-analyze/references/style-profile-protocol.md:7-14]().

### Technical Implementation: Sentence Length Analysis
Stage 6 executes a Python-based analysis on the host machine to calculate sentence length distribution and punctuation density [skills/story-long-analyze/references/style-profile-generator.md:61-84]().

**Style Space to Code Mapping**
```mermaid
classDiagram
    class StyleProfileGenerator {
        +Step4_SampleOriginalText()
        +Step4_ExecutePythonStats()
        +Step5_SelectAnchorFragments()
        +Step6_WriteStyleMD()
    }
    
    class StyleMD {
        +sentence_distribution: short_mid_long
        +punctuation_density: float
        +dialogue_subtext_patterns: list
        +anchor_fragments: list~300_500_words~
    }

    class NarrativeWriter {
        +GateD_RhythmAdjustment()
        +ApplyStyleProfile(StyleMD)
    }

    StyleProfileGenerator ..> StyleMD : generates
    StyleMD --> NarrativeWriter : influences prose
    
    Sources["Sources: [skills/story-long-analyze/references/style-profile-generator.md:7-125](), [skills/story-long-analyze/references/style-profile-protocol.md:40-108]()"]
```

### Style Profile Components
*   **Sentence Distribution:** Measured in Short (<15 chars), Mid (15-30), and Long (>30) categories [skills/story-long-analyze/references/style-profile-generator.md:75-84]().
*   **Anchor Fragments:** 4-6 verbatim samples (300-500 words each) categorized by tone (Tense, Sad, Relaxed, Hype) [skills/story-long-analyze/references/style-profile-protocol.md:73-108]().
*   **Confidence Levels:** Each section is marked as `high`, `med`, or `low` based on data availability (e.g., `high` for script-calculated stats, `low` if samples are missing) [skills/story-long-analyze/references/style-profile-protocol.md:115-122]().

**Sources:** [skills/story-long-analyze/references/style-profile-generator.md:7-125](), [skills/story-long-analyze/references/style-profile-protocol.md:1-133]()

---

## 5. Output Structure: The `拆文库` (Deconstruction Library)

All analysis results are stored in a standardized directory structure under `拆文库/{BookName}/` [skills/story-long-analyze/SKILL.md:41-43]().

| Path | Description |
| :--- | :--- |
| `原文/` | Backup of the original text files [skills/story-long-analyze/SKILL.md:73-74](). |
| `章节/` | Contains deep analysis for Ch 1-3 and summaries for all chapters [skills/story-long-analyze/SKILL.md:76-81](). |
| `角色/` | Full character dossiers and relationship maps [skills/story-long-analyze/SKILL.md:83-85](). |
| `剧情/` | Pacing, emotional modules, and story line maps [skills/story-long-analyze/SKILL.md:86-92](). |
| `设定/` | World-building, power systems, and faction details [skills/story-long-analyze/SKILL.md:93-100](). |
| `文风.md` | The technical style profile for prose emulation [skills/story-long-analyze/SKILL.md:102](). |
| `_progress.md` | The state machine file tracking pipeline progress and chapter boundaries [skills/story-long-analyze/SKILL.md:103](). |

**Sources:** [skills/story-long-analyze/SKILL.md:69-104](), [skills/story-long-analyze/references/output-templates.md:1-209]()

---

# Page: Short-Form Story Analysis (/story-short-analyze)

# Short-Form Story Analysis (/story-short-analyze)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-cover/SKILL.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/reader-profiling.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-analyze/references/character-basics.md
- skills/story-short-analyze/references/character-design-methods.md
- skills/story-short-analyze/references/character-relations.md
- skills/story-short-analyze/references/genre-catalog.md
- skills/story-short-analyze/references/genre-core-mechanics.md
- skills/story-short-analyze/references/genre-readers.md
- skills/story-short-analyze/references/genre-writing-techniques.md
- skills/story-short-analyze/references/material-decomposition.md
- skills/story-short-analyze/references/output-templates.md
- skills/story-short-analyze/references/quality-checklist.md
- skills/story-short-analyze/references/zhihu-style.md
- skills/story-short-scan/SKILL.md
- skills/story-short-write/references/quality-checklist.md

</details>



The **Short-Form Story Analysis** skill implements a specialized 5-stage deconstruction pipeline designed for narratives between 8,000 and 20,000 words [skills/story-short-analyze/SKILL.md:3-4](). It focuses on extracting the "Story Nucleus" (故事核), emotional curves, and reversal mechanisms to provide actionable templates for the downstream writing process [skills/story-short-analyze/SKILL.md:11-12]().

## 1. Pipeline Architecture & State Machine

The analysis follows a strictly serial 5-stage pipeline (Stages 2–6). Each stage is managed by a state machine recorded in `_meta.json` to ensure crash recovery and data integrity [skills/story-short-analyze/SKILL.md:149-156]().

### Analysis Pipeline Data Flow
This diagram maps the transition from raw text to structured analysis entities.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        RAW["Raw Story Text (.md/.txt)"]
        GENRE["Genre Context (genre-catalog.md)"]
    end

    subgraph "Code Entity Space (Processing & State)"
        Router["/story-short-analyze Router"]
        MetaState["_meta.json (State Machine)"]
        
        S2["Stage 2: Structure & Nodes"]
        S3["Stage 3: Emotional Curve"]
        S4["Stage 4: Reversals & Techniques"]
        S5["Stage 5: Character Profiling"]
        S6["Stage 6: Assessment & Metrics"]
    end

    subgraph "Output Artifacts"
        Report["拆文报告.md"]
        Nodes["情节节点.md"]
        Techniques["写作手法.md"]
    end

    RAW --> Router
    GENRE --> Router
    Router --> MetaState
    MetaState --> S2 --> S3 --> S4 --> S5 --> S6
    
    S2 --> Nodes
    S4 --> Techniques
    S2 & S3 & S4 & S5 & S6 --> Report
    S6 --> MetaState
```
**Sources:** [skills/story-short-analyze/SKILL.md:70-106](), [skills/story-short-analyze/SKILL.md:141-147]()

## 2. The 5-Stage Deconstruction Pipeline

### Stage 2: Structure & Plot Nodes
Extracts the **Story Nucleus** (Premise + Theme + Core Action) and performs functional segmenting (Opening, Development, Climax, Resolution) [skills/story-short-analyze/references/material-decomposition.md:93-101]().
*   **Node Density:** Calculated based on word count (e.g., 25–40 nodes for 5k–8k words) [skills/story-short-analyze/references/material-decomposition.md:111-116]().
*   **Entity:** `情节节点.md` contains objective "White Sketches" (白描) of events with intensity markers (-9 to +9) [skills/story-short-analyze/references/output-templates.md:85-89]().

### Stage 3: Emotional Curve & Hook Analysis
Maps the reader's emotional journey. It identifies "Hook Types" (Suspense, Conflict, Contrast, Empathy, Information Gap) [skills/story-short-analyze/references/output-templates.md:129-135]().
*   **Metric:** Tracks "Expectation Management"—ensuring no more than two sections pass without a new expectation being raised [skills/story-short-analyze/references/material-decomposition.md:170]().

### Stage 4: Reversals & Writing Techniques
Analyzes the "Reversal Chain" or "Retribution Design" (报应设计) for non-reversal stories [skills/story-short-analyze/references/material-decomposition.md:178-193]().
*   **Technique Profiling:** Documents POV strategy, dialogue subtext rates (target >60%), and time manipulation [skills/story-short-analyze/references/output-templates.md:233-257]().

### Stage 5: Character Profiling
Categorizes characters by **Narrative Role** (Protagonist, Support, Functional) and **Action Role** (Active, Passive, Transforming) [skills/story-short-analyze/references/material-decomposition.md:230-240]().
*   **Functional Tags:** Assigns specific roles such as "Pressure Source" (压迫源) or "Moral Anchor" (道德锚点) [skills/story-short-analyze/references/material-decomposition.md:254-265]().

### Stage 6: Assessment & Meta-Encoding
Finalizes the 5-dimensional quality score and writes the `structure_counts` to `_meta.json` [skills/story-short-analyze/SKILL.md:147]().

**Sources:** [skills/story-short-analyze/references/material-decomposition.md:89-265](), [skills/story-short-analyze/references/output-templates.md:13-23]()

## 3. State Management & Crash Recovery

The system utilizes `_meta.json` as a lightweight state machine to allow resuming after a crash or interruption.

### Resume Logic Flow
```mermaid
flowchart TD
    Start["/story-short-analyze Start"]
    CheckMeta{"_meta.json exists?"}
    
    CheckMeta -- "No" --> Init["Initialize _meta.json"]
    CheckMeta -- "Yes" --> ResumePrompt["Prompt User: (a) Overwrite (b) Resume (c) Cancel"]
    
    ResumePrompt -- "(b) Resume" --> GetStage["Read last_stage_in_progress"]
    GetStage --> RunStage["Re-run Stage N"]
    
    Init --> S2["Run Stage 2"]
    RunStage --> NextStage["Append to stages_completed[]"]
```
**Sources:** [skills/story-short-analyze/SKILL.md:70-84](), [skills/story-short-analyze/SKILL.md:152-156]()

### The `_meta.json` Schema
| Field | Purpose |
| :--- | :--- |
| `last_stage_in_progress` | Tracks the current active stage; if non-null, the stage is re-run on resume [skills/story-short-analyze/SKILL.md:79](). |
| `stages_completed` | Array of successfully finished stage IDs [skills/story-short-analyze/SKILL.md:80](). |
| `structure_counts` | Numerical counts of reversals, nodes, and techniques used for validation [skills/story-short-analyze/SKILL.md:147](). |

## 4. Guardrail Validation

Before a deconstruction is considered complete, it must pass three automated validation steps [skills/story-short-analyze/SKILL.md:174]():

1.  **AI Pattern Self-Check:** The `拆文报告.md` (Analysis Report) itself is scanned against `banned-words.md` and `anti-ai-writing.md` to ensure the analysis isn't written in "AI-style" prose [skills/story-short-analyze/SKILL.md:178-183]().
2.  **Structure Counts Validation:** Checks `_meta.json.structure_counts` against genre-specific thresholds (e.g., minimum number of nodes or reversals) [skills/story-short-analyze/SKILL.md:190-194]().
3.  **Template [BLOCK] Scan:** Scans the output for mandatory `[BLOCK]` tags defined in `output-templates.md` to ensure no critical analysis sections were skipped [skills/story-short-analyze/SKILL.md:195-199]().

**Sources:** [skills/story-short-analyze/SKILL.md:172-204](), [skills/story-short-analyze/references/output-templates.md:8-9]()

## 5. Output Artifacts

The analysis produces a standardized directory structure under `拆文库/{BookName}/` [skills/story-short-analyze/SKILL.md:95]():

*   **`原文/`**: Backup of the source text [skills/story-short-analyze/SKILL.md:96]().
*   **`拆文报告.md`**: The primary human-readable report covering all stages [skills/story-short-analyze/SKILL.md:97]().
*   **`情节节点.md`**: Independent list of plot nodes for rhythm mapping [skills/story-short-analyze/SKILL.md:98]().
*   **`写作手法.md`**: Reusable writing techniques and POV strategies [skills/story-short-analyze/SKILL.md:99]().
*   **`_meta.json`**: Machine-readable metadata for downstream `story-short-write` consumption [skills/story-short-analyze/SKILL.md:100]().

**Sources:** [skills/story-short-analyze/SKILL.md:92-106]()

---

# Page: Market Scanning (/story-long-scan & /story-short-scan)

# Market Scanning (/story-long-scan & /story-short-scan)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-cover/SKILL.md
- skills/story-import/references/length-routing.md
- skills/story-import/references/structure-mapping-short.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/genre-trends.md
- skills/story-long-scan/references/publishing-guide.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-long-scan/references/topic-decision.md
- skills/story-long-scan/scripts/ciweimao-rank-scraper.js
- skills/story-long-scan/scripts/fanqie-rank-scraper.js
- skills/story-long-scan/scripts/jjwxc-rank-scraper.js
- skills/story-long-scan/scripts/qidian-rank-scraper.js
- skills/story-long-scan/scripts/qimao-rank-scraper.js
- skills/story-long-write/references/emotional-arc-design.md
- skills/story-long-write/references/opening-design.md
- skills/story-long-write/references/style-combat-face.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md
- skills/story-short-scan/scripts/dz-browse-scraper.js
- skills/story-short-scan/scripts/heiyan-booklist-scraper.js

</details>



The Market Scanning system provides automated intelligence gathering for the Chinese web-novel market. It utilizes specialized scrapers to ingest data from major platforms (Qidian, Fanqie, Jinjiang, etc.), performs multi-dimensional trend analysis, and generates actionable topic decision reports to guide the writing process.

## System Architecture & Data Flow

The scanning process is divided into two specialized skills: `story-long-scan` for serialized novels and `story-short-scan` for short stories (Zhihu, Fanqie Short, etc.). Both rely on the `browser-cdp` skill for authenticated or dynamic scraping.

### Market Intelligence Workflow

```mermaid
graph TD
    User["User Input (/story-long-scan)"] --> P1["Phase 1: Confirm Platform/Direction"]
    P1 --> P2["Phase 2: Data Collection"]
    
    subgraph Scrapers ["Platform Scrapers (scripts/)"]
        QD["qidian-rank-scraper.js"]
        FQ["fanqie-rank-scraper.js"]
        JJ["jjwxc-rank-scraper.js"]
        QM["qimao-rank-scraper.js"]
        HY["heiyan-booklist-scraper.js"]
    end
    
    P2 --> Scrapers
    Scrapers --> CDP["browser-cdp (Chrome Control)"]
    CDP --> RawData["Markdown Data Files"]
    
    RawData --> QC["Data Quality Check"]
    QC --> P3["Phase 3: Market Analysis"]
    P3 --> P4["Phase 4: Output Report"]
    P4 --> P5["Phase 5: Topic Decision"]
    P5 --> Output["选题决策.md"]
    
    Sources["Sources: [skills/story-long-scan/SKILL.md:31-285](), [skills/story-short-scan/SKILL.md:31-170]()"]
```

## Scraper Implementation Details

The system employs different scraping strategies based on platform anti-bot measures and data delivery methods.

### 1. SSR & API Extraction (Qidian, Heiyan)
*   **Qidian**: Prioritizes `mobile-ssr` mode by reading `m.qidian.com`'s `pageContext` JSON to bypass PC-side WAF [skills/story-long-scan/scripts/qidian-rank-scraper.js:7-12]().
*   **Heiyan**: Extracts the `Admin-Token` from authenticated browser cookies to call backend APIs (`ms.zhangwenpindu.cn`) directly for structured JSON [skills/story-short-scan/scripts/heiyan-booklist-scraper.js:38-61]().

### 2. CDP-Based DOM Scraping (Fanqie, Jinjiang, Qimao)
*   **Fanqie**: Uses a two-step process to bypass font-obfuscation (anti-scraping). It extracts the `bookId` from list pages and then performs batch requests to detail pages to decode titles and authors from `__INITIAL_STATE__` JSON [skills/story-long-scan/scripts/fanqie-rank-scraper.js:106-111]().
*   **Jinjiang (JJWXC)**: Requires specific handling for `gb18030` encoding. It uses `TextDecoder` on `arrayBuffer` data to prevent Chinese character corruption during detail extraction [skills/story-long-scan/scripts/jjwxc-rank-scraper.js:113-127]().
*   **Qimao**: Relies on `innerText` parsing with specific anchor-based aggregation to map rankings to book URLs [skills/story-long-scan/scripts/qimao-rank-scraper.js:95-109]().

### 3. Shared Utilities (`cdp-utils.js`)
All scrapers use a shared library for browser control:
*   `ab(port, action, url)`: Controls browser navigation [skills/story-long-scan/scripts/qidian-rank-scraper.js:131-131]().
*   `evalJSONBase64(port, js)`: Executes JavaScript in the browser context and returns results safely [skills/story-long-scan/scripts/fanqie-rank-scraper.js:35-39]().
*   `scrollLoad(port, times)`: Simulates user scrolling to trigger lazy-loading [skills/story-long-scan/scripts/qimao-rank-scraper.js:147-147]().

Sources: `[skills/story-long-scan/scripts/qidian-rank-scraper.js:7-51]()`, `[skills/story-long-scan/scripts/fanqie-rank-scraper.js:106-159]()`, `[skills/story-long-scan/scripts/jjwxc-rank-scraper.js:113-127]()`, `[skills/story-short-scan/scripts/heiyan-booklist-scraper.js:38-61]()`

## Data Quality & Format

Collected data must pass a quality gate before analysis. Results are stored in `{Platform}{Rank}_{YYYYMMDD}.md` [skills/story-long-scan/SKILL.md:124-124]().

### Quality Check Constraints
| Check Category | Standard | Failure Handling |
| :--- | :--- | :--- |
| **Quantity** | >= 15 valid entries (10 for small platforms) | Mark as `[数据稀疏]` [skills/story-long-scan/SKILL.md:134-134]() |
| **Required Fields** | Rank, Book Name, Author | Remove invalid entries [skills/story-long-scan/SKILL.md:135-135]() |
| **Cleaning** | Remove platform templates (e.g., "Read for free") | Delete template text [skills/story-long-scan/SKILL.md:142-142]() |
| **Truncation** | Intros > 100 chars truncated at nearest punctuation | Add `...` suffix [skills/story-long-scan/SKILL.md:148-149]() |

Sources: `[skills/story-long-scan/SKILL.md:126-160]()`, `[skills/long-scan/references/scan-output-format.md:184-196]()`

## Market Analysis Dimensions

The analysis phase differentiates between "Traffic-based" and "Subscription-based" platforms.

### Long-Form Dimensions (`/story-long-scan`)
*   **Qidian**: Focuses on "Monthly Tickets" (paid user recognition) and "Sanjiang" (editor selection) [skills/story-long-scan/SKILL.md:182-187]().
*   **Fanqie**: Analyzes "In-Reading" numbers and "Tag Clouds" (e.g., `【Farming+SlowBurn】`) found in book intros [skills/story-long-scan/SKILL.md:195-199]().
*   **Jinjiang**: Prioritizes "Collection Count" and "Nutrition Liquid" [skills/story-long-scan/SKILL.md:219-219]().

### Short-Form Dimensions (`/story-short-scan`)
*   **Emotion Mapping**: Identifies the core emotional hook (e.g., Revenge, Regret, Face-slapping) [skills/story-short-scan/SKILL.md:105-105]().
*   **Dissemination Analysis**: Evaluates completion rates vs. shareability [skills/story-short-scan/SKILL.md:21-23]().
*   **Trend Lifespan**: Marks signals with an expiration date, as short-form trends saturate quickly [skills/story-short-scan/SKILL.md:25-27]().

Sources: `[skills/story-long-scan/SKILL.md:178-232]()`, `[skills/story-short-scan/SKILL.md:91-112]()`

## Topic Decision Workflow

The final output is the `选题决策.md` (Topic Decision) file, which evaluates the feasibility of new projects based on scanned data.

```mermaid
classDiagram
    class TopicDecision {
        +MarketFit Score
        +GenreBoundary
        +RiskThreshold
    }
    class FeasibilityCheck {
        +MaterialReserves
        +PlatformSaturation
        +WritingCapability
    }
    class OutputTemplate {
        +Direction
        +WhyFollow
        +ValidationSteps
    }
    TopicDecision --> FeasibilityCheck : triggers
    FeasibilityCheck --> OutputTemplate : generates
    
    Sources: [skills/story-long-scan/SKILL.md:282-285](), [skills/story-short-scan/SKILL.md:157-170]()
```

### Key Decision Factors
1.  **Pattern Recognition**: A single high-ranking book is an outlier; cross-rank repetition of a theme is a signal [skills/story-long-scan/SKILL.md:11-11]().
2.  **Platform Fit**: Matching the story's tone to the platform's specific "Golden Triangle" (e.g., Zhihu's "Peeling the Onion" vs. Fanqie's "Direct Golden Finger") [skills/story-short-analyze/SKILL.md:162-162]().
3.  **Opening Hook**: Validating the first 3 sentences against high-performing patterns [skills/story-short-scan/SKILL.md:167-167]().

Sources: `[skills/story-long-scan/SKILL.md:11-27]()`, `[skills/story-short-scan/SKILL.md:157-170]()`, `[skills/story-short-analyze/SKILL.md:161-164]()`

---

# Page: Novel Import & Reverse Engineering (/story-import)

# Novel Import & Reverse Engineering (/story-import)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-import/SKILL.md
- skills/story-import/references/character-state-reverse.md
- skills/story-import/references/length-routing.md
- skills/story-import/references/state-tracking.md
- skills/story-import/references/structure-mapping-long.md
- skills/story-import/references/structure-mapping-short.md
- skills/story-long-scan/references/topic-decision.md
- skills/story-long-write/references/workflow-daily.md
- skills/story-long-write/references/workflow-revision.md
- skills/story-setup/references/codex/agents/story-explorer.toml
- skills/story-setup/references/opencode/agents/story-explorer.md
- skills/story-setup/references/templates/agents/story-explorer.md

</details>



The `story-import` skill is a reverse-engineering pipeline designed to ingest existing novel text (whether complete or in-progress) and transform it into a standardized, executable project structure. It functions by routing the text through either long-form or short-form analysis pipelines, reconstructing character states, initializing tracking systems, and generating the necessary outline and setting files required for the system to resume writing or provide analysis.

### Sources:
- [skills/story-import/SKILL.md:4-11]()
- [skills/story-import/SKILL.md:28-35]()

---

## 1. Import Workflow & Pipeline Routing

The import process begins with intent confirmation and environment detection. The system determines whether the user requires a "Writing Project" (for continuation) or just a "Deconstruction Library" (for analysis) [skills/story-import/SKILL.md:65-72]().

### Length Routing Logic
The system uses `length-routing.md` to dispatch the import to either the Long-Form (Phase 3-L) or Short-Form (Phase 3-S) pipeline based on three priority levels:
1.  **User Declaration**: Explicitly stated "long-form" or "short-form" [skills/story-import/references/length-routing.md:13-13]().
2.  **Structural Signals**: Detection of chapter separators (e.g., "Chapter X", "第N章") combined with a chapter count $\ge 5$ [skills/story-import/references/length-routing.md:14-14]().
3.  **Word Count Threshold**: A fallback threshold of 30,000 words [skills/story-import/references/length-routing.md:54-62]().

### Technical Data Flow (Natural Language to Code Entity)

The following diagram illustrates how natural language input is routed to specific code entities and directory structures.

**Diagram: Import Routing & Entity Mapping**
```mermaid
graph TD
    User["User Text/Path"] -- "/story-import" --> Router["SKILL.md (story-import)"]
    Router -- "Phase 1: Detection" --> RoutingRules["length-routing.md"]
    
    RoutingRules -- "Long-Form Signal" --> Phase3L["Phase 3-L (Long-Form)"]
    RoutingRules -- "Short-Form Signal" --> Phase3S["Phase 3-S (Short-Form)"]
    
    Phase3L -- "Call Agent" --> ChapterExtractor["chapter-extractor agent"]
    Phase3L -- "Output Structure" --> LongDir["Project/
    ├── 正文/ (Split Chapters)
    ├── 设定/ (Settings)
    ├── 大纲/ (Outline)
    └── 追踪/ (Tracking)"]
    
    Phase3S -- "Call Agent" --> ShortAnalyze["story-short-analyze pipeline"]
    Phase3S -- "Output Structure" --> ShortDir["Project/
    ├── 正文.md (Single File)
    └── 设定.md (Combined)"]
    
    subgraph "Code Entity Space"
        ChapterExtractor
        ShortAnalyze
        LongDir
        ShortDir
    end
```
### Sources:
- [skills/story-import/references/length-routing.md:7-16]()
- [skills/story-import/SKILL.md:125-135]()
- [skills/story-import/references/structure-mapping-long.md:11-35]()
- [skills/story-import/references/structure-mapping-short.md:11-20]()

---

## 2. Character State Reconstruction

A critical component of the import process is `character-state-reverse.md`, which reconstructs the dynamic state of characters at the exact point where the imported text ends.

### Reverse Engineering Logic
The system does not simply copy character descriptions. It identifies the "Current State" at Chapter $N$ (the last imported chapter) by aggregating data from:
*   **Static Settings**: `拆文库/{书名}/角色/{角色名}.md` [skills/story-import/references/character-state-reverse.md:11-11]().
*   **Last Known Location/Status**: Extracted from the final chapter summaries (`章节/第N章_摘要.md`) [skills/story-import/references/character-state-reverse.md:13-13]().
*   **Relationship Mapping**: Derived from `角色关系.md` [skills/story-import/references/character-state-reverse.md:12-12]().

### State Initialization
The reconstructed data is formatted into a `character_snapshots` object within an initialization transaction [skills/story-import/references/character-state-reverse.md:3-3](). This JSON object includes `identity`, `location`, `goal`, `state`, `abilities_resources`, `relationships`, `knowledge`, and `open_threads` [skills/story-import/references/character-state-reverse.md:23-34]().

### Sources:
- [skills/story-import/references/character-state-reverse.md:1-34]()
- [skills/story-import/references/structure-mapping-long.md:80-82]()

---

## 3. Tracking Initialization & Transaction Flow

For long-form projects, the import concludes by initializing the `追踪/` (Tracking) system. This ensures that the `story-long-write` skill can pick up immediately with full context.

### The `tracking_commit.py` Integration
1.  **State Reconstruction**: The system gathers uncollected foreshadowing, timeline events, and character snapshots [skills/story-import/SKILL.md:55-57]().
2.  **Init Transaction**: An initialization JSON is constructed with `last_chapter = N` [skills/story-import/SKILL.md:57-57]().
3.  **Execution**: The command `tracking_commit.py init` is executed, which:
    *   Generates `追踪/_tracking-state.json` (The Single Source of Truth).
    *   Creates `追踪/上下文.md` (The 7-column context card).
    *   Populates `追踪/角色状态/` and `追踪/伏笔.md` [skills/story-import/references/structure-mapping-long.md:27-35]().

**Diagram: Tracking System Initialization Flow**
```mermaid
sequenceDiagram
    participant SI as story-import (Phase 3-L)
    participant CSR as character-state-reverse.md
    participant TC as tracking_commit.py
    participant FS as File System (追踪/)

    SI->>CSR: Extract snapshots for Chapter N
    CSR-->>SI: Return character_snapshots JSON
    SI->>SI: Aggregate Foreshadowing & Timeline
    SI->>TC: Execute `init` with Transaction JSON
    TC->>FS: Write _tracking-state.json
    TC->>FS: Generate 上下文.md (Context Card)
    TC->>FS: Generate 角色状态/*.md (Derived Views)
    TC->>FS: Generate 伏笔.md & 时间线/
    Note over FS: Project is now "Continuable"
```

### Sources:
- [skills/story-import/SKILL.md:51-60]()
- [skills/story-import/references/structure-mapping-long.md:27-35]()
- [skills/story-long-write/references/workflow-daily.md:48-53]()

---

## 4. Mapping Rules: Deconstruction to Project

The transition from the `拆文库/` (Deconstruction Library) to the active project structure follows strict mapping rules.

### Long-Form Mapping (Phase 3-L)
| Source (Deconstruction) | Target (Project) | Logic |
| :--- | :--- | :--- |
| `原文/` | `正文/第XXX章_章名.md` | Standardized naming (e.g., 第001章) [skills/story-import/references/structure-mapping-long.md:15-15]() |
| `角色/{角色名}.md` | `设定/角色/{角色名}.md` | Template field expansion [skills/story-import/references/structure-mapping-long.md:17-17]() |
| `章节/第N章_摘要.md` | `大纲/细纲_第N章.md` | Reverse-engineered detailed outline [skills/story-import/references/structure-mapping-long.md:25-25]() |
| `剧情/故事线.md` | `大纲/大纲.md` | Volume-level structural inference [skills/story-import/references/structure-mapping-long.md:21-21]() |

### Short-Form Mapping (Phase 3-S)
Short-form projects bypass the complex `追踪/` directory and use a flattened structure:
*   **正文.md**: A single file containing the entire story, standardized with `###N.` section markers [skills/story-import/references/structure-mapping-short.md:132-145]().
*   **设定.md**: Combines the "Core Framework" (theme/twist) and "Writing Baseline" (style/pacing) [skills/story-import/references/structure-mapping-short.md:38-93]().
*   **小节大纲.md**: Maps functional segments (Opening, Development, Twist, Ending) to specific beats [skills/story-import/references/structure-mapping-short.md:97-128]().

### Sources:
- [skills/story-import/references/structure-mapping-long.md:11-35]()
- [skills/story-import/references/structure-mapping-short.md:11-33]()

---

## 5. Integration with Analysis Skills

`story-import` does not perform deconstruction itself; it orchestrates the `story-long-analyze` and `story-short-analyze` skills.

*   **Long-Form Analysis**: Driven in a "full-run" mode, bypassing the standard Stage 1 checkpoint to ensure Stages 2-6 (summaries, pacing, emotional modules, style profiles) are completed [skills/story-import/SKILL.md:137-147]().
*   **Agent Usage**: If available, the `chapter-extractor` agent is spawned for parallel processing of chapter summaries. If unavailable, the system falls back to serial processing [skills/story-import/SKILL.md:15-17]().
*   **Explorer Integration**: The `story-explorer` agent is utilized during import to verify existing settings and avoid duplication when migrating from old tracking structures [skills/story-setup/references/templates/agents/story-explorer.md:42-43]().

### Sources:
- [skills/story-import/SKILL.md:125-132]()
- [skills/story-import/SKILL.md:137-147]()
- [skills/story-setup/references/templates/agents/story-explorer.md:3-9]()

---

# Page: Quality Assurance & Review

# Quality Assurance & Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- scripts/check-story-setup-deployment.sh
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-review/SKILL.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-short-write/references/writing-workflow.md

</details>



The Quality Assurance (QA) and Review system in `oh-story-claudecode` provides a multi-layered validation framework designed to eliminate "AI-isms," ensure narrative consistency, and maintain high writing standards across long-form and short-form projects. It combines automated static analysis scripts, an adversarial multi-agent review process, and a persistent author memory system to ensure the output aligns with specific platform rubrics and the author's unique style.

## Adversarial Review System (`/story-review`)

The adversarial review system is the primary quality gate for prose and outlines. It operates by spawning specialized reviewer agents that critique the work from distinct perspectives (architectural, character, narrative, and consistency).

*   **Review Modes**: Supports `full` (4 agents), `lean` (2 agents), and `solo` (current session only) modes [skills/story-review/SKILL.md:23-28]().
*   **Platform Rubrics**: Includes specific criteria for platforms like **Qidian**, **Fanqie**, and **Zhihu** [skills/story-review/SKILL.md:129-133]().
*   **Severity Schema**: Findings are categorized from **S1 (Critical/Fatal)** to **S4 (Minor/Suggestion)** [skills/story-review/SKILL.md:51-53]().
*   **Continuity**: Maintains cross-batch state via `.story-review/state.md` to track recurring issues across chapters [skills/story-review/SKILL.md:140-142]().

For details, see [Adversarial Review (/story-review)](#5.1).

### Adversarial Review Agent Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: /story-review"]
        Report["Final Review Report (S1-S4)"]
    end

    subgraph "Code Entity Space"
        ReviewSkill["story-review skill"]
        Architect["story-architect.md"]
        Checker["consistency-checker.md"]
        Designer["character-designer.md"]
        Writer["narrative-writer.md"]
        StateFile[".story-review/state.md"]
    end

    User --> ReviewSkill
    ReviewSkill --> Architect
    ReviewSkill --> Checker
    ReviewSkill --> Designer
    ReviewSkill --> Writer
    
    Architect -- "Structural Critique" --> ReviewSkill
    Checker -- "Logic/Setting Check" --> ReviewSkill
    Designer -- "Character Consistency" --> ReviewSkill
    Writer -- "Prose/AI-ism Check" --> ReviewSkill
    
    ReviewSkill --> StateFile
    ReviewSkill --> Report
```
Sources: [skills/story-review/SKILL.md:23-48](), [skills/story-review/SKILL.md:140-142]()

## Quality Checklists & Validation Scripts

The system employs a five-dimensional quality checklist covering **Core Consistency**, **Surface Rewrite**, **Format**, **Readability**, and **Logical Coherence** [skills/story-long-write/references/quality-checklist.md:98-146](). These are enforced through a combination of agent instructions and automated scripts.

*   **Static Analysis**: Scripts like `check-ai-patterns.js` and `normalize-punctuation.js` automatically detect and fix common AI writing artifacts [skills/story-review/SKILL.md:93-94]().
*   **Golden Three Chapters**: Specialized checks for the opening 3 chapters to ensure high reader retention [skills/story-long-write/references/quality-checklist.md:73-82]().
*   **Filler Detection**: Automated detection of "watery" content (filler) such as repetitive emotions or circular dialogue [skills/story-long-write/references/quality-checklist.md:60-68]().

For details, see [Quality Checklists & Validation Scripts](#5.2).

## Author Memory System

The Author Memory System is a workspace-level persistence layer that tracks the author's stylistic preferences and creative choices across sessions. It prevents the AI from reverting to generic patterns by remembering specific "Author Habits."

*   **Persistence**: Stored in the `.story/作者记忆/` directory, separate from specific book projects [skills/story-review/SKILL.md:15-17]().
*   **Memory Commit**: Managed by `author_memory_commit.py`, which handles querying and recording preferences [skills/story-review/SKILL.md:96]().
*   **Application**: Before a review or writing task, the system queries the memory state to retrieve relevant style and design preferences [skills/story-review/SKILL.md:17-19]().

For details, see [Author Memory System](#5.3).

### Author Memory Integration Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pref["'I prefer short, punchy dialogue'"]
        Style["Author Prose Style"]
    end

    subgraph "Code Entity Space"
        AM_Script["author_memory_commit.py"]
        AM_Storage[".story/作者记忆/state.md"]
        ReviewSkill["story-review skill"]
        WriteSkill["story-long-write skill"]
    end

    Pref --> AM_Script
    AM_Script --> AM_Storage
    AM_Storage -- "Query Context" --> AM_Script
    AM_Script --> ReviewSkill
    AM_Script --> WriteSkill
    WriteSkill --> Style
```
Sources: [skills/story-review/SKILL.md:15-20](), [skills/story-review/SKILL.md:96]()

## Summary Table: QA Layers

| Layer | Component | Target | Enforcement |
| :--- | :--- | :--- | :--- |
| **Adversarial** | Multi-Agent Review | Logic, Plot, Characters | S1-S4 Severity Schema |
| **Automated** | `check-ai-patterns.js` | AI-isms, Banned Words | Blocking/Advisory Hooks |
| **Structural** | Quality Checklist | Narrative Pacing, Hooks | Manual/Agent Verification |
| **Persistent** | Author Memory | Writing Style, Preferences | `author_memory_commit.py` |

Sources: [skills/story-review/SKILL.md:7-13](), [skills/story-long-write/references/quality-checklist.md:2-8](), [scripts/check-story-setup-deployment.sh:142-155]()

---

# Page: Adversarial Review (/story-review)

# Adversarial Review (/story-review)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- scripts/check-story-setup-deployment.sh
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-review/SKILL.md
- skills/story-review/references/quality-checklist.md
- skills/story-review/references/quality-rubric.md
- skills/story-review/references/rubrics/fanqie.md
- skills/story-review/references/rubrics/qidian.md
- skills/story-review/references/rubrics/zhihu.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-short-write/references/writing-workflow.md

</details>



The Adversarial Review skill (`/story-review`) provides a multi-perspective critique of story drafts. It employs up to four specialized reviewer agents to identify structural, character, narrative, and consistency issues, delivering actionable feedback through a unified severity-based findings schema.

## Overview and Execution Modes

The review process operates in three primary modes depending on the environment's capabilities and user requirements. It is designed with an "adversarial" mindset—prioritizing the identification of flaws rather than validating correctness [skills/story-review/SKILL.md:13-13]().

### Review Modes
| Mode | Description | Agent Orchestration |
| :--- | :--- | :--- |
| `full` | Comprehensive review (Default) | Spawns all 4 agents: `story-architect`, `character-designer`, `narrative-writer`, `consistency-checker`. |
| `lean` | Structural focus | Spawns 2 agents: `story-architect` and `consistency-checker`. |
| `solo` | Lightweight fallback | No agents spawned; the main session performs a basic review using internal rubrics. |

**Sources:** [skills/story-review/SKILL.md:23-28]()

---

## System Architecture & Data Flow

The skill follows a strict pre-flight and orchestration logic. It detects the project environment (Claude Code, OpenCode, Codex, etc.) to determine if custom agents are available for spawning.

### Review Orchestration Flow
The following diagram illustrates the transition from the Natural Language command to the internal spawning of code entities.

**Reviewer Agent Spawning Logic**
```mermaid
graph TD
    User["User Input: /story-review full"] --> Router["SKILL.md (story-review)"]
    Router --> Preflight["Phase 0: Pre-flight Check"]
    
    subgraph "Environment Validation"
        Preflight --> AgentCheck["Check .claude/agents/ or .opencode/agents/"]
        Preflight --> SpawnTool["Check Agent/Task Tool Availability"]
    end
    
    AgentCheck -- "Success" --> Orchestrator["Agent Orchestrator"]
    AgentCheck -- "Fail / ZCode" --> Solo["Solo Mode (Internal Rubric)"]
    
    subgraph "Agent Space (Sub-processes)"
        Orchestrator --> SA["story-architect.md"]
        Orchestrator --> CD["character-designer.md"]
        Orchestrator --> NW["narrative-writer.md"]
        Orchestrator --> CC["consistency-checker.md"]
    end
    
    SA & CD & NW & CC --> Aggregator["Findings Aggregator"]
    Aggregator --> Output["Unified Review Report"]
```
**Sources:** [skills/story-review/SKILL.md:32-48](), [skills/story-review/SKILL.md:134-137]()

---

## Review Rubrics & Findings Schema

Reviews are governed by specific rubrics. If external reference files are missing, the system falls back to an **Embedded Rubric Bundle** to ensure quality standards are maintained regardless of deployment state [skills/story-review/SKILL.md:98-100]().

### Unified Findings Schema
All issues found by agents must be categorized using the following severity levels:

*   **S1 (Critical):** Affects main plot, character motivation, world rules, or reader trust.
*   **S2 (High):** Significantly impacts retention, pacing, chapter effectiveness, or character believability.
*   **S3 (Medium):** Local quality issues, formatting, phrasing, or minor pacing hiccups.
*   **S4 (Low):** Style suggestions or optional enhancements.

**Sources:** [skills/story-review/references/quality-rubric.md:7-12]()

### Platform-Specific Rubrics
The system adapts its critique based on the target platform defined in `设定/题材定位.md` [skills/story-long-write/references/artifact-protocols.md:116-116]():

| Platform | Core Focus |
| :--- | :--- |
| **Qidian (起点)** | Logic consistency, upgrade paths, world-building depth. |
| **Fanqie (番茄)** | Strong openings, high-frequency hooks, low barrier to entry. |
| **Zhihu (知乎)** | Reversal density, emotional payoffs, information gaps. |

**Sources:** [skills/story-review/SKILL.md:129-133](), [skills/story-review/references/quality-rubric.md:22-22]()

---

## State Management & Continuity

To handle large-scale reviews (multiple chapters or full volumes), the skill maintains cross-batch continuity using a local state file.

### .story-review/state.md
This file acts as the memory for the review process, ensuring that agents don't repeat findings or miss context between batches. It tracks:
1.  **Global Issues:** Persistent problems across the entire work.
2.  **Unresolved Findings:** S1/S2 issues from previous batches that haven't been fixed.
3.  **Contextual Reminders:** Specific character or setting notes that agents need to remember for the next set of chapters.

**Sources:** [skills/story-review/SKILL.md:138-140]()

### Author Memory Integration
The review process queries the Author Memory system via `scripts/author_memory_commit.py query` to retrieve active author preferences [skills/story-review/SKILL.md:17-17](). These preferences help agents understand the author's intent but cannot be used to bypass platform rubrics or ignore factual conflicts [skills/story-review/SKILL.md:17-17]().

---

## Quality Checklist (The "Five Dimensions")

The review process evaluates text across five primary dimensions, as defined in the `quality-checklist.md`.

| Dimension | Description | Key Code Reference |
| :--- | :--- | :--- |
| **Core Consistency** | Conflict, action, and motivation alignment. | [skills/story-long-write/references/quality-checklist.md:98-99]() |
| **Surface Rewrite** | Originality of phrasing; anti-AI patterns. | [skills/story-long-write/references/quality-checklist.md:108-109]() |
| **Format Consistency** | Scene-based paragraphing and dialogue styles. | [skills/story-long-write/references/quality-checklist.md:118-119]() |
| **Readability** | Removal of "filler" (water) and AI tropes. | [skills/story-long-write/references/quality-checklist.md:127-128]() |
| **Logical Coherence** | Timeline and setting verification. | [skills/story-long-write/references/quality-checklist.md:138-139]() |

**Sources:** [skills/story-long-write/references/quality-checklist.md:95-147]()

### Implementation Detail: Anti-AI Guards
The review skill utilizes external scripts to perform deterministic checks:
*   `scripts/check-ai-patterns.js`: Scans for high-frequency AI套话 (formulaic phrases) like "命运的齿轮" [skills/story-review/SKILL.md:94-94]().
*   `scripts/normalize-punctuation.js`: Ensures punctuation serves narrative rhythm rather than AI-style mechanical pauses [skills/story-review/SKILL.md:93-93]().

---

## Data Flow: From Text to Finding

This diagram maps how raw text is processed through the reference standards to produce a structured finding.

**Data Transformation Diagram**
```mermaid
graph LR
    Prose["正文.md"] --> PuncScript["normalize-punctuation.js"]
    Prose --> AIScript["check-ai-patterns.js"]
    
    subgraph "Reference Standards"
        Checklist["quality-checklist.md"]
        Rubric["quality-rubric.md"]
        Platform["rubrics/fanqie.md"]
    end
    
    PuncScript & AIScript & Checklist & Rubric & Platform --> Reviewer["Reviewer Agent (e.g., narrative-writer)"]
    
    Reviewer --> Finding["Finding Object"]
    
    subgraph "Finding Schema"
        Finding --> Sev["Severity (S1-S4)"]
        Finding --> Loc["Location (Line/Context)"]
        Finding --> Ev["Evidence (Original Quote)"]
        Finding --> Fix["Actionable Suggestion"]
    end
```
**Sources:** [skills/story-review/SKILL.md:81-96](), [skills/story-review/references/quality-rubric.md:50-55]()

---

# Page: Quality Checklists & Validation Scripts

# Quality Checklists & Validation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-doc-budget.sh
- scripts/check-shared-files.sh
- scripts/shared-assets.json
- scripts/test-degeneration.sh
- scripts/test-outline-copy.sh
- skills/story-deslop/scripts/check-degeneration.js
- skills/story-deslop/scripts/check-outline-copy.js
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-long-write/scripts/check-degeneration.js
- skills/story-long-write/scripts/check-outline-copy.js
- skills/story-review/references/quality-checklist.md
- skills/story-review/scripts/check-degeneration.js
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-analyze/references/material-decomposition.md
- skills/story-short-analyze/references/output-templates.md
- skills/story-short-analyze/references/quality-checklist.md
- skills/story-short-write/references/quality-checklist.md
- skills/story-short-write/references/writing-workflow.md
- skills/story-short-write/scripts/check-degeneration.js

</details>



This page documents the multi-dimensional quality assurance framework used across the `oh-story-claudecode` system. It covers the standardized quality checklists, the automated validation scripts for detecting AI patterns and narrative degeneration, and the document budget enforcement system.

## 1. Five-Dimensional Quality Checklist

The system employs a standardized five-dimensional rubric to evaluate prose quality. This rubric is used by the `consistency-checker` agent and during adversarial reviews to ensure narrative integrity.

| Dimension | Scope | Key Checks |
| :--- | :--- | :--- |
| **Core Consistency** | Logical Integrity | Motivation alignment, conflict consistency, and character behavior [skills/story-long-write/references/quality-checklist.md:98-107](). |
| **Surface Rewrite** | Stylistic Originality | Avoidance of AI-isms, sentence variety, and removal of literary "purple prose" [skills/story-long-write/references/quality-checklist.md:108-117](). |
| **Format Consistency** | Structural Layout | Paragraph breaks at dramatic beats, target word count adherence, and uniform dialogue markers [skills/story-long-write/references/quality-checklist.md:118-126](). |
| **Readability** | Prose Flow | Elimination of empty emotional tags, excessive metaphors, and repetitive internal monologues [skills/story-long-write/references/quality-checklist.md:127-137](). |
| **Logical Coherence** | Narrative Logic | Timeline accuracy, setting consistency, and causal chain integrity [skills/story-long-write/references/quality-checklist.md:138-147](). |

### Special Validation: Reader Contract & Ending Reserves
For long-form writing, the checklist includes a "Dual-Review" of the **Reader Contract** (is the core selling point delivered?) and **Ending Reserves** (did we prematurely use a late-stage trump card?) [skills/story-long-write/references/quality-checklist.md:160-173]().

**Sources:** [skills/story-long-write/references/quality-checklist.md:94-173](), [skills/story-setup/references/agent-references/quality-checklist.md:95-173]()

---

## 2. Automated Validation Scripts

The system uses a suite of Node.js scripts to enforce quality standards. These scripts are shared across multiple skills (long-write, short-write, deslop, review) via a centralized asset manifest [scripts/shared-assets.json:1-91]().

### 2.1. AI Pattern & Degeneration Detection
`check-degeneration.js` is the primary guard against model collapse. It identifies several failure modes common in LLM-generated prose.

#### Narrative Degeneration Detection Flow
The following diagram illustrates how `check-degeneration.js` processes text to identify "Model Degeneration."

**Diagram: Prose Degeneration Validation Logic**
```mermaid
graph TD
    INPUT["Prose File (.md)"] --> LOAD["check-degeneration.js"]
    LOAD --> V_REP["Verbatim Repeat Check"]
    LOAD --> AI_REF["AI Self-Reference Check"]
    LOAD --> META_LK["Meta-Data Leak Check"]
    LOAD --> TRUNC["Truncation Check"]

    V_REP -- "Exact line repetition" --> B1["Severity: BLOCKING"]
    AI_REF -- "As an AI language model..." --> B2["Severity: BLOCKING"]
    META_LK -- "Chapter/Outline keywords in prose" --> A1["Severity: ADVISORY"]
    TRUNC -- "Sentence ends abruptly" --> B3["Severity: BLOCKING"]

    B1 & B2 & B3 & A1 --> REPORT["JSON Quality Report"]
```
**Sources:** [skills/story-deslop/scripts/check-degeneration.js](), [scripts/test-degeneration.sh:20-32](), [scripts/test-degeneration.sh:117-126]()

*   **Verbatim Repetition:** Detects exact line repeats, excluding intentional dialogue repetition or "bullet screen" effects in specific genres [scripts/test-degeneration.sh:34-45]().
*   **AI Self-Reference:** Flags phrases like "As an AI language model" or "As an AI assistant" [scripts/test-degeneration.sh:81-91]().
*   **Meta-Leaks:** Detects internal project terminology (e.g., "Fine Outline", "Story Unit", "Task Description") leaking into the story text [scripts/test-degeneration.sh:117-126]().

### 2.2. Outline-to-Prose Copy Guard
`check-outline-copy.js` prevents the model from simply copy-pasting descriptions from the `细纲` (Fine Outline) into the `正文` (Prose). It ensures that the writer agent actually expands the outline into narrative prose rather than just mirroring the plan [scripts/shared-assets.json:14-20]().

### 2.3. Punctuation Normalization
`normalize-punctuation.js` cleans up non-functional ellipses, dashes, and double-hyphens that often appear in raw LLM outputs. It enforces project-specific quote styles (e.g., standard quotes vs. Yanxuan `「」` style) [skills/story-short-write/references/writing-workflow.md:132](), [scripts/shared-assets.json:31-38]().

---

## 3. Document Budget Enforcement

To maintain performance and context window efficiency, the system enforces a strict "Document Budget" via `check-doc-budget.sh`.

### Budget Constraints
The system tracks the size of key state files to prevent context bloat:
*   **Context Card (`上下文.md`):** Fixed 7-column layout for continuity [skills/story-long-write/references/artifact-protocols.md:15]().
*   **Fine Outline (`细纲.md`):** Limited to specific chapter batches (usually 5-15 chapters) to keep the narrative focus tight [skills/story-long-write/references/outline-structure-theory.md:276-278]().
*   **Tracking State (`_tracking-state.json`):** Must remain the "Single Source of Truth" without redundant historical bloat [skills/story-long-write/references/artifact-protocols.md:10]().

**Sources:** [scripts/check-doc-budget.sh](), [skills/story-long-write/references/outline-structure-theory.md:276-280]()

---

## 4. Asset Consistency & Synchronization

Because these scripts and checklists are used across different specialized skills, the system employs a synchronization mechanism to prevent logic drift.

### Shared Asset Management
The `scripts/sync-shared-assets.py` script uses `scripts/shared-assets.json` to ensure that a change to a core script (like `check-ai-patterns.js` in `story-deslop`) is propagated to all other skills using it [scripts/shared-assets.json:1-11]().

**Diagram: Shared Asset Synchronization**
```mermaid
graph LR
    subgraph "Source Skill: story-deslop"
        S1["scripts/check-ai-patterns.js"]
        S2["scripts/normalize-punctuation.js"]
    end

    subgraph "Target Skill: story-long-write"
        T1["scripts/check-ai-patterns.js"]
        T2["scripts/normalize-punctuation.js"]
    end

    subgraph "Target Skill: story-short-write"
        T3["scripts/check-ai-patterns.js"]
        T4["scripts/normalize-punctuation.js"]
    end

    SYNC["sync-shared-assets.py"]
    MANIFEST["shared-assets.json"]

    MANIFEST -.-> SYNC
    S1 -- "Propagates to" --> SYNC
    SYNC -- "Updates" --> T1
    SYNC -- "Updates" --> T3
```

### Divergence Exceptions
Certain files are allowed to diverge based on skill-specific needs. For example, `quality-checklist.md` in `story-short-analyze` carries an `analyst-lens` header not present in writer skills [scripts/check-shared-files.sh:22-27]().

**Sources:** [scripts/shared-assets.json:1-91](), [scripts/check-shared-files.sh:1-58](), [scripts/sync-shared-assets.py]()

---

# Page: Author Memory System

# Author Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-author-memory-commit.py
- skills/story-deslop/references/author-memory.md
- skills/story-deslop/scripts/author_memory_commit.py
- skills/story-long-write/references/author-memory.md
- skills/story-long-write/scripts/author_memory_commit.py
- skills/story/references/author-memory.md

</details>



The Author Memory System is a cross-session persistence layer designed to store creative writing preferences rather than story-world facts [skills/story/references/author-memory.md:1-3](). It implements a structured pipeline ("Evidence → Candidate → Confirmed Profile → Change Log") that allows agents to adapt to an author's unique style, workflow, and design habits over time while keeping the final decision-making power with the human author [skills/story/references/author-memory.md:3-3]().

## 1. Architectural Overview

The system operates at the workspace level, separate from individual book directories. This allows preferences to persist even when switching between different novels [skills/story/scripts/author_memory_commit.py:6-7]().

### Data Persistence Layer
Memory is stored in a hidden `.story/作者记忆/` directory at the root of the creative workspace [skills/story/references/author-memory.md:20-23]().

| File | Role | Access Level |
| :--- | :--- | :--- |
| `_author-memory-state.json` | The single source of truth; structured JSON containing full history [skills/story/references/author-memory.md:24-24](). | System Only |
| `作者画像.md` | Human-readable view of all `active` preferences [skills/story/references/author-memory.md:25-25](). | Author Review |
| `待确认.md` | Contains `pending` or `conflict` items not yet applied to prompts [skills/story/references/author-memory.md:26-26](). | Author Review |
| `变更记录.md` | Transaction log showing the last 100 changes [skills/story/references/author-memory.md:27-27](). | Audit |

**Sources:** [skills/story/references/author-memory.md:20-30](), [skills/story/scripts/author_memory_commit.py:2-8]()

## 2. Preference Classification & Lifecycle

Preferences are categorized by "Kind" and "Scope" to ensure relevant context is injected without exceeding token limits.

### Preference Kinds
The system supports five specific types of memory:
*   `prose_style`: Linguistic habits, dialogue length, and descriptive patterns [skills/story/scripts/author_memory_commit.py:33-35]().
*   `story_design`: Structural preferences like reversal frequency or character tropes [skills/story/scripts/author_memory_commit.py:33-36]().
*   `workflow`: Habitual steps in the writing process [skills/story/scripts/author_memory_commit.py:33-37]().
*   `delivery`: Formatting and output requirements [skills/story/scripts/author_memory_commit.py:33-38]().
*   `interaction`: Preferred collaboration style between the author and AI [skills/story/scripts/author_memory_commit.py:33-39]().

### Item Status Lifecycle
Preferences transition through states based on user feedback and agent inference:
1.  **Pending**: Inferred patterns or repeated corrections that require confirmation [skills/story/references/author-memory.md:62-63]().
2.  **Conflict**: New preferences that contradict existing `active` items [skills/story/references/author-memory.md:81-81]().
3.  **Active**: Confirmed preferences used to constrain agent prompts [skills/story/references/author-memory.md:60-61]().
4.  **Superseded/Rejected/Forgotten**: Archived items retained for history but ignored during generation [skills/story/references/author-memory.md:82-84]().

**Sources:** [skills/story/scripts/author_memory_commit.py:33-42](), [skills/story/references/author-memory.md:56-78]()

## 3. The Memory Pipeline (Code Entity Space)

The system relies on `author_memory_commit.py` to handle all state transitions via atomic transactions.

### Data Flow: Capture to Application
This diagram shows how natural language instructions from the user are transformed into code-managed state and then applied back to writing tasks.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    User["Author Instruction: 'Make dialogues shorter'"] -- "Explicit Input" --> Agent["Writing Agent (Claude Code/OpenCode)"]
    Agent -- "Generates Transaction JSON" --> CommitTool["author_memory_commit.py record"]
    
    subgraph "Code Entity Space: author_memory_commit.py"
        CommitTool -- "validate_item()" --> Validator["Schema Validator"]
        Validator -- "apply_operation()" --> StateManager["_author-memory-state.json"]
        StateManager -- "render_views()" --> MDGen["Markdown View Generator"]
    end
    
    MDGen --> ProfileMD["作者画像.md"]
    MDGen --> PendingMD["待确认.md"]
    
    subgraph "Application during Writing"
        QueryTool["author_memory_commit.py query"] -- "Filters by Kind/Book" --> Context["Prompt Context (max 2048 bytes)"]
        StateManager --> QueryTool
    end
    
    Context -- "Constraints" --> NarrativeWriter["narrative-writer agent"]
```
**Sources:** [skills/story/scripts/author_memory_commit.py:104-202](), [skills/story/references/author-memory.md:87-103]()

### Transaction Execution Logic
The `commit` and `record` functions in `author_memory_commit.py` ensure that memory updates are atomic and idempotent.

```mermaid
sequenceDiagram
    participant A as Agent / User
    participant T as author_memory_commit.py
    participant S as _author-memory-state.json
    participant V as Markdown Views

    A->>T: record (transaction.json)
    T->>S: Read current state_revision
    T->>T: check_transaction_id (idempotency check)
    alt Transaction Exists
        T->>A: Return existing Receipt
    else New Transaction
        T->>T: validate_item (schema & constraints)
        T->>T: handle_conflicts (check active items)
        T->>S: Atomic write (increment revision)
        T->>V: Regenerate 作者画像.md & 变更记录.md
        T->>A: Return 'Author Memory Receipt: rN · APxxx'
    end
```
**Sources:** [skills/story/scripts/author_memory_commit.py:440-520](), [skills/story/references/author-memory.md:51-51](), [scripts/test-author-memory-commit.py:138-140]()

## 4. Conflict Resolution & Priority

When generating content, the system follows a strict hierarchy to resolve contradictions between memory and current project state.

### Loading Priority (Highest to Lowest)
1.  **Hard Constraints**: Safety, platform limits, word counts [skills/story/references/author-memory.md:9-9]().
2.  **Explicit Request**: Direct instructions in the current session prompt [skills/story/references/author-memory.md:10-10]().
3.  **Project Settings**: `设定/文风.md` and specific book outlines [skills/story/references/author-memory.md:11-11]().
4.  **Book-Level Memory**: Preferences scoped to the current book in Author Memory [skills/story/references/author-memory.md:12-12]().
5.  **Global Memory**: Genre-wide or global preferences in Author Memory [skills/story/references/author-memory.md:13-13]().
6.  **Defaults**: Benchmark materials and general writing rules [skills/story/references/author-memory.md:14-14]().

### Conflict Handling Rules
*   **Contradiction**: If a new preference contradicts an `active` item, the new item is tagged as `status: conflict` and the `conflicts_with` field is populated with the ID of the existing item [skills/story/references/author-memory.md:81-81]().
*   **Replacement**: The `replace` action allows the author to explicitly supersede old rules with new ones, moving the old item to `superseded` status [skills/story/references/author-memory.md:82-82]().
*   **Immutability**: Active items cannot be edited in place; any change in semantics requires a new transaction and a `replace` operation to maintain an audit trail [skills/story/references/author-memory.md:85-85]().

**Sources:** [skills/story/references/author-memory.md:5-16](), [skills/story/scripts/author_memory_commit.py:408-438]()

## 5. Technical Constraints

To ensure performance and reliability, the system enforces several hard limits:

*   **Query Budget**: The `query` command, used during agent initialization, returns a maximum of 2048 bytes of text to avoid bloating the prompt [skills/story/scripts/author_memory_commit.py:31-31]().
*   **State Size**: The structured `_author-memory-state.json` is capped at 2MB [skills/story/scripts/author_memory_commit.py:27-27]().
*   **View Limits**: Human-readable Markdown views (like `作者画像.md`) are capped at 12KB to ensure they remain manageable for authors [skills/story/scripts/author_memory_commit.py:28-28]().
*   **Atomic Operations**: The `commit` command supports up to 32 operations in a single transaction [skills/story/references/author-memory.md:163-163]().

**Sources:** [skills/story/scripts/author_memory_commit.py:25-53](), [skills/story/references/author-memory.md:99-103]()

---

# Page: Auxiliary Skills

# Auxiliary Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/browser-cdp/SKILL.md
- skills/story-cover/SKILL.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md

</details>



Auxiliary Skills provide the supporting infrastructure for the `oh-story-claudecode` ecosystem. While the core writing and analysis skills handle narrative logic, these utility skills manage external interactions: generating visual assets (book covers) and automating browser-based data collection via the Chrome DevTools Protocol (CDP).

## 1. Book Cover Generation (`/story-cover`)

The `story-cover` skill automates the creation of professional-grade web novel covers. It uses a multi-layered prompt engineering approach to ensure that generated images include correctly rendered Chinese titles and author names, adhering to platform-specific constraints like the "safe area" to prevent text clipping.

### Core Capabilities
*   **Genre Inference**: Automatically detects the story genre from the title or summary to select appropriate visual styles and typography [skills/story-cover/SKILL.md:52-59]().
*   **Multi-Layer Prompting**: Constructs complex prompts consisting of a **Text Layer** (font design), **Style Layer** (platform aesthetics), and **Content Layer** (character and background descriptions) [skills/story-cover/SKILL.md:60-118]().
*   **Platform Adaptation**: Specifically handles requirements for platforms like Fanqie (3:4 ratio) versus standard 2:3 ratios, using post-processing to ensure exact pixel dimensions (e.g., 600x800) [skills/story-cover/SKILL.md:43-50]().
*   **Dual Generation Path**: Prioritizes Codex built-in `image_gen` tools but provides a `curl`-based fallback to OpenAI-compatible APIs using `GPT_IMAGE_API_KEY` [skills/story-cover/SKILL.md:15-31]().

### Visual Design to Code Mapping
The following diagram illustrates how natural language genre definitions are translated into specific prompt instructions and file outputs.

**Cover Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["/story-cover 'My Immortal Cultivation'"]
        Genre["Genre: Xianxia/玄幻"]
    end

    subgraph "Code Entity Space"
        Scraper["Genre Inference Rules [SKILL.md:52]"]
        PromptBuilder["Prompt Construction [SKILL.md:127-136]"]
        TextLayer["Text Layer: 'bold golden brush calligraphy'"]
        ImageGen["Codex image_gen / scripts/story-cover.sh"]
        PostProc["magick/sips Center-Crop"]
    end

    UserIntent --> Scraper
    Scraper --> Genre
    Genre --> PromptBuilder
    PromptBuilder --> TextLayer
    TextLayer --> ImageGen
    ImageGen --> PostProc
    PostProc --> Output["covers/BOOK_NAME/封面_v1.png"]
```
**Sources:** [skills/story-cover/SKILL.md:43-152]()

For deep technical details on safe area constraints and text layer design, see **[Book Cover Generation (/story-cover)](#6.1)**.

---

## 2. Browser CDP Control (`/browser-cdp`)

The `browser-cdp` skill provides a standardized way for other skills (primarily market scanners) to interact with authenticated web sessions. It allows the system to bypass simple bot detection and reuse existing login states by controlling a debug instance of Google Chrome.

### Key Components
*   **`setup-cdp-chrome.js`**: A specialized utility to launch Chrome in debug mode. It includes a safety mechanism that detects running Chrome instances and requires explicit user consent before terminating them to avoid data loss [skills/browser-cdp/SKILL.md:20-55]().
*   **`cdp-utils.js`**: A shared library providing high-level abstractions for common tasks like `evalJSON` (executing JS and returning objects), `scrollLoad` (handling infinite scroll), and `safeStr` (cleaning extracted text) [skills/story-long-scan/SKILL.md:203]().
*   **`agent-browser` Integration**: Utilizes the `agent-browser` CLI to execute commands against the remote debugging port (default 9222) [skills/browser-cdp/SKILL.md:71-113]().

### Scraping Workflow
The browser control system acts as the "hands" for market analysis tools, navigating complex SPAs (Single Page Applications) to extract ranking data.

**CDP Integration Flow**
```mermaid
graph LR
    subgraph "Scanner Logic"
        ScanSkill["story-long-scan / story-short-scan"]
        ScraperScript["qidian-rank-scraper.js / fanqie-rank-scraper.js"]
    end

    subgraph "CDP Infrastructure"
        SetupJS["setup-cdp-chrome.js"]
        AgentBrowser["agent-browser --cdp 9222"]
        Chrome["Chrome (Debug Mode)"]
    end

    ScanSkill --> ScraperScript
    ScraperScript --> SetupJS
    SetupJS --> Chrome
    ScraperScript --> AgentBrowser
    AgentBrowser -- "eval / snapshot" --> Chrome
    Chrome -- "HTML/JSON Data" --> ScraperScript
```
**Sources:** [skills/browser-cdp/SKILL.md:20-55](), [skills/story-long-scan/SKILL.md:56-64]()

### Data Collection Targets
| Platform | Scraper Script | Strategy |
| :--- | :--- | :--- |
| **Qidian** | `qidian-rank-scraper.js` | Mobile SSR (Primary), CDP (Fallback) [skills/story-long-scan/SKILL.md:67]() |
| **Fanqie** | `fanqie-rank-scraper.js` | CDP-based Detail Page Decoding (Anti-font-obfuscation) [skills/story-long-scan/SKILL.md:91]() |
| **Jjwxc** | `jjwxc-rank-scraper.js` | Multi-step fetch with GB18030 decoding [skills/story-long-scan/SKILL.md:110]() |
| **Heiyan** | `heiyan-booklist-scraper.js` | Bearer Token extraction via CDP [skills/story-short-scan/SKILL.md:205]() |

For details on anti-bot-detection and authenticated session reuse, see **[Browser CDP Control (/browser-cdp)](#6.2)**.

---
**Sources:**
* [skills/story-cover/SKILL.md:1-160]()
* [skills/browser-cdp/SKILL.md:1-175]()
* [skills/story-long-scan/SKILL.md:54-126]()
* [skills/story-short-scan/SKILL.md:44-86]()
* [skills/story-long-scan/references/scan-output-format.md:1-207]()

---

# Page: Book Cover Generation (/story-cover)

# Book Cover Generation (/story-cover)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-cover/SKILL.md
- skills/story-cover/references/cover-styles.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md

</details>



The `story-cover` skill provides an automated pipeline for generating professional-grade web novel covers. It integrates genre inference, platform-specific visual styling, and multi-layered image generation (combining background, character, and typography) into a single workflow. The system prioritizes built-in image generation tools in supported environments while providing a robust API fallback for others.

### Sources:
- [skills/story-cover/SKILL.md:1-13]()

## 1. Core Logic & Data Flow

The cover generation process follows a linear pipeline that transforms basic story metadata into a finalized image asset. The system is designed to be "hands-off," requiring only a book title and author name to produce a viable cover.

### Logic Flow Diagram
"Book Cover Generation Pipeline"
```mermaid
graph TD
    subgraph "Input Space"
        A["User Input (Title, Author, Platform)"] --> B["/story-cover Skill"]
    end

    subgraph "Natural Language Space"
        B --> C["Genre Inference Engine"]
        C --> D["Prompt Constructor"]
        D --> E["Typography Designer"]
        D --> F["Visual Layer Designer"]
    end

    subgraph "Code Entity Space"
        E & F --> G["image_gen (Codex/ZCode)"]
        E & F --> H["GPT-Image-2 API (Fallback)"]
        G & H --> I["Raw Image Asset"]
        I --> J["magick / sips Post-Processor"]
        J --> K["Final Cover (./covers/{Title}/)"]
    end

    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```

### Sources:
- [skills/story-cover/SKILL.md:34-50]()
- [skills/story-cover/SKILL.md:147-151]()
- [skills/story-cover/SKILL.md:161-187]()

---

## 2. Genre Inference & Style Mapping

The system uses a rule-based engine to map story titles and descriptions to specific visual styles. This ensures that a "Xianxia" novel receives a brush-calligraphy title and ethereal background, while a "Suspense" novel receives high-contrast, moody visuals.

### Inference Rules
The system scans for keywords to determine the primary genre. If multiple genres match, it follows a strict priority hierarchy: **Xianxia > Western Fantasy > Ancient Romance > Modern Romance > Urban > Suspense > Sci-Fi > History > Supernatural > Light Novel** [skills/story-cover/SKILL.md:52-59]().

| Genre | Key Indicators | Typography Style |
| :--- | :--- | :--- |
| **Xianxia** | 仙, 剑, 灵, 宗 | Bold golden brush calligraphy, metallic glow [skills/story-cover/SKILL.md:77]() |
| **Urban** | 都市, 总裁, 系统 | Modern bold sans-serif, silver finish [skills/story-cover/SKILL.md:78]() |
| **Suspense** | 诡, 案, 悬疑 | Distorted bold cracked letters, blood red [skills/story-cover/SKILL.md:81]() |
| **Sci-Fi** | 星际, 末世, 机甲 | Neon glowing futuristic font, electric blue [skills/story-cover/SKILL.md:82]() |

### Sources:
- [skills/story-cover/SKILL.md:52-59]()
- [skills/story-cover/SKILL.md:73-86]()
- [skills/story-cover/references/cover-styles.md:40-54]()

---

## 3. Image Generation Engines

The skill supports two primary execution paths depending on the host environment's capabilities.

### 3.1 Codex/ZCode Built-in Tooling
When running in environments like Codex CLI, the skill invokes the internal `image_gen` tool. This method is preferred as it utilizes the platform's native credits and does not require external API keys [skills/story-cover/SKILL.md:17-18]().

### 3.2 GPT-Image-2 API Integration
For environments without native tools, the skill falls back to a `curl`-based implementation targeting the GPT-Image-2 API.
- **Authentication**: Requires `GPT_IMAGE_API_KEY` [skills/story-cover/SKILL.md:24]().
- **Endpoints**: Supports both `/v1/images/generations` (text-to-image) and `/v1/images/edits` (image-to-image if a `REF_IMAGE` is provided) [skills/story-cover/SKILL.md:159-160]().
- **Safe Area Enforcement**: Prompts include instructions to keep text within the central 85% area to avoid cropping by platform UIs [skills/story-cover/SKILL.md:135-136]().

### Sources:
- [skills/story-cover/SKILL.md:17-30]()
- [skills/story-cover/SKILL.md:147-187]()

---

## 4. Typography & Layout Design

Unlike standard image generators, `story-cover` explicitly designs the text layer within the prompt to ensure the AI renders legible Chinese characters for the title and author.

### Text Layer Construction
"Typography Mapping Logic"
```mermaid
classDiagram
    class PromptBuilder {
        +String title
        +String author
        +buildTextLayer()
        +buildVisualLayer()
    }
    class TitleDesign {
        +Position: top center
        +Style: brush/sans-serif/kai
        +Decoration: metallic/glow/neon
    }
    class AuthorDesign {
        +Position: bottom center
        +Style: small serif/sans
        +Decoration: cloud-scroll/divider/border
    }
    PromptBuilder --> TitleDesign : defines
    PromptBuilder --> AuthorDesign : defines
```

### Sources:
- [skills/story-cover/SKILL.md:64-110]()
- [skills/story-cover/references/cover-styles.md:57-68]()

---

## 5. Post-Processing & Platform Constraints

Different platforms (e.g., Fanqie, Qidian) have varying aspect ratio requirements. The system handles this through a combination of prompt-level aspect ratios and post-generation cropping.

### Platform Size Specifications
| Platform | Upload Size | Aspect Ratio | Target `GPT_IMAGE_SIZE` |
| :--- | :--- | :--- | :--- |
| **Fanqie (番茄)** | 600x800 | 3:4 | `768x1024` |
| **Default** | Variable | 2:3 | `1024x1536` |

### Center-Crop Post-Processing
If `UPLOAD_SIZE` is specified (e.g., `600x800`), the skill attempts to use local binaries (`magick` or `sips`) to perform a non-distorting center-crop and resize. This ensures the final output matches platform requirements exactly, regardless of the AI's output dimensions [skills/story-cover/SKILL.md:204-222]().

### Sources:
- [skills/story-cover/SKILL.md:43-50]()
- [skills/story-cover/SKILL.md:204-222]()

---

# Page: Browser CDP Control (/browser-cdp)

# Browser CDP Control (/browser-cdp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/browser-cdp/SKILL.md
- skills/browser-cdp/scripts/setup-cdp-chrome.js
- skills/story-long-scan/scripts/cdp-utils.js
- skills/story-short-scan/scripts/cdp-utils.js

</details>



The `browser-cdp` skill provides a standardized interface for controlling Google Chrome via the **Chrome DevTools Protocol (CDP)**. Its primary purpose is to enable automated platform scraping and data extraction while reusing existing authenticated user sessions, thereby bypassing complex login flows and basic anti-bot detection [skills/browser-cdp/SKILL.md:3-8]().

## Architecture & Integration

The system relies on the `agent-browser` CLI tool to communicate with a Chrome instance launched in debug mode. It provides a robust setup script to manage the browser lifecycle across different operating systems (macOS, Linux, Windows) [skills/browser-cdp/SKILL.md:12-14]().

### Component Interaction Diagram
This diagram bridges the natural language intent of "opening a browser" to the specific code entities that execute the task.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["'Extract token from browser'"]
    end

    subgraph "Code Entity Space"
        SKILL["SKILL.md (browser-cdp)"]
        SetupScript["setup-cdp-chrome.js"]
        CDPUtils["cdp-utils.js"]
        AgentBrowser["agent-browser CLI"]
        Chrome["Chrome Debug Instance"]
    end

    Intent -->|Triggers| SKILL
    SKILL -->|Calls| SetupScript
    SetupScript -->|Spawns| Chrome
    SKILL -->|Uses| CDPUtils
    CDPUtils -->|Executes| AgentBrowser
    AgentBrowser -->|CDP Commands| Chrome
```
**Sources:** [skills/browser-cdp/SKILL.md:3-20](), [skills/story-long-scan/scripts/cdp-utils.js:1-9]()

## Browser Setup & Lifecycle

The `setup-cdp-chrome.js` script is the core controller for the browser environment. It manages process detection, port allocation, and profile isolation.

### The Startup Workflow
To prevent accidental data loss, the skill follows a strict multi-step detection and consent flow [skills/browser-cdp/SKILL.md:20-53]().

1.  **Detection**: Runs `setup-cdp-chrome.js` with `--detect-only` to check if a CDP-enabled browser is already running on the target port (default 9222) [skills/browser-cdp/scripts/setup-cdp-chrome.js:65-67]().
2.  **Consent**: If a standard Chrome instance is running, the script returns exit code `3` (`NEEDS_CONSENT`). The AI agent must then ask the user for permission to terminate existing Chrome processes [skills/browser-cdp/SKILL.md:51-53]().
3.  **Execution**: Once consent is obtained (or if no Chrome is running), it launches Chrome with `--remote-debugging-port` and a custom `--user-data-dir` (typically `~/chrome-debug-profile`) [skills/browser-cdp/SKILL.md:63-64]().

### Platform Configuration Mapping
The script contains a `PLATFORM_CONFIG` object that abstracts OS-specific paths and process management commands [skills/browser-cdp/scripts/setup-cdp-chrome.js:103-185]().

| Feature | macOS (`darwin`) | Windows (`win32`) | Linux (`linux`) |
| :--- | :--- | :--- | :--- |
| **Binary Path** | `/Applications/Google Chrome.app/...` | `C:\Program Files\...\chrome.exe` | `/usr/bin/google-chrome` |
| **PID Lookup** | `pgrep -x 'Google Chrome'` | `tasklist /FI "IMAGENAME eq chrome.exe"` | `pgrep -x chrome` |
| **Termination** | `pkill -9 -x 'Google Chrome'` | `taskkill /F /IM chrome.exe` | `pkill -9 -x chrome` |

**Sources:** [skills/browser-cdp/scripts/setup-cdp-chrome.js:103-185](), [skills/browser-cdp/SKILL.md:119-123]()

## Shared Utility Library (`cdp-utils.js`)

The `cdp-utils.js` library provides a high-level wrapper around the `agent-browser` CLI, ensuring consistent behavior across different scraping skills (e.g., `story-long-scan`, `story-short-scan`).

### Key Functions

*   **`ab(port, ...args)`**: The core execution engine. It uses `execFileSync` to call `agent-browser` with a 20-second timeout [skills/story-long-scan/scripts/cdp-utils.js:85-104]().
*   **`evalJSON(port, js)`**: Executes JavaScript in the browser context and parses the result. It internally uses `evalJSONBase64` to avoid shell escaping issues with quotes and backslashes [skills/story-long-scan/scripts/cdp-utils.js:134-136]().
*   **`scrollLoad(port, times, interval)`**: Automates page scrolling to trigger lazy-loading of content, essential for infinite-scroll platforms [skills/story-long-scan/scripts/cdp-utils.js:162-167]().
*   **`safeStr(val)`**: Wraps values in `JSON.stringify` before inserting them into browser-side `eval` strings to prevent code injection or syntax errors [skills/story-long-scan/scripts/cdp-utils.js:152-154]().

### Data Flow for Browser Execution
This diagram shows how a JS command is safely passed from the Node.js environment to the Chrome browser.

```mermaid
sequenceDiagram
    participant Script as "Scraper Script"
    participant Utils as "cdp-utils.js (evalJSON)"
    participant AB as "agent-browser CLI"
    participant Chrome as "Chrome (CDP)"

    Script->>Utils: evalJSON(port, "document.title")
    Utils->>Utils: Buffer.from(js).toString('base64')
    Note right of Utils: Avoids shell escaping issues
    Utils->>AB: execFileSync("agent-browser", ["--cdp", port, "eval", "-b", encoded])
    AB->>Chrome: Runtime.evaluate
    Chrome-->>AB: { result: "Page Title" }
    AB-->>Utils: "Page Title" (stdout)
    Utils->>Script: Return parsed JSON
```
**Sources:** [skills/story-long-scan/scripts/cdp-utils.js:134-144](), [skills/story-long-scan/scripts/cdp-utils.js:85-97]()

## Anti-Bot & Stability Strategies

The skill implements several strategies to handle the volatile nature of browser automation:

1.  **Windows Shim Resolution**: On Windows, Node.js cannot execute `.cmd` files without a shell. `cdp-utils.js` includes `resolveWindowsAgentBrowser` which manually parses the npm shim to find the actual executable, bypassing the shell and avoiding argument mangling [skills/story-long-scan/scripts/cdp-utils.js:27-60]().
2.  **Base64 Encoding**: All complex JavaScript commands are Base64 encoded before being passed as CLI arguments, ensuring that characters like `$` or `"` do not interfere with the shell [skills/story-long-scan/scripts/cdp-utils.js:141-144]().
3.  **Timeout Wrappers**: In environments like OpenCode where long-running commands can block the session, the skill recommends using OS-level `timeout` commands or PowerShell Jobs to wrap CDP operations [skills/browser-cdp/SKILL.md:132-149]().
4.  **Local Date Stamping**: The `localDateStamp()` function ensures that filenames generated for scrapers use the local calendar day (UTC+8) rather than UTC, preventing data overwrites during the 00:00-08:00 window [skills/story-long-scan/scripts/cdp-utils.js:179-192]().

**Sources:** [skills/browser-cdp/SKILL.md:130-161](), [skills/story-long-scan/scripts/cdp-utils.js:27-60](), [skills/story-long-scan/scripts/cdp-utils.js:179-192]()

---

# Page: Development & CI/CD Infrastructure

# Development & CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/cross-platform.yml
- CONTRIBUTING.md
- scripts/README.md
- scripts/check-current-skill-contracts.py
- scripts/doc-budget.json
- scripts/test-current-skill-contracts.py
- scripts/test-scan-runtime.js
- skills/story-import/references/format-and-structure.md
- skills/story-long-write/references/format-and-structure.md
- skills/story-long-write/references/workflow-chapter.md
- skills/story-setup/references/agent-references/format-and-structure.md

</details>



This page provides a high-level overview of the development tooling, continuous integration (CI) pipelines, and contribution workflows for the `oh-story-claudecode` repository. The infrastructure is designed to ensure cross-platform compatibility across Claude Code, OpenCode, Codex, ZCode, OpenClaw, and Reasonix while maintaining strict creative writing quality standards.

### Infrastructure Overview

The repository utilizes a multi-layered verification system that combines static analysis, behavioral regression tests, and platform-specific adapter generation. All automation is anchored in the `scripts/` directory, which serves as the "guard rail" for the skill pack's creative content.

### System Interaction Diagram

The following diagram illustrates how the development scripts bridge the gap between human-authored skills and the multi-platform runtime environment.

**Development to Runtime Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["SKILL.md"]
        B["references/*.md"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        direction TB
        S1["scripts/static-check.sh"]
        S2["scripts/skill-numbering.py"]
        S3["scripts/sync-shared-assets.py"]
        S4["scripts/sync-opencode.py"]
        S5["scripts/generate-codex-agents.py"]
    end

    subgraph "CI/CD Pipeline (.github/workflows/)"
        C1["cross-platform.yml (Static & Smoke)"]
        C2["cli-compat.yml (Real CLI E2E)"]
    end

    subgraph "Platform Adapters"
        P1["Claude Code (.claude/)"]
        P2["OpenCode (.opencode/)"]
        P3["Codex (.codex/)"]
        P4["ZCode (plugin.json)"]
    end

    A & B --> S1
    A --> S2
    B --> S3
    S1 & S2 & S3 --> C1
    
    S4 --> P2
    S5 --> P3
    C1 --> C2
    C2 --> P1 & P2 & P3 & P4
```
**Sources:** [CONTRIBUTING.md:5-23](), [scripts/README.md:1-7](), [.github/workflows/cross-platform.yml:8-81]()

---

### CI Pipeline & Static Guards

The primary gatekeeper for the repository is the `cross-platform.yml` GitHub Actions workflow. It executes a comprehensive suite of static checks to ensure that the natural language "skills" follow strict structural contracts required by the AI agents.

*   **Static Analysis**: Validates frontmatter, Markdown anchors, and agent-to-reference reachability using `scripts/static-check.sh` [CONTRIBUTING.md:62]().
*   **Workflow Numbering**: Enforces sequential numbering for `Step N` titles to prevent fractional or duplicate steps using `scripts/skill-numbering.py` [CONTRIBUTING.md:127-140]().
*   **Contract Enforcement**: The `scripts/check-current-skill-contracts.sh` script ensures that the current version of the skill pack adheres to the schema defined in `scripts/current-contract.json` [scripts/README.md:14]().
*   **Document Budgeting**: To prevent context window inflation, `scripts/check-doc-budget.sh` monitors the character count of "hot-path" documents [scripts/doc-budget.json:1-11]().

For details, see [CI Pipeline & Static Guards](#7.1).

**Sources:** [.github/workflows/cross-platform.yml:20-37](), [scripts/README.md:9-27]()

---

### Test Suite & Regression Scripts

Beyond static checks, the repository maintains a suite of regression tests to ensure that the AI agents' behavior remains consistent across model updates and platform changes.

| Test Script | Purpose |
| :--- | :--- |
| `test-ai-patterns.sh` | Regresses the `check-ai-patterns.js` detector for formulaic AI prose [scripts/README.md:33](). |
| `test-prose-net-parity.sh` | Ensures the "Prose Net" fallback logic works identically across Claude, OpenCode, and Codex [scripts/README.md:35](). |
| `test-tracking-commit.py` | Validates the transaction integrity of `_tracking-state.json` [scripts/README.md:38](). |
| `test-author-memory-commit.py` | Tests the author memory persistence and conflict resolution logic [scripts/README.md:39](). |
| `test-hook-encoding-portable.sh` | Verifies hook path-encoding safety on Windows GBK/CP936 environments [.github/workflows/cross-platform.yml:90-91](). |

For details, see [Test Suite & Regression Scripts](#7.2).

**Sources:** [.github/workflows/cross-platform.yml:48-63](), [scripts/README.md:29-53]()

---

### Platform Adapter Generation

The repository follows a "Source of Truth" model where skills are written for Claude Code, and adapters for other platforms are generated automatically.

**Adapter Mapping Logic**
```mermaid
graph LR
    subgraph "Source"
        T1["templates/agents/*.md"]
        T2["CLAUDE.md.tmpl"]
    end

    subgraph "Generators"
        G1["sync-opencode.py"]
        G2["generate-codex-agents.py"]
        G3["sync-shared-assets.py"]
    end

    subgraph "Targets"
        direction TB
        OUT1["opencode/agents/"]
        OUT2[".codex/agents/*.toml"]
        OUT3["Shared Runtime Scripts"]
    end

    T1 & T2 --> G1 --> OUT1
    T1 --> G2 --> OUT2
    G3 --> OUT3
```
**Sources:** [CONTRIBUTING.md:179-203](), [scripts/README.md:55-64]()

*   **OpenCode Sync**: `scripts/sync-opencode.py` transforms Claude agent templates into OpenCode-compatible formats [CONTRIBUTING.md:181]().
*   **Codex/ZCode Generation**: `scripts/generate-codex-agents.py` and `generate-codex-hooks.py` manage the TOML agent definitions and JSON hook contracts for Codex and ZCode [scripts/README.md:60-61]().
*   **Shared Assets**: The `scripts/shared-assets.json` manifest ensures that runtime scripts (like `cdp-utils.js`) remain byte-identical across all skills that require them [CONTRIBUTING.md:148-151]().

For details, see [Platform Adapter Generation](#7.3).

**Sources:** [scripts/README.md:55-64](), [CONTRIBUTING.md:144-152]()

---

# Page: CI Pipeline & Static Guards

# CI Pipeline & Static Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/cli-compat.yml
- .github/workflows/cross-platform.yml
- .github/workflows/publish-clawhub.yml
- CONTRIBUTING.md
- scripts/README.md
- scripts/check-claude-adapter.sh
- scripts/check-current-skill-contracts.py
- scripts/doc-budget.json
- scripts/static-check.sh
- scripts/test-current-skill-contracts.py
- scripts/test-scan-runtime.js
- skills/story-import/references/format-and-structure.md
- skills/story-long-write/references/format-and-structure.md
- skills/story-long-write/references/workflow-chapter.md
- skills/story-setup/references/agent-references/format-and-structure.md

</details>



This page documents the automated validation infrastructure for the `oh-story-claudecode` repository. The CI pipeline ensures that all skills, agents, and cross-platform adapters adhere to strict structural and semantic contracts, preventing regression in AI writing quality and system stability.

## Pipeline Overview

The primary CI entry point is the **Cross-platform smoke test** workflow [[.github/workflows/cross-platform.yml:1-1]](), which executes on every push and pull request. It runs on `ubuntu-latest` and `windows-latest` to ensure compatibility across different operating systems [[.github/workflows/cross-platform.yml:9-105]]().

### CI Architecture: Static Guards to Regression Tests

The pipeline is divided into three functional layers:
1.  **Static Guards (`check-*`)**: Structural validation of Markdown, frontmatter, and directory layouts.
2.  **Regression Tests (`test-*`)**: Functional validation of script logic, such as AI pattern detection and tracking transactions.
3.  **Adapter Validation**: Verification of platform-specific generation (Claude Code, OpenCode, Codex, etc.).

### System Flow Diagram

The following diagram illustrates how the CI pipeline validates a contribution from PR submission to final acceptance.

**CI Validation Data Flow**
```mermaid
graph TD
    PR["PR / Push Event"] --> Workflow[".github/workflows/cross-platform.yml"]
    
    subgraph "Static Analysis Layer"
        Workflow --> SC["scripts/static-check.sh"]
        SC --> PY_SC["scripts/static-check.py"]
        Workflow --> SN["scripts/skill-numbering.py check"]
        Workflow --> DB["scripts/check-doc-budget.sh"]
    end
    
    subgraph "Contract & Logic Layer"
        Workflow --> CC["scripts/check-current-skill-contracts.sh"]
        Workflow --> TT["scripts/test-tracking-commit.py"]
        Workflow --> AM["scripts/test-author-memory-commit.py"]
    end
    
    subgraph "Platform Adapter Layer"
        Workflow --> CA["scripts/check-claude-adapter.sh"]
        Workflow --> OA["scripts/check-opencode-adapter.sh"]
        Workflow --> XA["scripts/check-codex-adapter.sh"]
    end
    
    PY_SC --> |"Validates"| Frontmatter["SKILL.md Frontmatter"]
    SN --> |"Enforces"| StepNum["Workflow Step Numbers"]
    DB --> |"Calculates"| WordCount["doc-budget.json Limits"]
    CC --> |"Checks"| Manifest["current-contract.json"]
    
    Frontmatter & StepNum & WordCount & Manifest --> Result{"All Passed?"}
    Result -->|Yes| Success["CI Green"]
    Result -->|No| Failure["CI Red / Blocked"]
```

**Sources:** [[.github/workflows/cross-platform.yml:1-85]](), [[scripts/README.md:8-27]](), [[CONTRIBUTING.md:58-81]]().

---

## Core Static Guards

### 1. Structural & Reference Guard (`static-check.py`)
This is the most critical guard. It performs a deep structural parse of the `skills/` directory [[scripts/README.md:12-12]]().
*   **Frontmatter Validation**: Ensures `SKILL.md` contains mandatory fields like `name`, `description`, and `metadata` in a single-line JSON format compatible with OpenClaw [[CONTRIBUTING.md:29-39]]().
*   **Reference Reachability**: Validates that all Markdown links and anchors within `references/` are valid and that cross-skill references are prohibited (except for `browser-cdp`) [[CONTRIBUTING.md:62-62]]().

### 2. Workflow Numbering Enforcer (`skill-numbering.py`)
This script prevents "fractional" versioning (e.g., `Step 1.5`) in workflow documentation [[scripts/README.md:68-68]]().
*   **Automatic Re-numbering**: The `fix` command automatically re-sequences `### Step N` headers and updates all internal references within the same file [[scripts/README.md:80-81]]().
*   **Fail-Closed Links**: If a header change would break an inbound link from another file, the script fails and requires a manual link update [[scripts/README.md:83-83]]().

### 3. Doc-Budget Enforcement (`check-doc-budget.sh`)
To prevent "context bloat," the system enforces character limits on "hot-path" files—those frequently loaded into the AI's context [[scripts/doc-budget.json:4-5]]().
*   **Measurement**: Calculated as the total character count excluding whitespace [[scripts/doc-budget.json:3-3]]().
*   **Limits**: Specific budgets are defined in `scripts/doc-budget.json`. For example, `story-long-write/SKILL.md` is capped at 13,420 characters [[scripts/doc-budget.json:15-15]]().

**Sources:** [[scripts/README.md:8-27]](), [[scripts/doc-budget.json:1-88]](), [[CONTRIBUTING.md:127-142]]().

---

## Skill & Artifact Contracts

The repository uses a centralized manifest, `scripts/current-contract.json`, to define the "Single Source of Truth" for the current system state [[scripts/check-current-skill-contracts.py:2-8]]().

### Contract Validation Logic
The `check-current-skill-contracts.py` script ensures the codebase does not silently revert to legacy behaviors [[scripts/check-current-skill-contracts.py:94-95]]().

| Guard Code | Enforcement Rule | Target Directory |
| :--- | :--- | :--- |
| `legacy-progress-branch` | Blocks keywords like `pre-v12` or `schema v1` [[scripts/check-current-skill-contracts.py:86-90]](). | `skills/` |
| `old-artifact-prose` | Blocks silent downgrades to old outline formats [[scripts/check-current-skill-contracts.py:93-96]](). | `skills/` |
| `silent-primary-artifact-fallback` | Blocks logic that attempts to use `拆文报告.md` if `剧情/节奏.md` is missing [[scripts/test-current-skill-contracts.py:153-159]](). | `skills/story-long-write` |

**Sources:** [[scripts/check-current-skill-contracts.py:1-202]](), [[scripts/test-current-skill-contracts.py:1-181]]().

---

## Shared Asset Synchronization

Because skills are often deployed as independent units, certain runtime scripts (e.g., `check-ai-patterns.js`) must be duplicated across multiple directories.

### Sync Workflow
1.  **Manifest**: `scripts/shared-assets.json` defines the `source` and all `target` locations for shared files [[CONTRIBUTING.md:148-148]]().
2.  **Enforcement**: `scripts/check-shared-files.sh` verifies that all target copies are byte-identical to the source [[scripts/README.md:15-15]]().
3.  **Owner Rule**: Each runtime script can only belong to one canonical group to prevent conflicting updates [[CONTRIBUTING.md:149-149]]().

**Sources:** [[CONTRIBUTING.md:144-152]](), [[scripts/README.md:62-62]]().

---

## Logic Regression Suite

The CI runs specialized tests to verify the behavior of complex state-management scripts.

### Entity Relationship: State & Memory
This diagram shows how the regression scripts map to the core state entities.

**State Regression Mapping**
```mermaid
graph LR
    subgraph "Tracking System"
        TC["scripts/test-tracking-commit.py"]
        TS["_tracking-state.json"]
    end
    
    subgraph "Author Memory"
        AM["scripts/test-author-memory-commit.py"]
        AW[".story/作者记忆/"]
    end
    
    subgraph "Writing Quality"
        AI["scripts/test-ai-patterns.sh"]
        DG["scripts/test-degeneration.sh"]
        PN["scripts/test-prose-net-parity.sh"]
    end

    TC -->|Validates Transaction| TS
    AM -->|Validates Persistence| AW
    AI -->|Validates Regex| Prose["Chapter Prose"]
    DG -->|Validates Repetition| Prose
    PN -->|Validates Multi-Platform| Prose
```

### Key Regression Tests
*   **`test-tracking-commit.py`**: Validates the "single authoritative tracking" behavior, ensuring that failures result in transaction rollbacks and that derived states remain consistent [[scripts/README.md:38-38]]().
*   **`test-author-memory-commit.py`**: Verifies that author preferences (e.g., `prose_style`) are correctly stored, queried within the 2KB limit, and handled during conflicts [[scripts/README.md:39-39]]().
*   **`test-prose-net-parity.sh`**: Ensures that the "Lightweight Deterministic Net" (the prose quality fallback) behaves identically across Claude Code, OpenCode, Codex, and ZCode [[scripts/README.md:35-35]]().
*   **`test-hook-encoding-portable.sh`**: Specifically tests that deployment hooks remain functional in Windows environments using GBK encoding (CP936) [[.github/workflows/cross-platform.yml:90-91]]().

**Sources:** [[scripts/README.md:30-53]](), [[.github/workflows/cross-platform.yml:48-63]]().

---

# Page: Test Suite & Regression Scripts

# Test Suite & Regression Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-zcode-adapter.sh
- scripts/static-check.py
- scripts/test-codex-hooks.sh
- scripts/test-prose-net-parity.sh
- scripts/test-static-check.py
- scripts/test-story-continuity.sh
- scripts/test-zcode-hooks.sh
- skills/story-setup/references/codex/hooks/story_codex_hook.py
- skills/story-setup/references/opencode/story_hook_core.js
- skills/story-setup/references/templates/hooks/story_hook_core.js
- skills/story-setup/references/zcode/hooks/story_hook_core.js
- skills/story-setup/references/zcode/hooks/story_zcode_hook.js
- skills/story/assets/app.js
- skills/story/assets/styles.css
- skills/story/scripts/dashboard-server.mjs
- tests/dashboard-server.test.mjs
- tests/e2e/dashboard.spec.mjs

</details>



This page documents the testing infrastructure and regression scripts used to ensure the stability, parity, and safety of the `oh-story-claudecode` skill pack across multiple platforms (Claude Code, Codex, ZCode, and OpenCode).

## Overview

The test suite is divided into three primary layers:
1.  **Cross-Platform Parity Tests**: Ensuring that core logic (like prose guardrails) behaves identically in Python (Codex), TypeScript (OpenCode), and JavaScript (ZCode/Claude) `[scripts/test-prose-net-parity.sh:2-17]()`.
2.  **Hook Contract Validation**: Synthetic tests that simulate platform-specific hook environments (stdin/stdout JSON contracts) to verify that safety guards correctly block or allow operations `[scripts/test-codex-hooks.sh:2-3]()` `[scripts/test-zcode-hooks.sh:2-2]()`.
3.  **End-to-End (E2E) Dashboard Tests**: Playwright-based tests verifying the local Dashboard UI, file system mutations, and search capabilities `[tests/e2e/dashboard.spec.mjs:5-6]()`.

---

## Prose Net Parity (Lightweight Deterministic Guard)

The "Prose Net" is a deterministic regex-based filter designed to catch AI hallucinations (e.g., "As an AI language model"), truncation, and engineering leaks (e.g., "TODO", "细纲") `[skills/story-setup/references/codex/hooks/story_codex_hook.py:170-172]()`.

Because this logic is implemented in both Python (for Codex) and JavaScript (for other platforms), `test-prose-net-parity.sh` enforces byte-for-byte identity on a large fixture set.

### Parity Data Flow

```mermaid
graph TD
    subgraph "Test Runner (test-prose-net-parity.sh)"
        Fixture["fixtures.json"]
        PyRunner["Python3 Runner"]
        JSRunner["Node.js Runner"]
        Diff["diff -u"]
    end

    subgraph "Code Entities"
        CodexHook["story_codex_hook.py"]
        ZCodeHook["story_hook_core.js"]
    end

    Fixture --> PyRunner
    Fixture --> JSRunner
    
    CodexHook -- "prose_net_findings()" --> PyRunner
    ZCodeHook -- "proseNetFindings()" --> JSRunner
    
    PyRunner --> PyOut["py.txt"]
    JSRunner --> ZOut["zcode.txt"]
    
    PyOut --> Diff
    ZOut --> Diff
    Diff -- "Exit 1 if Mismatch" --> Result["CI Failure"]
```

**Key Implementation Details:**
*   **Terminal Punctuation**: The net aligns with `check-degeneration.js` by checking for specific closing symbols `[。！？…”』」）)!?.~—】\"]` to detect truncation `[skills/story-setup/references/codex/hooks/story_codex_hook.py:173-176]()`.
*   **Self-Reference Detection**: It specifically targets patterns like `作为(一个)?(AI|人工智能|大?语言模型)` `[skills/story-setup/references/codex/hooks/story_codex_hook.py:181]()`.
*   **Encoding Safety**: The test scripts use `sys.stdout.buffer.write` and `sys.stdin.buffer.read` to avoid Windows-specific ANSI code page issues (cp1252/cp936) that would otherwise corrupt Chinese character processing `[scripts/test-prose-net-parity.sh:102-106]()` `[skills/story-setup/references/codex/hooks/story_codex_hook.py:24-28]()`.

**Sources**: `[scripts/test-prose-net-parity.sh:1-123]()`, `[skills/story-setup/references/codex/hooks/story_codex_hook.py:170-200]()`.

---

## Hook Contract Regression

These scripts verify the strict JSON interface required by different CLI platforms.

### Codex Hook Contract (`test-codex-hooks.sh`)
Validates that `story_codex_hook.py` correctly handles:
*   **PreToolUse**: Denying prose writes if the corresponding outline (`细纲`) is missing `[scripts/test-codex-hooks.sh:65-66]()`.
*   **Path Resolution**: Resolving relative paths based on the `cwd` provided in the Codex hook payload `[scripts/test-codex-hooks.sh:78-87]()`.
*   **Revision Mode**: Detecting if a prose rewrite is attempted when the `_tracking-state.json` is out of sync `[scripts/test-codex-hooks.sh:100-103]()`.

### ZCode Hook Contract (`test-zcode-hooks.sh`)
Ensures `story_zcode_hook.js` adheres to the ZCode 3.3.4 schema:
*   **Strict Output**: Validates that only `hookSpecificOutput` and its allowed sub-keys are emitted `[scripts/test-zcode-hooks.sh:31-41]()`.
*   **Windows Portability**: Specifically tests that `isPathInside` correctly handles cross-volume path comparisons on Windows (e.g., `C:\` vs `D:\`) `[scripts/test-zcode-hooks.sh:103-115]()`.

**Sources**: `[scripts/test-codex-hooks.sh:1-134]()`, `[scripts/test-zcode-hooks.sh:1-148]()`, `[skills/story-setup/references/zcode/hooks/story_zcode_hook.js:1-180]()`.

---

## Dashboard & E2E Test Suite

The Dashboard testing infrastructure combines unit tests for the Node.js server and Playwright tests for the browser UI.

### Dashboard Server Logic (`dashboard-server.test.mjs`)
Tests the core workspace scanning and file mutation logic in `dashboard-server.mjs`:
*   **Project Discovery**: Verifies that standard long-form and short-form projects are recognized based on directory markers like `正文` or `大纲` `[skills/story/scripts/dashboard-server.mjs:25-27]()` `[tests/dashboard-server.test.mjs:151-162]()`.
*   **Security Boundaries**: Ensures `resolveWorkspacePath` prevents directory traversal and refuses to serve files outside the project root `[skills/story/scripts/dashboard-server.mjs:149-171]()`.
*   **Search Budgeting**: Validates that the search engine respects depth and node limits (`MAX_SEARCH_NODES = 5000`) `[skills/story/scripts/dashboard-server.mjs:46]()` `[tests/dashboard-server.test.mjs:120-137]()`.

### Browser E2E (`dashboard.spec.mjs`)
Simulates real user interactions in the Dashboard:
*   **Save/Edit Workflow**: Verifies that `Control+S` (or `Meta+S`) correctly persists content and updates the "dirty" state `[tests/e2e/dashboard.spec.mjs:32-42]()`.
*   **Search & Filter**: Confirms that searching for a character name (e.g., "江晨") filters the file tree even if the directory hasn't been manually expanded `[tests/e2e/dashboard.spec.mjs:63-75]()`.
*   **Concurrency Safety**: A specialized test `保存途中切走文稿` ensures that if a user switches files while a slow save is in progress, the content of File A is not accidentally saved into File B `[tests/e2e/dashboard.spec.mjs:146-157]()`.

### Dashboard Architecture

```mermaid
graph LR
    subgraph "Client (app.js)"
        UI["UI Event"]
        State["state.activeFile"]
        Fetch["fetch(/api/file)"]
    end

    subgraph "Server (dashboard-server.mjs)"
        Router["HTTP Router"]
        Resolve["resolveWorkspacePath()"]
        Mutate["withSerializedFileMutation()"]
        FS["Node:fs"]
    end

    UI --> State
    State --> Fetch
    Fetch --> Router
    Router --> Resolve
    Resolve --> Mutate
    Mutate --> FS
```

**Sources**: `[skills/story/scripts/dashboard-server.mjs:1-177]()`, `[tests/dashboard-server.test.mjs:1-185]()`, `[tests/e2e/dashboard.spec.mjs:1-157]()`, `[skills/story/assets/app.js:1-217]()`.

---

## Tracking & Continuity Regression

`test-story-continuity.sh` and related scripts verify the integrity of the tracking system:
*   **Revision Mismatch**: Ensures that `trackingCheckpointIssue` detects when `上下文.md` and `_tracking-state.json` have diverging revision numbers `[skills/story-setup/references/templates/hooks/story_hook_core.js:133-136]()`.
*   **Stale Context**: Detects if prose has been updated but the tracking transaction has not been run, by comparing `mtime` of prose files vs `上下文.md` `[skills/story-setup/references/templates/hooks/story_hook_core.js:169-176]()`.

**Sources**: `[skills/story-setup/references/templates/hooks/story_hook_core.js:108-180]()`.

---

# Page: Platform Adapter Generation

# Platform Adapter Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/cross-platform.yml
- .github/workflows/sync-opencode.yml
- CONTRIBUTING.md
- scripts/README.md
- scripts/check-codex-adapter.sh
- scripts/check-openclaw-skills.sh
- scripts/check-opencode-adapter.sh
- scripts/check-reasonix-adapter.sh
- scripts/doc-budget.json
- scripts/generate-codex-agents.py
- scripts/shared-assets.json
- scripts/sync-opencode.py
- scripts/test-opencode-cli-e2e.sh
- scripts/test-outline-copy.sh
- skills/story-deslop/scripts/check-outline-copy.js
- skills/story-long-write/references/workflow-chapter.md
- skills/story-long-write/scripts/check-outline-copy.js
- skills/story-setup/references/opencode/plugin.ts
- skills/story-setup/references/reasonix/AGENTS.md.tmpl

</details>



The Platform Adapter Generation system comprises a suite of code-generation and synchronization scripts designed to maintain functional parity across six supported environments: **Claude Code**, **OpenCode**, **Codex**, **ZCode**, **OpenClaw**, and **Reasonix** [CONTRIBUTING.md:181-181](). The system ensures that agent definitions, slash commands, lifecycle hooks, and shared runtime assets remain byte-identical or platform-appropriate without manual duplication.

## Architecture Overview

The system uses a "Source of Truth" model where canonical definitions (primarily for Claude Code) are transformed into platform-specific manifests and scripts.

### Core Generation Pipeline

| Script | Purpose | Output |
| :--- | :--- | :--- |
| `sync-opencode.py` | Converts Claude agent templates and project instructions to OpenCode format [scripts/README.md:59-59](). | `.opencode/agents/`, `AGENTS.md.tmpl` |
| `generate-codex-agents.py` | Generates Codex-compatible `.toml` agent definitions from Markdown templates [scripts/README.md:60-60](). | `.codex/agents/*.toml` |
| `generate-codex-hooks.py` | Synthesizes the `hooks.json` manifest and POSIX/Windows launchers for Codex [scripts/README.md:61-61](). | `.codex/hooks/hooks.json` |
| `sync-shared-assets.py` | Synchronizes shared runtime scripts (e.g., `check-ai-patterns.js`) across different skill directories [scripts/README.md:62-62](). | Multiple `scripts/` subdirectories |

### Entity Mapping: Platform Space to Code Space

This diagram illustrates how platform-agnostic skill definitions are mapped to specific code entities across different adapters.

**Adapter Transformation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        UserIntent["User: /story-long-write"]
    end

    subgraph "Code Entity Space (Adapters)"
        direction TB
        SkillMD["SKILL.md (Frontmatter)"]
        
        subgraph "OpenCode Adapter"
            OC_Plugin["plugin.ts"]
            OC_Agents["opencode/agents/*.md"]
            OC_Config["opencode.json.patch"]
        end
        
        subgraph "Codex Adapter"
            CX_TOML["codex/agents/*.toml"]
            CX_Hooks["codex/hooks/hooks.json"]
            CX_Launcher["run-story-hook.sh/cmd"]
        end
        
        subgraph "Claude Adapter"
            CL_Agents["templates/agents/*.md"]
            CL_Config["CLAUDE.md.tmpl"]
        end
    end

    SkillMD --> OC_Plugin
    CL_Agents -- "sync-opencode.py" --> OC_Agents
    CL_Agents -- "generate-codex-agents.py" --> CX_TOML
    CL_Config -- "sync-opencode.py" --> OC_Config
```
**Sources:** [scripts/README.md:55-64](), [scripts/check-codex-adapter.sh:4-7](), [scripts/check-opencode-adapter.sh:23-30]()

---

## OpenCode Synchronization (`sync-opencode.py`)

OpenCode requires a specific structure for agents and commands. The `sync-opencode.py` script automates this conversion to prevent configuration drift.

### Implementation Details
1.  **Agent Conversion**: It reads Claude Code agent templates from `skills/story-setup/references/templates/agents/*.md` and converts them to OpenCode's expected format in `opencode/agents/` [CONTRIBUTING.md:200-200]().
2.  **Instruction Templating**: It copies `CLAUDE.md.tmpl` to `opencode/AGENTS.md.tmpl`, specifically replacing `.claude/` path references with `.opencode/` to ensure correct agent discovery [CONTRIBUTING.md:201-201]().
3.  **Validation**: The script includes a `--check` mode used in CI to verify that generated files are in sync without modifying them [scripts/check-opencode-adapter.sh:48-53]().

### Atomic Safety
The script follows a "validate-all-then-write" strategy. If any source file is malformed (e.g., missing frontmatter), the script fails before any destination files are modified, preventing partial or broken updates [scripts/check-opencode-adapter.sh:89-99]().

**Sources:** [CONTRIBUTING.md:179-202](), [scripts/check-opencode-adapter.sh:1-100]()

---

## Codex Adapter Generation

Codex support relies on a combination of symlinks for skill discovery and generated TOML files for agent configuration.

### Agent Generation (`generate-codex-agents.py`)
Codex agents are defined in `.toml` format. The generator maps Claude Markdown frontmatter to TOML fields, ensuring that platform-specific wording (e.g., using `$story-write` instead of `/story-write`) is applied [scripts/check-codex-adapter.sh:128-130]().

### Hook Manifest (`generate-codex-hooks.py`)
Codex utilizes a `hooks.json` file to register lifecycle events. The generation script:
*   Maps 6 core events to their respective scripts [scripts/README.md:61-61]().
*   Configures the `run-story-hook.sh` (POSIX) and `run-story-hook.cmd` (Windows) launchers [scripts/check-codex-adapter.sh:31-32]().
*   Ensures the `story_codex_hook.py` wrapper is correctly registered to handle stdin/stdout byte streams for Windows encoding safety [scripts/check-codex-adapter.sh:54-61]().

**Sources:** [scripts/README.md:60-61](), [scripts/check-codex-adapter.sh:1-130]()

---

## Shared Asset Management (`shared-assets.json`)

To avoid "dependency hell" while allowing skills to remain self-contained, the system uses a manifest-driven synchronization tool for runtime scripts.

### The Manifest Schema
The `scripts/shared-assets.json` file defines `groups` of files where one `source` is synchronized to multiple `targets` [scripts/shared-assets.json:3-4]().

### Enforcement Rules
*   **Byte-Identity**: The `sync-shared-assets.py` script enforces that all targets are byte-identical to the source [CONTRIBUTING.md:146-148]().
*   **Single Owner**: A runtime script can only belong to one canonical group, and every target must retain the source's basename [CONTRIBUTING.md:149-149]().
*   **CI Guard**: The `check-shared-files.sh` script runs during CI to block PRs where a shared file was modified in a target directory instead of the source [scripts/README.md:15-15]().

### Data Flow: Shared Asset Sync
This diagram tracks how a core logic change (e.g., a new AI pattern) propagates through the repository.

**Shared Asset Propagation Flow**
```mermaid
graph LR
    subgraph "Source Authority"
        Source["check-ai-patterns.js<br/>(skills/story-deslop/scripts/)"]
    end

    subgraph "Manifest Logic"
        Manifest["shared-assets.json<br/>(Group: prose-ai-pattern-detector)"]
    end

    subgraph "Target Destinations"
        T1["skills/story-long-write/scripts/"]
        T2["skills/story-review/scripts/"]
        T3["skills/story-short-write/scripts/"]
    end

    Source --> Manifest
    Manifest -- "sync-shared-assets.py" --> T1
    Manifest -- "sync-shared-assets.py" --> T2
    Manifest -- "sync-shared-assets.py" --> T3
```
**Sources:** [scripts/shared-assets.json:5-12](), [CONTRIBUTING.md:146-152]()

---

## Platform-Specific Hook Implementations

While the generation scripts handle the "where" and "how" of deployment, the runtime behavior is governed by shared libraries.

### `story_hook_core.js`
This is the primary logic engine for prose guards and outline enforcement. It is shared between OpenCode and ZCode [scripts/shared-assets.json:83-89]().
*   **OpenCode Integration**: Used in `plugin.ts` to hook into `tool.execute.before` and `tool.execute.after` [skills/story-setup/references/opencode/plugin.ts:108-152]().
*   **Logic Parity**: It provides functions like `proseBlockReason` (to block writing without an outline) and `proseAfterWrite` (to run the AI pattern detector) [skills/story-setup/references/opencode/plugin.ts:138-171]().

### `story_codex_hook.py`
For Codex, a Python wrapper is used to ensure Windows encoding safety (Issue #164). It handles `sys.stdin.buffer.read` and `sys.stdout.buffer.write` to prevent ANSI corruption of Chinese characters during hook execution [scripts/check-codex-adapter.sh:80-97]().

**Sources:** [skills/story-setup/references/opencode/plugin.ts:12-182](), [scripts/check-codex-adapter.sh:54-97](), [scripts/shared-assets.json:83-90]()

---

# Page: Demo Projects & Reference Examples

# Demo Projects & Reference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-long-write/references/genre-writing-formulas.md
- skills/story-short-analyze/references/genre-writing-formulas.md
- skills/story-short-scan/references/real-market-data.md
- skills/story-short-write/references/genre-writing-formulas.md

</details>



This page documents the reference materials and demonstration projects provided within the `oh-story-claudecode` repository. These assets serve as the "gold standard" for system behavior, providing concrete examples of the file-based state management, narrative structures, and market-aligned writing formulas that the agents are trained to produce.

## 1. Genre Writing Formulas ( Playbooks )

The core of the system's creative intelligence lies in its structured writing formulas. These formulas bridge the gap between abstract user intent (e.g., "write a revenge story") and specific code-driven narrative beats.

### 1.1 Multi-Platform Formula Library
The system maintains a comprehensive library of 21 genre-specific formulas. These are utilized by the `narrative-writer` and `story-architect` agents to ensure structural integrity across different story lengths and platforms.

| Category | File Reference | Primary Use Case |
| :--- | :--- | :--- |
| **Short-Form** | [skills/story-short-write/references/genre-writing-formulas.md:1-35]() | 5,000–20,000 word stories with high emotional density. |
| **Long-Form** | [skills/story-long-write/references/genre-writing-formulas.md:1-35]() | Web novel serials with focus on progression and world-building. |
| **Analysis** | [skills/story-short-analyze/references/genre-writing-formulas.md:7-16]() | Used as a "ruler" to measure how well a target text matches industrial standards. |

### 1.2 Data Flow: Formula to Prose
The following diagram illustrates how natural language genre requirements are transformed into code-structured prompts using these formulas.

**Natural Language to Code Entity Mapping: Formula Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: 'Write a modern revenge story'"]
        GenreRules["Genre Rules: 'Protagonist never loses cool'"]
    end

    subgraph "Code Entity Space (Playbooks)"
        FormulaFile["skills/story-short-write/references/genre-writing-formulas.md"]
        FormulaOne["## 公式一：现代复仇/打脸短篇 (Line 38)"]
        Beats["Chapter Nodes (1-6)"]
    end

    subgraph "Agent Execution"
        Architect["story-architect"]
        Writer["narrative-writer"]
    end

    UserIntent --> Architect
    FormulaFile --> FormulaOne
    FormulaOne --> Beats
    Beats --> Architect
    Architect -->|Constructs Outline| Writer
    GenreRules -.->|Constraint| Writer
```
**Sources:** [skills/story-short-write/references/genre-writing-formulas.md:38-52](), [skills/story-long-write/references/genre-writing-formulas.md:38-52]()

---

## 2. Short-Form Market Reference Data

The `story-short-scan` skill relies on a data-driven understanding of platform differences. The `real-market-data.md` file provides the technical parameters for different Chinese web-fiction platforms (Qidian, Fanqie, Zhihu, etc.).

### 2.1 Platform Comparison Matrix
The system uses this matrix to adjust parameters such as dialogue density, POV (Point of View), and chapter length based on the target platform.

| Dimension | Qimao (七猫) | Zhihu (知乎) | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **POV** | 95%+ First Person | Mixed (3rd for Historical) | [skills/story-short-scan/references/real-market-data.md:26-26]() |
| **Dialogue %** | 20-38% | 20-40% (High Gold Density) | [skills/story-short-scan/references/real-market-data.md:28-28]() |
| **Structure** | 1-3 sentences/paragraph | 1-3 sentences (30-60 chars) | [skills/story-short-scan/references/real-market-data.md:29-29]() |
| **Emotional Density** | High | Medium (Restrained/Powerful) | [skills/story-short-scan/references/real-market-data.md:36-36]() |

### 2.2 Introduction (Intro) Formulas
The system automates the creation of marketing copy using specific platform formulas. For example, the **Qimao CEO (七猫总裁)** formula follows a 5-step sequence: `Normal Life -> Traumatic Event -> Cruel Dialogue -> Protagonist Reversal -> Hook` [skills/story-short-scan/references/real-market-data.md:46-46]().

**Sources:** [skills/story-short-scan/references/real-market-data.md:20-40](), [skills/story-short-scan/references/real-market-data.md:42-50]()

---

## 3. Long-Form Demo Project: "让你管账号，你高燃混剪炸全网"

The repository includes a reference long-form project that demonstrates the full lifecycle of the tracking system. This project showcases how the `_tracking-state.json` and various state files interact during a complex narrative.

### 3.1 Tracking State & Foreshadowing
The demo project illustrates the implementation of the **Foreshadowing (伏笔)** system. In the reference project, every plot hook is tracked with a status (Open/Closed) and a specific chapter index.

**Tracking State Interaction Diagram**
```mermaid
graph LR
    subgraph "Tracking Files (追踪/)"
        StateJSON["_tracking-state.json"]
        ForeshadowMD["伏笔记录.md"]
        TimelineMD["时间线.md"]
        CharState["角色状态/主角.json"]
    end

    subgraph "Agent Logic"
        ConsistencyChecker["consistency-checker"]
        NarrativeWriter["narrative-writer"]
    end

    NarrativeWriter -->|Update| StateJSON
    StateJSON -->|Sync| ForeshadowMD
    ConsistencyChecker -->|Validate| ForeshadowMD
    ConsistencyChecker -->|Verify| CharState
    StateJSON -->|Read Context| NarrativeWriter
```

### 3.2 Key Demo Components
1.  **Character State Files**: JSON files in `设定/角色/` that track attributes like "Reputation Score" or "Skill Level" which are updated by the `chapter-extractor` after each chapter is written.
2.  **Timeline Reference**: A linear log in `追踪/时间线.md` that prevents logical paradoxes (e.g., a character appearing in two places simultaneously).
3.  **Deconstruction Library (拆文库)**: Examples of analyzed professional works that the `story-long-analyze` skill uses as benchmarks for the `narrative-writer` to emulate.

**Sources:** [skills/story-short-analyze/references/genre-writing-formulas.md:7-16](), [skills/story-short-write/references/genre-writing-formulas.md:1-6]()

---

## 4. Implementation Rules for Reference Assets

When the system is deployed via `/story-setup`, these reference files are copied into the local project's `.story/references/` directory. This ensures that:
1.  **Version Stability**: The project uses the specific formula version it was started with.
2.  **Customization**: Users can override specific genre rules in `genre-writing-formulas.md` to fine-tune the `narrative-writer`'s output for a specific sub-genre [skills/story-short-write/references/genre-writing-formulas.md:5-5]().
3.  **Scope Enforcement**: The system distinguishes between short-form and long-form prose standards. For instance, the short-sentence style of a short-form formula [skills/story-short-write/references/genre-writing-formulas.md:6-6]() is explicitly forbidden from being applied to long-form serials to maintain narrative flow.

**Sources:** [skills/story-short-write/references/genre-writing-formulas.md:1-6](), [skills/story-long-write/references/genre-writing-formulas.md:1-6]()

---

# Page: Glossary

# Glossary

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
- scripts/check-story-setup-deployment.sh
- skills/story-deslop/SKILL.md
- skills/story-deslop/references/anti-ai-writing.md
- skills/story-deslop/references/banned-words.md
- skills/story-long-analyze/SKILL.md
- skills/story-long-analyze/references/material-decomposition.md
- skills/story-long-analyze/references/output-templates.md
- skills/story-long-write/SKILL.md
- skills/story-long-write/references/anti-ai-writing.md
- skills/story-long-write/references/banned-words.md
- skills/story-review/SKILL.md
- skills/story-review/references/anti-ai-writing.md
- skills/story-review/references/banned-words.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/agent-references/anti-ai-writing.md
- skills/story-setup/references/agent-references/banned-words.md
- skills/story-setup/references/codex/agents/chapter-extractor.toml
- skills/story-setup/references/codex/agents/narrative-writer.toml
- skills/story-setup/references/opencode/agents/chapter-extractor.md
- skills/story-setup/references/opencode/agents/narrative-writer.md
- skills/story-setup/references/templates/agents/chapter-extractor.md
- skills/story-setup/references/templates/agents/narrative-writer.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-short-analyze/references/anti-ai-writing.md
- skills/story-short-analyze/references/banned-words.md
- skills/story-short-write/SKILL.md
- skills/story-short-write/references/banned-words.md
- skills/story/VERSION

</details>



This glossary defines technical terms, domain-specific concepts for Chinese web novels, and codebase-specific jargon used within the `oh-story-claudecode` system. It serves as a bridge between creative writing terminology and the underlying implementation logic.

## 1. System & Architecture Terms

Concepts related to the skill pack's infrastructure and cross-platform adaptation.

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Skill Pack** | The collection of 13 specialized capabilities for web novel creation, adaptable across multiple LLM CLI environments. | [README.md:3-7](), [.claude-plugin/marketplace.json:10-141]() |
| **Sentinel File** | The `.story-deployed` file in the project root that tracks the deployment state, versioning, and target CLI. | [skills/story-setup/SKILL.md:21-25](), [scripts/check-story-setup-deployment.sh:66-73]() |
| **Target CLI** | The specific AI environment (Claude Code, OpenCode, Codex, ZCode, OpenClaw, Reasonix) the system is currently adapted to. | [skills/story-setup/SKILL.md:25-65]() |
| **Solo/Direct Fallback** | A degraded execution mode used when specialized agents (e.g., `narrative-writer`) are missing or unsupported by the platform. | [skills/story-long-write/SKILL.md:13-15](), [skills/story-review/SKILL.md:44-49]() |
| **Agents Version** | A hard version gate (currently `25`) ensuring the project's deployed hooks and agents match the installed skill pack. | [README.md:19-23](), [skills/story-setup/SKILL.md:21-24]() |
| **CLI Bridge** | The `story_hook_cli.js` script that allows Bash-based hooks to execute shared Node.js logic for字数 (word count) and path validation. | [scripts/check-story-setup-deployment.sh:137-155]() |

**Sources:** [README.md](), [skills/story-setup/SKILL.md](), [scripts/check-story-setup-deployment.sh]()

---

## 2. Chinese Web Novel Domain Concepts

Specific terminology used in the Chinese web novel industry (网文) as implemented in the writing and analysis pipelines.

### 2.1 Narrative Structure
*   **Golden Three Chapters (黄金三章):** The critical first three chapters of a long-form novel that determine reader retention and platform signing. [skills/story-long-analyze/SKILL.md:118]()
*   **Hook (钩子):** A narrative device at the end of a chapter or scene designed to create suspense and ensure the reader continues to the next section. [skills/story-long-write/SKILL.md:129](), [skills/story-short-write/SKILL.md:24]()
*   **Beat/Plot Point (情节点):** The smallest unit of narrative action. The system enforces a minimum density of 10 beats per chapter. [skills/story-long-analyze/SKILL.md:119]()
*   **Payoff/Cool Point (爽点):** A moment of emotional release or character success, often following a period of suppressed tension (打脸/逆袭). [skills/story-long-write/SKILL.md:23](), [skills/story-short-write/SKILL.md:60]()
*   **Reader Contract (读者契约):** The implicit agreement between author and reader regarding genre expectations and progression speed. [skills/story-long-write/SKILL.md:25]()

### 2.2 Writing Craft
*   **De-Slop (去AI味):** The process of removing formulaic AI writing patterns, "literary" clichés, and overly explanatory prose. [skills/story-deslop/SKILL.md:9-11]()
*   **Show Don't Tell (心理外化):** Converting internal character thoughts into observable actions, physical reactions, or environmental interactions. [skills/story-deslop/SKILL.md:159](), [skills/story-setup/references/templates/agents/narrative-writer.md:99]()
*   **Three-Dimension Integration (三维度揉进):** A technique where "Event" (发生), "Perception" (感知), and "Reaction" (反应) are woven into a single continuous paragraph. [skills/story-setup/references/templates/agents/narrative-writer.md:112-118]()
*   **Depth-Limited Omniscience (深度限知):** A narrative perspective that strictly locks to the current POV character's senses and immediate thoughts. [skills/story-setup/references/templates/agents/narrative-writer.md:108]()

**Sources:** [skills/story-long-write/SKILL.md](), [skills/story-short-write/SKILL.md](), [skills/story-deslop/SKILL.md](), [skills/story-setup/references/templates/agents/narrative-writer.md]()

---

## 3. Data Entities & State Management

The file-based state management system that serves as the "source of truth" for the agents.

### Diagram: Natural Language Space to Code Entity Space (State)
This diagram maps abstract writing concepts to specific file entities managed by the system.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["World Rules"]
        B["Character Backstory"]
        C["Plot History"]
        D["Writing Style"]
    end

    subgraph "Code Entity Space (Files)"
        E["设定/世界观/背景设定.md"]
        F["设定/角色/{Name}.md"]
        G["追踪/_tracking-state.json"]
        H["设定/文风.md"]
        I["追踪/上下文.md"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    G --"Generates"--> I
```
**Sources:** [skills/story-long-write/SKILL.md:110-163](), [skills/story-setup/SKILL.md:79-89]()

### Key Data Structures
*   **`_tracking-state.json`**: The authoritative structured state for a long-form novel, tracking plot progress, character status, and foreshadowing. [skills/story-long-write/SKILL.md:155]()
*   **`上下文.md` (Context Card)**: A condensed, human-readable summary (max 12KB) derived from the tracking state, used to prime the writing agent. [skills/story-long-write/SKILL.md:156]()
*   **`_progress.md`**: Tracks the stages and chapter boundaries during the analysis pipeline (`story-long-analyze`). [skills/story-long-analyze/SKILL.md:103](), [skills/story-long-analyze/SKILL.md:127-135]()
*   **Author Memory (作者记忆)**: A cross-project persistence layer located in `.story/作者记忆/` that stores an author's stylistic preferences. [README.md:131](), [skills/story-long-write/SKILL.md:26]()

---

## 4. Agent Roles & Specialized Logic

The system utilizes seven specialized agents, each with a distinct system prompt and toolset.

### Diagram: Multi-Agent Orchestration
How the primary skills dispatch tasks to specialized sub-agents.

```mermaid
graph LR
    subgraph "Primary Skills (Entry Points)"
        SLW["/story-long-write"]
        SSW["/story-short-write"]
        SLA["/story-long-analyze"]
        SRV["/story-review"]
    end

    subgraph "Specialized Agents (Sub-Agents)"
        NW["narrative-writer"]
        SA["story-architect"]
        CD["character-designer"]
        CE["chapter-extractor"]
        CC["consistency-checker"]
    end

    SLW --"Writes Prose"--> NW
    SLW --"Builds Outline"--> SA
    SSW --"Designs Plot"--> SA
    SSW --"Creates Roles"--> CD
    SLA --"Extracts Data"--> CE
    SRV --"Adversarial Review"--> NW
    SRV --"Logic Check"--> CC
```
**Sources:** [skills/story-long-write/SKILL.md:13-15](), [skills/story-short-write/SKILL.md:15-17](), [skills/story-review/SKILL.md:37-47](), [skills/story-setup/references/templates/agents/narrative-writer.md]()

### Agent Definitions
*   **`narrative-writer`**: Expert in prose generation and de-slopping. Has access to `Bash` for word count validation. [skills/story-setup/references/templates/agents/narrative-writer.md:8-10]()
*   **`story-architect`**: Responsible for high-level structure, volume planning, and volume outlines (卷纲). [skills/story-short-write/SKILL.md:130-132]()
*   **`chapter-extractor`**: A high-throughput agent used in `story-long-analyze` to convert raw text into structured beats and summaries. [skills/story-long-analyze/SKILL.md:119]()
*   **`consistency-checker`**: Used in `story-review` to find contradictions in setting, timeline, and character logic. [skills/story-review/SKILL.md:40]()

---

## 5. The 7-Gate Anti-AI Framework

The `story-deslop` skill and `narrative-writer` agent use a tiered "Gate" system to identify and fix AI patterns.

| Gate | Target | Remediation Strategy |
|:---|:---|:---|
| **Gate A** | Banned Words | Replace high-frequency AI clichés (e.g., "命运的齿轮"). |
| **Gate B** | Formulaic Patterns | Break parallelism, remove "not-is" comparison sentences. |
| **Gate C** | Internalization | Convert abstract emotions into physical "Show Don't Tell" beats. |
| **Gate D** | Rhythm | Vary paragraph and sentence lengths; remove "telegraphic"碎句. |
| **Gate E** | Dialogue | Remove repetitive "said/asked" tags; add subtext. |
| **Gate F** | Ending | Remove "summary/uplifting" chapter endings. |
| **Gate G** | Narrator Intrusion | Remove "God-view" explanations or "little did he know" spoilers. |

**Sources:** [skills/story-deslop/SKILL.md:98-107](), [skills/story-deslop/SKILL.md:159-162](), [skills/story-setup/references/templates/agents/narrative-writer.md:154-165]()

---

## 6. Infrastructure & Automation Hooks

Scripts that enforce constraints during the development and writing lifecycle.

*   **`guard-outline-before-prose.sh`**: Prevents writing prose if the required outline files or tracking state are missing. [skills/story-setup/SKILL.md:82](), [CHANGELOG.md:25]()
*   **`check-prose-after-write.sh`**: Automatically runs quality checks (word count, AI patterns, outline copy detection) after an agent finishes a chapter. [skills/story-setup/SKILL.md:82](), [CHANGELOG.md:19]()
*   **`check-outline-copy.js`**: Detects if the prose has degenerated into simply transcribing the outline text (threshold: 15 consecutive matching characters). [CHANGELOG.md:23](), [CHANGELOG.md:37]()
*   **`check-ai-patterns.js`**: A static analysis tool that flags deterministic AI linguistic markers. [skills/story-deslop/SKILL.md:114-123]()
*   **`author_memory_commit.py`**: The CLI tool for querying and recording persistent author preferences. [skills/story-long-write/SKILL.md:26](), [skills/story-review/SKILL.md:96]()

**Sources:** [skills/story-setup/SKILL.md](), [CHANGELOG.md](), [scripts/check-story-setup-deployment.sh]()