# Page: Overview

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

# Page: Getting Started & Project Setup

# Getting Started & Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- SKILL.md

</details>



This page provides a technical guide for installing, initializing, and configuring the Short Drama Screenplay Skill. It details the directory architecture, the state management system, and the execution of the initial project setup command.

## Installation & Environment Setup

The Short Drama Screenplay Skill is designed to be integrated into AI programming assistants (such as Claude or similar IDE-based AI agents). It functions by loading a set of markdown-based reference documents and following a structured command pipeline.

### Installation Methods

There are two primary ways to install the skill depending on whether you want it available globally or restricted to a specific screenplay project.

| Method | Scope | Installation Command |
| :--- | :--- | :--- |
| **Global** | All projects | `git clone https://github.com/0xsline/short-drama.git ~/.claude/skills/short-drama` |
| **Project-level** | Specific folder | `git clone https://github.com/0xsline/short-drama.git .claude/skills/short-drama` |

**Sources:** [README.md:40-63]()

### Verification
Once installed, the skill is verified by initiating the AI assistant and entering the `/start` command. A successful installation will trigger the "Selection Guidance Interface" (选题引导界面) [README.md:65-68]().

---

## Project Initialization: The /start Command

The `/start` command is the entry point for all new projects. It defines the creative boundaries and technical parameters for the AI agent.

### Configuration Parameters
When `/start` is executed, the system prompts for the following configurations:

1.  **Genre (题材):** Selection of up to 2 genres from 13 mainstream templates (e.g., Overbearing CEO, Revenge, Rebirth) [README.md:107-109]().
2.  **Audience (受众):** Female-oriented, Male-oriented, or General audience [SKILL.md:78-78]().
3.  **Tone (调性):** Sweet, Sad, Dark, Humorous, etc [SKILL.md:79-79]().
4.  **Scale (集数):** Total episode count (standard options: 40, 60, 80, 100) [README.md:113-113]().
5.  **Mode (模式):** Domestic (Chinese standard) or Overseas (Hollywood standard) [README.md:115-115]().

### Data Flow: From Input to State
The following diagram illustrates how the `/start` command bridges natural language configuration to the underlying state management system.

**Initialization Data Flow**
```mermaid
graph TD
    User["User Input (/start)"] --> CmdStart["SKILL.md: /start command"]
    CmdStart --> LoadRef["Load references/genre-guide.md"]
    LoadRef --> Validate["Validate Genre & Scale"]
    Validate --> WriteState["Create .drama-state.json"]
    WriteState --> Confirm["Output: Direction Confirmation"]

    subgraph "Code Entity Space"
        CmdStart
        WriteState
    end

    subgraph "File System"
        StateFile[".drama-state.json"]
        GenreRef["references/genre-guide.md"]
    end

    WriteState -.-> StateFile
    LoadRef -.-> GenreRef
```
**Sources:** [SKILL.md:63-101](), [README.md:101-117]()

---

## State Management: .drama-state.json

The `.drama-state.json` file is the central source of truth for the project. It ensures persistence across different chat sessions, allowing the AI to "remember" the project settings and current progress.

### Schema Definition
The state file tracks both static configuration and dynamic progress.

| Key | Type | Description |
| :--- | :--- | :--- |
| `currentStep` | String | Current phase (e.g., `start`, `plan`, `characters`, `outline`, `episode`) |
| `genre` | Array | Selected genres |
| `totalEpisodes` | Integer | Target number of episodes |
| `completedEpisodes`| Array | List of episode numbers already written |
| `mode` | String | `domestic` or `overseas` |

**Sources:** [SKILL.md:28-40](), [README.md:345-357]()

---

## Directory Layout & File Roles

The skill operates within a specific directory structure. All artifacts generated by the AI are saved relative to the project root.

### Workspace Architecture
Upon completing the initial steps, the workspace will populate as follows:

```text
your-project/
├── .drama-state.json        # Progress & Config (Hidden)
├── creative-plan.md         # Output of /plan (Story backbone)
├── characters.md            # Output of /characters (Profiles & Relationships)
├── episode-directory.md     # Output of /outline (The Series Map)
├── episodes/                # Individual script files (ep001.md, etc.)
├── reviews/                 # QA reports for each episode
├── compliance-report.md     # Risk assessment output
└── export/                  # Final aggregated script
```
**Sources:** [README.md:321-341](), [SKILL.md:5-21]()

### File Generation Logic
The relationship between commands and the files they produce is strictly defined in the skill logic.

**Command-to-Artifact Mapping**
```mermaid
graph LR
    subgraph "User Commands"
        S["/start"]
        P["/plan"]
        C["/characters"]
        O["/outline"]
        E["/episode"]
    end

    subgraph "Artifacts (Code Entities)"
        DS[".drama-state.json"]
        CP["creative-plan.md"]
        CH["characters.md"]
        ED["episode-directory.md"]
        EP["episodes/epNNN.md"]
    end

    S --> DS
    P --> CP
    C --> CH
    O --> ED
    E --> EP

    DS -.-> P
    CP -.-> C
    CH -.-> O
    ED -.-> E
```
**Sources:** [SKILL.md:105-230](), [README.md:71-86]()

---

## Running the First Commands

1.  **Initialize:** Run `/start`. Choose your genre and target market (Domestic vs Overseas).
2.  **Generate Backbone:** Run `/plan`. The system will load `opening-rules.md` and `rhythm-curve.md` to create `creative-plan.md` [SKILL.md:111-127]().
3.  **Define Characters:** Run `/characters`. This populates `characters.md` using the 4-tier villain system defined in `villain-design.md` [SKILL.md:133-176]().
4.  **Map the Series:** Run `/outline`. This creates `episode-directory.md`, marking high-intensity episodes (🔥) and paywall traps (💰) [SKILL.md:182-210]().

**Sources:** [SKILL.md:105-214](), [README.md:71-86]()

---

# Page: Licensing & Contributing

# Licensing & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This page outlines the legal framework and community guidelines for the Short Drama Screenplay Skill. It details the MIT License terms, copyright requirements, and the technical implications of the open-source grant for developers looking to build derivative works or integrate this system into larger production pipelines.

## MIT License & Copyright

The Short Drama Screenplay Skill is released under the **MIT License**. This is a permissive free software license that puts very few restrictions on reuse and has high license compatibility.

### Key Provisions
The license grants any person obtaining a copy of the software and associated documentation files the following rights:
*   **Commercial Use**: You may use the software for commercial purposes.
*   **Modification**: You may modify the source code to suit specific production needs.
*   **Distribution**: You may redistribute the original or modified code.
*   **Sublicensing**: You may incorporate the code into larger projects and license those projects under different terms.

### Attribution Requirement
The only strict requirement is that the **copyright notice** and the **permission notice** must be included in all copies or substantial portions of the Software `[LICENSE:12-13]()`.

**Copyright Attribution:**
`Copyright (c) 2025 0xsline` `[LICENSE:3-3]()`

**Sources:**
* `[LICENSE:1-21]()`

---

## Technical Integration & Derivative Works

The open-source nature of this project allows developers to extend the core logic. Because the system relies on a Just-in-Time (JIT) reference loading mechanism, derivative works can easily swap out the domain knowledge stored in the `references/` directory while maintaining the command-driven architecture.

### Data Flow for Extensions
The following diagram illustrates how the `LICENSE` and core logic interact with external integrations or derivative modules.

**System Integration Architecture**
```mermaid
graph TD
    subgraph "Core_System [Short-Drama-Skill]"
        A["MIT_License [LICENSE]"] --> B["Command_Engine"]
        B --> C["/start"]
        B --> D["/episode"]
        B --> E["/export"]
    end

    subgraph "Derivative_Work [Third-Party_App]"
        F["Custom_UI"] --> G["API_Wrapper"]
        G --> B
    end

    subgraph "Legal_Requirement"
        H["Attribution_Notice"]
        A -.->|"Must Include"| H
    end
```
**Sources:**
* `[LICENSE:1-13]()`

---

## Contributing Guidelines

As an open-source project under `0xsline`, contributions are encouraged to improve the screenplay generation logic, localization mappings, and compliance checking accuracy.

### Contribution Flow
1.  **Forking**: Users are encouraged to fork the repository to experiment with new prompt engineering techniques or additional `references/` documentation.
2.  **Pull Requests**: When submitting a PR, ensure that any new logic adheres to the established state management schema defined in `.drama-state.json`.
3.  **No Warranty**: Contributors and users must acknowledge that the software is provided "as is," without warranty of any kind `[LICENSE:15-17]()`. The authors are not liable for any claims or damages arising from the use of the software `[LICENSE:17-21]()`.

### Code Entity Mapping
The following diagram maps the legal requirements to the physical entities within the codebase that must be maintained during contribution.

**Legal to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Legal_Space [Natural Language]"
        L1["Permission_Grant"]
        L2["Copyright_Holder"]
        L3["Liability_Limitation"]
    end

    subgraph "Code_Entity_Space [Filesystem]"
        E1["LICENSE_File [LICENSE:1-21]"]
        E2["State_File [.drama-state.json]"]
        E3["Reference_Docs [references/*.md]"]
    end

    L1 --- E1
    L2 --- E1
    L3 --- E1
    E2 -.->|"Persists_User_Data"| E3
```

**Sources:**
* `[LICENSE:1-21]()`

---

## Disclaimer

While the MIT License allows for broad usage, users of the Short Drama Screenplay Skill are responsible for ensuring that the generated content complies with local regulations. The `compliance-checklist.md` provided in the `references/` directory is a tool for risk mitigation but does not constitute legal advice.

**Sources:**
* `[LICENSE:15-21]()`

---

# Page: Command Reference & Workflow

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

# Page: Project Initialization: /start and /plan

# Project Initialization: /start and /plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/genre-guide.md

</details>



This page provides a technical reference for the initialization phase of the Short Drama Screenplay Skill. It covers the `/start` command, which establishes the project's foundational parameters and state, and the `/plan` command, which generates the comprehensive narrative and commercial strategy.

## 1. Project Initiation: The /start Command

The `/start` command is the entry point for all new screenplay projects. Its primary role is to initialize the `.drama-state.json` file and define the high-level configuration that governs subsequent AI generation logic.

### 1.1 Configuration Parameters
The command prompts the user for several key inputs that influence the "Natural Language Space" of the AI's creative engine:

| Configuration Item | Options / Range | Technical Impact |
| :--- | :--- | :--- |
| **Genre** | 13 mainstream types (up to 2-3 stacked) | Loads specific tropes from `genre-guide.md` |
| **Audience** | Male-oriented / Female-oriented / All-ages | Adjusts emotional resonance and satisfaction types |
| **Tone** | Sweet, Angsty, Sweet-Angsty, Cool, Burning, Comedy | Influences word choice and scene pacing |
| **Ending** | HE (Happy), BE (Bad), OE (Open) | Sets the final resolution logic in `/plan` |
| **Episodes** | 40, 60, 80, 100, or Custom | Determines the math for rhythm and paywall density |
| **Language** | zh-CN / en-US | Sets the output locale and formatting standards |
| **Mode** | Domestic / Overseas | Toggles between Chinese script marks (△/♪) and Hollywood standards |

Sources: [README.md:101-115](), [SKILL.md:63-86](), [references/genre-guide.md:98-104]()

### 1.2 State Persistence
Upon completion of the `/start` flow, the system initializes the `.drama-state.json` file. This file acts as the single source of truth for the project's lifecycle.

**State Initialization Logic:**
- `currentStep` is set to `"plan"`.
- `completedEpisodes` is initialized as an empty array `[]`.
- Configuration values are mapped to the JSON schema for Just-in-Time (JIT) reference loading in later steps.

Sources: [SKILL.md:27-40](), [README.md:343-357]()

---

## 2. Creative Planning: The /plan Command

The `/plan` command transforms the basic parameters from `/start` into a structured `creative-plan.md` file. It utilizes a multi-document JIT loading strategy to ensure the generated story follows industry-standard micro-drama mechanics.

### 2.1 Reference Integration
When `/plan` is executed, the engine injects four specific reference documents into its context to guide the generation:
1. `opening-rules.md`: Governs the "Golden 30-Second" rule and first 3 episodes.
2. `paywall-design.md`: Calculates the optimal placement of "Gold Traps."
3. `rhythm-curve.md`: Defines the four-stage series arc.
4. `satisfaction-matrix.md`: Maps out the distribution of emotional "payoffs."

Sources: [SKILL.md:46-57](), [SKILL.md:111-112]()

### 2.2 Core Output Components
The resulting `creative-plan.md` consists of eight mandatory technical sections:

1. **Title Candidates**: Three options with logic for click-through appeal.
2. **Spatiotemporal Background**: Era, location, and social hierarchy rules.
3. **Core Conflict**: A one-sentence logline and primary narrative driver.
4. **Three-Act Structure**:
    - **Act I (Setup)**: Episodes 1-15 (approx.), establishing the "inciting incident."
    - **Act II (Confrontation)**: The escalation of stakes and mid-point reversals.
    - **Act III (Resolution)**: The final battle and closure.
5. **Rhythm Waveform**: A textual representation of emotional peaks and troughs.
6. **Paywall Planning**: Specific episode numbers designated as "Gold Traps" (typically 10-15% of total count).
7. **Satisfaction Matrix**: A ratio-based distribution of the 8 types of "shuang" (satisfaction) points.
8. **Ending Design**: Final resolution of both the plot and the romantic/emotional arc.

Sources: [README.md:121-139](), [SKILL.md:113-127]()

---

## 3. Implementation Diagrams

### 3.1 Data Flow: From Command to State
The following diagram illustrates how the `/start` command populates the `StateTracker` and prepares the environment for the `/plan` command.

**Initialization Sequence Diagram**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command_Handler"
    participant State as ".drama-state.json"
    participant Ref as "references/genre-guide.md"

    User->>CLI: /start
    CLI->>Ref: Load Genre Definitions
    Ref-->>CLI: Return 13 Mainstream Genres
    CLI->>User: Display Genre/Audience/Tone Options
    User->>CLI: Input Selection (e.g., "Billionaire + Rebirth")
    CLI->>State: Write Initial Config
    Note over State: Set currentStep: "plan"<br/>Set mode: "domestic"
    CLI->>User: Confirm "Direction Locked"<br/>Prompt: /plan
```
Sources: [SKILL.md:63-101](), [README.md:101-117]()

### 3.2 Logic Mapping: Creative Planning Architecture
This diagram bridges the "Natural Language Space" (Story Concepts) to the "Code Entity Space" (Reference Files and Output Artifacts).

**Creative Planning Logic Flow**
```mermaid
graph TD
    subgraph "Input Entities"
        S[".drama-state.json"]
    end

    subgraph "Reference Knowledge Base"
        OR["opening-rules.md"]
        PD["paywall-design.md"]
        RC["rhythm-curve.md"]
        SM["satisfaction-matrix.md"]
    end

    subgraph "Processing Logic (/plan command)"
        direction TB
        CalcRhythm["Calculate Rhythm Curve<br/>(rhythm-curve.md)"]
        CalcPaywall["Calculate Gold Traps<br/>(paywall-design.md)"]
        MapSatisfaction["Map Satisfaction Points<br/>(satisfaction-matrix.md)"]
    end

    subgraph "Output Artifact"
        CP["creative-plan.md"]
    end

    S --> CalcRhythm
    S --> CalcPaywall
    S --> MapSatisfaction

    OR --> CalcRhythm
    RC --> CalcRhythm
    PD --> CalcPaywall
    SM --> MapSatisfaction

    CalcRhythm --> CP
    CalcPaywall --> CP
    MapSatisfaction --> CP
```
Sources: [SKILL.md:46-57](), [SKILL.md:105-130](), [README.md:121-140]()

## 4. Technical Constraints for /plan

When executing the `/plan` logic, the system adheres to specific micro-drama "industrial" constraints:
- **Paywall Density**: Must be 10-15% of total episodes. For a 60-episode series, exactly 6-9 episodes must be flagged as `💰`.
- **Rhythm Ratio**: 
    - Initial (15%)
    - Escalation (30%)
    - Storm (35%)
    - Final Battle (20%)
- **Genre Stacking**: Maximum of 3 genres allowed to prevent narrative incoherence.

Sources: [README.md:32-33](), [README.md:135-137](), [references/genre-guide.md:103]()

---

# Page: Character & Outline Generation: /characters and /outline

# Character & Outline Generation: /characters and /outline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/paywall-design.md
- references/villain-design.md

</details>



The character and outline generation phase transitions the abstract story structure defined in `/plan` into a concrete system of entities and a granular roadmap for production. This phase is governed by two primary commands: `/characters`, which establishes the four-tier villain system and relationship dynamics, and `/outline`, which maps the narrative arc across the specific episode count.

## Character System Generation: /characters

The `/characters` command builds a comprehensive role architecture. It is designed to ensure that every character serves a specific narrative or "satisfaction" function (爽点功能), preventing the inclusion of filler characters that do not contribute to the micro-drama's high-velocity pacing.

### Implementation Logic
When `/characters` is invoked, the system performs a Just-in-Time (JIT) load of `references/villain-design.md` [SKILL.md:133-140](). It uses the "Four-Tier Villain System" to ensure a steady progression of conflict intensity.

**The Four-Tier Villain Hierarchy:**
| Tier | Name | Role | Exit Strategy |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Cannon Fodder (小反派) | Early "warm-up" targets; easily defeated. | Immediate exit after face-slapping. |
| **Tier 2** | Mid-Tier (中反派) | Mid-term obstacles with resources. | Defeated in 2-3 major confrontations. |
| **Tier 3** | Boss (大反派) | Ultimate antagonist with deep motives. | Final showdown (2-3 episodes). |
| **Tier 4** | Hidden (隐藏反派) | Optional betrayal/reversal character. | Revealed in the final act for maximum shock. |

Sources: [references/villain-design.md:14-153](), [SKILL.md:170-175]()

