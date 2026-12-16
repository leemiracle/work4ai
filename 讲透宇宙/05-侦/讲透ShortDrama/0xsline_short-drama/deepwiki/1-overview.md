<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- SKILL.md

</details>



The **Short Drama Screenplay Skill** is a professional-grade AI toolkit designed for the end-to-end production of micro-drama scripts (typically 50–100 episodes). It provides a structured, command-driven workflow that guides creators from initial concept and genre selection through character design, plotting, drafting, and final export [SKILL.md:1-5]().

The skill is built to support both domestic Chinese production standards and international "Overseas" standards (Hollywood style), ensuring that scripts are formatted correctly for their target markets [README.md:35-36]().

## Key Capabilities

The system integrates industry-standard methodology for short-form video content, including:

| Capability | Technical Implementation |
| :--- | :--- |
| **Genre Templates** | 13 mainstream micro-drama genres (e.g., CEO, Revenge, Rebirth) [README.md:29](). |
| **Villain Hierarchy** | A four-tier system (Cannon Fodder to Hidden Villain) to drive conflict [README.md:30](). |
| **Hook Design** | Five specific hook types (Suspense, Reversal, etc.) deployed at episode ends [README.md:31](). |
| **Rhythm Control** | A four-stage waveform model (15%/30%/35%/20%) to manage series pacing [README.md:32](). |
| **Monetization** | Strategic placement of paywalls (10-15% of total episodes) [README.md:33](). |
| **Dual Formatting** | Support for domestic (△/♪) and overseas (INT./EXT.) script conventions [README.md:35](). |

**Sources:** [README.md:25-37](), [SKILL.md:1-5]()

---

## Technical Architecture

The skill operates by bridging high-level creative intent ("Natural Language Space") with structured file outputs and state tracking ("Code Entity Space").

### System Workflow Diagram
This diagram illustrates how user commands interact with the underlying reference knowledge base and the state management system.

```mermaid
graph TD
    subgraph "User Interface"
        [Command_Input] -- "/start, /plan, /episode" --> [Command_Processor]
    end

    subgraph "Logic Engine (Code Entity Space)"
        [Command_Processor] -- "Read/Write" --> [State_Manager]
        [State_Manager] -. "tracks" .-> [".drama-state.json"]
        [Command_Processor] -- "JIT Loading" --> [Reference_Loader]
    end

    subgraph "Reference Knowledge Base (references/)"
        [Reference_Loader] --> ["genre-guide.md"]
        [Reference_Loader] --> ["rhythm-curve.md"]
        [Reference_Loader] --> ["hook-design.md"]
        [Reference_Loader] --> ["compliance-checklist.md"]
    end

    subgraph "Project Artifacts (Workspace)"
        [Command_Processor] --> ["creative-plan.md"]
        [Command_Processor] --> ["characters.md"]
        [Command_Processor] --> ["episodes/epNNN.md"]
    end
```
**Sources:** [SKILL.md:5-21](), [SKILL.md:42-57](), [README.md:321-341]()

---

## Core Components

### 1. Command Pipeline
The workflow is strictly sequential to ensure narrative consistency. Each command reads the output of previous steps and the global state [SKILL.md:316-321]().
*   `/start`: Initializes the project and creates `.drama-state.json` [SKILL.md:63-101]().
*   `/plan`: Generates the story backbone in `creative-plan.md` [SKILL.md:105-129]().
*   `/characters`: Develops the character roster and relationship maps in `characters.md` [SKILL.md:133-178]().
*   `/outline`: Produces the episode-by-episode directory in `episode-directory.md` [SKILL.md:182-214]().
*   `/episode`: Drafts specific scripts, saving them to the `episodes/` directory [SKILL.md:218-324]().

### 2. State & File Persistence
The system uses `.drama-state.json` to track variables such as `currentStep`, `genre`, `totalEpisodes`, and `completedEpisodes` [SKILL.md:28-40](). This allows the AI to maintain context across multiple sessions.

### 3. Knowledge-Driven Generation
Unlike generic LLM prompts, this skill utilizes a "Just-in-Time" (JIT) loading mechanism for its reference library. For example, the `/characters` command specifically loads `villain-design.md` to ensure villains follow the four-tier hierarchy [SKILL.md:53]().

### Code Entity Mapping
This diagram maps the functional requirements of a micro-drama to the specific files and state variables in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        [Narrative_Pacing]
        [Character_Conflict]
        [Monetization_Points]
        [Script_Formatting]
    end

    subgraph "Code Entity Space"
        [Narrative_Pacing] --> ["rhythm-curve.md"]
        [Character_Conflict] --> ["villain-design.md"]
        [Monetization_Points] --> ["paywall-design.md"]
        
        ["rhythm-curve.md"] --> [".drama-state.json"]
        ["villain-design.md"] --> ["characters.md"]
        ["paywall-design.md"] --> ["episode-directory.md"]
        
        [Script_Formatting] -- "mode: domestic" --> ["episodes/ (△ format)"]
        [Script_Formatting] -- "mode: overseas" --> ["episodes/ (INT./EXT. format)"]
    end
```
**Sources:** [SKILL.md:28-40](), [SKILL.md:46-56](), [README.md:213-232](), [README.md:280-292]()

---

## Documentation Roadmap

This wiki is organized into several detailed sub-pages:

*   **[Getting Started & Project Setup](#1.1)**: Instructions for installation and your first `/start` command.
*   **[Licensing & Contributing](#1.2)**: Details on the MIT License and how to contribute to the skill.
*   **Command Reference & Workflow**: Deep dives into each command from `/start` to `/export`.
*   **State Management & File Architecture**: Technical details on the JSON schema and directory structure.
*   **Reference Knowledge Base**: Detailed breakdowns of the rules governing hooks, rhythm, and compliance.
*   **Domestic vs. Overseas Production Modes**: A comparison of the two supported script standards.

**Sources:** [README.md:9-21]()

---

