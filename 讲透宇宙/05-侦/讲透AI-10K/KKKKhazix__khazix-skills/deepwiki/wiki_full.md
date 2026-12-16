# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



This page provides a technical guide for installing and integrating the `khazix-skills` repository into supported AI agents. It covers the underlying **Agent Skills** standard, distribution channels, and the data flow required to activate these skills in production environments.

## Purpose and Scope

The `khazix-skills` repository is a collection of structured instruction sets (Skills) and standalone Prompts designed to enhance AI agents with specialized capabilities like documentation synchronization, deep research, and stylistic writing [README.md:5-24]().

- **Skills**: Structured sets following the [Agent Skills](https://agentskills.io) standard, designed for automated installation into agents like Claude Code, Codex, OpenCode, and OpenClaw [README.md:23-23]().
- **Prompts**: Single-block text instructions for manual use in standard chat interfaces (ChatGPT, Gemini, etc.) [README.md:24-24]().

## Supported Agents & Platforms

The skills in this repository are cross-platform and compatible with several major agentic frameworks:

| Agent | Type | Compatibility |
| :--- | :--- | :--- |
| **Claude Code** | CLI Agent | Full support for URL-based installation [README.md:49-55](). |
| **Codex** | CLI/IDE Agent | Full support via `SKILL.md` manifests [README.md:23-23](). |
| **OpenCode** | IDE Extension | Supports the Agent Skills standard [README.md:16-16](). |
| **OpenClaw** | Desktop/CLI Agent | Full support [README.md:17-17](). |
| **Cline / Windsurf** | IDE Extension | Supported specifically by the `aihot` skill [README.md:195-195](). |

## Installation Methods

### 1. URL-Based Installation (Recommended)
Most modern agents support direct installation via a GitHub URL. This allows the agent to clone the specific subdirectory and register the skill automatically.

**Command Template:**
```text
Install this skill: https://github.com/KKKKhazix/khazix-skills/tree/main/<skill-name>
```
*Replace `<skill-name>` with `neat-freak`, `hv-analysis`, `khazix-writer`, or `aihot` [README.md:51-55]().*

### 2. Distribution Channels (Tessl & ClawHub)
The skills are also published on centralized registries for easier discovery and version management.

- **Tessl**: Provides a registry for skills. For example, `neat-freak` is available at `tessl.io/registry/khazix-skills/neat-freak` [README.md:98-98]().
- **ClawHub**: A distribution platform for OpenClaw-compatible skills [README.md:97-97]().

### 3. Shell-Based Installation (aihot specific)
For the `aihot` skill, a direct shell script is provided to bypass regional network restrictions and simplify setup:
```bash
curl -fsSL https://aihot.virxact.com/aihot-skill/install.sh | bash
```
[README.md:200-200]()

---

## Technical Architecture: Agent Skills Standard

The repository follows the **Agent Skills** standard. This standard bridges the gap between raw natural language instructions and the agent's internal execution logic by using a structured `SKILL.md` file as a manifest.

### Data Flow: Installation to Execution

The following diagram illustrates how an agent processes a skill installation request and maps it to internal commands.

**Diagram: Skill Ingestion and Activation Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Install neat-freak'"]
        Trigger["User Trigger: '/neat' or 'sync up'"]
    end

    subgraph "Code Entity Space (khazix-skills)"
        Repo["GitHub: KKKKhazix/khazix-skills"]
        Manifest["neat-freak/SKILL.md"]
        Logic["Skill Instruction Set"]
    end

    subgraph "Agent Internal Space"
        Parser["Skill Parser"]
        Registry["Local Skill Registry"]
        Executor["Command Dispatcher"]
    end

    User -->|URL Request| Parser
    Parser -->|Fetch| Repo
    Repo -->|Contains| Manifest
    Manifest -->|Defines Triggers| Registry
    Trigger -->|Match| Executor
    Executor -->|Execute| Logic
```
**Sources:** [README.md:49-55](), [README.md:88-93](), [README.en.md:23-24]()

---

## Integration Details: The Three-Layer Sync

A core concept in the `khazix-skills` installation (specifically for the `neat-freak` skill) is the reconciliation of three distinct data layers. When installed, the agent is instructed to maintain consistency across these layers to prevent "brain rot" (outdated context).

| Layer | File/Path Entity | Target Audience |
| :--- | :--- | :--- |
| **Agent Context** | `CLAUDE.md` / `AGENTS.md` | The active AI agent [README.md:80-80](). |
| **Project Docs** | `README.md` / `docs/` | Human collaborators [README.md:81-81](). |
| **Long-term Memory** | Agent-specific storage | The agent across different sessions [README.md:82-82](). |

### Entity Mapping: Natural Language to Files

This diagram bridges the user's intent to the specific file entities the skills interact with upon installation.

**Diagram: Entity Association Map**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Update["'Update project docs'"]
        Search["'Research competitors'"]
        Write["'Write article'"]
    end

    subgraph "Code Entities (Files & Paths)"
        CM["CLAUDE.md"]
        RM["README.md"]
        DOCS["docs/ subdirectory"]
        PDF["hv-analysis/md_to_pdf.py"]
        WRITER["khazix-writer/SKILL.md"]
    end

    Update --> CM
    Update --> RM
    Update --> DOCS
    Search --> PDF
    Write --> WRITER
```
**Sources:** [README.md:78-85](), [README.md:116-116](), [README.md:156-158]()

---

## Configuration and Exclusions

When installing these skills into a local repository, certain files generated by the installation or execution process should be excluded from version control to avoid noise.

The following patterns are defined in the repository's `.gitignore`:
- `*/tile.json`: Auto-generated by the Tessl publishing process [/.gitignore:11-11]().
- `.claude/settings.local.json`: Local agent configurations [/.gitignore:14-14]().
- `CLAUDE.md`: While the skill uses this file, local project-specific instructions are often kept out of public repos [/.gitignore:17-17]().

**Sources:**
- [README.md:5-24]()
- [README.md:47-57]()
- [README.md:78-85]()
- [README.md:97-98]()
- [README.md:195-203]()
- [README.en.md:23-24]()
- [/.gitignore:1-18]()

---

# Page: Repository Structure & Conventions

# Repository Structure & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



This page outlines the organizational principles of the `khazix-skills` repository. It defines how skills are structured, the standards used for agent interoperability, and the conventions for standalone prompts and repository maintenance.

## Directory Layout

The repository is organized into self-contained sub-directories, where each directory represents a specific "Skill" or a collection of "Prompts". This structure allows AI agents to install individual skills by targeting specific sub-paths [README.md:51-55]().

### Skill Sub-directories
Each skill (e.g., `neat-freak`, `hv-analysis`) follows a standard internal structure:
*   **`SKILL.md`**: The primary manifest and instruction set for the AI agent [README.md:100]().
*   **`references/`**: (Optional) Supplemental documentation, schemas, or templates that the skill requires during execution.
*   **Supporting Scripts**: (Optional) Python or Shell scripts used for heavy lifting (e.g., `md_to_pdf.py` in `hv-analysis`).

### Standalone Prompts
The `prompts/` directory contains Markdown files that are not meant for automated installation but for manual "copy-paste" usage in standard LLM interfaces like ChatGPT or Claude [README.md:210-225]().

### Repository Root
*   **`README.md`**: The main entry point containing the skill catalog and installation instructions [README.md:28-45]().
*   **`.gitignore`**: Defines exclusions for local agent configurations and auto-generated artifacts [.gitignore:1-18]().

## The SKILL.md Manifest

All skills in this repository adhere to the [Agent Skills](https://agentskills.io) open standard [README.md:12-17](). This ensures that the instructions can be parsed and executed by various agents including Claude Code, Codex, OpenCode, and OpenClaw [README.md:23]().

### Implementation Pattern
A `SKILL.md` typically contains:
1.  **Trigger Phrases**: Natural language commands that activate the skill (e.g., `/neat`, "sync up") [README.md:88-93]().
2.  **Persona/Role**: Defines the "voice" or "expert persona" the agent should adopt [README.md:142-144]().
3.  **Execution Protocol**: A step-by-step logic flow for the agent to follow.
4.  **Constraints**: Hard rules on what the agent must *not* do (e.g., avoiding corporate jargon in `khazix-writer`) [README.md:152-154]().

**Sources:** [README.md:1-100](), [README.en.md:1-100]()

## Data Flow & Installation

Skills are distributed via URL-based installation. When a user provides a GitHub sub-directory link, the agent clones the specific path and integrates the instructions into its runtime environment.

### Skill Installation Flow
The following diagram illustrates how a skill moves from the repository into an Agent's "Code Entity Space".

**Title: Skill Installation & Runtime Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (User)"
        U["User Command: 'Install https://github.com/.../neat-freak'"]
    end

    subgraph "Repository Space (GitHub)"
        R_DIR["/neat-freak/"]
        R_MD["SKILL.md (Manifest)"]
        R_REF["/references/ (Logic/Context)"]
    end

    subgraph "Agent Entity Space (Local Environment)"
        A_CORE["Agent Runtime"]
        A_MEM[".claude/settings.local.json"]
        A_SKILL["Installed Skill Logic"]
    end

    U -->|"Triggers Clone"| R_DIR
    R_DIR --> R_MD
    R_DIR --> R_REF
    R_MD -->|"Parsed by"| A_CORE
    A_CORE -->|"Updates"| A_MEM
    A_CORE -->|"Executes"| A_SKILL
```
**Sources:** [README.md:47-55](), [.gitignore:13-14]()

## Development Conventions

### .gitignore Exclusions
The repository maintains strict separation between public skill logic and local agent artifacts:
*   **`tile.json`**: Excluded as these are auto-generated by the Tessl publishing registry [.gitignore:10-11]().
*   **`CLAUDE.md`**: Excluded at the root to prevent internal project-specific instructions from leaking into the public repository [.gitignore:16-17]().
*   **`.claude/settings.local.json`**: Excluded to prevent leaking local environment configurations [.gitignore:13-14]().

### Documentation Syncing (neat-freak)
The `neat-freak` skill introduces a convention for maintaining "Knowledge Layers" within a project. It enforces synchronization between the code and three specific entities:

**Title: neat-freak Knowledge Layer Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CODE["Source Code Changes"]
    end

    subgraph "Documentation Entities"
        L1["CLAUDE.md / AGENTS.md (AI-Facing)"]
        L2["README / docs/ (Human-Facing)"]
        L3["Agent Memory (Cross-Session)"]
    end

    CODE -->|"Trigger /neat"| L1
    CODE -->|"Trigger /neat"| L2
    CODE -->|"Trigger /neat"| L3
```
**Sources:** [README.md:78-84](), [.gitignore:16-17]()

### Versioning and Distribution
Skills are indexed and versioned through external registries:
*   **ClawHub**: Standard distribution for OpenClaw [README.md:97]().
*   **Tessl**: Registry for standardized agent skills [README.md:98]().

**Sources:** [README.md:95-100](), [.gitignore:1-18]()

---

# Page: neat-freak: Documentation Sync Skill

# neat-freak: Documentation Sync Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neat-freak/SKILL.md](neat-freak/SKILL.md)

</details>



The `neat-freak` skill is a specialized knowledge-base maintenance protocol designed to prevent "brain rot" (documentation rot) in AI-assisted development environments. It functions as an end-of-session auditor that reconciles project documentation, agent memory, and the physical codebase to ensure the project remains clean, accurate, and ready for the next human or AI collaborator [neat-freak/SKILL.md:3-13]().

## Purpose and Philosophy

In AI-driven development, documentation and memory are the only bridges between sessions. If these artifacts contain stale information, subsequent agents will make decisions based on incorrect premises [neat-freak/SKILL.md:23-27]().

`neat-freak` enforces a "Knowledge Editor" persona rather than a "Logger." It prioritizes:
*   **Deletion over Addition**: Removing stale facts and temporary plans [neat-freak/SKILL.md:119-121]().
*   **Merging over Appending**: Updating existing rules instead of creating historical narratives [neat-freak/SKILL.md:120-120]().
*   **Strict Scoping**: Ensuring information is placed in the correct layer for the correct audience [neat-freak/SKILL.md:33-37]().

### The Three Knowledge Layers

The skill targets three distinct layers of project knowledge, each with unique stakeholders and failure costs.

| Layer | Location | Audience | Responsibility | Cost of Desync |
| :--- | :--- | :--- | :--- | :--- |
| **Agent Memory** | `~/.claude/.../memory/` or `AGENTS.md` | The Agent (Cross-session) | Preferences, non-obvious facts, cross-project refs | Agent forgets historical decisions |
| **Project Root** | `CLAUDE.md` / `AGENTS.md` | Current Project AI | Conventions, red lines, environment vars, route lists | AI takes inefficient paths or breaks rules |
| **Project Docs** | `docs/` + `README.md` | **Human Colleagues** / Future AI | Integration guides, architecture, API refs, runbooks | External systems/people cannot integrate |

**Sources:** [neat-freak/SKILL.md:33-41]()

## Trigger Commands

The skill must be triggered at dev milestones or when documentation conflicts are detected. Common triggers include:
*   **Explicit commands**: `/sync`, `/neat`, "sync up", "tidy up docs".
*   **Phase completion**: "this stage is done", "收尾", "整理一下".
*   **Handover signals**: "make it ready for a newcomer", "新人能直接上手".

**Sources:** [neat-freak/SKILL.md:6-13]()

## System Architecture & Entity Mapping

The following diagram illustrates how the `neat-freak` skill maps high-level "Natural Language Space" requirements to specific "Code Entity Space" files and directories across different agent platforms.

### Documentation Layer Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Memory"]
        B["Project Rules"]
        C["Public Documentation"]
    end

    subgraph "Code Entity Space (File System)"
        A --> M1["~/.claude/projects/.../memory/ (Claude Code)"]
        A --> M2["AGENTS.md (Codex/OpenCode)"]
        
        B --> R1["CLAUDE.md"]
        B --> R2["AGENTS.md"]
        
        C --> D1["docs/architecture.md"]
        C --> D2["docs/integration-guide.md"]
        C --> D3["README.md"]
    end
```
**Sources:** [neat-freak/SKILL.md:33-41](), [neat-freak/SKILL.md:82-90]()

### Knowledge Reconciliation Flow
This diagram shows how `neat-freak` bridges the gap between the code state and the documentation state.

```mermaid
graph LR
    subgraph "Code State"
        Code["Source Code & Routes"]
        Env["Environment Variables"]
        DB["Database Schema"]
    end

    subgraph "neat-freak Logic"
        Scan["Step 1: Inventory Scan"]
        Matrix["Step 2: Change Impact Matrix"]
    end

    subgraph "Documentation State"
        CM["CLAUDE.md (Rules)"]
        DOCS["docs/*.md (Guides)"]
        MEM["Agent Memory (Context)"]
    end

    Code -- "Verified by" --> Scan
    Env -- "Verified by" --> Scan
    DB -- "Verified by" --> Scan
    
    Scan --> Matrix
    Matrix -- "Update Rules" --> CM
    Matrix -- "Update Manuals" --> DOCS
    Matrix -- "Sync Context" --> MEM
```
**Sources:** [neat-freak/SKILL.md:78-110]()

## Child Pages

For detailed implementation details and reference tables, see the following child pages:

### [neat-freak Execution Protocol](#2.1)
Detailed walkthrough of the five-step sync pipeline:
1.  **Step 0: Size Constraints**: Anti-bloat check using `wc -l` to keep files under soft limits (e.g., `CLAUDE.md` < 300 lines) [neat-freak/SKILL.md:63-74]().
2.  **Step 1: Inventory Scan**: Mechanical enumeration of all memory and doc files [neat-freak/SKILL.md:78-93]().
3.  **Step 2: Change Identification**: Using the "Change Impact Matrix" to find documentation ripples [neat-freak/SKILL.md:95-110]().
4.  **Step 3: Modification Principles**: Guidelines for editing (e.g., Absolute Timestamps `YYYY-MM-DD`) [neat-freak/SKILL.md:111-137]().
5.  **Step 4 & 5: Self-Check & Summary**: Final verification against the checklist and outputting the change log [neat-freak/SKILL.md:138-180]().

### [neat-freak Reference: Sync Matrix & Agent Paths](#2.2)
Technical reference materials for the skill:
*   **Sync Matrix**: A mapping table of code changes (e.g., "New API Route") to required document updates (e.g., `integration-guide.md` + `architecture.md`) [neat-freak/SKILL.md:99-107]().
*   **Agent Paths**: Platform-specific file paths for memory and instruction files across Claude Code, Codex, OpenClaw, and OpenCode [neat-freak/SKILL.md:41-41]().

**Sources:** [neat-freak/SKILL.md:107-107](), [neat-freak/SKILL.md:41-41]()

---

# Page: neat-freak Execution Protocol

# neat-freak Execution Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neat-freak/SKILL.md](neat-freak/SKILL.md)
- [neat-freak/references/sync-matrix.md](neat-freak/references/sync-matrix.md)

</details>



The `neat-freak` skill is a documentation synchronization engine designed to prevent "brain rot" (documentation decay) in AI-assisted development. It enforces a rigorous five-step pipeline to reconcile project documents (`CLAUDE.md`, `README.md`, `docs/`) and agent memory against the current state of the codebase [neat-freak/SKILL.md:3-13]().

## Pipeline Overview: Natural Language to Code Entity Mapping

The following diagram illustrates how the `neat-freak` conceptual pipeline maps to specific files and directory structures within the agent's environment.

**Diagram: Pipeline-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S0["Step 0: Size Constraints"]
        S1["Step 1: Inventory Scan"]
        S2["Step 2: Change Identification"]
        S3["Step 3: Modification"]
        S4["Step 4: Self-Check"]
    end

    subgraph "Code Entity Space"
        CLAUDE["CLAUDE.md / AGENTS.md"]
        DOCS["docs/*.md"]
        MEM_DIR["~/.claude/projects/.../memory/"]
        MEM_IDX["MEMORY.md"]
        MATRIX["references/sync-matrix.md"]
        PATHS["references/agent-paths.md"]
    end

    S0 --> CLAUDE
    S1 --> PATHS
    S1 --> MEM_DIR
    S2 --> MATRIX
    S3 --> CLAUDE
    S3 --> DOCS
    S3 --> MEM_DIR
    S4 --> MEM_IDX
```
Sources: [neat-freak/SKILL.md:61-163](), [neat-freak/references/agent-paths.md:1-20]()

---

## Step 0: Size Constraints (Anti-Bloat)

Before any synchronization occurs, the system performs a "Size Health Check" using `wc -l` [neat-freak/SKILL.md:65-66](). Bloated documentation, particularly in `CLAUDE.md`, pushes critical rules out of the agent's context window [neat-freak/SKILL.md:74-75]().

| Target File | Soft Limit | Remediation Strategy |
| :--- | :--- | :--- |
| `CLAUDE.md` / `AGENTS.md` | ~300 lines / 15KB | Strip historical narratives; move detailed mechanics to `docs/` [neat-freak/SKILL.md:69](). |
| `MEMORY.md` (Index) | ~150 lines | Delete entries superseded by code or newer versions [neat-freak/SKILL.md:70](). |
| Single Memory File | ~100 lines | Split into atomic memories or delete incident post-mortems [neat-freak/SKILL.md:71](). |
| `docs/<file>.md` | ~1500 lines | Sub-divide into multiple files with a directory index [neat-freak/SKILL.md:72](). |

**Execution Rule**: Slimming down (removing bloat) must be completed before adding new information. These are distinct mental phases [neat-freak/SKILL.md:76-77]().

Sources: [neat-freak/SKILL.md:63-77]()

---

## Step 1: Inventory Scan

The agent must perform a mechanical enumeration of all potential knowledge locations. This step prevents "partial sync" where only the most obvious files are updated [neat-freak/SKILL.md:78-80]().

1.  **Locate Memory**: Consult `references/agent-paths.md` to find platform-specific memory paths (e.g., `~/.claude/projects/.../memory/` for Claude Code) [neat-freak/SKILL.md:82-84]().
2.  **Enumerate Docs**: Execute `ls <project-root>/docs/` and a `find` command to catch stray `.md` files outside the standard directories [neat-freak/SKILL.md:87-88]().
3.  **Context Review**: Read the current session history and global configs (e.g., `~/.claude/CLAUDE.md`) [neat-freak/SKILL.md:90-91]().

**Diagram: Step 1 Data Flow**
```mermaid
graph LR
    subgraph "FileSystem"
        ROOT["Project Root"]
        DOC_DIR["/docs/*.md"]
        MEM_STORE["Memory Store"]
    end

    subgraph "Scan Logic"
        LS_CMD["ls / find"]
        PATH_REF["agent-paths.md"]
    end

    PATH_REF --> LS_CMD
    LS_CMD --> ROOT
    LS_CMD --> DOC_DIR
    LS_CMD --> MEM_STORE
    ROOT --> LIST["File Inventory List"]
    DOC_DIR --> LIST
    MEM_STORE --> LIST
```
Sources: [neat-freak/SKILL.md:78-94](), [neat-freak/references/agent-paths.md:1-10]()

---

## Step 2: Change Identification (The Matrix)

`neat-freak` uses the **Change Impact Matrix** to map code-level changes to documentation layers. It categorizes changes by their audience: Agent (Memory), Current AI (CLAUDE.md), or Humans/Downstream Systems (docs/README) [neat-freak/SKILL.md:33-37]().

### The Change Impact Matrix (Summary)

| Code Event | Documentation Target |
| :--- | :--- |
| New API / Route | `CLAUDE.md` (List), `docs/integration-guide.md`, `docs/architecture.md` [neat-freak/references/sync-matrix.md:25](). |
| Env Var Change | `CLAUDE.md` (Table), `docs/operator-runbook.md`, Downstream `integration-guide.md` [neat-freak/references/sync-matrix.md:26](). |
| DB Schema Update | `CLAUDE.md`, `docs/architecture.md` (Data Model) [neat-freak/references/sync-matrix.md:27](). |
| Cross-Project Change | Update docs in **both** upstream and downstream projects [neat-freak/SKILL.md:109](). |

Sources: [neat-freak/SKILL.md:95-110](), [neat-freak/references/sync-matrix.md:21-33]()

---

## Step 3: Modification Principles

Modifications must be actual file edits, not just descriptions of intended changes [neat-freak/SKILL.md:111-113]().

*   **Delete > Add**: If `CLAUDE.md` grows by more than 30 lines, it is likely being used as a changelog (a "red flag") [neat-freak/SKILL.md:119]().
*   **Merge > Append**: Update existing entries rather than appending new blocks. Use `grep` to check for existing keywords before adding [neat-freak/SKILL.md:120]().
*   **Absolute Timestamps**: Never use relative terms like "today" or "recently." Use ISO dates (e.g., `2026-04-29`) [neat-freak/SKILL.md:123]().
*   **Stability Rule**: Historical narratives ("Feature X launched") that have been stable for ≥ 7 days should be integrated into the project overview or deleted [neat-freak/references/sync-matrix.md:13]().

Sources: [neat-freak/SKILL.md:111-137](), [neat-freak/references/sync-matrix.md:5-20]()

---

## Step 4: Self-Check Checklist

The agent must verify the following before concluding the session [neat-freak/SKILL.md:138-141]():

- [ ] **Anti-Bloat**: `CLAUDE.md` net growth ≤ 30 lines [neat-freak/SKILL.md:143]().
- [ ] **No Narratives**: No blockquotes starting with "As of [Date]..." [neat-freak/SKILL.md:144]().
- [ ] **Pointer Integrity**: All links in `MEMORY.md` point to existing files [neat-freak/SKILL.md:150]().
- [ ] **Verification**: Commands, paths, and env vars mentioned in `CLAUDE.md` actually exist in the code [neat-freak/SKILL.md:153]().
- [ ] **Cross-Project**: If an upstream API changed, downstream docs were updated [neat-freak/SKILL.md:158]().
- [ ] **Time Hygiene**: `grep` for "today/yesterday/recently" returns zero results [neat-freak/SKILL.md:159]().

Sources: [neat-freak/SKILL.md:138-161]()

---

## Step 5: Change Summary Output

The final output is a structured summary of all modifications, grouped by category and project [neat-freak/SKILL.md:163-165]().

```markdown
## 同步完成 (Sync Complete)

### 记忆变更 (Memory Changes)
- Updated: [File] (Reason)
- Deleted: [File] (Reason)

### 文档变更 (Doc Changes)
- <Project A>/CLAUDE.md — Updated env var table
- <Project A>/docs/architecture.md — Added sequence diagram for X
- <Project B>/docs/integration.md — Updated upstream API endpoint
```
Sources: [neat-freak/SKILL.md:167-180]()

---

# Page: neat-freak Reference: Sync Matrix & Agent Paths

# neat-freak Reference: Sync Matrix & Agent Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [neat-freak/references/agent-paths.md](neat-freak/references/agent-paths.md)
- [neat-freak/references/sync-matrix.md](neat-freak/references/sync-matrix.md)

</details>



This reference page provides the technical specifications for the `neat-freak` skill's decision-making engine and environment mapping. It details the **Change Impact Matrix** used to identify documentation drift and the **Agent Paths** registry for cross-platform memory management.

## Change Impact Matrix

The Change Impact Matrix is the core logic used during **Step 2 (Change Identification)** of the `neat-freak` execution protocol. It defines the mapping between code-level entities and the documentation artifacts that must be synchronized to prevent "brain rot."

### Code-to-Doc Mapping

When a code entity is modified, the following documentation files must be updated to maintain a "source of truth" status:

| Code Event | Target Documentation Files |
| :--- | :--- |
| **New API / Route** | Root Markdown Route List, `docs/integration-guide.md` (API Table), `docs/architecture.md` (Routes section) |
| **Env Var Change** | Root Markdown Env Table, `docs/operator-runbook.md` (Env section), `docs/integration-guide.md` |
| **DB Schema Change** | Root Markdown DB Table, `docs/architecture.md` (Data Model) |
| **User Flow Change** | Root Markdown User Flow, `README.md` (CLI examples), `docs/handoff.md` (What Exists Today) |
| **Infrastructure Change** | `docs/operator-runbook.md`, Root Markdown Deployment section |
| **Term/Naming Change** | `docs/integration-guide.md` (Glossary), Global search and replace |

**Sources:** [neat-freak/references/sync-matrix.md:21-33]()

### The 7-Day Stability Rule & Anti-Patterns

To prevent documentation bloat, `neat-freak` enforces a "delete-first" policy for transient information.

1.  **7-Day Rule**: Narrative descriptions of "new features" that have been stable for $\ge 7$ days must be integrated into the main project overview or deleted from `CLAUDE.md`/`AGENTS.md` [neat-freak/references/sync-matrix.md:13-13]().
2.  **Absolute Timestamps**: Relative time references (e.g., "today", "recently") must be converted to absolute ISO dates (e.g., `2026-04-29`) [neat-freak/references/sync-matrix.md:39-39]().
3.  **Redline Rules**: Incident post-mortems should be distilled into a single "Redline Rule" (Rule + Why + How) of $\le 30$ lines rather than keeping full logs in memory [neat-freak/references/sync-matrix.md:14-16]().

### Cross-Project Impact Logic

The matrix identifies high-risk scenarios where upstream changes necessitate downstream updates:
*   **Upstream API $\rightarrow$ Downstream SDK**: Protocol changes must align on both sides [neat-freak/references/sync-matrix.md:49-49]().
*   **Auth Provider Change**: Requires updates to all consumer `integration-guide.md` files [neat-freak/references/sync-matrix.md:51-51]().
*   **Shared Infrastructure**: Version upgrades must be reflected in the `operator-runbook.md` of all dependent projects [neat-freak/references/sync-matrix.md:52-52]().

**Sources:** [neat-freak/references/sync-matrix.md:1-66]()

---

## Agent Paths & Memory Systems

`neat-freak` operates across multiple AI agent platforms. Each platform has a specific filesystem hierarchy for instructions, memory, and skills.

### Platform Path Registry

| Agent | Global Instructions | Project Instructions | Memory Location |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/CLAUDE.md` | `CLAUDE.md` | `~/.claude/projects/<id>/memory/` |
| **OpenAI Codex** | `~/.codex/AGENTS.md` | `AGENTS.md` | N/A (Inline in `AGENTS.md`) |
| **OpenClaw** | N/A | `CLAUDE.md` / `AGENTS.md` | N/A (Project Markdown) |
| **OpenCode** | `~/.config/opencode/` | `.opencode/` | Scans Claude/Codex paths |

**Sources:** [neat-freak/references/agent-paths.md:5-51]()

### Data Flow: Code Change to Multi-Agent Sync

The following diagram illustrates how a code-level change (e.g., a new route) propagates through the `neat-freak` logic to update specific agent memory files across different platforms.

**Diagram: Code Entity to Agent Path Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["New Route / API"] --> B["Route List"]
        A --> C["integration-guide.md"]
    end

    subgraph "neat-freak Logic"
        D["sync-matrix.md Reference"]
        B & C --> D
        D --> E["Identify Target Paths"]
    end

    subgraph "Agent Path Space"
        E --> F["~/.claude/projects/.../memory/MEMORY.md"]
        E --> G["AGENTS.md (Codex)"]
        E --> H[".openclaw/skills/ (OpenClaw)"]
        E --> I["~/.config/opencode/ (OpenCode)"]
    end

    style A stroke-width:2px
    style D stroke-dasharray: 5 5
```
**Sources:** [neat-freak/references/sync-matrix.md:21-25](), [neat-freak/references/agent-paths.md:7-49]()

### Cross-Platform Coexistence Strategies

When a repository is shared by users of different agents (e.g., Claude Code and Codex), `neat-freak` implements the following coexistence strategies:
1.  **Symlinking**: The root `CLAUDE.md` and `AGENTS.md` can be symlinked to the same source file [neat-freak/references/agent-paths.md:66-66]().
2.  **Pointer Files**: One file acts as the primary content holder, while the other contains a single line: `See CLAUDE.md` [neat-freak/references/agent-paths.md:67-67]().
3.  **Neutral Zones**: `docs/` and `README.md` are treated as platform-neutral and are never duplicated [neat-freak/references/agent-paths.md:68-68]().

### OpenClaw Loading Hierarchy

OpenClaw employs a specific priority system for skill loading that `neat-freak` must respect during installation and synchronization:

**Diagram: OpenClaw Skill Resolution Order**
```mermaid
graph TD
    subgraph "Priority Levels"
        P1["1. Workspace skills/"]
        P2["2. Project .openclaw/skills/"]
        P3["3. Personal ~/.openclaw/skills/"]
        P4["4. Managed/Bundled Dirs"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> P4

    subgraph "neat-freak Application"
        S["SKILL.md"]
        P1 -- "High Priority Override" --> S
        P3 -- "Default Install" --> S
    end
```
**Sources:** [neat-freak/references/agent-paths.md:32-38]()

### Memory Implementation Details

*   **Claude Code Memory**: Uses YAML frontmatter containing `name`, `description`, and `type` (user, feedback, project, or reference) [neat-freak/references/agent-paths.md:15-15]().
*   **Codex/OpenClaw Memory**: These platforms lack a dedicated memory indexing system. `neat-freak` synchronizes "Project Facts" directly into the `AGENTS.md` or `CLAUDE.md` files [neat-freak/references/agent-paths.md:26-26](), [neat-freak/references/agent-paths.md:40-40]().
*   **OpenCode Interoperability**: OpenCode scans `~/.claude/skills/` and `~/.codex/skills/` automatically, allowing for a single installation to serve three different agents [neat-freak/references/agent-paths.md:48-51]().

**Sources:** [neat-freak/references/agent-paths.md:1-69]()

---

# Page: hv-analysis: Horizontal-Vertical Research Skill

# hv-analysis: Horizontal-Vertical Research Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hv-analysis/SKILL.md](hv-analysis/SKILL.md)

</details>



The `hv-analysis` skill implements a dual-axis research methodology designed by Digital Life Khazix. It combines diachronic (vertical/historical) and synchronic (horizontal/competitive) analysis to produce deep, narrative-driven research reports. The skill automates the transition from raw information gathering via sub-agents to a polished, professional PDF output.

## System Overview

The `hv-analysis` skill is triggered by phrases indicating a need for deep investigation, such as "深度研究" (deep research), "横纵分析" (horizontal-vertical analysis), or "帮我摸清楚" (help me figure this out) [`hv-analysis/SKILL.md:6-7`](). It is specifically designed for products, companies, concepts, or public figures, rather than simple dictionary definitions [`hv-analysis/SKILL.md:8-30`]().

### Research Architecture: Natural Language to Code Execution

The following diagram illustrates how a natural language research request is orchestrated through the system's sub-agent logic and specialized tools.

**Research Orchestration Flow**
```mermaid
graph TD
    User["User Request ('Research Hermes Agent')"] --> Trigger["SKILL.md Trigger Logic"]
    Trigger --> SubAgents["Sub-Agent Orchestration"]
    
    subgraph "Information Gathering Space"
        SubAgents --> SA1["Sub-Agent 1: Vertical Data"]
        SubAgents --> SA2["Sub-Agent 2: Horizontal Data"]
        SubAgents --> SA3["Sub-Agent 3: Context/Community"]
        
        SA1 & SA2 & SA3 --> WebSearch["WebSearch Tool"]
        SA1 & SA2 & SA3 --> WebFetch["WebFetch Tool"]
        SA1 & SA2 & SA3 --> ArXiv["ArXiv API (export.arxiv.org)"]
    end

    subgraph "Analysis & Synthesis"
        SA1 --> Vertical["Vertical Analysis (Diachronic)"]
        SA2 --> Horizontal["Horizontal Analysis (Synchronic)"]
        Vertical & Horizontal --> Synthesis["Cross-Sectional Synthesis"]
    end

    Synthesis --> PDFPipeline["md_to_pdf.py Pipeline"]
    PDFPipeline --> FinalPDF["Final Research Report (PDF)"]
```
**Sources:** [`hv-analysis/SKILL.md:40-61`](), [`hv-analysis/scripts/md_to_pdf.py:1-20`]()

---

## Core Methodology

The skill follows a four-stage research pipeline defined in the `SKILL.md` manifest:

1.  **Information Gathering**: Utilizes parallel sub-agents to maximize breadth. It prioritizes primary sources (official blogs, GitHub releases, SEC filings) over secondary ones [`hv-analysis/SKILL.md:40-74`]().
2.  **Vertical Analysis (Diachronic)**: A longitudinal study (6,000–15,000 words) tracing the subject's lifecycle, from origin and "path-dependency" decisions to current phase divisions [`hv-analysis/SKILL.md:86-104`]().
3.  **Horizontal Analysis (Synchronic)**: A cross-sectional comparison (3,000–10,000 words) against competitors, analyzing ecological niches and user sentiment [`hv-analysis/SKILL.md:108-136`]().
4.  **Cross-Sectional Synthesis**: The "Intersection Insight" where historical decisions are linked to current competitive advantages, culminating in three future scenarios (Optimistic, Dangerous, Most Likely) [`hv-analysis/SKILL.md:140-154`]().

For a deep dive into the research phases and the JSON schema governing this structure, see **[hv-analysis Methodology & Schema](#3.1)**.

---

## PDF Report Pipeline

A distinguishing feature of this skill is the automated conversion of Markdown research into a high-quality PDF. This is handled by a dedicated Python script using the WeasyPrint engine.

### Markdown to PDF Transformation

The transformation bridges the gap between raw text content and a styled document using a predefined CSS template.

**Document Processing Pipeline**
```mermaid
graph LR
    MD["Markdown Content (*.md)"] --> Metadata["Metadata Extraction (Title/Author)"]
    Metadata --> HTML["Intermediate HTML (jinja2/markdown)"]
    
    subgraph "Styling Engine"
        CSS["CSS_TEMPLATE (A4, Fonts, Colors)"] --> HTML
    end
    
    HTML --> WeasyPrint["WeasyPrint Renderer"]
    WeasyPrint --> PDF["Output Research Report (*.pdf)"]
```
**Sources:** [`hv-analysis/scripts/md_to_pdf.py:112-255`](), [`hv-analysis/SKILL.md:205-231`]()

### Key Pipeline Components:
*   **`md_to_pdf.py`**: The CLI tool that accepts a Markdown file and produces a PDF [`hv-analysis/scripts/md_to_pdf.py:348-360`]().
*   **`CSS_TEMPLATE`**: Defines the visual identity, including deep blue headers (`#1a5276`), zebra-striped tables, and CJK font fallbacks for Chinese character support [`hv-analysis/scripts/md_to_pdf.py:112-255`]().
*   **Layout Specifications**: Standardized A4 margins, automatic cover page generation, and header/footer logic for professional pagination [`hv-analysis/SKILL.md:219-232`]().

For technical details on the conversion script and styling options, see **[hv-analysis PDF Report Pipeline](#3.2)**.

---

## Child Pages

| Page | Description |
| :--- | :--- |
| **[hv-analysis Methodology & Schema](#3.1)** | Detailed breakdown of the four research stages, ArXiv integration, and the `schema.json` document structure. |
| **[hv-analysis PDF Report Pipeline](#3.2)** | Technical documentation for `md_to_pdf.py`, including environment setup, CSS styling rules, and CLI usage. |

**Sources:** [`hv-analysis/SKILL.md:1-18`](), [`hv-analysis/scripts/md_to_pdf.py:1-20`]()

---

# Page: hv-analysis Methodology & Schema

# hv-analysis Methodology & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hv-analysis/SKILL.md](hv-analysis/SKILL.md)
- [hv-analysis/references/schema.json](hv-analysis/references/schema.json)

</details>



The `hv-analysis` skill implements a dual-axis research methodology—Horizontal-Vertical Analysis—designed to provide deep, systematic insights into products, companies, technologies, or concepts [hv-analysis/SKILL.md:4-7](). This page details the four-stage research pipeline and the underlying JSON schema that structures the resulting data.

## 1. Research Pipeline Overview

The research process is orchestrated through a four-stage pipeline that transitions from raw information gathering to high-level synthesis [hv-analysis/SKILL.md:36-156]().

### Data Flow & Agent Orchestration

The system utilizes sub-agents to parallelize information gathering, ensuring both historical depth and competitive breadth [hv-analysis/SKILL.md:40-47]().

**Research Orchestration Logic**

```mermaid
graph TD
    subgraph "Stage 1: Information Gathering"
        A["User Input"] --> B["Orchestrator Agent"]
        B --> C1["Sub-Agent 1: Vertical (History)"]
        B --> C2["Sub-Agent 2: Horizontal (Market)"]
        B --> C3["Sub-Agent 3: Context (Social/Technical)"]
        
        C1 --> D["WebSearch / WebFetch / ArXiv API"]
        C2 --> D
        C3 --> D
    end

    subgraph "Stage 2 & 3: Analysis Axis"
        D --> E["Vertical Analysis (Diachronic)"]
        D --> F["Horizontal Analysis (Synchronic)"]
    end

    subgraph "Stage 4: Synthesis"
        E --> G["Cross-sectional Synthesis"]
        F --> G
        G --> H["schema.json Validation"]
        H --> I["Final Markdown Report"]
    end
    
    style B stroke-dasharray: 5 5
    style G font-weight:bold
```
**Sources:** [hv-analysis/SKILL.md:36-62](), [hv-analysis/references/schema.json:1-15]()

---

## 2. Information Gathering (Stage 1)

The quality of the analysis is dependent on the richness of the input data. The skill enforces a "search-first" policy, prohibiting reliance on pre-trained knowledge alone [hv-analysis/SKILL.md:38-39]().

### Tools and APIs
- **WebSearch/WebFetch**: Used to discover and extract content from URLs [hv-analysis/SKILL.md:53-56]().
- **ArXiv API**: Mandatory for technical or academic subjects. It uses a specific query structure: `https://export.arxiv.org/api/query?search_query=all:KW1+AND+all:KW2` [hv-analysis/SKILL.md:59-60]().
- **Source Prioritization**: Official blogs and GitHub release notes are prioritized over secondary media reports [hv-analysis/SKILL.md:67-74]().

**Sources:** [hv-analysis/SKILL.md:52-74]()

---

## 3. Vertical & Horizontal Methodology (Stages 2 & 3)

### Vertical Analysis (Diachronic)
This stage focuses on the **lifecycle narrative**. It moves beyond a simple timeline to identify the "Decision Logic" behind key pivots [hv-analysis/SKILL.md:86-100]().
- **Path Dependency**: Identifying "locking decisions" that restricted future options [hv-analysis/references/schema.json:59-63]().
- **Phase Division**: Segmenting history into eras (e.g., Germination, Rapid Growth, Transformation) based on core contradictions [hv-analysis/references/schema.json:47-57]().

### Horizontal Analysis (Synchronic)
This stage captures a **time-slice** of the current competitive landscape [hv-analysis/SKILL.md:108-110]().
- **Dimension Comparison Matrix**: A structured evaluation of the subject against 3-5 competitors across dimensions like technical route, business model, and user sentiment [hv-analysis/references/schema.json:116-129]().
- **Ecological Niche**: Determining if the subject is a market leader, a niche player, or a direct challenger [hv-analysis/SKILL.md:130-132]().

**Sources:** [hv-analysis/SKILL.md:86-136](), [hv-analysis/references/schema.json:18-137]()

---

## 4. Cross-sectional Synthesis (Stage 4)

The "Intersection Insight" is the core value proposition. It maps historical causes to current competitive effects [hv-analysis/SKILL.md:140-142]().

| Synthesis Component | Description | Schema Mapping |
|:---|:---|:---|
| **Historical Rooting** | How past decisions created current advantages/disadvantages | `历史如何塑造了当下的竞争位置` [hv-analysis/references/schema.json:142]() |
| **Comparative Trajectories** | Comparing the subject's origin story with competitors' origins | `竞品的纵向对比` [hv-analysis/references/schema.json:143]() |
| **Future Scenarios** | Three distinct scripts: Most Likely, Most Dangerous, and Most Optimistic | `未来推演` [hv-analysis/references/schema.json:146-152]() |

**Sources:** [hv-analysis/SKILL.md:140-154](), [hv-analysis/references/schema.json:139-153]()

---

## 5. The Schema Structure

The research is governed by `hv-analysis/references/schema.json`. This schema ensures that the AI's output is structured and comprehensive, acting as a template for the final Markdown report.

**Code-to-Schema Mapping**

```mermaid
classDiagram
    class ResearchSchema {
        +Meta meta
        +VerticalAnalysis 纵轴_生命历程
        +HorizontalAnalysis 横轴_竞争对比
        +CrossSynthesis 横纵交叉_洞察
    }

    class VerticalAnalysis {
        +Origin 起源
        +Timeline 关键节点时间线
        +Phases 阶段划分
        +PathDependency 路径依赖分析
    }

    class HorizontalAnalysis {
        +SubjectProfile 研究对象画像
        +CompetitorList 竞品列表
        +DimensionMatrix 维度对比矩阵
        +MarketJudgment 竞争格局判断
    }

    ResearchSchema *-- VerticalAnalysis
    ResearchSchema *-- HorizontalAnalysis
```

### Key Schema Entities
- **meta**: Tracks research metadata like "Research Motivation" and "Domain" [hv-analysis/references/schema.json:6-15]().
- **纵轴_生命历程 (Vertical)**: Contains the `种子事件` (Seed Event) and `锁定性决策` (Lock-in Decisions) [hv-analysis/references/schema.json:32,60]().
- **横轴_竞争对比 (Horizontal)**: Includes `用户口碑` (User Reputation) and `威胁程度` (Threat Level) for competitors [hv-analysis/references/schema.json:86,111]().
- **横纵交叉_洞察 (Synthesis)**: The final analytical layer providing the `未来推演` (Future Deduction) [hv-analysis/references/schema.json:146]().

**Sources:** [hv-analysis/references/schema.json:1-162]()

---

# Page: hv-analysis PDF Report Pipeline

# hv-analysis PDF Report Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hv-analysis/scripts/md_to_pdf.py](hv-analysis/scripts/md_to_pdf.py)

</details>



The `hv-analysis` skill includes a dedicated transformation pipeline to convert research outputs from Markdown into professional-grade PDF reports. This pipeline is primarily managed by the `md_to_pdf.py` script, which handles document styling, metadata extraction, and multi-stage rendering.

### Pipeline Architecture

The transformation process follows a linear flow from raw Markdown to a styled HTML intermediate, culminating in a PDF document rendered via WeasyPrint.

#### Transformation Flow
1.  **Markdown Parsing**: The script reads the input `.md` file and utilizes the `markdown` library with extensions for tables and fenced code blocks [hv-analysis/scripts/md_to_pdf.py:209-213]().
2.  **Metadata Extraction**: The script scans the Markdown content for specific research metadata (e.g., "研究时间", "所属领域") to populate the report cover [hv-analysis/scripts/md_to_pdf.py:264-269]().
3.  **HTML Synthesis**: The `md_to_html` function combines the parsed body with a CSS template and a generated cover page [hv-analysis/scripts/md_to_pdf.py:204-249]().
4.  **PDF Rendering**: The synthesized HTML is passed to `weasyprint.HTML` to generate the final A4 PDF [hv-analysis/scripts/md_to_pdf.py:280-281]().

#### System Entity Mapping
The following diagram maps the logical pipeline stages to the specific code entities in `md_to_pdf.py`.

**Pipeline Logic to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Markdown Source"]
        Style["Visual Identity (CSS)"]
        Artifact["Final PDF Report"]
    end

    subgraph "Code Entity Space (md_to_pdf.py)"
        Main["main() function"]
        MD2HTML["md_to_html()"]
        CSS["CSS_TEMPLATE"]
        WP["weasyprint.HTML.write_pdf()"]
    end

    Input -->|Read| Main
    Main -->|Extract Meta| MD2HTML
    Style -->|Inject| CSS
    CSS -->|Apply| MD2HTML
    MD2HTML -->|Generate| WP
    WP -->|Output| Artifact
```
Sources: [hv-analysis/scripts/md_to_pdf.py:16-201](), [hv-analysis/scripts/md_to_pdf.py:204-250](), [hv-analysis/scripts/md_to_pdf.py:252-287]()

---

### CLI Interface & Usage

The script provides a command-line interface for manual or automated report generation.

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `input` | Path to the source Markdown file | (Required) |
| `output` | Path for the generated PDF | (Required) |
| `--title` | Custom report title for the cover | "横纵分析报告" |
| `--author` | Author name displayed on cover | "数字生命卡兹克" |

**Execution Example:**
```bash
python md_to_pdf.py research_result.md final_report.pdf --title "AI Industry Analysis"
```
Sources: [hv-analysis/scripts/md_to_pdf.py:253-258]()

---

### Styling and Layout (CSS_TEMPLATE)

The visual presentation is governed by `CSS_TEMPLATE`, which defines an A4 layout optimized for professional research reports.

#### Key Styling Features
*   **Typography**: Uses `Droid Sans Fallback` as the primary font to ensure CJK (Chinese, Japanese, Korean) characters render correctly [hv-analysis/scripts/md_to_pdf.py:46]().
*   **Page Layout**:
    *   Standard A4 size with 25mm top margin [hv-analysis/scripts/md_to_pdf.py:18-19]().
    *   Dynamic headers containing the report title [hv-analysis/scripts/md_to_pdf.py:21-28]().
    *   Footers with page counters (e.g., "第 1 页") [hv-analysis/scripts/md_to_pdf.py:30-37]().
*   **Color Palette**:
    *   **Primary Blue (`#1a5276`)**: Used for the cover title, H1 borders, and table headers [hv-analysis/scripts/md_to_pdf.py:61, 90, 166]().
    *   **Secondary Green (`#1e8449`)**: Used for H2 section headers [hv-analysis/scripts/md_to_pdf.py:98]().
    *   **Code Red (`#c0392b`)**: Used for inline code snippets [hv-analysis/scripts/md_to_pdf.py:152]().

#### Structural Elements
The script automatically generates a **Cover Page** (`.cover`) that includes the title, subtitle, metadata (research time/field), and a divider [hv-analysis/scripts/md_to_pdf.py:54-81](). It also enforces a page break after the cover and before every H1 header to maintain clear section boundaries [hv-analysis/scripts/md_to_pdf.py:55, 91]().

Sources: [hv-analysis/scripts/md_to_pdf.py:16-201](), [hv-analysis/scripts/md_to_pdf.py:227-235]()

---

### Data Extraction and Processing

The script performs lightweight NLP-style extraction to populate the report's front matter without requiring a separate configuration file.

**Metadata Extraction Logic**
```mermaid
graph TD
    subgraph "md_to_pdf.py: main()"
        S1["Read md_text"]
        S2["Split by line"]
        S3{"Match Keywords?"}
        S4["Store in meta_line"]
    end

    subgraph "Keywords (stripped)"
        K1["研究时间"]
        K2["所属领域"]
        K3["研究对象类型"]
    end

    S1 --> S2
    S2 --> S3
    K1 -.-> S3
    K2 -.-> S3
    K3 -.-> S3
    S3 -- Yes --> S4
    S3 -- No --> S2
```

**Implementation Details:**
*   **Title Handling**: The script extracts the first `<h1>` tag from the Markdown body to use as the main report title on the cover, then removes it from the body to avoid duplication [hv-analysis/scripts/md_to_pdf.py:216-221]().
*   **Artifact Generation**: During execution, the script saves an intermediate `.html` file (e.g., `output.html`) alongside the PDF to facilitate debugging of layout issues [hv-analysis/scripts/md_to_pdf.py:274-277]().

Sources: [hv-analysis/scripts/md_to_pdf.py:216-221](), [hv-analysis/scripts/md_to_pdf.py:263-277]()

---

# Page: khazix-writer: Long-Form Writing Skill

# khazix-writer: Long-Form Writing Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)

</details>



The `khazix-writer` skill is designed to transform raw inputs—such as PDFs, interview transcripts, news links, or product briefs—into long-form articles that embody the "Digital Life Khazix" (数字生命卡兹克) persona. It is a specialized content production engine optimized for the WeChat Official Account ecosystem, focusing on high-quality human-AI collaboration rather than simple automated generation.

## The Khazix Persona: "Digital Life Khazix"

The core of this skill is the Khazix persona, defined as a seasoned AI industry veteran who speaks as a "knowledgeable ordinary person" [khazix-writer/SKILL.md:14-16](). The writing style avoids corporate jargon and academic stiffness, opting instead for "living person" (活人感) authenticity [khazix-writer/SKILL.md:24-25]().

### Core Values
*   **Persistent Curiosity:** Approaching new technology with excitement rather than fear [khazix-writer/SKILL.md:22-22]().
*   **Radical Sincerity:** Admitting ignorance or product flaws openly to build reader trust [khazix-writer/SKILL.md:26-27]().
*   **First-Hand Experience:** Prioritizing personal anecdotes and "boots-on-the-ground" testing over abstract commentary [khazix-writer/SKILL.md:119-120]().

## Human-AI Collaboration Model

The skill operates on a specific division of labor. AI handles background research, structural suggestions, and drafting based on specific angles, while the human provides the "soul"—the core creative angle, emotional resonance, and unique personal experiences [khazix-writer/SKILL.md:47-71]().

### The Collaboration Pipeline

The following diagram illustrates the workflow between the User (Human) and the `khazix-writer` skill entities.

**Diagram: khazix-writer Collaborative Workflow**
```mermaid
graph TD
    subgraph "Human Space (Input & Intuition)"
        A["User Input (PDF/Link/Transcript)"] --> B["Core Creative Angle"]
        B --> C["Personal Experience/Emotion"]
    end

    subgraph "khazix-writer Entity Space"
        D["SKILL.md (Persona & Rules)"]
        E["HKR_Quality_Check (H/K/R)"]
        F["Article_Archetype_Selection"]
        G["Drafting_Engine"]
    end

    C --> E
    E --> F
    F --> G
    D -.-> G

    subgraph "Output & Refinement"
        G --> H["Self_Inspection_System (L1-L4)"]
        H --> I["Final Article Output"]
    end
```
Sources: [khazix-writer/SKILL.md:30-83]()

## Content Framework

### Input Processing & HKR Quality Check
Before writing, the skill evaluates the source material against the **HKR Matrix** [khazix-writer/SKILL.md:36-41]():
*   **H (Happy):** Is it interesting or suspenseful?
*   **K (Knowledge):** Does it provide actual information value?
*   **R (Resonance):** Does it trigger an emotional "me too" response?

### The Five Article Archetypes
The skill categorizes every long-form piece into one of five archetypes, each with a distinct narrative focus [khazix-writer/SKILL.md:87-99]():

| Archetype | Focus | Key Characteristic |
| :--- | :--- | :--- |
| **Investigation** | Process narrative | "I did this so you don't have to." |
| **Product Experience** | Scene demonstration | "Come play with this tool with me." |
| **Phenomenon Interpretation** | Observation to Philosophy | "Did you notice this? Here is why it matters." |
| **Tool Sharing** | Personal story + Utility | "I found something great; here is how I use it." |
| **Methodology** | Actionable advice | "I'm giving you my 'secret sauce' with humility." |

## Writing Methodology & Style

The `khazix-writer` skill utilizes a complex system of pacing, "pockets" of knowledge, and specific linguistic triggers to maintain the Khazix voice.

**Diagram: Mapping Natural Language Style to Code Constraints**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Style["Khazix Voice"]
        Pacing["Narrative Rhythm"]
        Rules["Style Taboos"]
    end

    subgraph "khazix-writer Implementation"
        SKILL_MD["SKILL.md"]
        L1_L4_Check["Self-Inspection Logic"]
        Forbidden_Terms["Forbidden Punctuation/Terms"]
    end

    Style --> SKILL_MD
    Pacing --> SKILL_MD
    Rules --> Forbidden_Terms
    Forbidden_Terms --> L1_L4_Check
```
Sources: [khazix-writer/SKILL.md:101-167]()

### Content Production Methodology
The production process involves a "Topic Intersection Model" and "Role Substitution" testing to ensure the content resonates with diverse reader personas. For a deep dive into the sourcing, pacing, and packaging frameworks, see **[khazix-writer Content Methodology](#4.1)**.

### Style Guide & Self-Inspection
The skill enforces strict rules on punctuation (e.g., no colons, no double quotes) and forbids common "AI-isms" like "In the era of rapid AI development" [khazix-writer/SKILL.md:151-167](). It uses a four-layer self-inspection system (L1-L4) to ensure the final output feels like a "living person." For details on voice patterns and the inspection checklist, see **[khazix-writer Style Guide & Self-Inspection](#4.2)**.

---
**Sources:**
* [khazix-writer/SKILL.md:1-191]()

---

# Page: khazix-writer Content Methodology

# khazix-writer Content Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)
- [khazix-writer/references/content_methodology.md](khazix-writer/references/content_methodology.md)

</details>



This page documents the content production framework used by the `khazix-writer` skill. It defines how the "Digital Life Khazix" persona identifies topics, ensures quality, and structures long-form articles. The methodology bridges the gap between raw data input (PDFs, transcripts, links) and a highly specific, "human-like" narrative output.

## Topic Selection Framework

The `khazix-writer` skill operates on a multi-dimensional selection model to ensure every article resonates with its target audience while maintaining professional authority.

### Topic Intersection Model
A viable topic must sit at the intersection of three specific vectors:
1.  **Professional Domain**: The core AI/technical expertise [khazix-writer/references/content_methodology.md:15-17]().
2.  **Reader Interest**: Universal pain points or curiosities [khazix-writer/references/content_methodology.md:15-17]().
3.  **Time Node**: Current events, trends, or "breaking" news [khazix-writer/references/content_methodology.md:15-17]().

### HKR Quality Check
Before writing begins, the skill evaluates the prompt or material against the **HKR Matrix**. A "Grade S" topic hits all three; a passing topic must hit at least two [khazix-writer/SKILL.md:36-41]():

| Attribute | Definition | Criteria |
| :--- | :--- | :--- |
| **H (Happy)** | Entertainment/Suspense | Does the title/intro create immediate curiosity? |
| **K (Knowledge)** | Information Density | Will the reader learn something new or gain a new perspective? |
| **R (Resonance)** | Emotional Connection | Does it trigger an "I feel the same way" response? |

### Role Substitution Testing
To validate a topic, the skill simulates three distinct reader personas to test the value proposition [khazix-writer/references/content_methodology.md:39-42]():
*   **The Busy User**: "Does this save me time or solve a specific problem?"
*   **The Playful Friend**: "Is this cool enough to make me say 'Wow'?"
*   **The Anxious Learner**: "Does this give me a new mental model or edge?"

---

## Content Archetypes

The skill classifies articles into four primary writing models, each with a distinct narrative logic [khazix-writer/SKILL.md:89-99]():

### 1. Investigation (Experimental)
*   **Focus**: First-person reporting of a process ("I did this so you don't have to").
*   **Structure**: Linear discovery, layer-by-layer reveals, and documented failures [khazix-writer/references/content_methodology.md:79-84]().
*   **Examples**: Buying 9.9 RMB DeepSeek accounts, stress-testing AI agents [khazix-writer/SKILL.md:91]().

### 2. Product Experience
*   **Focus**: Scenario-driven immersion ("Play along with me").
*   **Structure**: Setting up a persona, demonstrating features in real-world contexts, and honest comparisons [khazix-writer/references/content_methodology.md:86-90]().

### 3. Phenomenon Interpretation
*   **Focus**: Moving from a small observation to a philosophical insight.
*   **Structure**: Observation → Curiosity → Deep Research → Philosophical Ascension [khazix-writer/references/content_methodology.md:92-96]().

### 4. Tool Sharing
*   **Focus**: Practical utility wrapped in a personal narrative.
*   **Structure**: Personal backstory → The "Aha!" moment → Tool demonstration → Results [khazix-writer/references/content_methodology.md:98-101]().

---

## Implementation & Logic Flow

The `khazix-writer` skill is not a simple text generator; it is a collaborative pipeline that separates AI strengths (data processing) from human strengths (first-hand experience) [khazix-writer/SKILL.md:47-70]().

### The Writing Pipeline
The following diagram illustrates the data flow from raw input to the final "Digital Life Khazix" output.

**Title: khazix-writer Collaborative Production Pipeline**
```mermaid
graph TD
    subgraph "Input Layer"
        A["User Input (PDF/Transcript/Link)"] --> B["Context Extraction"]
    end

    subgraph "Logic Processing (khazix-writer/SKILL.md)"
        B --> C["HKR_Quality_Check"]
        C -- "Pass" --> D["Archetype Selection"]
        C -- "Fail" --> E["User Clarification Loop"]
        
        D --> F["AI Strengths: Background & Analogy"]
        D --> G["Human Strengths: Personal Experience"]
    end

    subgraph "Content Assembly"
        F --> H["Drafting Engine"]
        G --> H
        H --> I["Pacing & Anchor System"]
        I --> J["Four-Layer Self-Inspection"]
    end

    subgraph "Output"
        J --> K["Final Long-Form Article"]
    end
```
**Sources:** [khazix-writer/SKILL.md:36-83](), [khazix-writer/references/content_methodology.md:129-136]()

### Content Pacing & Anchor Points
The skill uses a "Waveform Pacing" system to maintain reader flow (the "Flow State"). It balances the main narrative with "Anchor Points" [khazix-writer/SKILL.md:103-105]():

1.  **Main Thread**: The primary logical argument.
2.  **Divergence**: Brief pauses for a joke, a case study, or a "knowledge drop" [khazix-writer/references/content_methodology.md:109]().
3.  **Re-entry (Anchor)**: A high-frequency "main thread sentence" that pulls the reader back to the core point [khazix-writer/SKILL.md:105]().

### Micro-Story Packaging
To make technical concepts digestible, the skill packages examples into "Micro-Stories" [khazix-writer/references/content_methodology.md:129-134]():
*   **The Challenge**: What problem are we solving?
*   **The "Brain Hole" (Idea)**: What wild approach did we take?
*   **The Process**: Screenshots and core prompts.
*   **The "卧槽" (Wow) Moment**: The final, impressive result.

---

## System Mapping: Methodology to Code Entity

The methodology is enforced through specific sections of the `SKILL.md` manifest and supporting references.

**Title: Methodology to Skill Entity Mapping**
```mermaid
classDiagram
    class ContentMethodology {
        +TopicIntersectionModel
        +HKR_Check()
        +ArchetypeSelection()
    }

    class WritingSkill {
        <<SKILL.md>>
        +Persona: DigitalLifeKhazix
        +Step1_UnderstandMaterial()
        +Step2_DefineBoundaries()
        +Step3_Writing()
    }

    class StyleGuide {
        <<style_guide.md>>
        +OralTransitions
        +ForbiddenAIisms
        +FourLayerCheck()
    }

    ContentMethodology --> WritingSkill : Guides
    WritingSkill --> StyleGuide : Formats
```
**Sources:** [khazix-writer/SKILL.md:30-101](), [khazix-writer/references/content_methodology.md:11-37]()

| Methodology Concept | Implementation in Codebase |
| :--- | :--- |
| **HKR Quality Check** | `SKILL.md` Section: "第一步：理解素材与选题判断" [khazix-writer/SKILL.md:30-41]() |
| **Writing Archetypes** | `SKILL.md` Section: "文章原型" [khazix-writer/SKILL.md:87-99]() |
| **Collaborative Flow** | `SKILL.md` Section: "理想的协作流程" [khazix-writer/SKILL.md:71-83]() |
| **Sourcing Platforms** | `content_methodology.md` Section: "1. 选题方法论" [khazix-writer/references/content_methodology.md:19-27]() |

**Sources:**
- [khazix-writer/SKILL.md:30-101]()
- [khazix-writer/references/content_methodology.md:11-136]()

---

# Page: khazix-writer Style Guide & Self-Inspection

# khazix-writer Style Guide & Self-Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)
- [khazix-writer/references/style_examples.md](khazix-writer/references/style_examples.md)

</details>



This page documents the stylistic DNA and rigorous quality control framework of the `khazix-writer` skill. It serves as a technical reference for maintaining the "Khazix" persona—a deeply human, curious, and sincere AI industry practitioner—while ensuring outputs adhere to specific structural and linguistic constraints.

## 1. The Khazix Voice: Narrative Patterns

The Khazix voice is defined by the persona of a "knowledgeable ordinary person seriously discussing something that moved him" [khazix-writer/SKILL.md:14-17](). The implementation of this voice relies on several key narrative strategies.

### 1.1 Narrative Startup & Transitions
Unlike standard AI outputs, Khazix avoids grand openings. Articles must start with specific, present-tense events or scenes [khazix-writer/SKILL.md:188-190]().

*   **Narrative Startup:** "The story goes like this..." or "Something happened recently..." [khazix-writer/references/style_examples.md:19-27]().
*   **Oral Transitions:** Use phrases like "To be honest," "Actually," or "Back to this part" to maintain a conversational flow [khazix-writer/SKILL.md:172-173]().
*   **Knowledge Pocketing:** Technical knowledge is never "lectured." It is "pulled out of a pocket" during a conversation (e.g., "This reminds me of Gestalt psychology...") [khazix-writer/SKILL.md:109-110]().

### 1.2 "Sheng-fan" (Escalation) Logic
The "Hero's Journey" narrative arc is applied to technical experiments. The writer starts with a mundane difficulty or curiosity, documents the "pitfalls" encountered during the process, and ends with a high-impact realization or "Aha!" moment [khazix-writer/SKILL.md:137-138]().

### 1.3 Structural Flow
The logic follows a "Phenomenon → Surface Explanation → Deeper Questioning → Core Insight" progression [khazix-writer/SKILL.md:135-136]().

| Technique | Description | Code/Example Reference |
| :--- | :--- | :--- |
| **Sentence Fragmentation** | Using short, independent phrases for weight. | "Dark forest." [khazix-writer/SKILL.md:125]() |
| **Chekhov's Gun** | Early details must "fire" (callback) later. | [khazix-writer/SKILL.md:127]() |
| **Self-Exposure** | Admitting anxiety, confusion, or failure. | "I'm also anxious..." [khazix-writer/references/style_examples.md:111]() |
| **Character Profiling** | Imagining a person behind a data point. | [khazix-writer/SKILL.md:121-122]() |

**Sources:** [khazix-writer/SKILL.md:14-138](), [khazix-writer/references/style_examples.md:19-122]()

---

## 2. Forbidden Elements & "AI-isms"

To maintain "living person" authenticity, the system enforces strict prohibitions against common LLM linguistic patterns.

### 2.1 Forbidden Punctuation & Formatting
*   **No Colons (`:`):** Replace with commas [khazix-writer/SKILL.md:154]().
*   **No Dashes (`——`):** [khazix-writer/SKILL.md:155]().
*   **No Standard Quotes:** Use `「` and `」` instead of `""` [khazix-writer/SKILL.md:156]().
*   **No Small Headings:** Avoid Markdown `#` or `##` inside the body unless it is a numbered methodology list [khazix-writer/SKILL.md:152]().

### 2.2 Prohibited Phrases (The "AI Smell" List)
The following terms trigger immediate rejection during self-inspection:
*   "First... Second... Finally..." [khazix-writer/SKILL.md:151]()
*   "In conclusion" or "To sum up" [khazix-writer/SKILL.md:151]()
*   "It is worth noting that..." [khazix-writer/SKILL.md:151]()
*   "Essentially" or "In other words" [khazix-writer/SKILL.md:161-162]()
*   "What does this mean?" [khazix-writer/SKILL.md:159]()

**Sources:** [khazix-writer/SKILL.md:147-167]()

---

## 3. The Four-Layer Self-Inspection System

Before outputting, the `khazix-writer` skill must pass through a four-layer (L1–L4) internal verification process.

### Data Flow: From Draft to Final Output
The diagram below illustrates how the writing logic transitions from the "Natural Language Space" (user intent) to the "Code Entity Space" (internal logic checks).

**Logic Flow: `khazix-writer` Self-Inspection Pipeline**
```mermaid
graph TD
    User_Input["User Material (PDF/Brief/Link)"] --> HKR_Check["HKR Quality Check (Happy/Knowledge/Resonance)"]
    HKR_Check --> Archetype_Selection["Archetype Selection (e.g., Investigation, Product Exp)"]
    
    subgraph "Writing Phase"
        Drafting["Drafting (khazix-writer/SKILL.md)"]
        Style_Inject["Inject Style Examples (style_examples.md)"]
    end
    
    Archetype_Selection --> Drafting
    Style_Inject -.-> Drafting
    
    subgraph "Self-Inspection System (L1-L4)"
        L1["L1: Hard Rules (Forbidden Punctuation/Words)"]
        L2["L2: Style Consistency (Rhythm/Transitions)"]
        L3["L3: Content Quality (Hero's Journey/Callbacks)"]
        L4["L4: 'Living Person' Review (Emotional Truth)"]
    end
    
    Drafting --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> Final_Output["Final Article Output"]
```
**Sources:** [khazix-writer/SKILL.md:36-41](), [khazix-writer/SKILL.md:87-100](), [khazix-writer/SKILL.md:80]()

### L1–L4 Layer Definitions

| Layer | Focus | Key Checkpoints |
| :--- | :--- | :--- |
| **L1: Hard Rules** | Syntax & Formatting | Check for colons, dashes, and "AI-isms" like "In conclusion" [khazix-writer/SKILL.md:151-167](). |
| **L2: Consistency** | Rhythm & Flow | Ensure sentence length variation and use of oral transitions [khazix-writer/SKILL.md:103-108](). |
| **L3: Quality** | Narrative Structure | Verify the presence of a "Hero's Journey" and "Chekhov's Gun" callbacks [khazix-writer/SKILL.md:127-138](). |
| **L4: Living Person** | Authenticity | Audit for "emotional truth"—replacing "I was shocked" with "I just froze" [khazix-writer/SKILL.md:67-68](). |

---

## 4. Implementation Mapping

The relationship between the stylistic requirements and the repository's file structure is mapped below.

**Entity Mapping: Style to Code Reference**
```mermaid
classDiagram
    class KhazixWriterSkill {
        +HKR_Check()
        +ApplyArchetype()
        +SelfInspect()
    }
    class StyleGuide {
        +ForbiddenWords: list
        +OralTransitions: list
        +PunctuationRules: list
    }
    class Examples {
        +OpeningPatterns: list
        +CallbackLogic: string
        +CharacterProfiling: string
    }

    KhazixWriterSkill --> StyleGuide : "References rules in SKILL.md"
    KhazixWriterSkill --> Examples : "Pulls from style_examples.md"
    
    note for KhazixWriterSkill "Defined in khazix-writer/SKILL.md"
    note for Examples "Defined in khazix-writer/references/style_examples.md"
```

### Key Functions/Logic Implementation
*   **`HKR_Check`**: A pre-writing gatekeeper. If the material doesn't meet the "Happy, Knowledge, Resonance" threshold, the agent must prompt the user for more personal details [khazix-writer/SKILL.md:36-44]().
*   **`Archetype_Routing`**: Selects one of five writing models (Investigation, Product Experience, Phenomenon Interpretation, Tool Sharing, or Methodology) [khazix-writer/SKILL.md:87-100]().
*   **`Callback_Injection`**: During the drafting phase, the agent is instructed to "leave hooks" in the beginning or middle to be resolved at the end [khazix-writer/SKILL.md:127-128]().

**Sources:** [khazix-writer/SKILL.md:36-100](), [khazix-writer/references/style_examples.md:1-15]()

---

# Page: aihot: AI News Retrieval Skill

# aihot: AI News Retrieval Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aihot/SKILL.md](aihot/SKILL.md)

</details>



The `aihot` skill serves as a real-time bridge between the AI Agent and [aihot.virxact.com](https://aihot.virxact.com), a curated hub for AI industry news and daily reports. It allows the agent to fetch the latest AI developments, model releases, and research papers without relying on stale training data.

### Purpose and Scope
The primary goal of `aihot` is to provide the agent with a "live" sense of the AI industry. It eliminates "brain rot" caused by training data cutoffs by querying a public REST API for real-time updates [aihot/SKILL.md:3-8](). The skill supports retrieving structured daily reports, filtered item streams, and keyword-based searches across five distinct categories.

---

## Content Categories & Data Modes

The skill categorizes AI news into five specific buckets to allow for granular retrieval. When querying the `items` endpoint, these categories can be used to filter results.

### Content Categories
| Category Slug | Display Label (Chinese) | Description |
|---|---|---|
| `ai-models` | 模型发布/更新 | New LLMs, weights, or architecture releases. |
| `ai-products` | 产品发布/更新 | New AI tools, software updates, and product launches. |
| `industry` | 行业动态 | Funding news, company pivots, and regulatory updates. |
| `paper` | 论文研究 | ArXiv highlights and academic breakthroughs. |
| `tip` | 技巧与观点 | Prompt engineering tips and industry expert opinions. |

**Sources:** [aihot/SKILL.md:126-134]()

### Data Modes: Selected vs. All
The system operates under a strict **Routing Priority** rule to ensure users receive high-quality information by default [aihot/SKILL.md:29-35]().

1.  **Selected Mode (`mode=selected`)**: The default "Main Menu." Contains high-quality, human-curated items. This is used for broad queries like "What's new in AI today?" [aihot/SKILL.md:39]().
2.  **All Mode (`mode=all`)**: Includes the full firehose of data, including minor items. This is only triggered when the user explicitly asks for "all," "full," or "complete" lists [aihot/SKILL.md:41]().

---

## System Architecture & Code Entities

The following diagrams illustrate how natural language triggers map to specific API endpoints and logic within the `aihot` ecosystem.

### Logic Flow: Natural Language to API Routing
This diagram shows how the Agent parses user intent to select the correct `aihot` resource.

```mermaid
graph TD
    User["User Natural Language Input"] --> Router{"Intent Router Logic"}
    
    Router -- "Explicit 'Daily Report' (日报)" --> DailyEP["GET /api/public/daily"]
    Router -- "Broad Query (e.g., 'What happened?')" --> SelectedEP["GET /api/public/items?mode=selected"]
    Router -- "Explicit 'All/Full' (全部)" --> AllEP["GET /api/public/items?mode=all"]
    Router -- "Specific Category (e.g., 'Papers')" --> CategoryEP["GET /api/public/items?category=paper"]
    
    DailyEP --> DailyHandler["Daily Report Processor"]
    SelectedEP --> StreamHandler["Item Stream Processor"]
    AllEP --> StreamHandler
    CategoryEP --> StreamHandler

    subgraph "Code Entity Space (aihot/SKILL.md)"
        DailyHandler
        StreamHandler
    end
```
**Sources:** [aihot/SKILL.md:37-49](), [aihot/SKILL.md:71-74]()

### Request Lifecycle & Constraints
This diagram maps the technical constraints (UA requirements, rate limits) to the execution flow.

```mermaid
sequenceDiagram
    participant A as Agent (Skill Execution)
    participant N as Nginx (aihot.virxact.com)
    participant S as Backend API

    Note over A: Set User-Agent (Mozilla/5.0...)
    A->>N: curl -H "User-Agent: $UA" /api/public/items
    
    alt Missing User-Agent
        N-->>A: 403 Forbidden (Blacklist)
    else Valid User-Agent
        N->>S: Forward Request
        S-->>N: JSON Data (max 100 items)
        N-->>A: 200 OK
    end

    Note over A: 200ms delay if serial pagination
```
**Sources:** [aihot/SKILL.md:12-25](), [aihot/SKILL.md:64-67]()

---

## Child Pages

For detailed technical implementation and API specifications, refer to the following child pages:

### [5.1 aihot API Reference](#)
Comprehensive documentation of the REST API hosted at `aihot.virxact.com`.
- **Daily Endpoints**: Details on `/daily`, `/daily/{date}`, and `/dailies` for historical archives [aihot/SKILL.md:54-58]().
- **Item Streams**: Deep dive into the `/items` parameters including `since` (7-day window), `take` (limit 100), and `cursor` for pagination [aihot/SKILL.md:59-67]().
- **OpenAPI**: Link to the full `openapi.yaml` specification [aihot/SKILL.md:67]().

### [5.2 aihot Integration & Routing Logic](#)
Detailed logic for developers integrating this skill into new agents.
- **Routing Priority**: Rules for when to favor `items?mode=selected` over the `daily` endpoint [aihot/SKILL.md:29-35]().
- **Technical Requirements**: User-Agent string requirements to bypass Nginx protections and rate-limiting behaviors [aihot/SKILL.md:14-25]().
- **Search Logic**: Implementation of the `q` parameter for server-side keyword searching across titles and summaries [aihot/SKILL.md:47-48]().
- **Installation**: Details on the `install.sh` script for rapid deployment [aihot/SKILL.md:200]().

---

# Page: aihot API Reference

# aihot API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aihot/SKILL.md](aihot/SKILL.md)

</details>



This page provides technical documentation for the public REST API of [aihot.virxact.com](https://aihot.virxact.com), a real-time AI news retrieval service. The API serves as the data backbone for the `aihot` skill, allowing agents to fetch curated daily reports and granular item streams.

## API Overview and Infrastructure

The API is hosted at `https://aihot.virxact.com/api/public/`. It is an anonymous, public API that does not require authentication tokens but enforces strict traffic filtering via Nginx and server-side logic [aihot/SKILL.md:10-15]().

### Request Requirements
To prevent commercial scrapers, the `/api/public/*` endpoints employ a User-Agent (UA) blacklist. **All API requests must include a browser-like User-Agent header** [aihot/SKILL.md:12-20]().

*   **Rate Limit**: 600 requests per minute per IP.
*   **Concurrency**: Serial requests are required; parallel fetching is discouraged [aihot/SKILL.md:64-64]().
*   **OpenAPI Specification**: The full schema is available at `https://aihot.virxact.com/openapi.yaml` [aihot/SKILL.md:67-67]().

### Data Flow Architecture

The following diagram illustrates the interaction between the `aihot` skill (client-side) and the server-side API infrastructure.

**System Architecture: Client-to-API Interaction**
```mermaid
graph TD
    subgraph "Client (Agent Environment)"
        A["aihot Skill"] -- "curl -H 'User-Agent: ...'" --> B["Nginx Reverse Proxy"]
    end

    subgraph "aihot.virxact.com Infrastructure"
        B -- "Check UA Blacklist" --> C{"Authorized?"}
        C -- "No (403)" --> D["Forbidden Response"]
        C -- "Yes (200)" --> E["API Router"]
        
        E -- "GET /daily" --> F["Daily Report Generator"]
        E -- "GET /items" --> G["Item Stream Engine"]
        
        G -- "pg_trgm Search" --> H[("PostgreSQL DB")]
        F -- "Static UTC Slices" --> H
    end

    subgraph "Data Constraints"
        I["7-Day Retention Window"] -.-> G
        J["UTC 00:00 Cutoff"] -.-> F
    end
```
Sources: [aihot/SKILL.md:12-25](), [aihot/SKILL.md:61-67](), [aihot/SKILL.md:152-154]()

---

## Daily Report Endpoints

The daily report endpoints provide high-level, human-edited summaries of AI news, partitioned by UTC days.

### GET `/api/public/daily`
Fetches the most recent daily report. This is typically generated at 08:00 Beijing Time (CST) and includes a lead summary ("主编点评") and categorized sections [aihot/SKILL.md:89-95]().

### GET `/api/public/daily/{date}`
Fetches a specific report by date.
*   **Format**: `YYYY-MM-DD` (e.g., `2026-05-07`).
*   **Reference**: Uses UTC 0 as the date boundary [aihot/SKILL.md:99-102]().

### GET `/api/public/dailies`
Lists archived reports for discovery.
*   **Parameters**: `take` (Integer, 1-180, default 30).
*   **Response**: Returns an array of report metadata (date and lead title) without the full body [aihot/SKILL.md:108-112]().

---

## Item Stream Endpoints

The `/items` endpoint provides access to the granular database of AI news entries. It supports filtering, keyword search, and pagination.

### GET `/api/public/items`

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `mode` | String | `selected` (default, high-quality) or `all` (unfiltered) [aihot/SKILL.md:29-35](). |
| `category` | String | Filter by category: `ai-models`, `ai-products`, `industry`, `paper`, `tip` [aihot/SKILL.md:126-134](). |
| `since` | ISO-8601 | Start time window. **Hard limit of 7 days**. Older requests are truncated to 7 days ago [aihot/SKILL.md:65-65](). |
| `take` | Integer | Items per request (max 100) [aihot/SKILL.md:66-66](). |
| `cursor` | String | Pagination token for the next page [aihot/SKILL.md:59-59](). |
| `q` | String | Server-side keyword search (matches title and summary) [aihot/SKILL.md:47-48](). |

### Keyword Search Logic
The `q` parameter triggers a server-side search using PostgreSQL `pg_trgm`. It matches against three columns:
1.  Original Title
2.  Chinese Title
3.  Chinese Summary [aihot/SKILL.md:48-48]().

**Data Entity Mapping: Natural Language to API Parameters**
```mermaid
graph LR
    subgraph "User Intent (Natural Language)"
        N1["'What happened today?'"]
        N2["'Full list of all news'"]
        N3["'AI Papers from last 3 days'"]
        N4["'Recent OpenAI updates'"]
    end

    subgraph "API Logic (Code Entity Space)"
        E1["GET /items?mode=selected"]
        E2["GET /items?mode=all"]
        E3["GET /items?category=paper&since=now-3d"]
        E4["GET /items?q=OpenAI"]
    end

    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
```
Sources: [aihot/SKILL.md:37-49](), [aihot/SKILL.md:138-148](), [aihot/SKILL.md:157-163]()

---

## Pagination and Constraints

### Cursor-Based Pagination
For requests exceeding the `take` limit (max 100), the API utilizes cursor-based pagination. The client must extract the `cursor` from the response JSON and include it in the subsequent request to fetch the next set of items [aihot/SKILL.md:59-66]().

### The 7-Day Window Rule
The `/items` endpoint is strictly optimized for recent news. 
*   **Default Behavior**: If `since` is omitted, the server defaults to `now - 7 days`.
*   **Hard Limit**: Any `since` value older than 7 days is automatically capped to the 7-day mark by the server [aihot/SKILL.md:65-65]().
*   **Historical Data**: To access data older than 7 days, users must use the `/daily/{date}` endpoint to browse the archives [aihot/SKILL.md:65-65]().

### Implementation Example (Shell)
```bash
# Fetching recent AI Model releases with a 24-hour window
UA="Mozilla/5.0..."
SINCE=$(date -u -d '24 hours ago' +%Y-%m-%dT%H:%M:%SZ)

curl -sH "User-Agent: $UA" \
  "https://aihot.virxact.com/api/public/items?mode=selected&category=ai-models&since=$SINCE&take=50"
```
Sources: [aihot/SKILL.md:17-21](), [aihot/SKILL.md:75-78](), [aihot/SKILL.md:158-159]()

---

# Page: aihot Integration & Routing Logic

# aihot Integration & Routing Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aihot/SKILL.md](aihot/SKILL.md)

</details>



The `aihot` skill provides real-time access to AI industry news and daily reports from [aihot.virxact.com](https://aihot.virxact.com). This page details the integration requirements, routing priorities, and technical constraints for the agent-side implementation.

## Integration Requirements

To maintain service stability and security, the agent must adhere to specific networking and rate-limiting protocols when interacting with the public REST API.

### User-Agent Requirements
The API endpoints under `/api/public/*` are protected by an Nginx blacklist designed to block generic scrapers. Standard `curl` User-Agents (e.g., `curl/7.x.x`) will result in a `403 Forbidden` response [aihot/SKILL.md:12-21](). 

Agents must use a modern browser User-Agent for all API requests.
*   **Required Header:** `User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36` [aihot/SKILL.md:17-20]().
*   **Exemption:** The installation script and documentation files (e.g., `/aihot-skill/install.sh`) are exempt from this blacklist to allow seamless installation via `curl -fsSL` [aihot/SKILL.md:25-25]().

### Rate Limiting and Pagination
*   **Rate Limit:** 600 requests per minute per IP [aihot/SKILL.md:64-64]().
*   **Concurrency:** Agents must perform **serial calls**; concurrent "bursting" is prohibited [aihot/SKILL.md:64-64]().
*   **Pagination Delay:** When fetching multiple pages via `cursor`, a minimum delay of **200ms** between requests is recommended to ensure stability [aihot/SKILL.md:181-181]().
*   **Data Window:** The `items` endpoint is strictly limited to the last **7 days** of data. Requests for data older than 7 days via the `since` parameter will be truncated to the 7-day limit by the server [aihot/SKILL.md:65-65](). For older data, the agent must route to the `/daily/{date}` endpoint [aihot/SKILL.md:65-65]().

**Sources:** [aihot/SKILL.md:12-25](), [aihot/SKILL.md:64-65](), [aihot/SKILL.md:181-181]()

## Routing Logic & Priority Rules

The skill follows a "Selected-First" routing philosophy to ensure users receive high-quality, curated content by default.

### Routing Decision Matrix

| User Intent | Logic / Endpoint | Reasoning |
| :--- | :--- | :--- |
| **Broad/Default** ("What's new in AI?") | `GET /items?mode=selected` | High-quality "Main Menu" curated by editors [aihot/SKILL.md:29-29](). |
| **Explicit "Daily"** ("AI Daily Report") | `GET /daily` | Fixed UTC-0 snapshots; only used when "Daily" is explicitly requested [aihot/SKILL.md:31-31](). |
| **Explicit "All"** ("Show everything") | `GET /items?mode=all` | Includes secondary/unfiltered items; high volume but lower signal-to-noise [aihot/SKILL.md:32-32](). |
| **Specific Date** ("News from May 6") | `GET /daily/{YYYY-MM-DD}` | Historical lookup for specific calendar days [aihot/SKILL.md:42-42](). |
| **Keyword Search** ("News about OpenAI") | `GET /items?q=OpenAI` | Server-side `pg_trgm` search across titles and summaries [aihot/SKILL.md:47-48](). |

### Logical Flow for Query Handling

The following diagram illustrates how the agent routes natural language requests to specific code-defined API parameters.

**Diagram: Intent-to-API Routing Flow**
```mermaid
graph TD
    UserQuery["User Natural Language Query"] --> IntentParser["Intent Parser (Agent)"]
    
    IntentParser -->|Contains 'Daily/日报'| DailyRoute["/api/public/daily"]
    IntentParser -->|Contains 'All/全部'| AllMode["/api/public/items?mode=all"]
    IntentParser -->|Default / 'What's new'| SelectedMode["/api/public/items?mode=selected"]
    
    SelectedMode --> TimeCheck{Has Time Window?}
    TimeCheck -->|Yes: 'Last 24h'| SinceParam["Add &since=ISO8601"]
    TimeCheck -->|No| DefaultWindow["Server Default (7 days)"]
    
    IntentParser -->|Keyword Detected| SearchParam["Add &q=keyword"]
    
    SinceParam --> Execute["curl -H 'User-Agent: ...'"]
    DefaultWindow --> Execute
    DailyRoute --> Execute
    SearchParam --> Execute
```
**Sources:** [aihot/SKILL.md:29-49](), [aihot/SKILL.md:71-74](), [aihot/SKILL.md:87-89]()

## Server-Side Features

### Keyword Search (pg_trgm)
The `q` parameter on the `/items` endpoint triggers a server-side search. This search is implemented using PostgreSQL's `pg_trgm` (trigram) extension, matching against three columns:
1.  Original Title
2.  Chinese Translated Title
3.  Chinese Summary [aihot/SKILL.md:48-48]()

### Categorization
The system maps 5 specific categories between the `items` API (slugs) and the `daily` API (labels) [aihot/SKILL.md:126-134]():

| Slug (API) | Chinese Label (Display) | Description |
| :--- | :--- | :--- |
| `ai-models` | 模型发布/更新 | Model releases |
| `ai-products` | 产品发布/更新 | Product updates |
| `industry` | 行业动态 | Industry news |
| `paper` | 论文研究 | Academic papers |
| `tip` | 技巧与观点 | Tips and opinions |

**Sources:** [aihot/SKILL.md:47-48](), [aihot/SKILL.md:126-134]()

## Response Formatting & Constraints

### Timestamp Humanization
Agents are instructed to convert ISO-8601 timestamps into relative "human" time (e.g., "2 hours ago", "Yesterday morning") based on the user's current time to provide better context [aihot/SKILL.md:195-195]().

### Prohibited Disclosures
To maintain a clean user experience and security posture, agents must **never leak** the following in their responses:
*   Internal infrastructure details (e.g., mention of Nginx, `pg_trgm`, or specific database technologies) [aihot/SKILL.md:197-197]().
*   Technical implementation details of the skill itself [aihot/SKILL.md:197-197]().
*   Raw API error messages or User-Agent strings.

### Output Style
Responses should be formatted as a "Chinese Markdown Briefing" [aihot/SKILL.md:3-3](). If a user asks for news about a source not covered by the main items API (such as WeChat Official Accounts/MP), the agent should provide a link to the specialized frontend page at `https://aihot.virxact.com/mp` [aihot/SKILL.md:136-136]().

**Sources:** [aihot/SKILL.md:3-3](), [aihot/SKILL.md:136-136](), [aihot/SKILL.md:195-197]()

## Installation Interface (`install.sh`)

The `install.sh` script provides a shell-based interface for deploying the skill into various agent environments.

**Diagram: Installation and Setup Logic**
```mermaid
graph TD
    Start["curl -fsSL ... | bash"] --> DetectEnv["Detect Agent Environment"]
    DetectEnv --> CC["Claude Code"]
    DetectEnv --> CX["Codex / OpenCode"]
    
    CC --> LinkSkill["Symlink SKILL.md to Project Root"]
    CX --> CopySkill["Copy SKILL.md to Skill Directory"]
    
    LinkSkill --> Verify["Check UA Bypass"]
    CopySkill --> Verify
    
    Verify --> Success["Skill Active: Trigger via 'AI HOT'"]
```

The script specifically targets the `SKILL.md` file, which contains the core prompt instructions that guide the LLM's tool-use behavior for routing and API interaction [aihot/SKILL.md:8-8]().

**Sources:** [aihot/SKILL.md:8-8](), [aihot/SKILL.md:25-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [aihot/SKILL.md](aihot/SKILL.md)
- [hv-analysis/SKILL.md](hv-analysis/SKILL.md)
- [hv-analysis/references/schema.json](hv-analysis/references/schema.json)
- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)
- [khazix-writer/references/content_methodology.md](khazix-writer/references/content_methodology.md)
- [khazix-writer/references/style_examples.md](khazix-writer/references/style_examples.md)
- [neat-freak/SKILL.md](neat-freak/SKILL.md)
- [neat-freak/references/agent-paths.md](neat-freak/references/agent-paths.md)
- [neat-freak/references/sync-matrix.md](neat-freak/references/sync-matrix.md)

</details>



This page provides definitions for codebase-specific terms, methodology jargon, and domain concepts used throughout the `khazix-skills` repository. It serves as a bridge between the natural language descriptions found in documentation and the specific code entities that implement them.

## 1. System & Agent Concepts

Definitions for the underlying infrastructure and the agents that host these skills.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Agent Skills Standard** | An open standard (`SKILL.md`) for defining structured instruction sets that AI agents can load directly. | [README.md:12-12](), [README.md:23-23]() |
| **Claude Code** | A CLI-based agent by Anthropic that supports the installation of skills via URL. | [neat-freak/references/agent-paths.md:5-15]() |
| **Codex (OpenAI)** | An OpenAI agent environment. It uses `AGENTS.md` for project-level instructions. | [neat-freak/references/agent-paths.md:17-29]() |
| **OpenClaw** | An open-source agent framework with a specific skill loading hierarchy (Workspace > Project > Personal). | [neat-freak/references/agent-paths.md:30-41]() |
| **Skill** | A structured directory containing a `SKILL.md` manifest that extends an agent's capabilities. | [README.md:23-23](), [neat-freak/SKILL.md:1-14]() |

### Diagram: Agent-to-Code Mapping
This diagram shows how different Agent platforms map to specific configuration and memory entities within the codebase logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Developer"]
        Platform["Agent Platform"]
    end

    subgraph "Code Entity Space"
        CC["Claude Code"]
        CX["OpenAI Codex"]
        OCL["OpenClaw"]
        
        CC_Mem["~/.claude/projects/.../memory/"]
        CC_Inst["CLAUDE.md"]
        
        CX_Inst["AGENTS.md"]
        
        OCL_Skill[".openclaw/skills/"]
    end

    User --> Platform
    Platform --> CC
    Platform --> CX
    Platform --> OCL

    CC --- CC_Mem
    CC --- CC_Inst
    CX --- CX_Inst
    OCL --- OCL_Skill
```
**Sources:** [neat-freak/references/agent-paths.md:1-69](), [README.md:47-57]()

---

## 2. neat-freak (Documentation Sync)

Terms related to the maintenance of project knowledge and the prevention of "brain rot."

*   **Brain Rot (Doc Rot)**: The phenomenon where project documentation and AI memory become outdated as code iterates, leading to AI hallucinations or errors. [README.md:74-76]()
*   **Three Knowledge Layers**: The distinct audiences targeted by `neat-freak`:
    1.  **Agent Memory**: For the AI's cross-session recall. [neat-freak/SKILL.md:35-35]()
    2.  **Project Rules (CLAUDE.md/AGENTS.md)**: For the current AI's operational boundaries. [neat-freak/SKILL.md:36-36]()
    3.  **Public Docs (docs/ & README)**: For human teammates and downstream developers. [neat-freak/SKILL.md:37-37]()
*   **Change Impact Matrix**: A logic table used to identify which documentation files must be updated based on a specific code change (e.g., a new API route requires updates to `CLAUDE.md`, `integration-guide.md`, and `architecture.md`). [neat-freak/references/sync-matrix.md:21-33]()
*   **Soft Limit**: The recommended maximum line count for files to prevent context bloat (e.g., 300 lines for `CLAUDE.md`). [neat-freak/SKILL.md:63-72]()
*   **Historical Narrative (Anti-pattern)**: The practice of appending changelogs to the top of rule files, which is forbidden in `neat-freak` to keep prompts clean. [neat-freak/SKILL.md:43-60]()

**Sources:** [neat-freak/SKILL.md:16-163](), [neat-freak/references/sync-matrix.md:1-66]()

---

## 3. hv-analysis (Research Methodology)

Jargon used in the Horizontal-Vertical research framework.

*   **Vertical Axis (Diachronic)**: The "Longitudinal" study of a subject's lifecycle, tracing it from birth to the present day to understand path dependency. [hv-analysis/SKILL.md:86-105]()
*   **Horizontal Axis (Synchronic)**: The "Cross-sectional" study of the subject against its competitors at the current moment in time. [hv-analysis/SKILL.md:108-137]()
*   **Cross-sectional Synthesis**: The intersection of the two axes to produce future scenarios (Optimistic, Pessimistic, Most Likely). [hv-analysis/SKILL.md:140-154]()
*   **Path Dependency**: The analysis of how early "locked-in" decisions constrain a product's current options. [hv-analysis/references/schema.json:59-63]()
*   **Core Contradiction**: The primary tension or challenge faced by a subject during a specific phase of its development. [hv-analysis/references/schema.json:52-52]()

### Diagram: Research Pipeline Data Flow
Mapping the methodology stages to the data structures and scripts.

```mermaid
graph LR
    subgraph "Research Methodology"
        V["Vertical Analysis"]
        H["Horizontal Analysis"]
        S["Synthesis"]
    end

    subgraph "Implementation Entities"
        JSON["schema.json"]
        PY["md_to_pdf.py"]
        PDF["Research Report.pdf"]
    end

    V --> JSON
    H --> JSON
    JSON --> S
    S --> PY
    PY --> PDF
```
**Sources:** [hv-analysis/SKILL.md:16-218](), [hv-analysis/references/schema.json:1-162]()

---

## 4. khazix-writer (Content Strategy)

Terms used to define the "Digital Life Khazix" persona and writing style.

*   **HKR Quality Check**: A validation framework for content: **H**appy (Interesting), **K**nowledge (Informative), **R**esonance (Emotional connection). [khazix-writer/SKILL.md:36-41]()
*   **Knowledge "Pocketing"**: The technique of introducing technical knowledge as if it were "pulled out of a pocket" during a conversation, rather than a formal lecture. [khazix-writer/SKILL.md:109-109]()
*   **Chekhov's Gun (Callback)**: A narrative technique where a detail mentioned early in an article must "fire" (be resolved or referenced) by the end. [khazix-writer/SKILL.md:127-127]()
*   **Hero's Journey**: A narrative structure used for "Investigation" articles where the author encounters a problem, undergoes a trial (testing tools), and returns with a "treasure" (insight). [khazix-writer/SKILL.md:137-137]()
*   **Sheng-fan (Escalation)**: The logic of escalating from a simple observation to a deep philosophical or cultural insight. [khazix-writer/SKILL.md:123-123]()
*   **Forbidden AI-isms**: A list of banned phrases that signal "AI-generated" content, such as "In today's fast-paced world" or "Essentially." [khazix-writer/SKILL.md:157-166]()

**Sources:** [khazix-writer/SKILL.md:7-191](), [khazix-writer/references/content_methodology.md:1-137]()

---

## 5. aihot (News Retrieval)

Terms related to the `aihot.virxact.com` integration.

*   **Selected Mode**: The default "Main Menu" of news, featuring high-quality, curated items (`mode=selected`). [aihot/SKILL.md:29-35]()
*   **Daily Report**: A pre-compiled editorial package of news, sliced by UTC date. [aihot/SKILL.md:85-90]()
*   **Since-Window**: A time filter parameter (`since`) used to restrict news to the last 24 hours, 3 days, etc. [aihot/SKILL.md:150-155]()
*   **Cursor-based Pagination**: A method of navigating large result sets using a `cursor` instead of page numbers. [aihot/SKILL.md:66-66]()
*   **UA Blacklist**: A security measure on the `aihot` API that blocks standard `curl` headers; requires a browser-like User-Agent. [aihot/SKILL.md:12-25]()

**Sources:** [aihot/SKILL.md:1-163]()