### Relationship Mapping (Mermaid)
The system generates a Mermaid-formatted relationship diagram to visualize conflicts and emotional threads. This diagram is stored within `characters.md` [SKILL.md:152-158]().

**Entity Association Diagram: Character Logic to Code Artifacts**
This diagram bridges the conceptual character design to the resulting markdown structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Character Motive"]
        B["Villain Tiers"]
        C["Relationship Dynamics"]
    end

    subgraph "Code Entity Space (characters.md)"
        D["[Character Profile]"]
        E["[Mermaid Relationship Graph]"]
        F["[Character Arc Timeline]"]
    end

    A -->|mapped to| D
    B -->|defined via| E
    C -->|visualized in| E
    D -.->|persisted in| F
```
Sources: [SKILL.md:143-176](), [references/villain-design.md:207-225]()

## Series Outline Generation: /outline

The `/outline` command generates the `episode-directory.md` file. This is a high-density roadmap where every episode is assigned a core conflict or "satisfaction point" [SKILL.md:182-196]().

### Distribution Constraints
The engine enforces specific metadata ratios to ensure the series maintains commercial viability (hooks and paywalls):

*   **🔥 Critical Plot Episodes (25-35%):** Major turning points, reveals, or climaxes [SKILL.md:199-206]().
*   **💰 Paywall/Gold Trap Episodes (10-15%):** Strategically placed cliffhangers designed to trigger payment [SKILL.md:200-207]().
*   **Early Retention:** The first 10 episodes must contain at least 3 🔥 and 2 💰 markers [SKILL.md:205]().

### Paywall Strategy Integration
The `/outline` command references `references/paywall-design.md` to place 💰 markers. The system follows a "Sinking Cost" logic, placing the first paywall typically between episodes 8-12 [references/paywall-design.md:17-21]().

**Paywall Placement Logic:**
```mermaid
graph LR
    subgraph "Outline Engine"
        START["/outline Command"] --> LOAD["Load paywall-design.md"]
        LOAD --> CALC["Calculate Density (10-15%)"]
        CALC --> DIST["Distribute 💰 Markers"]
    end

    DIST --> P1["Ep 8-12: Identity Reveal"]
    DIST --> P2["Ep 18-25: Mid-point Twist"]
    DIST --> P3["Ep 35-45: Emotional Peak"]
    DIST --> P4["End-3: Final Battle"]
```
Sources: [references/paywall-design.md:15-37](), [SKILL.md:188-208]()

## Data Flow and Persistence

The outputs of these commands are stored as markdown files which serve as the "Context Memory" for the subsequent `/episode` command.

| Command | Reference Input | Output File | State Update (`.drama-state.json`) |
| :--- | :--- | :--- | :--- |
| `/characters` | `villain-design.md` | `characters.md` | `currentStep: "characters"` |
| `/outline` | `paywall-design.md`, `rhythm-curve.md` | `episode-directory.md` | `currentStep: "outline"` |

Sources: [SKILL.md:25-40](), [SKILL.md:176-178](), [SKILL.md:210-214]()

---

# Page: Episode Drafting: /episode

# Episode Drafting: /episode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/hook-design.md
- references/opening-rules.md

</details>



The `/episode` command is the core production engine of the Short Drama Screenplay Skill. It transforms the structural planning from previous stages into a formatted, production-ready script. The engine utilizes a Just-In-Time (JIT) reference loading system to ensure every episode adheres to genre-specific rhythms, hook strategies, and formatting standards (Domestic vs. Overseas).

## 1. Execution Modes

The command supports three primary operational modes to facilitate both granular control and rapid drafting.

| Mode | Syntax | Behavior |
| :--- | :--- | :--- |
| **Single** | `/episode {N}` | Generates a specific episode (e.g., `/episode 1`). |
| **Range** | `/episode {N}-{M}` | Batch generates a sequence of episodes (e.g., `/episode 3-5`). |
| **Next** | `/episode next` | Automatically identifies the next unwritten episode by checking `completedEpisodes` in `.drama-state.json`. |

**Sources:** [README.md:205-211](), [SKILL.md:226-229]()

## 2. Data Flow & Context Integration

Before generating content, the engine aggregates data from upstream assets to maintain narrative consistency.

### Contextual Inputs
1.  **State Tracking:** Reads `.drama-state.json` to determine the current `mode` (domestic/overseas), `language`, and `totalEpisodes` [SKILL.md:28-40]().
2.  **Character Integrity:** References `characters.md` to ensure dialogue styles, catchphrases, and motivations remain consistent [SKILL.md:316-320]().
3.  **Structural Blueprint:** Reads `episode-directory.md` to fetch the specific title, core conflict, and hook type assigned to the target episode [SKILL.md:319-320]().
4.  **Reference Knowledge:** Loads `hook-design.md`, `rhythm-curve.md`, and `satisfaction-matrix.md` to apply micro-structure rules [SKILL.md:224-225]().

### Diagram: /episode Data Pipeline
"This diagram illustrates how the /episode command synthesizes static references and dynamic project state into a final script."

```mermaid
graph TD
    subgraph "Input Space"
        STATE[".drama-state.json"]
        CHARS["characters.md"]
        DIR["episode-directory.md"]
    end

    subgraph "Knowledge Space (references/)"
        HOOK["hook-design.md"]
        RHYTHM["rhythm-curve.md"]
        OPEN["opening-rules.md"]
    end

    subgraph "Code Entity: /episode Command"
        JIT["JIT Context Loader"]
        FORMAT["Format Selector (Domestic/Overseas)"]
        GEN["Script Generator Engine"]
    end

    STATE --> JIT
    CHARS --> JIT
    DIR --> JIT
    HOOK --> GEN
    RHYTHM --> GEN
    OPEN -- "If N <= 3" --> GEN
    
    JIT --> FORMAT
    FORMAT --> GEN
    GEN --> OUTPUT["episodes/epNNN.md"]
```
**Sources:** [SKILL.md:42-57](), [SKILL.md:224-225](), [SKILL.md:316-320]()

## 3. Formatting Standards

The engine branches its output based on the `mode` selected during `/start`.

### 3.1 Domestic Mode (Chinese Standard)
Uses specific markers for camera movements and audio cues tailored for Chinese production teams.
*   **Scene Headings:** `## 场景一：地点·内/外·日/夜` [README.md:216]()
*   **Camera Marks:** Uses `△` (e.g., `△ 全景`, `△ 特写`) to denote shot sizes [README.md:220-232]().
*   **Audio Cues:** Uses `♪` for music atmosphere descriptions [README.md:218]().

### 3.2 Overseas Mode (Hollywood Standard)
Adopts Western screenplay conventions for international markets.
*   **Scene Headings:** `## Scene 1: INT. LOCATION - DAY` [README.md:288]()
*   **Camera Marks:** Uses standard English terminology (e.g., `WIDE SHOT`, `CLOSE-UP`) [README.md:289]().
*   **Dialogue:** Formatted as `**CHARACTER NAME**: (direction) "Dialogue"` [SKILL.md:295]().

**Sources:** [README.md:213-240](), [README.md:280-300](), [SKILL.md:231-305]()

## 4. Opening Rules (Episodes 1–3)

For the first three episodes, the engine strictly applies the "Golden 5-Second Rule" from `opening-rules.md`.

### Mandatory Opening Requirements
*   **Immediate Conflict:** No "slice-of-life" intros; the script must start with a high-impact conflict or reversal [references/opening-rules.md:17-23]().
*   **Template Selection:** The engine selects from 6 proven templates (e.g., "Direct Face-slapping," "Identity Reversal," or "Extreme Predicament") based on the genre [references/opening-rules.md:26-172]().
*   **Character Cap:** No more than 3 characters introduced in the first scene to avoid information overload [references/opening-rules.md:182]().

**Sources:** [SKILL.md:224](), [references/opening-rules.md:7-23](), [references/opening-rules.md:189-206]()

## 5. Hook Design & Termination

Every episode must end with a "Hook" to ensure viewer retention. The engine references `hook-design.md` to select the appropriate ending mechanism.

| Hook Type | Mechanism | Code Marker |
| :--- | :--- | :--- |
| **Suspense** | Question with no immediate answer | `🎣 End Hook` |
| **Reversal** | Sudden subversion of expectation | `🎣 End Hook` |
| **Emotion** | Peak emotional intensity before a cut | `🎣 End Hook` |
| **Crisis** | Immediate threat to the protagonist | `🎣 End Hook` |

### Diagram: Script Component Architecture
"This diagram maps the structural components of an episode script to the logic defined in the reference library."

```mermaid
classDiagram
    class EpisodeScript {
        +Metadata (Keywords, Hook Type)
        +Scene_Heading
        +Action_Description (△ / WIDE SHOT)
        +Dialogue (Character + Instruction)
        +Audio_Cues (♪ / Music cue)
        +End_Hook (🎣)
        +Next_Preview (📺)
    }

    class OpeningRules {
        <<Reference>>
        applyTo(Ep1_3)
    }

    class HookDesign {
        <<Reference>>
        applyToEnd(All)
    }

    class RhythmCurve {
        <<Reference>>
        governsSceneCount()
    }

    EpisodeScript ..> OpeningRules : "First 30 seconds"
    EpisodeScript ..> HookDesign : "Last 10 seconds"
    EpisodeScript ..> RhythmCurve : "3-5 scenes per episode"
```
**Sources:** [SKILL.md:231-305](), [references/hook-design.md:11-213](), [references/rhythm-curve.md:1-51]() (implied)

## 6. Technical Requirements for Generated Output

The `/episode` engine enforces the following constraints:
1.  **Length:** Minimum 800 Chinese characters or 600 English words per episode [SKILL.md:309]().
2.  **Scene Density:** 3–5 scenes per episode to maintain micro-drama pacing [SKILL.md:308]().
3.  **File Naming:** Files are saved in `episodes/` using three-digit padding (e.g., `ep001.md`) [SKILL.md:322]().
4.  **Consistency Check:** If the generated plot contradicts `episode-directory.md` or `characters.md`, the engine is instructed to flag the discrepancy to the user [SKILL.md:316-321]().

**Sources:** [SKILL.md:307-326](), [README.md:321-340]()

---

# Page: Quality Assurance: /review and /compliance

# Quality Assurance: /review and /compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/compliance-checklist.md

</details>



The Quality Assurance (QA) phase ensures that generated scripts meet industry standards for engagement, pacing, and regulatory safety. This phase is handled by two primary commands: `/review`, which provides a quantitative 50-point quality score, and `/compliance`, which performs a qualitative risk assessment against industry "Red Lines."

## 1. The Review System (/review)

The `/review` command executes a multi-dimensional analysis of a specific episode or a range of episodes. It uses a weighted scoring rubric to determine if a script is ready for export or requires a rewrite.

### 1.1. Scoring Dimensions
The system evaluates five core dimensions, each worth 10 points, for a total of 50 [SKILL.md:339-347]():

| Dimension | Evaluation Criteria |
| :--- | :--- |
| **Rhythm (Pacing)** | Opening speed, presence of "drag" segments, and the balance of tension/release [SKILL.md:343](). |
| **Satisfaction (Hooks)** | Quantity and intensity of "slap-in-the-face" or "payoff" moments [SKILL.md:344](). |
| **Dialogue** | Naturalism, character distinction, and removal of filler [SKILL.md:345](). |
| **Formatting** | Correct use of scene headings, camera marks (△), and music cues (♪) [SKILL.md:346](). |
| **Consistency** | Alignment with `characters.md` and previous episode logic [SKILL.md:347](). |

### 1.2. Implementation and Thresholds
The command generates a report saved to `reviews/ep{NNN}-review.md` [README.md:249](). Based on the total score, the engine suggests a workflow action:

*   **45-50 (Excellent):** Direct export [SKILL.md:376]().
*   **35-44 (Good):** Minor adjustments recommended [SKILL.md:377]().
*   **25-34 (Pass):** Revision required followed by a re-check [SKILL.md:378]().
*   **Below 25 (Fail):** Complete rewrite recommended [SKILL.md:379]().

### 1.3. Review Data Flow
The following diagram illustrates how the `/review` command interacts with existing artifacts and the state file.

**Review Command Logic**
```mermaid
graph TD
    subgraph "Input Space"
        EP["episodes/epNNN.md"]
        STATE[".drama-state.json"]
        CHARS["characters.md"]
    end

    subgraph "Code Entity: /review {N}"
        LOAD["Load Episode Content"]
        DIM["Evaluate 5 Dimensions"]
        SCORE["Calculate Total Score / 50"]
        SUGGEST["Generate Revision Suggestions"]
    end

    subgraph "Output Space"
        REPORT["reviews/epNNN-review.md"]
    end

    EP --> LOAD
    STATE --> LOAD
    CHARS --> DIM
    LOAD --> DIM
    DIM --> SCORE
    SCORE --> SUGGEST
    SUGGEST --> REPORT
```
**Sources:** [README.md:243-261](), [SKILL.md:328-381]()

---

## 2. Compliance Auditing (/compliance)

The `/compliance` command acts as a safety "guardrail" [references/compliance-checklist.md:5](). It scans the creative plan and episodes for content that could lead to platform de-platforming or legal issues.

### 2.1. Hierarchical Risk Management
Compliance is categorized into three priority levels to handle different types of content risks [references/compliance-checklist.md:270-295]():

1.  **Red Line (P0 - Immediate Deletion):** Political sensitivity, pornography, illegal acts, and harm to minors [references/compliance-checklist.md:14-55]().
2.  **Gray Zone (P1/P2 - Modification):** Values such as "money is everything," "vigilante justice," or excessive violence. These require "skillful avoidance" (e.g., ensuring legal consequences follow a violent act) [references/compliance-checklist.md:58-91]().
3.  **Positive Value Injection (P3):** Active promotion of justice, family harmony, and self-improvement [references/compliance-checklist.md:142-156]().

### 2.2. The Compliance Report
The command outputs a `compliance-report.md` [README.md:308](). It includes:
*   **Per-episode Checklist:** Scans for profanity, gore, and excessive intimacy [references/compliance-checklist.md:211-223]().
*   **Series-level Checklist:** Ensures "good triumphs over evil" and female characters have independent agency [references/compliance-checklist.md:228-237]().

**Compliance Risk Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        V["Violence"]
        P["Politics"]
        M["Money Worship"]
    end

    subgraph "Code Entity: references/compliance-checklist.md"
        RL["## 一、红线清单 (Red Line)"]
        GZ["## 二、高风险灰区 (Gray Zone)"]
        PV["## 四、正向价值观 (Positive Value)"]
    end

    subgraph "Code Entity: /compliance Command"
        SCAN["Scan episodes/ & creative-plan.md"]
        REPORT["Generate compliance-report.md"]
    end

    V -- "P0: Blood/Gore" --> RL
    P -- "P0: National Image" --> RL
    M -- "P1: Money solves all" --> GZ
    
    RL --> SCAN
    GZ --> SCAN
    PV --> SCAN
    SCAN --> REPORT
```
**Sources:** [README.md:302-319](), [references/compliance-checklist.md:8-10, 270-295]()

---

## 3. International Compliance Adaptations

When the system is in `overseas` mode (toggled via `/overseas` or `/start`), the compliance engine switches its focus [README.md:280-299]().

### 3.1. Cultural Mapping
The engine replaces Chinese-specific regulatory concerns with Western industry standards and regional sensitivities:
*   **Southeast Asia:** Focus on religious sensitivity [references/compliance-checklist.md:246]().
*   **Middle East:** Strict dress codes and alcohol prohibitions [references/compliance-checklist.md:247]().
*   **North America/Europe:** Emphasis on copyright, diversity, and "political correctness" [references/compliance-checklist.md:248]().

### 3.2. Legal Substitution
The `/compliance` command identifies Chinese-specific legal systems or social structures in the script and suggests universal or localized equivalents (e.g., changing "Household Registration" issues to "Visa/Immigration" issues in an overseas context) [references/compliance-checklist.md:257]().

**Sources:** [README.md:280-299](), [references/compliance-checklist.md:240-263]()

---

# Page: Finalization & Export: /export and /overseas

# Finalization & Export: /export and /overseas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/genre-guide.md

</details>



This section covers the concluding phases of the short drama production pipeline: aggregating all generated assets into a professional distribution format via the `/export` command and reconfiguring the entire creative engine for international markets using the `/overseas` toggle.

## The /export Command

The `/export` command serves as the final assembly line, taking fragmented episode files, character profiles, and metadata to generate a unified screenplay package. It ensures that the final output adheres to professional industry standards for production readiness.

### Implementation and Data Flow
The export process reads the current state from `.drama-state.json` to identify which episodes have been completed [SKILL.md:28-40](). It then scrapes the `episodes/` directory to compile the full script [SKILL.md:14-17]().

**Key Outputs in `export/` directory:**
*   **Unified Screenplay:** A single file containing all episodes in chronological order [README.md:273]().
*   **Character Sheets:** Extracted from `characters.md` for casting and wardrobe [README.md:274]().
*   **Scene List:** A breakdown of locations (INT./EXT.) for production scheduling [README.md:275]().
*   **Music Cue Sheet:** A compilation of all `♪` (Domestic) or `♪ Music cue` (Overseas) markers for the sound department [README.md:276]().

### Export Logic Diagram
The following diagram illustrates how the system transitions from individual markdown files to a finalized export package.

**Export Assembly Pipeline**
```mermaid
graph TD
    subgraph "Source_Assets"
        STATE[".drama-state.json"]
        EP_DIR["episodes/ep*.md"]
        CHAR_FILE["characters.md"]
    end

    subgraph "Export_Logic"
        PARSE["Parse CompletedEpisodes"]
        AGGREGATE["Aggregate Script Content"]
        EXTRACT["Extract Metadata (Scenes/Music)"]
    end

    subgraph "Final_Artifacts"
        FINAL_SCRIPT["export/{Title}-Full-Script.md"]
        CHAR_SHEET["export/Character-List.md"]
        SCENE_LIST["export/Scene-Index.md"]
    end

    STATE --> PARSE
    EP_DIR --> AGGREGATE
    CHAR_FILE --> CHAR_SHEET
    PARSE --> AGGREGATE
    AGGREGATE --> EXTRACT
    AGGREGATE --> FINAL_SCRIPT
    EXTRACT --> SCENE_LIST
