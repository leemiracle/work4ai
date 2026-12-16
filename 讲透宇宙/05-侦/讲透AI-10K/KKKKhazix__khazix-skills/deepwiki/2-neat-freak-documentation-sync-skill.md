<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 2 neat-freak: Documentation Sync Skill · fetched 2026-11-19 -->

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

