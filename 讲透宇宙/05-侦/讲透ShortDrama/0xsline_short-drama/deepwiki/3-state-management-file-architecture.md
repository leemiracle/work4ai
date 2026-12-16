<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 3 State Management & File Architecture · fetched 2026-11-12 -->

# State Management & File Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- SKILL.md

</details>



The Short Drama Screenplay Skill utilizes a structured file-based system to manage the lifecycle of a screenplay project. By combining a persistent state file (`.drama-state.json`) with a standardized directory hierarchy, the skill ensures continuity across sessions and maintains a clear separation between creative assets, metadata, and final exports.

## Persistent State Management

The core of the system's continuity is the `.drama-state.json` file. This file acts as the "source of truth" for the AI agent, allowing it to automatically recover progress and maintain context without requiring the user to re-input project parameters.

The state is initialized during the `/start` command [SKILL.md:63-101]() and updated incrementally as the user progresses through the workflow. Whenever a session begins, the skill is instructed to check the project directory for this file to restore the current context [SKILL.md:23-40]().

For details on specific fields and transition logic, see [.drama-state.json Schema](#3.1).

### State Flow Diagram
The following diagram illustrates how system commands interact with the state file and the transition between different logical steps.

**Command-to-State Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        START_CMD["/start Command"]
        PLAN_CMD["/plan Command"]
        CHAR_CMD["/characters Command"]
        OUTLINE_CMD["/outline Command"]
        EP_CMD["/episode Command"]
    end

    subgraph "Code Entity Space"
        STATE_FILE[".drama-state.json"]
        CURRENT_STEP["currentStep Field"]
        COMPLETED_EPS["completedEpisodes Array"]
    end

    START_CMD -->|Writes Initial Config| STATE_FILE
    START_CMD -->|Sets currentStep: 'plan'| CURRENT_STEP
    PLAN_CMD -->|Sets currentStep: 'characters'| CURRENT_STEP
    CHAR_CMD -->|Sets currentStep: 'outline'| CURRENT_STEP
    OUTLINE_CMD -->|Sets currentStep: 'episode'| CURRENT_STEP
    EP_CMD -->|Appends to| COMPLETED_EPS
```
**Sources:** [SKILL.md:27-40](), [README.md:117-118](), [README.md:343-357]()

---

## Project Directory Structure

A project is organized into a specific folder hierarchy that separates high-level planning from granular episode drafting. This structure allows the Just-in-Time (JIT) mechanism to load only the necessary context for a specific command, preventing token overflow while maintaining narrative consistency.

### Standard Hierarchy
```text
your-project/
├── .drama-state.json        # Session metadata & progress tracking
├── creative-plan.md          # High-level story arc & strategy
├── characters.md             # Character profiles & relationship maps
├── episode-directory.md      # Full series outline & hook placement
├── episodes/                 # Individual script files (ep001.md, etc.)
├── reviews/                  # Quality assurance reports
├── compliance-report.md      # Regulatory & risk assessment
└── export/                   # Final aggregated production scripts
```
**Sources:** [README.md:321-341](), [SKILL.md:9-21]()

For a detailed breakdown of each file's content and its role in the production pipeline, see [Project Directory Structure & File Roles](#3.2).

---

## Just-in-Time (JIT) Reference Loading

To ensure the AI remains grounded in professional screenwriting methodology, the skill utilizes a JIT loading mechanism for its internal knowledge base. Instead of loading all domain knowledge at once, the system selectively reads documents from the `references/` directory based on the active command [SKILL.md:42-57]().

### Reference Loading Logic
The following table maps commands to the specific domain knowledge they consume:

| Command | Reference Documents Loaded | Purpose |
| :--- | :--- | :--- |
| `/start` | `genre-guide.md` | Define tropes and target audience [SKILL.md:48]() |
| `/plan` | `opening-rules.md`, `paywall-design.md`, `rhythm-curve.md`, `satisfaction-matrix.md` | Structure the 3-act arc and pacing [SKILL.md:111]() |
| `/characters` | `villain-design.md` | Construct the 4-tier antagonist system [SKILL.md:139]() |
| `/outline` | `paywall-design.md`, `rhythm-curve.md` | Map hooks and monetization points [SKILL.md:188]() |
| `/episode` | `opening-rules.md`, `rhythm-curve.md`, `satisfaction-matrix.md`, `hook-design.md` | Ensure micro-pacing and cliffhangers [SKILL.md:224]() |
| `/compliance` | `compliance-checklist.md` | Verify regulatory adherence [SKILL.md:55]() |

**Sources:** [SKILL.md:42-57](), [README.md:361-373]()

### Knowledge Retrieval Architecture
This diagram shows how the `SKILL.md` logic orchestrates the loading of static references and dynamic project files to generate content.

**Context Assembly Diagram**
```mermaid
graph LR
    subgraph "References (Static)"
        REF_GENRE["genre-guide.md"]
        REF_HOOK["hook-design.md"]
        REF_RHYTHM["rhythm-curve.md"]
    end

    subgraph "Project Assets (Dynamic)"
        ASSET_PLAN["creative-plan.md"]
        ASSET_CHARS["characters.md"]
        ASSET_OUTLINE["episode-directory.md"]
    end

    subgraph "Execution Engine"
        EP_LOGIC["/episode {N} Logic"]
        STATE_CHECK["State Validator"]
    end

    REF_HOOK --> EP_LOGIC
    REF_RHYTHM --> EP_LOGIC
    ASSET_CHARS --> EP_LOGIC
    ASSET_OUTLINE --> EP_LOGIC
    
    EP_LOGIC -->|Generates| EP_FILE["episodes/epNNN.md"]
    EP_LOGIC -.->|Updates| STATE_CHECK
```
**Sources:** [SKILL.md:46-56](), [SKILL.md:316-320](), [README.md:197-211]()

---