```
**Sources:** [README.md:263-278](), [SKILL.md:9-21]()

---

## The /overseas Toggle

The `/overseas` command is a global state modifier that switches the skill from Chinese domestic standards to Western/Hollywood standards [README.md:280-282](). This affects formatting, linguistic style, and cultural tropes.

### Format Mapping
The system performs a structural transformation on the screenplay syntax to match international industry expectations.

| Element | Domestic (zh-CN) | Overseas (en-US) | Code Reference |
| :--- | :--- | :--- | :--- |
| **Scene Heading** | `## 场景一：地点·内/外·日/夜` | `## Scene 1: INT. LOCATION - DAY` | [README.md:288]() |
| **Camera Cues** | `△ 全景/中景/近景/特写` | `WIDE/MEDIUM/CLOSE-UP/DETAIL` | [README.md:289-232]() |
| **Music** | `♪ 配乐描述` | `♪ Music cue: Atmosphere` | [README.md:290]() |
| **Dialogue** | `**角色名**：（动作）台词` | `**NAME**: (action) Dialogue` | [README.md:291]() |

### Cultural Mapping & Adaptation
Beyond formatting, the `/overseas` mode utilizes the `genre-guide.md` and `compliance-checklist.md` to perform "Cultural Mapping" [references/genre-guide.md:121]().

1.  **Trope Substitution:**
    *   **Billionaire/CEO** replaces the "Domineering President" (霸道总裁) [references/genre-guide.md:125]().
    *   **Werewolf/Alpha** is introduced as a high-conversion S-tier Western trope [references/genre-guide.md:138]().
    *   **Charity Galas** replace traditional Chinese banquets [references/genre-guide.md:157]().
2.  **Conflict Resolution:**
    *   Replaces "Kneeling for forgiveness" with verbal apologies or resource-based retaliation to suit Western individualism [references/genre-guide.md:179]().
    *   Replaces "Filial Piety" (孝道) pressure with economic or emotional manipulation [references/genre-guide.md:178]().

### Overseas Mode Entity Relationship
This diagram shows how the `/overseas` command interacts with the state and reference files to alter the output of the `/episode` command.

**Overseas Transformation Logic**
```mermaid
graph LR
    CMD_OVERSEAS["/overseas Command"]
    STATE[".drama-state.json"]
    GENRE_GUIDE["references/genre-guide.md"]
    EP_GEN["/episode Generator"]

    CMD_OVERSEAS -->|"Update mode: 'overseas'"| STATE
    STATE -->|"Read mode"| EP_GEN
    GENRE_GUIDE -->|"Load Western Tropes"| EP_GEN
    EP_GEN -->|"Output"| EN_SCRIPT["Hollywood Format Script"]

    subgraph "Ref_Mapping"
        TR1["Billionaire"]
        TR2["Werewolf"]
        TR3["Secret Baby"]
    end
    GENRE_GUIDE --- Ref_Mapping
```
**Sources:** [README.md:280-300](), [SKILL.md:275-305](), [references/genre-guide.md:119-154]()

---

## Technical Specifications for Exported Assets

### Metadata Integration
During `/export`, the system injects metadata into the final file to assist production teams.
*   **Hook Distribution:** The export includes a summary of hook types (Suspense, Reversal, etc.) to ensure the series rhythm is maintained [README.md:187-194]().
*   **Paywall Positioning:** Episodes marked with `💰` are highlighted in the export to indicate where the platform should trigger payment prompts [README.md:182]().

### Compliance Verification
Before a final export is recommended, the `/compliance` command is typically invoked to generate a `compliance-report.md` [README.md:302-308](). This checks for:
*   **Red Lines:** Political sensitivity, violence, or illegal content [README.md:314]().
*   **International Adaptation:** Ensures that "Slapping faces" or "Extreme kneeling" is adjusted for the target market's cultural norms [references/genre-guide.md:184-185]().

**Sources:** [README.md:180-194](), [README.md:302-318](), [references/genre-guide.md:174-186]()

---

# Page: State Management & File Architecture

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

# Page: .drama-state.json Schema

# .drama-state.json Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- SKILL.md

</details>



The `.drama-state.json` file serves as the central persistence layer for the Short Drama Screenplay Skill. It tracks the progress of the screenplay generation pipeline, stores user-defined configuration parameters, and ensures that the system can resume operations across different sessions by maintaining a consistent state of the project.

## Purpose and Scope

This state file is initialized during the `/start` command and updated by every subsequent command in the workflow. It acts as the "Source of Truth" for the current project context, allowing the LLM to understand which stage of the creative process is active and which assets have already been generated.

## Field-by-Field Documentation

The following table details every field within the `.drama-state.json` object:

| Field | Type | Description | Valid Values / Constraints |
| :--- | :--- | :--- | :--- |
| `currentStep` | `string` | Tracks the active phase of the workflow. | `start`, `plan`, `characters`, `outline`, `episode`, `review`, `export` |
| `genre` | `array` | A collection of selected genres. Supports "genre stacking" (e.g., War God + Cute Baby). | Values from `references/genre-guide.md` |
| `audience` | `string` | The target demographic for the drama. | `Male-oriented`, `Female-oriented`, `All ages` |
| `tone` | `string` | The emotional and narrative atmosphere. | `爽燃` (Fast-paced), `甜虐` (Sweet/Sad), `搞笑` (Comedy), `暗黑` (Dark), `温情` (Warm) |
| `totalEpisodes` | `number` | The planned length of the series. | 50–60 (Compact), 60–80 (Standard), 80–100 (Long-line) |
| `completedEpisodes` | `array` | A list of integers representing successfully generated episode numbers. | Integers up to `totalEpisodes` |
| `language` | `string` | The output language for the scripts. | `zh-CN`, `en-US` (implied by English selection) |
| `mode` | `string` | The production standard and formatting style. | `domestic`, `overseas` |
| `dramaTitle` | `string` | The finalized title of the project. | Generated during `/plan` or user-defined |

Sources: [SKILL.md:27-40](), [SKILL.md:63-87]()

## State Transition Logic

The state progresses linearly through the command sequence. Each command validates the `currentStep` before execution to ensure prerequisite files (like `characters.md` or `episode-directory.md`) exist.

### State Transition Diagram

The following diagram illustrates how user commands trigger transitions within the `currentStep` field and update associated metadata.

**Title: State Machine and Command Flow**
```mermaid
graph TD
    INIT["[Start]"] -->|"/start"| START_STEP["currentStep: 'start'"]
    START_STEP -->|"/plan"| PLAN_STEP["currentStep: 'plan'"]
    PLAN_STEP -->|"/characters"| CHAR_STEP["currentStep: 'characters'"]
    CHAR_STEP -->|"/outline"| OUTLINE_STEP["currentStep: 'outline'"]
    OUTLINE_STEP -->|"/episode {N}"| EPISODE_STEP["currentStep: 'episode'"]
    EPISODE_STEP -->|"/review {N}"| REVIEW_STEP["currentStep: 'review'"]
    REVIEW_STEP -->|"/export"| EXPORT_STEP["currentStep: 'export'"]

    subgraph StateUpdates ["Metadata Updates"]
        START_STEP -.->|"Sets genre, audience, mode"| DB[".drama-state.json"]
        EPISODE_STEP -.->|"Updates completedEpisodes[]"| DB
        PLAN_STEP -.->|"Sets dramaTitle"| DB
    end
```
Sources: [SKILL.md:27-40](), [SKILL.md:63-214](), [SKILL.md:328-330]()

## Implementation Details

### Data Flow: From Natural Language to JSON
When a user executes `/start`, the system parses the natural language input (e.g., "I want a 60-episode Male-oriented revenge drama in English") and maps it to the schema.

**Title: Command Parsing to State Mapping**
```mermaid
graph LR
    USER["User Input: /start"] --> PARSER["SKILL.md Logic"]
    PARSER -->|Map Genre| STATE_GENRE["genre: ['Revenge']"]
    PARSER -->|Map Language| STATE_LANG["language: 'en-US'"]
    PARSER -->|Set Mode| STATE_MODE["mode: 'overseas'"]
    
    STATE_GENRE --> JSON[".drama-state.json"]
    STATE_LANG --> JSON
    STATE_MODE --> JSON
    
    JSON -->|Load Context| EPISODE_CMD["/episode {N}"]
    EPISODE_CMD -->|Check Mode| FORMATTER{"Formatting Engine"}
    FORMATTER -->|domestic| DOM_OUT["△/♪ Format"]
    FORMATTER -->|overseas| OVR_OUT["INT./EXT. Format"]
```
Sources: [SKILL.md:82-87](), [SKILL.md:231-305]()

### Persistence Rules
1.  **Initialization**: The file is created only after the user confirms the configuration at the end of the `/start` flow [SKILL.md:86-87]().
2.  **Incremental Updates**: The `completedEpisodes` array is updated every time a new `ep{NNN}.md` file is successfully saved to the `episodes/` directory [SKILL.md:322-324]().
3.  **Mode Switching**: If the `language` is set to English during `/start`, the `mode` automatically switches to `overseas`, which changes the prompt instructions for all subsequent episode generations [SKILL.md:84-85]().
4.  **Exclusion**: The `.drama-state.json` file is explicitly ignored by version control to allow for local-only project tracking [ .gitignore:2-2]().

### Valid Values and References
*   **Genre Selection**: Must align with the 13 mainstream categories defined in `references/genre-guide.md` [SKILL.md:69-75]().
*   **Episode Increments**: The `/episode next` command reads the `completedEpisodes` array, finds the maximum value, and generates `N+1` [SKILL.md:229-230]().

Sources: [SKILL.md:23-40](), [SKILL.md:218-230](), [SKILL.md:46-55]()

---

# Page: Project Directory Structure & File Roles

# Project Directory Structure & File Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- SKILL.md

</details>



This page documents the file-system artifacts produced by the Short Drama Screenplay Skill. Each file serves a specific role in the screenplay production pipeline, transitioning from high-level creative concepts to granular scene-by-scene scripts.

## Overview of Artifact Generation

The workflow is strictly command-driven, where each command consumes upstream files and produces downstream artifacts. State is persisted in a hidden JSON file to ensure continuity across sessions.

### Artifact Lifecycle Diagram

This diagram illustrates how commands (Code Space) generate specific files (Natural Language Space) and the dependencies between them.

**Artifact Flow & Command Association**

```mermaid
graph TD
    subgraph "Command Layer (Code Entities)"
        START["/start"]
        PLAN["/plan"]
        CHARS["/characters"]
        OUTLINE["/outline"]
        EPISODE["/episode {N}"]
        REVIEW["/review {N}"]
        COMP["/compliance"]
        EXPORT["/export"]
    end

    subgraph "File System (Project Directory)"
        STATE[".drama-state.json"]
        CREATIVE["creative-plan.md"]
        CHAR_MD["characters.md"]
        DIR_MD["episode-directory.md"]
        EP_DIR["episodes/epNNN.md"]
        REV_DIR["reviews/epNNN-review.md"]
        COMP_MD["compliance-report.md"]
        EXP_DIR["export/"]
    end

    START -->|creates/updates| STATE
    PLAN -->|reads STATE, writes| CREATIVE
    CHARS -->|reads CREATIVE, writes| CHAR_MD
    OUTLINE -->|reads CHAR_MD, writes| DIR_MD
    EPISODE -->|reads DIR_MD & CHAR_MD, writes| EP_DIR
    REVIEW -->|reads EP_DIR, writes| REV_DIR
    COMP -->|reads all MD, writes| COMP_MD
    EXPORT -->|aggregates all, writes| EXP_DIR
```

**Sources:** [README.md:73-86](), [README.md:321-341](), [SKILL.md:5-21]()

---

## Core Configuration & State

### `.drama-state.json`
The primary state management file. It acts as the "source of truth" for the AI agent to recover context between chat sessions.

*   **Role:** Tracks project metadata (genre, audience, tone), progress (completed episodes), and output settings (language, mode).
*   **Created by:** `/start` [README.md:117-118]()
*   **Key Fields:** `currentStep`, `totalEpisodes`, `completedEpisodes`, `mode` (domestic/overseas). [SKILL.md:28-40]()

**Sources:** [README.md:343-357](), [SKILL.md:25-40]()

---

## Creative Planning Artifacts

### `creative-plan.md`
The high-level architectural blueprint of the drama.

*   **Role:** Defines the three-act structure, rhythm curve, and paywall distribution.
*   **Created by:** `/plan` [README.md:127-128]()
*   **Key Sections:** Storyline, Three-Act Structure (入局/纠缠/决战), Satisfaction Matrix (爽感矩阵), and Paywall Planning. [README.md:129-139]()

### `characters.md`
The comprehensive character encyclopedia.

*   **Role:** Documents character arcs, motivations, and the hierarchical villain system.
*   **Created by:** `/characters` [README.md:148-149]()
*   **Key Components:** Mermaid relationship diagrams, 4-tier villain hierarchy (Small → Mid → Boss → Hidden), and character growth arcs. [SKILL.md:141-176]()

### `episode-directory.md`
The series-wide table of contents.

*   **Role:** Maps the plot to specific episodes, ensuring the rhythm follows the planned curve.
*   **Created by:** `/outline` [README.md:176-177]()
*   **Markers:** 🔥 (Key Plot Point), 💰 (Paywall/Gold Trap). [SKILL.md:198-202]()

**Sources:** [README.md:121-184](), [SKILL.md:105-214]()

---

## Production & Quality Artifacts

### `episodes/` (Directory)
Contains the actual screenplay files, named using a three-digit padding format (e.g., `ep001.md`).

*   **Role:** Stores individual episode scripts with scene headings, camera marks (`△`), and music cues (`♪`).
*   **Created by:** `/episode {N}` [README.md:203-205]()
*   **Data Flow:** Inherits formatting rules from the `mode` (domestic vs. overseas) defined in `.drama-state.json`. [SKILL.md:275-305]()

### `reviews/` (Directory)
Stores quality assessment reports for written episodes.

*   **Role:** Provides a 50-point scoring breakdown across five dimensions: Rhythm, Satisfaction, Dialogue, Format, and Consistency.
*   **Created by:** `/review {N}` [README.md:249-251]()
*   **Logic:** Recommends rewrites if the score falls below 25/50. [SKILL.md:375-379]()

### `compliance-report.md`
A safety and regulatory audit of the entire project.

*   **Role:** Scans for "Red Line" (Politics, Violence, Pornography) and "Gray Zone" risks.
*   **Created by:** `/compliance` [README.md:308-309]()

**Sources:** [README.md:197-259](), [README.md:302-319](), [SKILL.md:218-381]()

---

## Final Output

### `export/` (Directory)
The final distribution-ready folder.

*   **Role:** Aggregates all episodes into a single formatted document and includes production-ready metadata.
*   **Created by:** `/export` [README.md:269-270]()
*   **Contents:** Full script, Character List, Scene List, and BGM/Music Cue Table. [README.md:271-278]()

**Sources:** [README.md:263-278](), [SKILL.md:19-21]()

---

## Data Flow: Code to File Mapping

This diagram maps specific logic/functions to the files they manipulate.

**Function-to-File Mapping**

```mermaid
graph LR
    subgraph "Logic Layer (Code Space)"
        InitProc["InitializeState()"]
        PlanGen["GenerateCreativePlan()"]
        CharGen["BuildCharacterProfiles()"]
        OutlineGen["CalculateRhythmMarkers()"]
        Drafting["FormatScreenplay(mode)"]
        Scoring["CalculateQualityScore()"]
    end

    subgraph "Persistence Layer (File Space)"
        JSON[".drama-state.json"]
        PLAN["creative-plan.md"]
        CHAR["characters.md"]
        OUT["episode-directory.md"]
        EP["episodes/epNNN.md"]
        REV["reviews/epNNN-review.md"]
    end

    InitProc -.->|updates| JSON
    PlanGen -.->|writes| PLAN
    CharGen -.->|writes| CHAR
    OutlineGen -.->|writes| OUT
    Drafting -.->|writes| EP
    Scoring -.->|writes| REV

    JSON -->|provides mode/genre| Drafting
    PLAN -->|provides arc| CharGen
    CHAR -->|provides traits| Drafting
    OUT -->|provides hook type| Drafting
    EP -->|input for| Scoring
```

**Sources:** [README.md:117-118](), [README.md:321-341](), [SKILL.md:23-57](), [SKILL.md:316-322]()

---

# Page: Reference Knowledge Base

# Reference Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



The Reference Knowledge Base is a collection of eight specialized domain documents located in the `references/` directory. These files serve as the "brain" of the Short Drama Screenplay Skill, providing the AI engine with the specific industry heuristics, structural formulas, and compliance standards required to produce professional micro-drama content.

Rather than loading all knowledge at once, the system utilizes a Just-in-Time (JIT) loading mechanism. Specific reference files are injected into the LLM context only when relevant commands are executed, ensuring high precision and adherence to the methodology without overwhelming the context window. [SKILL.md:42-57]()

## Knowledge Loading Architecture

The following diagram illustrates how the `SKILL.md` orchestrator maps specific reference documents to the command-driven workflow.

