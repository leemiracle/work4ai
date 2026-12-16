<!-- source: DeepWiki mcp.deepwiki.com · repo 0xsline/short-drama · page 5 Domestic vs. Overseas Production Modes · fetched 2026-11-12 -->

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

