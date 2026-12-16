<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 4 Reference Knowledge Base · fetched 2026-11-12 -->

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