**Diagram: JIT Knowledge Injection Flow**
```mermaid
graph TD
    subgraph "Command Layer"
        START["/start"]
        PLAN["/plan"]
        CHAR["/characters"]
        OUTLINE["/outline"]
        EPISODE["/episode"]
        COMP["/compliance"]
    end

    subgraph "Knowledge Base (references/)"
        G_GUIDE["genre-guide.md"]
        O_RULES["opening-rules.md"]
        P_DESIGN["paywall-design.md"]
        R_CURVE["rhythm-curve.md"]
        S_MATRIX["satisfaction-matrix.md"]
        V_DESIGN["villain-design.md"]
        H_DESIGN["hook-design.md"]
        C_CHECK["compliance-checklist.md"]
    end

    START --> G_GUIDE
    PLAN --> O_RULES
    PLAN --> P_DESIGN
    PLAN --> R_CURVE
    PLAN --> S_MATRIX
    CHAR --> V_DESIGN
    OUTLINE --> P_DESIGN
    OUTLINE --> R_CURVE
    EPISODE --> O_RULES
    EPISODE --> R_CURVE
    EPISODE --> S_MATRIX
    EPISODE --> H_DESIGN
    COMP --> C_CHECK
```
**Sources:** [SKILL.md:42-57](), [README.md:361-373]()

---

## Core Reference Areas

