<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 6 Glossary · fetched 2026-11-12 -->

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