<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 2 Command Reference & Workflow · fetched 2026-11-12 -->

# Command Reference & Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



The Short Drama Screenplay Skill operates through a structured, command-driven pipeline designed to guide a creator from a raw concept to a production-ready script. Each command transitions the project state and generates specific markdown artifacts, ensuring narrative consistency and professional formatting.

## Workflow Overview

The pipeline is divided into five primary phases, managed by the AI's internal state engine. This state is persisted in `.drama-state.json` [README.md:327-357](), allowing creators to resume work across different sessions without losing context.

### The Linear Command Chain

```mermaid
graph TD
    subgraph "Initialization Phase"
        Start["/start"] --> Plan["/plan"]
    end

    subgraph "Structure Phase"
        Plan --> Characters["/characters"]
        Characters --> Outline["/outline"]
    end

    subgraph "Production Phase"
        Outline --> Episode["/episode {N}"]
        Episode --> Review["/review {N}"]
        Review --> Compliance["/compliance"]
    end

    subgraph "Delivery Phase"
        Compliance --> Export["/export"]
        Overseas["/overseas (Toggle)"] -.-> Start
    end

    style Start stroke-width:2px
    style Export stroke-width:2px
```
**Sources:** [README.md:71-86](), [SKILL.md:23-40]()

---

## 1. Project Initialization: `/start` and `/plan` {#2.1}

The initialization phase defines the "DNA" of the project. The `/start` command configures the fundamental parameters—genre, audience, tone, and scale—which are then written to the state file [SKILL.md:63-101](). 

Following initialization, the `/plan` command builds the **Creative Plan**. This document establishes the three-act structure, maps the "Satisfaction Matrix" (爽感矩阵), and identifies the strategic placement of paywalls (付费卡点) [SKILL.md:105-129]().

For details, see [Project Initialization: /start and /plan](#2.1).

**Sources:** [README.md:101-139](), [SKILL.md:63-130]()

---

## 2. Character & Outline Generation: `/characters` and `/outline` {#2.2}

Once the strategy is set, the workflow moves to entity creation. The `/characters` command implements a unique **Four-Tier Villain System** (Cannon Fodder to Hidden Boss) to ensure escalating conflict [README.md:159-167](). It also generates a Mermaid relationship diagram to visualize character dynamics [SKILL.md:152-158]().

The `/outline` command then generates the `episode-directory.md`. This file acts as the roadmap for the entire series, marking "Key Episodes" (🔥) and "Paywall Episodes" (💰) based on a mathematical distribution of hooks [SKILL.md:182-214]().

For details, see [Character & Outline Generation: /characters and /outline](#2.2).

**Sources:** [README.md:142-195](), [SKILL.md:133-215]()

---

## 3. Episode Drafting: `/episode` {#2.3}

The drafting phase is where the narrative is fleshed out. The `/episode` command supports single, range, or sequential (`next`) modes [README.md:205-211](). The engine performs **Just-in-Time (JIT) Reference Loading**, pulling data from `characters.md` and `episode-directory.md` to ensure the script doesn't deviate from the established plan [SKILL.md:316-321]().

The output format adapts automatically based on the project mode (Domestic vs. Overseas), handling elements like camera marks (△) and music cues (♪) [README.md:213-240]().

For details, see [Episode Drafting: /episode](#2.3).

**Sources:** [README.md:197-241](), [SKILL.md:218-325]()

---

## 4. Quality Assurance: `/review` and `/compliance` {#2.4}

To maintain professional standards, the workflow includes built-in QA. The `/review` command evaluates episodes across five dimensions: Rhythm, Satisfaction Points, Dialogue, Format, and Consistency [SKILL.md:339-348](). 

The `/compliance` command runs a specialized check against "Red Lines" (prohibited content) and "Gray Zones" (risky content), ensuring the script is suitable for platform distribution [README.md:302-319]().

For details, see [Quality Assurance: /review and /compliance](#2.4).

**Sources:** [README.md:243-261](), [SKILL.md:328-383]()

---

## 5. Finalization & Export: `/export` and `/overseas` {#2.5}

The final phase aggregates all individual episode files and supporting documents into an `export/` directory [README.md:263-278](). 

The `/overseas` command is a global toggle that can be invoked at any time to switch the project's cultural and technical formatting. It transforms Chinese micro-drama tropes into Western equivalents (e.g., changing "Ancestral Halls" to "Court Scenes") and switches the script to Hollywood industry standards (INT./EXT.) [README.md:280-300]().

For details, see [Finalization & Export: /export and /overseas](#2.5).

**Sources:** [README.md:263-300](), [SKILL.md:88-98]()

---

## State & Data Flow Diagram

The following diagram illustrates how the command-driven workflow interacts with the codebase entities and the persistent `.drama-state.json`.

### Logic-to-Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space (Commands)"
        C1["/start"]
        C2["/plan"]
        C3["/characters"]
        C4["/outline"]
        C5["/episode"]
    end

    subgraph "Code Entity Space (State & Files)"
        State[".drama-state.json"]
        PlanFile["creative-plan.md"]
        CharFile["characters.md"]
        DirFile["episode-directory.md"]
        EpFiles["episodes/epNNN.md"]
    end

    C1 -->|"Initialize"| State
    C2 -->|"Read State / Write"| PlanFile
    C3 -->|"Read Plan / Write"| CharFile
    C4 -->|"Read Char / Write"| DirFile
    C5 -->|"Read All / Write"| EpFiles

    State -.->|"Tracks"| EpFiles
```
**Sources:** [README.md:321-357](), [SKILL.md:5-40]()

---