### 4.1 Genre Guide
Governs the 13 mainstream micro-drama genres, including definitions for "Overbearing CEO," "Rebirth," and "Suspense." It defines the core audience, typical "satisfaction points," and rhythm templates for each genre. It also contains the localization mapping for overseas markets.
*   **Primary Command:** `/start`
*   **Details:** [Genre Guide (genre-guide.md)](#4.1)

### 4.2 Hook Design
Defines the five core hook types (Suspense, Reversal, Emotion, Information, Crisis) used to maintain viewer retention at the end of every episode. It provides the mathematical distribution for hook types across a series. [README.md:187-194]()
*   **Primary Command:** `/episode`
*   **Details:** [Hook Design (hook-design.md)](#4.2)

### 4.3 Rhythm Curve
Provides the four-stage waveform model for the series arc: Initial (15%), Escalation (30%), Storm (35%), and Final Battle (20%). It ensures the narrative tension scales correctly toward the climax. [README.md:32]()
*   **Primary Commands:** `/plan`, `/outline`, `/episode`
*   **Details:** [Rhythm Curve (rhythm-curve.md)](#4.3)

### 4.4 Satisfaction Matrix
Categorizes "satisfaction points" (爽点) into archetypes like Identity Overpowering and Slap-in-the-face Revenge. It guides the density of these moments to prevent audience fatigue. [README.md:34]()
*   **Primary Commands:** `/plan`, `/episode`
*   **Details:** [Satisfaction Matrix (satisfaction-matrix.md)](#4.4)

### 4.5 Villain Design
Documents the four-tier hierarchy of antagonists: Cannon Fodder, Mid-Tier, Boss, and Hidden Villains. It ensures that the conflict scales in difficulty and emotional stakes. [README.md:159-167]()
*   **Primary Command:** `/characters`
*   **Details:** [Villain Design (villain-design.md)](#4.5)

### 4.6 Paywall Design
Strategically places "gold traps" (付费卡点) at 10-15% of the total episode count. It focuses on high-suspense cliffhangers designed to maximize conversion. [README.md:33]()
*   **Primary Commands:** `/plan`, `/outline`
*   **Details:** [Paywall Design (paywall-design.md)](#4.6)

### 4.7 Opening Rules
Focuses on the "Golden 5-Second Rule" and the critical structure of the first three episodes. It provides six templates to ensure the drama captures immediate attention.
*   **Primary Commands:** `/plan`, `/episode`
*   **Details:** [Opening Rules (opening-rules.md)](#4.7)

### 4.8 Compliance Checklist
The safety and quality filter. It maps Red Line prohibitions (Politics, Violence) and Gray Zone treatments to ensure the script is ready for platform publication. [README.md:312-318]()
*   **Primary Command:** `/compliance`
*   **Details:** [Compliance Checklist (compliance-checklist.md)](#4.8)

---

## Domain Mapping: Natural Language to Code Entities

The following table bridges the conceptual "Natural Language" requirements found in the references with the "Code Entities" (commands and files) that implement them.

| Conceptual Domain | Code Entity (Command) | Output Artifact | Reference Source |
| :--- | :--- | :--- | :--- |
| **Market Positioning** | `/start` | `.drama-state.json` | `genre-guide.md` |
| **Structural Pacing** | `/plan` | `creative-plan.md` | `rhythm-curve.md` |
| **Conflict Hierarchy** | `/characters` | `characters.md` | `villain-design.md` |
| **Retention Strategy** | `/outline` | `episode-directory.md` | `paywall-design.md` |
| **Narrative Execution** | `/episode` | `episodes/epNNN.md` | `hook-design.md` |
| **Risk Mitigation** | `/compliance` | `compliance-report.md` | `compliance-checklist.md` |

**Sources:** [SKILL.md:61-383](), [README.md:321-341]()

---

# Page: Genre Guide (genre-guide.md)

# Genre Guide (genre-guide.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/genre-guide.md

</details>



This page documents the structural foundations of the Short Drama Screenplay Skill's narrative engine. It defines the 13 core genres supported by the system, the logic for combining them (Genre Stacking), and the cultural mapping rules used when the system transitions from Domestic (Chinese) to Overseas (Western) production modes.

## 1. Mainstream Micro-Drama Genres

The system recognizes 13 distinct genres, each with specific audience profiles and "satisfaction points" (爽点). These definitions are utilized by the `/start` command to initialize the project state and by the `/plan` command to align the narrative arc with audience expectations.

| Genre | Core Audience | Key "Satisfaction" Hooks | Typical Setting |
| :--- | :--- | :--- | :--- |
| **Urban Romance** | Females, 20-35 | Reconciliation, deep confession, dumping "scumbags" | Offices, cafes, apartments |
| **Overbearing CEO** | Females, 18-40 | Identity crushing, protective male lead, high-society face-slapping | Corporate HQs, mansions, auctions |
| **Sweet Pet** | Females, 18-28 | High-sugar moments, jealous male lead, constant pampering | Campuses, workplaces, shared living |
| **Rebirth/Time-Travel** | Unisex, 20-35 | Foresight advantage, revenge, rewriting destiny | Key historical turning points |
| **War God Return** | Males, 25-45 | Hidden identity reveal, crushing arrogant foes, family protection | Military discharge, underworld, family biz |
| **Palace Intrigue** | Females, 20-40 | Strategic counter-attacks, outsmarting rivals, emperor's favor | Imperial palaces, harems, courts |
| **Inspirational Counter-attack** | Unisex, 20-35 | Underdog victory, skill mastery, falling of villains | Workplace, business competitions |
| **Family Ethics** | Females, 30-50 | Punishing toxic in-laws, inheritance truth, moral justice | Family dinners, shared homes |
| **Cute Baby** | Females, 25-40 | Genius child assists parents, witty child remarks, reunion | Kindergartens, amusement parks |
| **Suspense/Detective** | Unisex, 22-40 | Plot twists, culprit reveal, deductive superiority | Crime scenes, interrogation rooms |
| **Soft Sci-Fi** | Males, 20-35 | Superpowers, system leveling, time loops, tech advantage | System interfaces, future cities |
| **Apocalypse Rebirth** | Males, 20-35 | Resource hoarding, crisis management, team building | Post-disaster zones, zombie outbreaks |
| **Comedy** | General | Absurd reversals, punchlines, misunderstanding humor | Daily life scenarios |

**Sources:** [references/genre-guide.md:3-95]()

---

## 2. Genre Stacking Rules

The system allows for multi-genre configuration to increase market competitiveness. These rules are enforced during the project initialization phase.

*   **Primary + Secondary Structure:** The primary genre sets the tone; secondary genres add unique flavor [references/genre-guide.md:102-102]().
*   **Maximum Stack:** No more than 3 genres may be stacked to avoid narrative fragmentation [references/genre-guide.md:103-103]().
*   **Conflict Avoidance:** Certain combinations (e.g., Dark Suspense + Pure Comedy) are flagged as conflicting unless an intentional contrast is specified [references/genre-guide.md:104-104]().

### Common Stacking Formulas
| Combination | Effect | Example Title |
| :--- | :--- | :--- |
| **War God + Cute Baby** | Tough guy with a soft spot for child | *The War God Daddy Returns* |
| **CEO + Rebirth** | Business domination with future knowledge | *Back as the CEO's Muse* |
| **Suspense + Rebirth** | Solving a murder with past-life memories | *I Know the Killer After Rebirth* |

**Sources:** [references/genre-guide.md:98-116]()

---

## 3. Implementation: From Natural Language to State

The following diagram illustrates how the `genre-guide.md` data informs the initialization logic within the `Short Drama Screenplay Skill` workflow.

### Genre Logic Flow
"This diagram shows how the `/start` command parses genre inputs and stores them in the `.drama-state.json` file."

```mermaid
graph TD
    A["User Input (/start)"] --> B["Command Handler: /start"]
    B --> C["Reference Loader: genre-guide.md"]
    C --> D{"Validation Engine"}
    D -- "Valid Stack (<=3)" --> E["Update .drama-state.json"]
    D -- "Invalid Stack" --> F["Error: Conflict/Too Many"]
    E --> G["State: genre: ['CEO', 'Rebirth']"]
    G --> H["Prompt Generator: /plan"]
    H --> I["creative-plan.md Output"]

    subgraph "State Entities"
        E
        G
    end
```

**Sources:** [references/genre-guide.md:98-106](), [3.1. .drama-state.json Schema]()

---

## 4. Internationalization (Overseas Mode)

When the system is toggled to `Overseas Mode`, it utilizes a cultural mapping table to substitute Chinese tropes with Western equivalents.

### Cultural Mapping Table
| Chinese Trope | Western Equivalent (US/EU) | Cultural Logic |
| :--- | :--- | :--- |
| Overbearing CEO | **Billionaire/CEO** | Wealth/Power focus |
| War God | **Special Forces/Ex-Military** | Individual combat prowess |
| Cultivation (修仙) | **Werewolf/Vampire/Alpha** | Supernatural hierarchy |
| Ancestral Hall | **Court Scene** | Legal authority vs. Elder authority |
| Red Envelope/Gift | **Charity Gala** | High-society social currency |
| Filial Piety Pressure | **Economic/Trust Fund Control** | Shift from moral to financial leverage |

**Sources:** [references/genre-guide.md:121-132](), [references/genre-guide.md:154-186]()

### Western Trope Tiering (ReelShort/DramaBox Standards)
The system prioritizes these elements when generating scripts in `Overseas Mode`:
*   **S-Tier:** Billionaire Romance, Werewolf/Alpha, Flash Marriage, Secret Baby.
*   **A-Tier:** Revenge/Payback, Hidden Identity, Rejected Mate, Mafia Romance.
*   **B-Tier:** Royal Romance, Fake Dating, Enemies to Lovers.

**Sources:** [references/genre-guide.md:134-153]()

---

## 5. Script Formatting & Dialogue Adaptation

The `Overseas Mode` triggers a transformation in how dialogue and scene headings are generated, moving away from Chinese "△" notation to Hollywood standards.

### Mapping Logic: Domestic vs. Overseas
"This diagram maps the internal logic switches between domestic and international script generation."

```mermaid
graph LR
    subgraph "Input Logic"
        START["/episode Command"]
        STATE[".drama-state.json (mode)"]
    end

    subgraph "Formatting Engine"
        START --> MODE_CHECK{"Check Mode"}
        STATE --> MODE_CHECK
        
        MODE_CHECK -- "Domestic" --> CN_FORMAT["Use △ / ♪ notation"]
        MODE_CHECK -- "Overseas" --> US_FORMAT["Use INT./EXT. / WIDE SHOT"]
    end

    subgraph "Linguistic Engine"
        CN_FORMAT --> CN_DIALOGUE["Direct Translation / Proverbial"]
        US_FORMAT --> US_DIALOGUE["Contractions (I'm, Don't) / Slang"]
    end

    CN_DIALOGUE --> OUT_CN["epNNN.md (CN Style)"]
    US_DIALOGUE --> OUT_US["epNNN.md (US Style)"]
```

### Key Dialogue Rules for Overseas
1.  **Contractions:** Use `I'm`, `don't`, `can't` instead of formal `I am`, `do not` [references/genre-guide.md:190-190]().
2.  **Fillers:** Naturalize with `Well...`, `Look,`, `Honestly?` [references/genre-guide.md:192-192]().
3.  **Prohibition of Literal Translation:**
    *   "Give face" → "Show respect" [references/genre-guide.md:195-195]().
    *   "Eat vinegar" → "Get jealous" [references/genre-guide.md:195-195]().

**Sources:** [references/genre-guide.md:187-196]()

---

# Page: Hook Design (hook-design.md)

# Hook Design (hook-design.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/hook-design.md

</details>



The **Hook Design** module is a core component of the Short Drama Screenplay Skill's knowledge base. It defines the structural "gravity" used at the end of every episode to ensure viewer retention. In the context of micro-dramas, the hook is the primary driver of the "swipe-up" action or the "unlock" decision at paywalls.

## Core Philosophy: The 10-Second Rule
Every episode end is a "gate." The viewer's decision to continue or leave is made in the final 10 seconds of an episode. The hook formula is to create a question the viewer *must* answer, and then withhold that answer until the next episode [references/hook-design.md:3-8]().

## The Five Hook Types
The system utilizes five distinct hook archetypes, each with specific sub-modes and implementation mechanics.

### 1. Suspense Hook (悬念钩)
*   **Mechanism:** Establish expectation → Approach answer → Cut before reveal [references/hook-design.md:19-19]().
*   **Sub-modes:**
    *   **Identity:** Real identity about to be revealed.
    *   **Result:** Outcome of an event is pending (e.g., a pregnancy test result).
    *   **Choice:** Protagonist faces a difficult dilemma.
    *   **Arrival:** Someone arrives, but their identity is hidden.
    *   **Discovery:** A character finds something shocking that the audience cannot see [references/hook-design.md:23-29]().

### 2. Reversal Hook (反转钩)
*   **Mechanism:** Audience expects A → Final second reveals B → Cut [references/hook-design.md:55-55]().
*   **Sub-modes:** Identity reversal, situational reversal, relationship reversal (e.g., DNA test results), time reversal, and motive reversal [references/hook-design.md:59-65]().
*   **Constraint:** Use no more than 5-7 times per series to avoid audience immunity [references/hook-design.md:85-85]().

### 3. Emotion Hook (情绪钩)
*   **Mechanism:** Emotional buildup → Temperature rise → Peak approach → Cut [references/hook-design.md:95-95]().
*   **Sub-modes:** Interrupted kiss/confession, heartbreak peak, misunderstanding explosion, painful decision, or near-reunion [references/hook-design.md:99-105]().

### 4. Information Hook (信息钩)
*   **Mechanism:** Reveal critical global info → Start interpretation → Stop halfway → Cut [references/hook-design.md:138-138]().
*   **Sub-modes:** Evidence exposure, overheard secrets, memory flashes, discovery of hidden documents (wills/contracts), or connecting scattered clues [references/hook-design.md:142-148]().

### 5. Crisis Hook (危机钩)
*   **Mechanism:** Illusion of peace/victory → Sudden threat → Danger approaches → Cut [references/hook-design.md:179-179]().
*   **Sub-modes:** Sudden attack, betrayal (backstabbing), exposure of a secret, countdown (time limit), or a dead-end predicament [references/hook-design.md:183-189]().

---

## Technical Deployment Strategy

The deployment of hooks is managed across the series arc in four phases, ensuring the intensity matches the narrative progression.

### Phase-Based Configuration
| Phase | Range | Primary Hooks | Intensity | Frequency |
| :--- | :--- | :--- | :--- | :--- |
| **Initial (起势)** | 0% - 15% | Suspense, Information | Medium | Every episode [references/hook-design.md:221-225]() |
| **Escalation (攀升)** | 15% - 45% | Suspense, Emotion, Reversal | Medium-High | Every episode; Strongest at Paywalls [references/hook-design.md:227-231]() |
| **Storm (风暴)** | 45% - 80% | Reversal, Crisis, Information | High | Every episode; Dual-stacking allowed [references/hook-design.md:233-237]() |
| **Final Battle (决战)** | 80% - 100% | Crisis, Reversal, Suspense | Maximum | Every episode except the finale [references/hook-design.md:239-244]() |

### Hook Stacking Rules
The system allows stacking hooks for exponential impact but imposes constraints to prevent cognitive overload [references/hook-design.md:260-273]().

*   **Valid Combinations:**
    *   `Suspense + Emotion`: Question + Heartbeat.
    *   `Reversal + Crisis`: A reversal that triggers immediate danger.
    *   `Information + Suspense`: New info leading to a bigger mystery.
    *   `Crisis + Emotion`: Emotional choice during danger.
*   **Prohibited Combinations:**
    *   `Reversal + Reversal`: Dilutes the shock value.
    *   `Information + Information`: Causes information overload.
    *   `Triple Stacks`: Generally avoided as the audience cannot process them.

---

## Data Flow & System Integration

The hook design logic is utilized by the `/outline` and `/episode` commands to ensure structural integrity.

### Hook Generation Logic Flow
The following diagram illustrates how the `Hook Design` reference influences the script generation via the `EPISODE_ENGINE`.

Title: Hook Integration in Script Generation
```mermaid
graph TD
    subgraph "Reference Space"
        HOOK_REF["references/hook-design.md"]
        PAYWALL_REF["references/paywall-design.md"]
    end

    subgraph "Code Entity Space"
        CMD_OUTLINE["/outline command"]
        CMD_EPISODE["/episode command"]
        EPISODE_DIR["episode-directory.md"]
        EP_FILE["episodes/epNNN.md"]
    end

    HOOK_REF -->|Provides Hook Types| CMD_OUTLINE
    PAYWALL_REF -->|Identifies Gold Traps| CMD_OUTLINE
    
    CMD_OUTLINE -->|Distributes Hooks| EPISODE_DIR
    
    EPISODE_DIR -->|JIT Context| CMD_EPISODE
    HOOK_REF -->|Formatting Rules| CMD_EPISODE
    
    CMD_EPISODE -->|Generates Script with Hook| EP_FILE
    
    EP_FILE -->|Self-Check| QUALITY_PROTOCOL["Quality Protocol Table"]
end
```
**Sources:** [references/hook-design.md:216-245](), [references/hook-design.md:277-290]()

### Paywall Integration
The system distinguishes between "Normal Hooks" and "Paywall Hooks." A Paywall Hook must combine the **Strongest Hook** + **Highest Emotion** + **Most Critical Moment** to force a purchase decision [references/hook-design.md:280-290]().

---

## Quality Self-Check Protocol

The system applies a mandatory check for every episode generated via the `/episode` command.

| Check Item | Standard | Failure Handling |
| :--- | :--- | :--- |
| **Unanswered Question** | At least 1 urgent mystery | Add suspense elements |
| **Emotional Peak** | High emotional state at end | Strengthen buildup |
| **Cut Timing** | Sudden stop at critical point | Adjust cut-off line |
| **Continuity** | Natural transition to next ep | Check bridge logic |
| **Relevance** | Tied to core plot | Replace with core hook |
| **Repetition** | No same type for 3 consecutive eps | Rotate hook type |

**Sources:** [references/hook-design.md:294-304]()

### Fatal Errors (Red Lines)
The engine is programmed to avoid these "Fatal Hook Problems":
1.  **Hard Ending:** No hook provided; no reason to continue [references/hook-design.md:306]().
2.  **Instant Resolution:** Hook is solved in the first seconds of the next episode (Fake Suspense) [references/hook-design.md:307]().
3.  **Information Overload:** Giving too much info so the audience guesses the answer [references/hook-design.md:310]().

---
**Sources:**
*   [references/hook-design.md:1-311]()

---

# Page: Rhythm Curve (rhythm-curve.md)

# Rhythm Curve (rhythm-curve.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/rhythm-curve.md

</details>



This page details the structural mechanics of pacing within the Short Drama Screenplay Skill. It defines the "Tension-Release" waveform model, the micro-structure of individual episodes, and the macro-progression of a series across four distinct phases. These principles ensure that the generated scripts maintain high viewer retention through strategic hook placement and emotional intensity management.

## 1. Core Philosophy: The Waveform Model

The rhythm of a micro-drama is not a constant high-intensity "rush," but rather a oscillating waveform described as **Tension → Accumulation → Release → Breathing → New Accumulation** [references/rhythm-curve.md:7-7](). Constant acceleration leads to audience fatigue; effective rhythm uses "peaks and valleys" to create an addictive viewing experience [references/rhythm-curve.md:5-5]().

### Rhythm Control Ratios
The skill applies specific acceleration/deceleration ratios based on the current narrative phase to maintain momentum.

| Phase | Acceleration : Deceleration Ratio | Description |
| :--- | :--- | :--- |
| **Initial** | 6:4 | Slightly fast; building information [references/rhythm-curve.md:221-221]() |
| **Escalation** | 7:3 | Continuous acceleration [references/rhythm-curve.md:222-222]() |
| **Storm** | 8:2 | Extreme speed; minimal breathing [references/rhythm-curve.md:223-223]() |
| **Final Battle** | 9:1 → 3:7 | Peak speed followed by rapid cooldown [references/rhythm-curve.md:224-224]() |

**Sources:** [references/rhythm-curve.md:219-225]()

---

## 2. Single-Episode Micro-Structure (1-3 Minutes)

Each episode functions as a "Micro Three-Act Play" [references/rhythm-curve.md:13-13](). The engine enforces a strict structure to prevent "information vacuums" where the plot fails to progress.

### Structure Breakdown
1.  **The Hook (First 30s):** Captures attention. For Episode 1, it uses templates from `opening-rules.md`. For subsequent episodes, it spends ~5 seconds resolving the previous cliffhanger before introducing a new conflict [references/rhythm-curve.md:15-29]().
2.  **Conflict Escalation (Middle 60-90s):** Drives the plot through 2-3 scenes. Scene 1 usually carries the most information, while Scene 2 increases pressure via villain actions or misunderstandings [references/rhythm-curve.md:31-41]().
3.  **Payoff/Hook (Last 30s):** Either resolves the current episode's conflict while hinting at a new crisis (Standard) or cuts hard at the peak of emotion (Paywall/Cliffhanger) [references/rhythm-curve.md:48-63]().

### Micro-Structure Data Flow
The following diagram shows how the `rhythm-curve.md` logic influences the generation of an episode file via the `/episode` command.

**Diagram: Episode Rhythm Logic Mapping**
```mermaid
graph TD
    subgraph "Knowledge Base: rhythm-curve.md"
        [RC_HOOK]:::logic --> [RC_CONFLICT]:::logic
        [RC_CONFLICT]:::logic --> [RC_PAYOFF]:::logic
        classDef logic stroke-dasharray: 5 5
    end

    subgraph "Code Execution: /episode"
        [Episode_Gen] --> [Apply_Hook_Logic]
        [Apply_Hook_Logic] --> [Apply_Escalation_Logic]
        [Apply_Escalation_Logic] --> [Apply_Cliffhanger_Logic]
    end

    [RC_HOOK] -- "Governs" --> [Apply_Hook_Logic]
    [RC_CONFLICT] -- "Governs" --> [Apply_Escalation_Logic]
    [RC_PAYOFF] -- "Governs" --> [Apply_Cliffhanger_Logic]

    [Apply_Cliffhanger_Logic] -- "Writes to" --> [epNNN.md]
```
**Sources:** [references/rhythm-curve.md:11-63]()

---

## 3. Four-Stage Macro Waveform

The series arc is divided into four stages, each with specific climax intensities (rated 1-5 stars) and frequency requirements.

### Stage 1: Initial (0% - 15%)
*   **Focus:** Rapidly establishing the core 5 characters and the protagonist's predicament [references/rhythm-curve.md:101-102]().
*   **Rhythm:** Small climaxes (★★☆☆☆) every 2-3 episodes [references/rhythm-curve.md:95-96]().
*   **Constraint:** Do not reveal major secrets or introduce too many characters [references/rhythm-curve.md:109-112]().

### Stage 2: Escalation (15% - 45%)
*   **Focus:** Main conflict expansion and the first defeat of a "Mid-Tier" villain [references/rhythm-curve.md:126-129]().
*   **Rhythm:** Medium climaxes (★★★☆☆) every 5-7 episodes [references/rhythm-curve.md:120-121]().
*   **Technique:** "Two steps forward, one step back"—the protagonist wins small but faces larger setbacks [references/rhythm-curve.md:136-136]().

### Stage 3: Storm (45% - 80%)
*   **Focus:** Core secrets revealed; protagonist hits their absolute lowest point followed by a rebound [references/rhythm-curve.md:152-156]().
*   **Rhythm:** Large climaxes (★★★★☆) every 3-5 episodes [references/rhythm-curve.md:146-147]().

### Stage 4: Final Battle (80% - 100%)
*   **Focus:** Ultimate confrontation and resolution of all subplots [references/rhythm-curve.md:180-184]().
*   **Rhythm:** Peak intensity (★★★★★). The final battle should span 2-3 episodes [references/rhythm-curve.md:173-189]().

**Sources:** [references/rhythm-curve.md:67-192]()

---

## 4. Genre-Specific Rhythm Presets

The system adjusts the rhythm curve based on the genre selected during `/start`.

| Genre | Pacing Characteristic | Climax Distribution |
| :--- | :--- | :--- |
| **God of War** | Extremely Fast | Evenly spaced "slap-in-the-face" moments [references/rhythm-curve.md:233-233]() |
| **CEO/Romance** | Medium-Fast | Alternating "Sweet vs. Anguish" waveform [references/rhythm-curve.md:234-234]() |
| **Rebirth** | Extremely Fast | Layered "Butterfly Effect" progression [references/rhythm-curve.md:236-236]() |
| **Suspense** | Medium | Loop of Clue → Inference → Reversal [references/rhythm-curve.md:237-237]() |

**Sources:** [references/rhythm-curve.md:231-240]()

---

## 5. Rhythm Self-Check List

The `/review` command utilizes this checklist to validate the rhythm of generated content. Failure to meet these criteria triggers a rewrite suggestion.

*   **Emotional Fluctuation:** Does the 5-episode block have peaks and valleys? [references/rhythm-curve.md:250-250]()
*   **Information Density:** Is there at least one new development per episode? [references/rhythm-curve.md:251-251]()
*   **Climax Gap:** Are major climaxes spaced no more than 8 episodes apart? [references/rhythm-curve.md:261-261]()
*   **Vacuum Check:** Are there 2+ consecutive episodes with no plot progression? (Fatal Error) [references/rhythm-curve.md:260-260]()
*   **Ending Pacing:** Does the resolution exceed 3 episodes? (Fatal Error: Padding) [references/rhythm-curve.md:263-263]()

**Diagram: Rhythm Review Logic**
```mermaid
graph LR
    subgraph "Review Engine: /review"
        [Review_Input] --> [Check_Climax_Gap]
        [Review_Input] --> [Check_Info_Density]
        [Review_Input] --> [Check_Emotional_Wave]
    end

    [Check_Climax_Gap] -- "If > 8 episodes" --> [REWRITE_TRIGGER]
    [Check_Info_Density] -- "If Vacuum Detected" --> [REWRITE_TRIGGER]
    [Check_Emotional_Wave] -- "If Flatline" --> [REWRITE_TRIGGER]

    [REWRITE_TRIGGER] -- "Updates" --> [.drama-state.json]
```
**Sources:** [references/rhythm-curve.md:244-264]()

---

# Page: Satisfaction Matrix (satisfaction-matrix.md)

# Satisfaction Matrix (satisfaction-matrix.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/satisfaction-matrix.md

</details>



The **Satisfaction Matrix** defines the core engine of short drama engagement: the "satisfaction point" (爽点, *shuǎng diǎn*). In the context of micro-dramas, satisfaction is the fuel that drives viewer retention and monetization [references/satisfaction-matrix.md:3-5](). This page details the five fundamental archetypes of satisfaction, their implementation patterns, and the strategic distribution required to maintain viewer interest across a 60-episode arc.

## Core Philosophy: Suppression and Release

The fundamental mechanism of a satisfaction point is the transition from **Suppression** (压抑) to **Release** (释放) [references/satisfaction-matrix.md:7](). The intensity of the satisfaction is directly proportional to the depth of the preceding suppression. A "cheap" satisfaction point without sufficient buildup fails to sustain long-term engagement [references/satisfaction-matrix.md:7-8]().

### From Concept to Script Implementation

The following diagram illustrates how satisfaction archetypes defined in the `satisfaction-matrix.md` reference are processed by the system to generate script content.

**Diagram: Satisfaction Logic Flow**
```mermaid
graph TD
    subgraph "Reference Knowledge Space"
        REF["references/satisfaction-matrix.md"]
        ARCH["5 Archetypes: Identity, Revenge, Turnaround, Emotion, Suspense"]
        DENSITY["Density Planning: 60-Episode Arc"]
    end

    subgraph "System Logic Space"
        PLAN["/plan Command"]
        OUTLINE["/outline Command"]
        EPISODE["/episode Command"]
    end

    subgraph "Output Artifacts"
        CP["creative-plan.md"]
        ED["episode-directory.md"]
        EPS["episodes/epNNN.md"]
    end

    REF --> ARCH
    ARCH --> PLAN
    PLAN --> CP
    CP --> OUTLINE
    OUTLINE --> ED
    ED --> EPISODE
    EPISODE --> EPS
    DENSITY -.-> ED
```
**Sources:** [references/satisfaction-matrix.md:11-13](), [references/satisfaction-matrix.md:243-245]()

---

## The Five Satisfaction Archetypes

The matrix categorizes satisfaction into five distinct types, each with specific emotional formulas and sub-modes.

### 1. Identity Overpowering (身份碾压)
**Definition:** A character previously looked down upon reveals a powerful true identity, causing shock and submission [references/satisfaction-matrix.md:13-15]().
*   **Formula:** Insult → Build-up → Identity Reveal → Overpowering → Begging for Mercy [references/satisfaction-matrix.md:17]().
*   **Sub-modes:** Military Rank, Credentials/Certificates, Phone Call (solving everything), Wealth, Capability (physical/skill), and Relationship (VIP respect) [references/satisfaction-matrix.md:23-30]().

### 2. Slap-in-the-face Revenge (打脸复仇)
**Definition:** Using the antagonist's own methods against them, making them "hoist by their own petard" [references/satisfaction-matrix.md:61-63]().
*   **Formula:** Bullying/Framing → Endurance → Counter-attack → Public Humiliation [references/satisfaction-matrix.md:65]().
*   **Sub-modes:** Quoting back insults, Evidence reveal (audio/video), Trap-within-a-trap, Eye-for-an-eye, and Public Judgment [references/satisfaction-matrix.md:71-78]().

### 3. Counter-attack Turnaround (逆袭翻盘)
**Definition:** A total reversal of fate from the absolute bottom [references/satisfaction-matrix.md:112-114]().
*   **Formula:** Rock Bottom → Despair → Turning Point → Step-by-step Ascent → Peak [references/satisfaction-matrix.md:116]().
*   **Sub-modes:** Desperate reversal, Skill/Resource upgrade, Against-all-odds win, and Serial turnaround [references/satisfaction-matrix.md:122-128]().

### 4. Emotional Outburst (情感爆发)
**Definition:** Sudden release of long-suppressed emotions, hitting the viewer's heart [references/satisfaction-matrix.md:159-161]().
*   **Formula:** Misunderstanding/Suppression → Limit → Outburst/Confession → Reconciliation/Tears [references/satisfaction-matrix.md:163]().
*   **Sub-modes:** Confession, Truth reveal, Misunderstanding cleared, Reunion, and Sacrifice discovery [references/satisfaction-matrix.md:169-176]().

### 5. Suspense Revelation (悬念揭秘)
**Definition:** Long-standing mysteries are revealed with shocking truths [references/satisfaction-matrix.md:214-216]().
*   **Formula:** Mystery established → Clue accumulation → Truth approaching → Ultimate Reveal → Shock [references/satisfaction-matrix.md:218]().
*   **Sub-modes:** Identity reveal (hidden mole), Conspiracy reveal, Relationship reveal (hidden siblings), and Motive reveal [references/satisfaction-matrix.md:224-230]().

---

## Intensity and Density Planning

The system plans satisfaction points across a standard 60-episode arc using four distinct phases [references/satisfaction-matrix.md:243-246]().

| Phase | Episodes | Density | Intensity | Primary Types | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Initial (起势)** | 1-9 | 1 per 2-3 eps | ★★☆ | Identity, Emotion | Hook the audience [references/satisfaction-matrix.md:248-252]() |
| **Climbing (攀升)** | 10-27 | 1 per 3-5 eps | ★★★ | Revenge, Turnaround | Build paywall habits [references/satisfaction-matrix.md:254-258]() |
| **Storm (风暴)** | 28-48 | 1 per 2-4 eps | ★★★★ | All types mixed | High-density bombardment [references/satisfaction-matrix.md:260-264]() |
| **Final (决战)** | 49-60 | Almost every ep | ★★★★★ | Ultimate Revenge/Reveal | Maximum satisfaction [references/satisfaction-matrix.md:266-270]() |

**Sources:** [references/satisfaction-matrix.md:246-271]()

---

## Mixing Principles & Anti-Fatigue

To prevent "satisfaction fatigue," the engine applies several mixing rules during outline generation:

1.  **Non-consecutive Similarity:** The same type of satisfaction point (e.g., Slap-in-the-face) should not appear consecutively [references/satisfaction-matrix.md:277]().
2.  **Power/Emotion Alternation:** Alternate between "Power" points (Identity/Revenge) and "Emotional" points [references/satisfaction-matrix.md:278]().
3.  **Intensity Progression:** Large satisfaction points must be preceded by smaller ones and followed by emotional "afterglow" scenes [references/satisfaction-matrix.md:279-280]().
4.  **Genre Alignment:** Satisfaction types are weighted based on the genre selected during `/start` [references/satisfaction-matrix.md:286-297]().

**Diagram: Satisfaction Weighting by Genre**
```mermaid
graph LR
    GENRE["Genre Selection"] --> WS["War God: Identity (60%)"]
    GENRE --> CEO["CEO: Emotion (60%)"]
    GENRE --> REB["Rebirth: Turnaround (60%)"]
    GENRE --> FAM["Family: Revenge (60%)"]

    subgraph "Archetype Mapping"
        ID["Identity Overpowering"]
        RV["Revenge"]
        TA["Turnaround"]
        EM["Emotion"]
        SN["Suspense"]
    end

    WS --> ID
    CEO --> EM
    REB --> TA
    FAM --> RV
```
**Sources:** [references/satisfaction-matrix.md:286-297]()

---

## Quality Self-Check (P0-P3)

Every generated satisfaction scene is evaluated against a checklist to ensure it meets production standards [references/satisfaction-matrix.md:301-305]():

*   **Suppression Check:** Is there at least 1-2 episodes of buildup? [references/satisfaction-matrix.md:307]()
*   **Witness Check:** Are there bystanders to amplify the shock? [references/satisfaction-matrix.md:309]()
*   **Consequence Check:** Does the antagonist pay a clear price? [references/satisfaction-matrix.md:310]()
*   **Fatal Errors:** No "cheap" satisfaction without buildup, no immediate reversal of a win, and no repetitive patterns [references/satisfaction-matrix.md:315-318]().

**Sources:** [references/satisfaction-matrix.md:301-320]()

---

# Page: Villain Design (villain-design.md)

# Villain Design (villain-design.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/villain-design.md

</details>



The **Villain Design System** provides a structured framework for creating antagonists that drive the "Slap-in-the-face" (打脸) mechanics core to the short drama genre. It defines a four-tier hierarchy that scales in power and complexity as the series progresses, ensuring that the protagonist's growth is matched by increasing stakes.

## Core Design Principles

The system is built on the philosophy that "the stronger the villain, the more satisfying the protagonist's triumph" [references/villain-design.md:3-5](). High-quality villains are not merely "evil"; they are tools to maximize the audience's emotional release.

| Principle | Technical Requirement |
| :--- | :--- |
| **Hatefulness (可恨)** | The villain must trigger strong negative emotions (anger, disgust, fear) [references/villain-design.md:8](). |
| **Credibility (可信)** | Actions must have rational motivations; they cannot be "evil for the sake of evil" [references/villain-design.md:9](). |
| **Progression (递进)** | Villains must upgrade in layers, with each tier more difficult to defeat than the last [references/villain-design.md:10](). |

Sources: [references/villain-design.md:7-10]()

---

## Four-Tier Villain Hierarchy

The system organizes antagonists into four distinct levels based on their role in the narrative arc and the difficulty of their defeat.

### 1. Cannon Fodder (Small Villain)
*   **Role:** Early-stage "practice targets" for the protagonist to showcase initial power [references/villain-design.md:18]().
*   **Timing:** Appearance in the "Rise" phase (first 15% of episodes) [references/villain-design.md:20]().
*   **Outcome:** Rapid exit after a decisive "slap-in-the-face" moment; no comeback capability [references/villain-design.md:25]().

### 2. Mid-Tier (Main Rival)
*   **Role:** Significant obstacles with resources (wealth, power, or status) [references/villain-design.md:53-58]().
*   **Timing:** "Climbing" phase (15% - 45% of episodes) [references/villain-design.md:55]().
*   **Defeat Model:** Requires 2-3 major confrontations to overcome [references/villain-design.md:61]().

### 3. Boss (Ultimate Villain)
*   **Role:** The final opponent with deep-seated conflicts tied to the protagonist's fate [references/villain-design.md:98-106]().
*   **Timing:** Foreshadowed in the "Storm" phase (45%+); direct confrontation in the "Final Battle" [references/villain-design.md:100]().
*   **Defeat Model:** The climax of the entire series, typically spanning 2-3 episodes [references/villain-design.md:124]().

### 4. Hidden Villain (The Twist)
*   **Role:** An optional final reversal involving a trusted ally or benefactor [references/villain-design.md:155-162]().
*   **Timing:** Revealed during or after the Boss's defeat [references/villain-design.md:157]().
*   **Requirement:** Must have at least 3 distinct pieces of foreshadowing [references/villain-design.md:178]().

Sources: [references/villain-design.md:14-183]()

---

## Implementation Logic & Data Flow

The following diagram illustrates how the `villain-design.md` reference informs the character generation logic during the `/characters` command and how the tiers map to the episode structure.

### Villain Progression Logic
"This diagram maps the conceptual hierarchy to the narrative flow used in the character creation phase."

```mermaid
graph TD
    subgraph "Logic Tier Mapping"
        CF["Cannon Fodder (Level 1)"]
        MT["Mid-Tier (Level 2)"]
        BS["Boss (Level 3)"]
        HV["Hidden Villain (Level 4)"]
    end

    subgraph "Episode Progression (episode-directory.md)"
        E1["Episodes 1-15: Rise"]
        E2["Episodes 16-45: Climbing"]
        E3["Episodes 46-80: Storm"]
        E4["Episodes 81-100: Final Battle"]
    end

    CF -->|Defeated| E1
    MT -->|Conflict| E2
    BS -->|Anticipation| E3
    BS -->|Showdown| E4
    HV -.->|Optional Reveal| E4

    subgraph "Character Definition (characters.md)"
        C1["Name/Role"]
        C2["Hate Trigger"]
        C3["Defeat Mode"]
    end

    CF & MT & BS & HV --> C1
    CF & MT & BS & HV --> C2
    CF & MT & BS & HV --> C3
```

Sources: [references/villain-design.md:209-225](), [references/villain-design.md:288-298]()

---

## The Three-Stage Defeat Model

Mid-tier and Boss villains follow a specific confrontation cycle to maintain tension.

| Stage | Action | Narrative Effect |
| :--- | :--- | :--- |
| **First Encounter** | Probing / Small Win | Protagonist wins slightly or draws; villain is alerted [references/villain-design.md:83](). |
| **Second Encounter** | Setback / Low Point | Villain counterattacks; protagonist suffers a major loss [references/villain-design.md:84](). |
| **Third Encounter** | Climax / Reversal | Protagonist uses hidden strength/wisdom to crush the villain [references/villain-design.md:85](). |

Sources: [references/villain-design.md:81-86]()

---

## Genre-Specific Configurations

The system adapts villain archetypes based on the selected genre.

| Genre | Cannon Fodder | Mid-Tier | Boss |
| :--- | :--- | :--- | :--- |
| **War God (战神)** | Mocking relative/colleague | Corrupt family elder | Leader of enemy force |
| **CEO (霸总)** | Snobbish coworker | Rival executive | Shadowy business tycoon |
| **Rebirth (重生)** | Past-life petty thief | Past-life traitor | Mastermind of the tragedy |
| **Palace (宫廷)** | Low-rank maid/concubine | Favored high-rank consort | Empress Dowager/Regent |

Sources: [references/villain-design.md:288-298]()

---

## Technical Checkpoints & Failure Modes

The system provides a self-inspection list to ensure villain quality before finalizing `characters.md`.

### Foreshadowing Template (Hidden Villain)
To prevent "asspull" reversals, the Hidden Villain must follow this data flow:
1.  **Seed (Early Stage):** A minor detail that seems normal (e.g., leaving a room for a "family call") [references/villain-design.md:186-187]().
2.  **Suspect (Mid Stage):** A suspicious action with a plausible excuse (e.g., missing during a crisis due to "traffic") [references/villain-design.md:189-190]().
3.  **Near-Exposure (Late Stage):** Almost caught contacting the enemy, interrupted by a sudden event [references/villain-design.md:192-193]().

### Fatal Design Failures
"The following failure modes trigger a review requirement in the workflow."

```mermaid
graph LR
    A["Villain Design"] --> B{"Failure Detection"}
    B -->|No Motivation| C["Audience perceives as 'Fake'"]
    B -->|Too Weak| D["Zero Tension/Boredom"]
    B -->|Too Strong| E["Luck-based Victory (Unconvincing)"]
    B -->|No Foreshadowing| F["Hidden Villain feels like a Scam"]
    
    C & D & E & F --> G["/review Command Triggers Rewrite"]
```

Sources: [references/villain-design.md:303-320]()

---

# Page: Paywall Design (paywall-design.md)

# Paywall Design (paywall-design.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/paywall-design.md

</details>



The paywall design strategy is the commercial backbone of the Short Drama Screenplay Skill. It governs how the engine strategically places "Gold Traps" (付费卡点) to maximize user conversion and retention. This page details the technical logic, narrative patterns, and density constraints used to ensure scripts remain commercially viable while maintaining narrative integrity.

## Core Philosophy: The "Must-Pay" Trigger

The paywall system operates on three primary design principles to ensure viewers transition from free to paid content:

1.  **Emotional Peak Principle**: Paywalls are placed at the highest point of audience emotion, never during lulls [references/paywall-design.md:9-9]().
2.  **Unresolved Suspense Principle**: Every paywall must leave a "Burning Question" unanswered [references/paywall-design.md:10-10]().
3.  **Sunk Cost Principle**: Paywalls are positioned after sufficient emotional investment has been built, making it difficult for the viewer to abandon the story [references/paywall-design.md:11-11]().

## Gold-Trap Positioning

The system identifies four "Golden Positions" across a series arc where paywalls are most effective.

| Position | Episode Range | Strategy | Rationale |
| :--- | :--- | :--- | :--- |
| **First Trap** | Eps 8-12 | Strongest Suspense | The critical conversion window after free content [references/paywall-design.md:21-21](). |
| **Second Trap** | Eps 18-25 | Identity/Reversal | Mid-arc climax where investment is deep [references/paywall-design.md:22-22](). |
| **Third Trap** | Eps 35-45 | Emotional Peak | Maximum emotional intensity [references/paywall-design.md:23-23](). |
| **Final Trap** | Last 3-5 Eps | Pre-Final Battle | Viewers must see the resolution [references/paywall-design.md:24-24](). |

### Density Constraints by Series Length
The engine enforces specific density rules based on the `totalEpisodes` defined in `.drama-state.json` [references/paywall-design.md:28-31]():
*   **50-60 Episodes**: 5-7 traps.
*   **60-80 Episodes**: 7-10 traps.
*   **80-100 Episodes**: 10-13 traps.
*   **Minimum Interval**: 5 episodes between traps to prevent "payment fatigue" [references/paywall-design.md:33-33]().

Sources: [references/paywall-design.md:17-37]()

## Narrative Trap Patterns

The system utilizes five classic narrative patterns to trigger the paywall.

### 1. Identity Reveal (身份即将揭露)
Common in "God of War" or "CEO" genres. The protagonist has endured humiliation for N episodes, and the truth is revealed just before the episode cuts [references/paywall-design.md:43-60]().

### 2. Life-and-Death (生死一线)
Common in suspense or palace dramas. A character's survival is left hanging (e.g., a hand slipping from a cliff) [references/paywall-design.md:63-82]().

### 3. Emotional Burst Interruption (情感爆发中断)
Common in romance. A confession or kiss is interrupted by a sudden external event (e.g., a phone call from an ex) [references/paywall-design.md:85-106]().

### 4. Villain Success (反派阴谋得逞)
Common in family or revenge dramas. The protagonist loses everything or is betrayed by a trusted partner, hitting rock bottom [references/paywall-design.md:109-130]().

### 5. Truth Discovery (真相即将大白)
Common in mystery or rebirth genres. A key piece of evidence is opened, but the content is not shown to the viewer [references/paywall-design.md:133-154]().

Sources: [references/paywall-design.md:41-155]()

## Technical Implementation & Data Flow

The paywall design is integrated into the `/plan` and `/outline` commands. The logic flows from high-level strategy to specific episode markers.

### Logic Flow: Strategy to Script
The following diagram illustrates how the `paywall-design.md` reference influences the creation of the `episode-directory.md` and the final `episodes/` content.

**Paywall Logic Integration Diagram**
```mermaid
graph TD
    subgraph "Reference Knowledge Space"
        REF["references/paywall-design.md"]
    end

    subgraph "State & Planning Space"
        STATE[".drama-state.json"]
        PLAN["creative-plan.md"]
    end

    subgraph "Output Generation Space"
        OUTLINE["episode-directory.md"]
        SCRIPT["episodes/epNNN.md"]
    end

    REF -->|Provides Density Rules| OUTLINE
    REF -->|Provides Trap Patterns| SCRIPT
    STATE -->|totalEpisodes| REF
    PLAN -->|Genre Selection| REF
    OUTLINE -->|Defines Hook Positions| SCRIPT
```
Sources: [references/paywall-design.md:28-31](), [references/paywall-design.md:41-43]()

## Free-to-Paid Handoff Rhythm

The transition from free episodes (typically 1-12) to paid episodes is strictly governed to ensure conversion.

### Free Episode Tasks (Eps 1-12)
*   Establish core conflict and character stakes [references/paywall-design.md:186-186]().
*   Accumulate at least 3 unresolved hooks [references/paywall-design.md:187-187]().
*   Place the strongest "Gold Trap" hook at the end of the last free episode [references/paywall-design.md:190-190]().

### Paid Episode Rhythm
*   **Immediate Payoff**: The first paid episode must resolve the hook from the free section to prove value [references/paywall-design.md:193-193]().
*   **Cycle**: Every 5-8 episodes must include a "Medium Satisfaction Point" (爽点); every 15-20 episodes must include a "Major Satisfaction Point" [references/paywall-design.md:195-196]().

Sources: [references/paywall-design.md:184-203]()

## Operational 'Don'ts' (Prohibitions)

To maintain quality and trust, the system avoids several "Negative Patterns":

1.  **Hard Cuts**: Ending an episode on a flat scene with no hook [references/paywall-design.md:161-164]().
2.  **False Suspense**: Resolving a major cliffhanger in the first 10 seconds of the next episode in a trivial way [references/paywall-design.md:165-168]().
3.  **Information Leakage**: Allowing the audience to guess the resolution before the paywall [references/paywall-design.md:169-172]().
4.  **Repetitive Hooks**: Using the same suspense point (e.g., identity reveal) for multiple consecutive paywalls [references/paywall-design.md:173-176]().

**Entity Mapping: Strategy to Prohibitions**
```mermaid
classDiagram
    class PaywallStrategy {
        +Enum TrapType
        +Int EpisodeInterval
        +Float ConversionRate
    }
    class ProhibitionRules {
        +NoHardCut()
        +NoFalseSuspense()
        +NoInfoLeak()
        +NoRepetitiveHooks()
    }
    PaywallStrategy --> ProhibitionRules : "Validated by"
```
Sources: [references/paywall-design.md:157-180]()

---

# Page: Opening Rules (opening-rules.md)

# Opening Rules (opening-rules.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/opening-rules.md

</details>



This page documents the structural and narrative requirements for the opening of a short drama series. In the micro-drama industry, the first few seconds determine user retention and conversion. The rules defined here are utilized by the `DramaEngine` during the execution of the `/episode` command to ensure that the first three episodes of any series adhere to high-retention "Hook" patterns.

## The Golden 5-Second Rule

The core principle of short drama openings is that the audience's attention window is extremely narrow. If the viewer is not captured within the first 5 seconds, they will swipe away [references/opening-rules.md:3-5]().

### Retention Milestones
| Timeframe | Requirement | Technical Implementation |
| :--- | :--- | :--- |
| **1 Second** | Visual impact or immediate suspense | High-contrast scene descriptions in `ep001.md` |
| **3 Seconds** | Core conflict or identity contrast established | Immediate character dialogue or status reveal |
| **5 Seconds** | Curiosity generated ("What happens next?") | Open-loop hook insertion |
| **30 Seconds** | Full context: Conflict + Protagonist Situation + First Hook | Completion of the first scene block |

**Sources:** [references/opening-rules.md:7-16]()

### Absolute Prohibitions
The following patterns are strictly forbidden in the opening sequences generated by the `/episode` command:
*   **Voiceover Overload:** Long narrations explaining background [references/opening-rules.md:18]().
*   **Static Scenery:** Slow-paced landscape shots without characters [references/opening-rules.md:19]().
*   **Daily Routine:** Mundane "slice-of-life" activities [references/opening-rules.md:20]().
*   **Linear Introduction:** "Once upon a time..." style storytelling [references/opening-rules.md:21]().
*   **Information Overload:** More than 3 characters appearing simultaneously in the first scene [references/opening-rules.md:22, 182]().

---

## Opening Templates

The system employs six standardized templates to structure the start of a series. These are mapped to specific genres during the `/plan` and `/episode` phases.

### 1. Direct Face-slapping (直接打脸型)
Focuses on public humiliation followed by a hint of the protagonist's hidden power.
*   **Structure:** Humiliation → Arrogant Villain → Subtle Protagonist Reaction (Identity Hint) [references/opening-rules.md:32-35]().
*   **Key Logic:** The harsher the initial insult, the more satisfying the eventual reversal.

### 2. Identity Reversal (身份反转型)
Creates a cognitive gap between how a character is perceived and who they actually are.
*   **Structure:** Low Evaluation of Character A → Instant Reveal of True High Status → Cognitive Dissonance [references/opening-rules.md:54-57]().

### 3. Extreme Predicament (极端困境型)
Forces immediate empathy by placing the protagonist at the edge of death or ruin.
*   **Structure:** Near-death/Despair → Miraculous Turning Point (Rebirth/Awakening) → Second Chance Realization [references/opening-rules.md:78-81]().

### 4. Flash-forward Suspense (倒叙悬念型)
Starts with a shocking result and then jumps back in time to explain how it happened.
*   **Structure:** High-impact Result (Trial/Funeral/Crime) → "XX Days Ago" Caption → Start of Journey [references/opening-rules.md:104-107]().

### 5. High-Sweet Hook (高甜钩子型)
Common in romance genres, focusing on immediate "heart-fluttering" chemistry.
*   **Structure:** Accidental Physical Contact → Chemical Reaction (Blushing/Eye Contact) → High-tension Dialogue [references/opening-rules.md:130-133]().

### 6. Rebirth Starting Point (重生起始型)
Common in "Returner" or "Transmigration" stories, skipping the past life details to focus on the new mission.
*   **Structure:** Immediate Awakening → Rapid Status Confirmation → First Action using "Golden Finger" (Knowledge/Power) [references/opening-rules.md:154-157]().

**Sources:** [references/opening-rules.md:26-172]()

---

## Technical Mapping: Genre to Template

When the `/episode` command is invoked, the `DramaEngine` references the selected genre from `.drama-state.json` to select the appropriate opening template [references/opening-rules.md:191-206]().

### Template Selection Logic
| Genre | Primary Template | Alternative Template |
| :--- | :--- | :--- |
| **Urban Romance** | Identity Reversal | Flash-forward Suspense |
| **CEO / Boss** | High-Sweet Hook | Identity Reversal |
| **Rebirth / Time-Travel** | Extreme Predicament | Rebirth Starting Point |
| **War God / Returner** | Direct Face-slapping | Rebirth Starting Point |
| **Suspense / Thriller** | Flash-forward Suspense | Extreme Predicament |
| **Family Drama** | Direct Face-slapping | Flash-forward Suspense |

**Sources:** [references/opening-rules.md:191-206]()

---

## Data Flow & System Integration

The following diagram illustrates how the opening rules are ingested by the system during the generation of the first episode.

### Opening Rule Ingestion Diagram
Title: Episode 1 Generation Flow
```mermaid
graph TD
    subgraph "Natural Language Space (References)"
        OR["opening-rules.md"]
        GG["genre-guide.md"]
    end

    subgraph "Code Entity Space (System Logic)"
        CMD_EP["/episode command"]
        STATE[".drama-state.json"]
        ENG["DramaEngine::generateEpisode"]
        VAL["Validation Logic"]
    end

    STATE -- "provides genre & mode" --> ENG
    OR -- "provides templates & 5s rule" --> ENG
    GG -- "provides genre-specific hooks" --> ENG
    
    ENG -- "applies templates" --> CMD_EP
    CMD_EP -- "writes to" --> EP1["ep001.md"]
    
    EP1 -- "Self-Inspection" --> VAL
    VAL -- "Check: Information Overload" --> EP1
    VAL -- "Check: 5s Impact" --> EP1
```
**Sources:** [references/opening-rules.md:1-24](), [references/opening-rules.md:174-186]()

---

## Quality Self-Inspection Checklist

After generating `ep001.md`, the system (or the human reviewer via `/review`) checks the content against these standards:

| Inspection Item | Standard | Failure Handling |
| :--- | :--- | :--- |
| **5-Second Impact** | Visual shock or suspense present? | Rewrite opening scene |
| **30-Second Setup** | Conflict/Identity/Predicament established? | Compress preamble |
| **Information Density** | Max 3 characters in first scene? | Remove minor characters |
| **Narrative Style** | No voiceover or "Once upon a time"? | Change to visual action |
| **Hook Presence** | At least 1 unanswered question? | Insert open-loop suspense |
| **Protagonist Empathy** | Situation triggers sympathy/curiosity? | Intensify predicament |

### Implementation in Review Workflow
Title: Opening Quality Check (Code Mapping)
```mermaid
graph LR
    subgraph "Review Logic"
        R_CMD["/review"]
        SCORE["Scoring Algorithm"]
    end

    subgraph "Opening Criteria (opening-rules.md)"
        C1["Impact Check"]
        C2["Character Count Check"]
        C3["Narrative Check"]
    end

    R_CMD --> SCORE
    SCORE -- "References" --> C1
    SCORE -- "References" --> C2
    SCORE -- "References" --> C3
    
    C1 -- "Fails if slow" --> FAIL["Threshold < 60: Rewrite"]
    C2 -- "Fails if > 3 chars" --> FAIL
    C3 -- "Fails if Voiceover" --> FAIL
```

**Sources:** [references/opening-rules.md:174-186]()

---

# Page: Compliance Checklist (compliance-checklist.md)

# Compliance Checklist (compliance-checklist.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/compliance-checklist.md

</details>



The **Compliance Checklist** serves as the safety governance framework for the Short Drama Screenplay Skill. It defines a hierarchical pipeline for content validation, ensuring scripts adhere to regulatory standards while maintaining narrative impact. This module governs the `/compliance` command, which generates the `compliance-report.md` artifact [references/compliance-checklist.md:209-237]().

## 1. Compliance Pipeline Architecture

The compliance engine operates on a three-tier principle: **Red Lines** (zero tolerance), **Gray Zones** (mitigation required), and **Positive Principles** (value injection) [references/compliance-checklist.md:7-10]().

### 1.1 Risk Priority Logic (P0–P3)

When the system scans a script, it categorizes issues into four priority levels to determine the necessary corrective action:

| Priority | Category | Action | Key Domains |
| :--- | :--- | :--- | :--- |
| **P0** | Red Line | **Immediate Deletion** | Politics, Pornography, Crime Incitement, Minors [references/compliance-checklist.md:272-276]() |
| **P1** | High-Risk Gray Zone | **Mandatory Rewrite** | Value Deviations, Excessive Violence, Sexual Harassment [references/compliance-checklist.md:278-282]() |
| **P2** | Low-Risk Gray Zone | **Optimization Suggested** | Superstition, Luxury Display, Medical Inaccuracy [references/compliance-checklist.md:284-288]() |
| **P3** | Positive Guidance | **Enhancement** | Rule of Law, Social Responsibility, Healthy Relationships [references/compliance-checklist.md:290-294]() |

### 1.2 System Data Flow

The following diagram illustrates how the `/compliance` command interacts with the state and reference files to produce a report.

**Compliance Validation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        STATE[".drama-state.json"]
        EP_DIR["episodes/*.md"]
        CHECKLIST["references/compliance-checklist.md"]
    end

    subgraph "Processing Logic"
        CMD_COMPLIANCE["/compliance Command"]
        SCANNER["Risk Scanner Engine"]
        PRIORITY_LOGIC["P0-P3 Priority Filter"]
    end

    subgraph "Output Space"
        REPORT["compliance-report.md"]
    end

    STATE --> CMD_COMPLIANCE
    EP_DIR --> CMD_COMPLIANCE
    CHECKLIST --> SCANNER
    CMD_COMPLIANCE --> SCANNER
    SCANNER --> PRIORITY_LOGIC
    PRIORITY_LOGIC --> REPORT
```
**Sources:** [references/compliance-checklist.md:267-295](), [references/compliance-checklist.md:209-215]()

---

## 2. Prohibited Content (Red Lines)

Red lines are absolute prohibitions. Any detection results in a failure of the compliance check.

*   **Political (P0):** Damage to national image, distortion of historical facts, or inciting regional/ethnic conflict [references/compliance-checklist.md:16-24]().
*   **Violence (P0):** Close-ups of blood/gore, detailed torture (including animals), and the "beautification" of violence as "cool" [references/compliance-checklist.md:26-34]().
*   **Pornography (P0):** Nudity, sexual acts, or excessive sexual suggestion in dialogue/camera cues [references/compliance-checklist.md:36-44]().
*   **Illegality (P0):** Demonstrating drug use, gambling techniques, fraud processes, or illegal fundraising [references/compliance-checklist.md:46-54]().

**Sources:** [references/compliance-checklist.md:14-55]()

---

## 3. Gray Zone Management

Gray zones represent content that is narrative-essential but risky. The system applies specific "Treatment Methods" to mitigate these risks.

| Gray Zone Content | Risk Point | Treatment Method [references/compliance-checklist.md:62-69]() |
| :--- | :--- | :--- |
| **Vigilante Justice** | Lead taking law into own hands | Must include legal consequences or character reflection. |
| **Money Worship** | Money solving all problems | Conflict must be resolved via wisdom/emotion; money is auxiliary. |
| **Toxic Workplace** | Beautifying PUA as "training" | Lead must resist treatment, not just endure it. |
| **Dominant CEO Force** | Non-consensual intimacy | Convert to mutual confirmation or "near-miss" scenarios [references/compliance-checklist.md:75](). |

**Sources:** [references/compliance-checklist.md:58-91]()

---

## 4. Genre-Specific Constraints

Different genres have specific "trap" patterns that the compliance engine monitors.

*   **War God (战神):** Prohibits leads using military force for private matters or implying military rank is above the law [references/compliance-checklist.md:98-102]().
*   **Sweet Pet (甜宠):** Prohibits stalking or controlling behavior being framed as "deep love" [references/compliance-checklist.md:110-114]().
*   **Rebirth (重生):** Prohibits using future knowledge for illegal financial gain (e.g., insider trading) [references/compliance-checklist.md:122-126]().
*   **Suspense (悬疑):** Prohibits detailed "how-to" guides for crimes that could be imitated [references/compliance-checklist.md:134-138]().

**Sources:** [references/compliance-checklist.md:94-139]()

---

## 5. Internationalization (Overseas) Adapter

When the `language` in `.drama-state.json` is set to English or the `/overseas` mode is active, the compliance engine switches to the Internationalization Adapter [references/compliance-checklist.md:240-242]().

### 5.1 Regional Compliance Matrix

| Market | Critical Focus Area [references/compliance-checklist.md:244-250]() |
| :--- | :--- |
| **Southeast Asia** | Religious sensitivity (Islam), avoiding racial discrimination. |
| **Middle East** | Strict dress codes, prohibition of alcohol/pork content. |
| **North America/EU** | Diversity/Inclusion (DEI), strict IP/Copyright (music/brands). |
| **Japan/Korea** | Portrait rights, cultural respect, historical sensitivity. |

### 5.2 Overseas Processing Rules
The engine applies the following transformations:
1.  **Political Scrubbing:** Removal of China-specific political content [references/compliance-checklist.md:256]().
2.  **Legal Mapping:** Replacing specific Chinese legal terms with universal equivalents [references/compliance-checklist.md:257]().
3.  **Naming Audit:** Checking if character/place names have negative connotations in the target language [references/compliance-checklist.md:258]().

**Sources:** [references/compliance-checklist.md:240-263]()

---

## 6. Self-Check Protocols

The system generates a `compliance-report.md` based on two distinct checklists.

### 6.1 Per-Episode Check (Micro)
Executed during `/episode` generation or `/review`:
*   **Line Compliance:** No profanity or personal attacks [references/compliance-checklist.md:219]().
*   **Visual Scale:** No excessive intimacy or gore in camera descriptions [references/compliance-checklist.md:220-221]().

### 6.2 Full-Series Check (Macro)
Executed during `/compliance` or `/export`:
*   **Karmic Justice:** Ensuring villains face punishment by the finale [references/compliance-checklist.md:230]().
*   **Character Integrity:** Ensuring female leads have independent agency [references/compliance-checklist.md:232]().
*   **Positive Closure:** The ending must point toward a positive value [references/compliance-checklist.md:233]().

**Compliance Entity Mapping**
```mermaid
classDiagram
    class ComplianceReport {
        +String dramaTitle
        +List p0_Violations
        +List p1_RequiredChanges
        +List p2_Optimizations
        +Boolean isApproved
    }
    class RedLineScanner {
        +checkPolitics()
        +checkViolence()
        +checkPornography()
    }
    class ValueInjector {
        +addLegalFramework()
        +ensurePositiveEnding()
    }
    class OverseasAdapter {
        +mapCulturalTaboos()
        +verifyDiversity()
    }

    ComplianceReport --> RedLineScanner : "calls"
    ComplianceReport --> ValueInjector : "validates"
    ComplianceReport --> OverseasAdapter : "conditional use"
```
**Sources:** [references/compliance-checklist.md:142-178](), [references/compliance-checklist.md:209-237]()

---

# Page: Domestic vs. Overseas Production Modes

# Domestic vs. Overseas Production Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/compliance-checklist.md
- references/genre-guide.md

</details>



This page provides a high-level technical comparison between the two primary output modes of the Short Drama Screenplay Skill: **Domestic** (Chinese Standard) and **Overseas** (Hollywood Standard). Choosing the correct mode affects not only the formatting of the generated `.md` files but also the underlying narrative logic, cultural tropes, and compliance checks applied by the engine.

The mode is typically selected during the initialization phase via the `/start` command [README.md:101-115]() or toggled later using the `/overseas` command [README.md:280-282]().

## Mode Comparison Overview

The system maintains a state in `.drama-state.json` where the `"mode"` field dictates the behavior of the `/episode` and `/export` commands [SKILL.md:28-40]().

| Feature | Domestic Mode (`domestic`) | Overseas Mode (`overseas`) |
| :--- | :--- | :--- |
| **Primary Language** | Chinese (zh-CN) | English (en-US) |
| **Script Format** | Stage-play style with camera marks | Hollywood Standard Screenplay |
| **Scene Headings** | `## 场景一：地点·内/外·日/夜` | `## Scene 1: INT./EXT. LOCATION - DAY` |
| **Camera Cues** | △ (Full/Medium/Close-up/Feature) | WIDE SHOT, MEDIUM SHOT, CLOSE-UP |
| **Audio Cues** | ♪ Music description | ♪ Music cue: Atmosphere |
| **Cultural Tropes** | Traditional filial piety, face-slapping | Werewolves, Billionaires, Western legalism |

**Sources:** [README.md:284-292](), [SKILL.md:231-305]()

## Bridging Natural Language to Code Entities

The following diagram illustrates how the production mode selection influences the internal logic and the resulting file artifacts.

### Mode Logic Flow
```mermaid
graph TD
    subgraph "Input Space"
        START["/start command"]
        OVERSEAS["/overseas command"]
    end

    subgraph "Logic Engine (Code Entity Space)"
        STATE[".drama-state.json"]
        EP_GEN["/episode logic"]
        COMP["/compliance logic"]
        
        STATE -->| "mode: domestic" | EP_GEN
        STATE -->| "mode: overseas" | EP_GEN
    end

    subgraph "Output Space (Markdown Artifacts)"
        DOM_EP["episodes/epNNN.md (△ Format)"]
        OVR_EP["episodes/epNNN.md (INT./EXT. Format)"]
        DOM_COMP["compliance-report.md (CN Redlines)"]
        OVR_COMP["compliance-report.md (International Adaptation)"]
    end

    EP_GEN -->| "domestic" | DOM_EP
    EP_GEN -->| "overseas" | OVR_EP
    COMP -->| "domestic" | DOM_COMP
    COMP -->| "overseas" | OVR_COMP
```
**Sources:** [README.md:117-118](), [README.md:280-302](), [SKILL.md:23-40]()

## Cultural and Narrative Mapping

When switching to Overseas mode, the engine does not simply translate text; it performs **Cultural Substitution**. This ensures that the narrative resonates with Western audiences who may not understand specific Chinese social constructs.

### Trope Substitution Table

| Chinese Concept | Western Equivalent | Logic Location |
| :--- | :--- | :--- |
| **Filial Piety (孝道)** | Economic/Emotional Control | [references/genre-guide.md:178]() |
| **Kneeling (跪地道歉)** | Verbal Apology / Restitution | [references/genre-guide.md:179]() |
| **Ancestral Hall (祠堂)** | Courtroom / Boardroom | [references/genre-guide.md:158]() |
| **Red Envelopes (红包)** | Charity Galas / Trusts | [references/genre-guide.md:157]() |
| **Cultivation (修仙)** | Werewolves / Vampires | [references/genre-guide.md:132]() |

**Sources:** [references/genre-guide.md:121-186]()

## Compliance and Safety Differences

The `/compliance` command adapts its "Red Line" checks based on the target market. Domestic mode focuses heavily on local regulatory requirements, while Overseas mode prioritizes Western "Political Correctness" and international copyright standards.

### Compliance Logic Mapping
```mermaid
graph LR
    subgraph "Compliance Engine"
        CHECK["/compliance command"]
    end

    subgraph "Domestic Focus"
        CN_P0["Political Redlines"]
        CN_P1["Social Values (Positive Energy)"]
        CN_P2["Traditional Morality"]
    end

    subgraph "Overseas Focus"
        INT_P0["Copyright & IP Safety"]
        INT_P1["Diversity & Inclusion"]
        INT_P2["Religious Sensitivity"]
    end

    CHECK -->| "mode: domestic" | CN_P0
    CHECK -->| "mode: domestic" | CN_P1
    CHECK -->| "mode: overseas" | INT_P0
    CHECK -->| "mode: overseas" | INT_P1
```
**Sources:** [references/compliance-checklist.md:14-55](), [references/compliance-checklist.md:240-263]()

## Child Pages

For deep dives into the specific technical requirements of each mode, refer to the following:

- **[Domestic Mode (Chinese Standard)](#5.1)**: Detailed documentation on the `△` camera marking system, `♪` music cue conventions, and the "Face-slapping" (打脸) narrative structure.
- **[Overseas Mode (Hollywood Standard)](#5.2)**: Technical guide for Hollywood screenplay formatting, English dialogue rules (contractions, pacing), and the S/A/B-level Western trope rankings (Werewolves, Billionaires).

---

# Page: Domestic Mode (Chinese Standard)

# Domestic Mode (Chinese Standard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/opening-rules.md

</details>



The **Domestic Mode** is the default operational configuration for the Short Drama Screenplay Skill, specifically engineered to meet the production standards of the Chinese micro-drama market (e.g., platforms like Kuaishou, Douyin, and domestic apps similar to ReelShort/DramaBox) [README.md:115-117](). It enforces a specific script syntax using symbolic markers (△, ♪), adheres to the "Golden 5-Second Rule" for retention, and integrates Chinese narrative tropes such as "Face-slapping" (打脸) and "Identity Reversal" (身份反转) [README.md:225-233](), [references/opening-rules.md:7-10]().

## Script Format & Syntax

In Domestic Mode, scripts are structured to facilitate rapid production and clear communication between the screenwriter and the filming crew. The format moves away from traditional sluglines in favor of a visual-first notation [README.md:213-223]().

### Visual Markers (△)
Camera movements and shot types are indicated using the `△` symbol. This allows directors to quickly parse the visual requirements of a scene [README.md:227-232]().

| Marker | Shot Type | Technical Purpose |
| :--- | :--- | :--- |
| `△ 全景` | Full Shot | Establishes the environment and spatial relationships at the start of a scene. |
| `△ 中景` | Medium Shot | Focuses on the character from the waist up; used for standard dialogue and interaction. |
| `△ 近景` | Close-up | Focuses on the face/shoulders; used for emotional expression and reaction shots. |
| `△ 特写` | Feature/Extreme Close-up | Highlights specific details (e.g., a phone screen, a clenched fist, a tear). |

### Audio Cues (♪)
Music and sound effects are prefixed with the `♪` symbol. These cues are essential for setting the high-intensity emotional tone characteristic of Chinese short dramas [README.md:218]().
*   **Example:** `♪ 音乐提示：低沉钢琴，压迫感` (Music Cue: Low piano, sense of oppression) [references/opening-rules.md:118]().

### Scene Headers
Scenes are numbered and categorized by location and time of day using a specific string format:
`## 场景一：地点·内/外·日/夜` [README.md:216]().

**Sources:** [README.md:213-233](), [SKILL.md:231-258](), [references/opening-rules.md:118]().

## Narrative Conventions & Tropes

The Domestic Mode is governed by the "Satisfaction Matrix" and specific opening templates designed to maximize viewer retention in the first few seconds of a mobile broadcast [README.md:34](), [references/opening-rules.md:3-5]().

### The Golden 5-Second Rule
The engine prioritizes high-impact openings in the first three episodes to prevent user "swiping" [references/opening-rules.md:7-16]().
1.  **1st Second:** Visual shock or a massive suspense hook.
2.  **3rd Second:** Establish core conflict or identity contrast.
3.  **5th Second:** Trigger "What happens next?" curiosity.

### Core Domestic Tropes
The system utilizes six primary templates for domestic openings [references/opening-rules.md:26-170]():

*   **Direct Face-slapping (直接打脸型):** The protagonist is publicly humiliated, followed by a hint of their hidden power or wealth [references/opening-rules.md:28-46]().
*   **Identity Reversal (身份反转型):** A character is looked down upon by an antagonist, only for a high-status third party to reveal the protagonist's true elite status [references/opening-rules.md:50-70]().
*   **Extreme Predicament (极端困境型):** Starts at the brink of death or ruin, often leading into a "Rebirth" or "Transmigration" hook [references/opening-rules.md:74-97]().

**Sources:** [README.md:34](), [SKILL.md:313-314](), [references/opening-rules.md:3-170]().

## Implementation & Data Flow

When `mode` is set to `domestic` in `.drama-state.json`, the `/episode` command invokes a specific formatting logic that pulls from `references/opening-rules.md` and `references/hook-design.md` to generate the Markdown output [SKILL.md:224-233]().

### Domestic Mode Architecture

Title: Domestic Mode Logic Flow
```mermaid
graph TD
    subgraph "Input Space"
        UserCmd["/episode {N}"]
        StateFile[".drama-state.json"]
    end

    subgraph "Logic Engine"
        CheckMode{"Check 'mode'"}
        LoadRef["Load references/opening-rules.md"]
        ApplyDomestic["Apply △/♪ Formatting"]
    end

    subgraph "Output Space (Code Entities)"
        EpFile["episodes/epNNN.md"]
        ReviewFile["reviews/epNNN-review.md"]
    end

    UserCmd --> CheckMode
    StateFile -.->|"mode: domestic"| CheckMode
    CheckMode -->|Yes| LoadRef
    LoadRef --> ApplyDomestic
    ApplyDomestic --> EpFile
    EpFile --> ReviewCmd["/review {N}"]
    ReviewCmd --> ReviewFile
```

**Sources:** [SKILL.md:25-40](), [SKILL.md:218-233](), [README.md:115-117]().

### Script Structure Association

Title: Script Component Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Visual["Visual Action"]
        Audio["Sound/Music"]
        Dialogue["Character Speech"]
        Cliffhanger["Ending Hook"]
    end

    subgraph "Domestic Mode Symbols"
        MarkerA["△ (Shot Type)"]
        MarkerB["♪ (Audio Cue)"]
        MarkerC["**Name** (Tone):"]
        MarkerD["> 🎣 本集钩子"]
    end

    Visual --- MarkerA
    Audio --- MarkerB
    Dialogue --- MarkerC
    Cliffhanger --- MarkerD
```

**Sources:** [README.md:213-239](), [SKILL.md:231-273]().

## Platform-Specific Requirements

The Domestic Mode aligns with the operational logic of major micro-drama platforms.

| Feature | Domestic Requirement | Implementation in Skill |
| :--- | :--- | :--- |
| **Paywall Timing** | 10-15% of total episodes [README.md:33]() | `/plan` & `/outline` mark `💰` episodes [SKILL.md:123-207](). |
| **Episode Length** | 800+ Chinese Characters [SKILL.md:309]() | `/episode` generation constraints [SKILL.md:307-315](). |
| **Hook Density** | High (Every episode end) [README.md:31]() | `hook-design.md` logic applied via `/episode` [SKILL.md:224](). |
| **Compliance** | Strict "Red Line" avoidance [README.md:314]() | `/compliance` checks against `compliance-checklist.md` [SKILL.md:302-319](). |

**Sources:** [README.md:27-36](), [SKILL.md:105-215](), [SKILL.md:302-319]().

---

# Page: Overseas Mode (Hollywood Standard)

# Overseas Mode (Hollywood Standard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/compliance-checklist.md
- references/genre-guide.md

</details>



The **Overseas Mode** is a specialized production configuration within the Short Drama Screenplay Skill designed to adapt Chinese micro-drama narratives for international markets, specifically targeting North American and European audiences (e.g., platforms like ReelShort and DramaBox). It automates the transition from domestic script conventions to Hollywood industry standards, encompassing formatting, linguistic nuances, and cultural substitution logic.

## 1. System Implementation & Mode Activation

Overseas Mode is activated either during the initial project setup via `/start` or by using the `/overseas` toggle. This state is persisted in the project's metadata to ensure consistent generation across all subsequent commands.

### Data Flow & State Persistence
When a user selects "English" or "Overseas" during the `/start` phase, the system updates the `.drama-state.json` file. This state acts as a global flag for the script generation engine.

| State Field | Overseas Value | Impact |
|:---|:---|:---|
| `language` | `en-US` | Sets the output language for all generated files. |
| `mode` | `overseas` | Switches formatting logic from △/♪ to Hollywood Standard. |

**Sources:** [SKILL.md:28-40](), [SKILL.md:82-86]()

### Architectural Mapping: Natural Language to Code Entities

The following diagram illustrates how the "Overseas" intent in natural language commands maps to specific logic gates and reference data within the system.

**Overseas Logic Integration**
```mermaid
graph TD
    User["User Command: /start or /overseas"] --> Controller["Command Controller"]
    Controller --> StateManager["State Manager (.drama-state.json)"]
    
    subgraph "Logic Processing"
        StateManager -->|mode: overseas| FormatEngine["Script Formatting Engine"]
        StateManager -->|language: en-US| TranslationEngine["Linguistic Adaptation Engine"]
    end
    
    subgraph "Reference Knowledge Base"
        FormatEngine -->|Loads| IndustryStd["Hollywood Standards (INT./EXT.)"]
        TranslationEngine -->|Loads| GenreGuide["genre-guide.md (Cultural Mapping)"]
    end
    
    FormatEngine --> Output["episodes/epNNN.md (English Format)"]
```
**Sources:** [SKILL.md:46-57](), [SKILL.md:275-305]()

## 2. Script Formatting Standards

Overseas mode abandons the domestic Chinese script notation (△ for camera, ♪ for music) in favor of the **Hollywood Industry Standard**. This ensures the script is readable by international directors and production crews.

### Comparison of Formatting Elements

| Element | Domestic Mode (Chinese) | Overseas Mode (Hollywood) |
|:---|:---|:---|
| **Scene Heading** | `## 场次一` | `## Scene 1` |
| **Location/Time** | `内景/外景 · {地点} · 日/夜` | `**INT./EXT. {LOCATION} - DAY/NIGHT**` |
| **Wide Shot** | `△ （全景）` | `WIDE SHOT -` |
| **Action/Detail** | `△ （中景/特写）` | `MEDIUM SHOT / CLOSE-UP -` |
| **Music Cue** | `♪ 音乐提示：` | `♪ Music cue:` |

### Implementation Example (Episode Script)
When the `/episode` command is invoked in Overseas Mode, the system follows this template:
[SKILL.md:275-305]()

```markdown
# Episode {N}: {Title}

> Key Words: {3 keywords}
> Hook Type: {hook type}

---

## Scene 1

**INT. MANSION - NIGHT**
**Characters: LIAM, SOPHIA**

WIDE SHOT - The moonlight spills through the floor-to-ceiling windows.

MEDIUM SHOT - LIAM stands by the fireplace, his grip tightening on a crystal glass.

**LIAM** (coldly): "I told you never to come back here."
```
**Sources:** [SKILL.md:275-305](), [SKILL.md:307-315]()

## 3. Cultural Substitution & Trope Mapping

A core technical challenge in Overseas Mode is the "Cultural Mapping" of Chinese tropes that do not resonate with Western audiences. The system utilizes a pre-defined mapping table from `references/genre-guide.md`.

### Cultural Substitution Table

| Chinese Concept | Overseas Substitution | Logic/Reasoning |
|:---|:---|:---|
| **Ancestral Hall / Clan Meeting** | **Court Scene / Boardroom** | Replaces collective/familial authority with legal/corporate authority. |
| **Red Envelopes (Hongbao)** | **Charity Galas / Wire Transfers** | Aligns with Western high-society wealth display. |
| **Kneeling for Forgiveness** | **Verbal Confrontation / Lawsuit** | Avoids the "subservience" trap; Western audiences prefer active resistance. |
| **"Filial Piety" Pressure** | **Financial Control / Emotional Manipulation** | Translates "unfilial" (non-resonant) to "abusive/controlling" (resonant). |

**Sources:** [references/genre-guide.md:154-167](), [references/genre-guide.md:174-186]()

### Western Trope Rankings (S/A/B Tiers)
The system prioritizes specific tropes when generating outlines for Overseas projects to maximize conversion rates on Western platforms.

*   **S-Tier (Conversion Drivers):** Billionaire Romance, Werewolf/Alpha settings, Flash Marriage, Secret Baby.
*   **A-Tier (High Engagement):** Revenge/Payback, Hidden Identity, Mafia/Dark Romance.
*   **B-Tier (Steady Traffic):** Royal Romance, Enemies to Lovers, Second Chance.

**Sources:** [references/genre-guide.md:134-153]()

## 4. English Dialogue & Linguistic Rules

Overseas Mode enforces strict linguistic rules to avoid "Chinglish" and maintain the fast-paced rhythm required for short dramas.

### Core Linguistic Constraints
1.  **Natural Contractions:** Use `I'm`, `don't`, `can't` instead of formal `I am`, `do not`, `cannot`. [references/genre-guide.md:190]()
2.  **Filler Words:** Incorporate natural fillers like `Well...`, `Look,`, `Honestly?` to mimic contemporary American speech. [references/genre-guide.md:192]()
3.  **Monologue Suppression:** Large blocks of text are broken into rapid-fire dialogue exchanges to maintain high-tension rhythm. [references/genre-guide.md:193]()
4.  **Idiomatic Adaptation:**
    *   *Domestic:* "Give face" → *Overseas:* "Show respect"
    *   *Domestic:* "Eat vinegar" → *Overseas:* "Get jealous"
    [references/genre-guide.md:195]()

## 5. Overseas Compliance Adapter

The compliance engine (`/compliance`) switches its logic to account for Western-specific sensitivities and "Political Correctness" while allowing for higher visual stakes (e.g., more direct intimacy or violence compared to domestic standards).

**Compliance Logic Flow**
```mermaid
graph LR
    Input["Script Segment"] --> ModeCheck{"Mode == Overseas?"}
    ModeCheck -- Yes --> WesternCheck["Apply Western Compliance (Diversity, Copyright, PC)"]
    ModeCheck -- No --> DomesticCheck["Apply NRTA/Domestic Red-lines"]
    
    WesternCheck --> Report["compliance-report.md (Overseas Version)"]
    
    subgraph "Overseas Risk Factors"
        Diversity["Race/Gender Diversity"]
        Religious["Religious Sensitivity"]
        Copyright["Brand/Music IP Rights"]
    end
    
    WesternCheck --- Diversity
    WesternCheck --- Religious
    WesternCheck --- Copyright
```
**Sources:** [references/compliance-checklist.md:240-263](), [SKILL.md:55]()

### Regional Nuances
*   **Europe/US:** Focus on diversity, individual autonomy, and strict IP protection.
*   **Middle East:** Strict dress codes, zero alcohol/pork references, high religious sensitivity.
*   **Southeast Asia:** Respect for religious traditions (Islam/Buddhism), avoidance of racial tension.

**Sources:** [references/compliance-checklist.md:243-251]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/compliance-checklist.md
- references/genre-guide.md
- references/hook-design.md
- references/opening-rules.md
- references/paywall-design.md
- references/rhythm-curve.md
- references/satisfaction-matrix.md
- references/villain-design.md

</details>



This page provides definitions for codebase-specific terms, domain concepts, and Chinese-language jargon used within the Short Drama Screenplay Skill. It bridges the gap between the creative terminology of micro-drama production and the underlying technical implementation.

## Core System Terms

The following terms refer to the primary technical components and workflow stages of the skill.

| Term | Definition | Code/File Reference |
|:---|:---|:---|
| **Drama State** | The JSON-based persistence layer that tracks user progress, genre, and metadata across sessions. | `[.drama-state.json:1-12]()` |
| **Skill Package** | The collection of prompts, reference documents, and command definitions that constitute the AI's "brain." | `[SKILL.md:1-5]()` |
| **JIT Loading** | "Just-in-Time" loading of reference documents from the `references/` directory based on the active command. | `[SKILL.md:46-57]()` |
| **Domestic Mode** | A formatting standard for the Chinese market using `△` for cameras and `♪` for music. | `[README.md:213-223]()` |
| **Overseas Mode** | A formatting standard for international markets using Hollywood `INT./EXT.` and `WIDE SHOT` conventions. | `[README.md:280-299]()` |

**Sources:** `[README.md:117-118]()`, `[SKILL.md:25-40]()`, `[SKILL.md:46-57]()`.

---

## Domain Concepts (The Creative Engine)

These terms represent the "Methodology" defined in the `references/` directory, which the AI uses to generate high-quality scripts.

### 1. Narrative Structure & Rhythm
*   **Rhythm Curve (节奏曲线):** A four-stage waveform model (Initial, Escalation, Storm, Final Battle) used to map the emotional intensity of the series. [references/rhythm-curve.md:69-87]().
*   **Golden 5-Second Rule (黄金5秒法则):** The requirement to establish a hook or conflict within the first 5 seconds of the first episode. [references/opening-rules.md:7-11]().
*   **Micro-Structure (单集微结构):** The 3-part breakdown of a single 2-minute episode: Hook → Conflict Escalation → Payoff/New Hook. [references/rhythm-curve.md:11-15]().

### 2. Monetization & Retention
*   **Hook (钩子):** A narrative device at the end of an episode designed to prevent the user from "swiping away." Types include Suspense, Reversal, Emotion, Information, and Crisis. [references/hook-design.md:11-12]().
*   **Paywall / Gold Trap (付费卡点):** Specific episodes (usually 10-15% of the total) where the narrative reaches a peak cliffhanger to force user conversion. [references/paywall-design.md:7-12]().
*   **Satisfaction Matrix (爽感矩阵):** A framework of 8 "pleasure points" (e.g., Face-slapping, Identity Reveal) distributed across the series to maintain engagement. [references/satisfaction-matrix.md:11-12]().

### 3. Character & Conflict
*   **Four-Tier Villain System (四层反派体系):** A hierarchical design for antagonists ranging from "Cannon Fodder" to "Hidden Mastermind." [references/villain-design.md:14-16]().
*   **Face-slapping (打脸):** A common trope where a character who was previously humiliated reveals their power/wealth to shame their oppressor. [references/satisfaction-matrix.md:61-65]().

**Sources:** `[references/rhythm-curve.md:7-8]()`, `[references/hook-design.md:7-8]()`, `[references/paywall-design.md:1-5]()`, `[references/villain-design.md:1-11]()`.

---

## Technical Mapping Diagrams

### Diagram 1: From Command to State Persistence
This diagram shows how natural language commands interact with the `SKILL.md` logic and persist data into the `Code Entity Space`.

"Command to State Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD_START["/start command"]
        CMD_EP["/episode {N} command"]
    end

    subgraph "Code Entity Space (State Management)"
        STATE_FILE[".drama-state.json"]
        
        subgraph "Schema Fields"
            STEP["currentStep"]
            GENRE["genre[]"]
            COMPLETED["completedEpisodes[]"]
        end
    end

    CMD_START -->|sets| STEP
    CMD_START -->|populates| GENRE
    CMD_EP -->|appends to| COMPLETED
    STEP -.->|persisted in| STATE_FILE
    GENRE -.->|persisted in| STATE_FILE
    COMPLETED -.->|persisted in| STATE_FILE
```
**Sources:** `[SKILL.md:25-40]()`, `[README.md:101-117]()`, `[README.md:343-357]()`.

### Diagram 2: Methodology to Output Generation
This diagram bridges the "Natural Language Space" of the reference guides to the "Code Entity Space" of the generated Markdown artifacts.

"Reference Knowledge to Artifact Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space (Methodology)"
        VG["villain-design.md"]
        RG["rhythm-curve.md"]
        HG["hook-design.md"]
    end

    subgraph "Code Entity Space (Generated Files)"
        CHAR_MD["characters.md"]
        OUTLINE_MD["episode-directory.md"]
        EP_MD["episodes/epNNN.md"]
    end

    VG -->|defines| CHAR_MD
    RG -->|calculates distribution for| OUTLINE_MD
    HG -->|injects cliffhangers into| EP_MD
    
    CHAR_MD -.->|context for| EP_MD
    OUTLINE_MD -.->|roadmap for| EP_MD
```
**Sources:** `[SKILL.md:46-57]()`, `[README.md:321-341]()`, `[SKILL.md:133-141]()`.

---

## Formatting Jargon Reference

When generating scripts via `/episode`, the following formatting symbols are used in the codebase:

| Symbol | Chinese Term | Meaning | Code Usage |
|:---|:---|:---|:---|
| `△` | 镜头标记 | Camera/Shot Marker | Used for `全景` (Wide), `中景` (Medium), `特写` (Close-up). [README.md:227-232]() |
| `♪` | 配乐提示 | Music Cue | Indicates background music or atmospheric sound. [README.md:218]() |
| `🎣` | 钩子 | End Hook | Marker for the cliffhanger at the end of an episode file. [SKILL.md:271]() |
| `💰` | 付费卡点 | Paywall Marker | Metadata marker in the directory to flag conversion points. [README.md:182]() |
| `🔥` | 重点集 | Key Episode | Marker for high-impact plot twists or climaxes. [SKILL.md:199]() |

**Sources:** `[README.md:213-233]()`, `[SKILL.md:198-202]()`, `[SKILL.md:271-273]()`.