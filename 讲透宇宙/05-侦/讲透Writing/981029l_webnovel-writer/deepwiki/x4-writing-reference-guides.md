<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · extra page Writing Reference Guides · fetched 2026-11-12 -->

# Writing Reference Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-init/references/creativity/selling-points.md
- .claude/skills/webnovel-init/references/worldbuilding/character-design.md
- .claude/skills/webnovel-init/references/worldbuilding/power-systems.md
- .claude/skills/webnovel-write/references/writing/combat-scenes.md
- .claude/skills/webnovel-write/references/writing/desire-description.md
- .claude/skills/webnovel-write/references/writing/dialogue-writing.md
- .claude/skills/webnovel-write/references/writing/emotion-psychology.md
- .claude/skills/webnovel-write/references/writing/scene-description.md
- .claude/skills/webnovel-write/references/writing/typesetting.md

</details>



The Writing Reference Guides are a collection of specialized Markdown files that serve as the tactical "playbook" for the chapter generation pipeline. These guides are dynamically injected into the LLM context during the `webnovel-write` process to ensure that generated content adheres to professional webnovel standards regarding pacing, emotional resonance, sensory detail, and technical formatting.

## Reference System Architecture

The reference guides are stored in `.claude/skills/webnovel-write/references/writing/` and are categorized by narrative function. During the execution of the `/webnovel-write` skill, the system selects relevant guides based on the chapter's requirements (e.g., a combat-heavy chapter will load the `combat-scenes.md` guide).

### Data Flow: Reference Injection

The following diagram illustrates how natural language writing principles from the reference guides are transformed into system prompts for the generation agents.

**Reference to Prompt Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Guides)"
        A["combat-scenes.md"]
        B["emotion-psychology.md"]
        C["dialogue-writing.md"]
        D["typesetting.md"]
    end

    subgraph "Code Entity Space (Pipeline Logic)"
        E["ContextPackBuilder"]
        F["GenrePromptManager"]
        G["ChapterGenerator (LLM)"]
    end

    A -->|"Load Reference"| E
    B -->|"Load Reference"| E
    C -->|"Load Reference"| E
    D -->|"Hard Constraint"| F

    E -->|"Context Pack JSON"| G
    F -->|"System Instruction"| G

    G -->|"Output"| H["Generated Chapter Content"]
```

**Sources:**
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:1-8]()
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:1-8]()
- [.claude/skills/webnovel-write/references/writing/typesetting.md:1-3]()

---

## Technical Reference Modules

### 1. Combat Scene Techniques (`combat-scenes.md`)
This guide enforces a "Five-Phase Structure" for battles to prevent repetitive "he hit, I hit" descriptions. It categorizes combat by word count and intensity, from "Instant Kill" (50-100 words) to "Epic Battle" (2000+ words).

| Phase | Content Focus | Pacing |
| :--- | :--- | :--- |
| **Start** | Confrontation, atmosphere, psychological maneuvering | Slow |
| **Probe** | Initial exchanges, testing strength | Gradual |
| **Escalation** | Main conflict, revealing "trump cards" | Fast |
| **Climax** | Decisive blow, emotional peak | Extremely Fast |
| **Ending** | Aftermath, victory/defeat impact | Slow |

**Critical Logic: The Suspension Rule**
If the outline only specifies the start of a battle, the system is strictly forbidden from finishing the fight in one chapter. It must stop at a "High-Point Prelude" or the end of the first conflict wave to maintain chapter hooks [[.claude/skills/webnovel-write/references/writing/combat-scenes.md:32-43]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:12-30]()
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:53-70]()

### 2. Emotion & Psychology (`emotion-psychology.md`)
This module provides a hierarchy of psychological depth, moving from conscious thoughts to subconscious leaks.

*   **Three Layers of Psychology**:
    1.  **Conscious**: Thoughts the character is aware of.
    2.  **Subconscious**: Feelings the character refuses to face.
    3.  **Unconscious Leakage**: Micro-expressions or involuntary actions (e.g., clenched fists while saying "I'm fine").
*   **Intensity Grading**: Dictates word count based on emotional weight. Level 1 (Daily) uses ~10 words, while Level 4 (Climax) requires 100-200 words of internal struggle [[.claude/skills/webnovel-write/references/writing/emotion-psychology.md:92-100]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:12-30]()
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:126-136]()

### 3. Dialogue & Subtext (`dialogue-writing.md`)
Focuses on the "Subtext Five-Layer Analysis" (Emotion, Motivation, Relationship, Plot, Theme). It establishes a "Golden Ratio" for webnovels:
*   **Dialogue**: 40-50%
*   **Narrative**: 30-40%
*   **Psychology**: 10-20%

It specifically targets the "Said Disease" (overuse of "he said/she said") by requiring dialogue to be anchored with actions or environmental changes [[.claude/skills/webnovel-write/references/writing/dialogue-writing.md:165-173]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/dialogue-writing.md:12-48]()
- [.claude/skills/webnovel-write/references/writing/dialogue-writing.md:108-129]()

### 4. Scene Description & Sensory Detail (`scene-description.md`)
Implements a multi-sensory approach (Visual, Auditory, Tactile, Olfactory, Gustatory). It uses "Sensory Interweaving" modes:
*   **Parallel**: Multiple senses presented simultaneously.
*   **Progressive**: Increasing intensity (e.g., faint scent → light touch → hot breath).
*   **Contrast**: Using opposing sensations (e.g., biting cold wind vs. warm embrace) [[.claude/skills/webnovel-write/references/writing/scene-description.md:45-69]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/scene-description.md:12-42]()
- [.claude/skills/webnovel-write/references/writing/scene-description.md:150-171]()

---

## Formatting & Typesetting Standards

The `typesetting.md` guide defines the "Mobile-First" reading experience. This is a set of hard constraints enforced during the `polish` phase of the `webnovel-write` pipeline.

### Rules for Mobile Optimization
1.  **Paragraph Function**: One paragraph per action or piece of information.
2.  **Length Limit**: No paragraph should exceed 5 lines on a standard mobile screen.
3.  **Dialogue Formatting**: "One person, one line." Switching speakers requires a mandatory line break [[.claude/skills/webnovel-write/references/writing/typesetting.md:7-21]()] .
4.  **Chapter Hooks**: Every chapter must end with a "Hook" (Question, Threat, Promise, or Reversal) [[.claude/skills/webnovel-write/references/writing/typesetting.md:41-46]()] .

### Reference Implementation Diagram

This diagram shows how the `typesetting.md` rules are enforced by the system's `QualityChecker` agents.

```mermaid
graph LR
    subgraph "Input Reference"
        TS["typesetting.md"]
    end

    subgraph "Agent Logic"
        AC["Anti-AI Detector"]
        DR["Dialogue Reality Enforcer"]
        PC["Pacing Checker"]
    end

    TS -->|"Rule: Paragraph Length"| AC
    TS -->|"Rule: One Person One Line"| DR
    TS -->|"Rule: Chapter Hooks"| PC

    AC -->|"Score"| Res["Review Summary Table"]
    DR -->|"Score"| Res
    PC -->|"Score"| Res
```

**Sources:**
- [.claude/skills/webnovel-write/references/writing/typesetting.md:1-61]()
- [.claude/skills/webnovel-init/references/worldbuilding/character-design.md:1-4]()

---

## Worldbuilding Reference Integration

While writing guides focus on *how* to write, worldbuilding references provide the *what*. These are often cross-referenced during the `webnovel-write` process.

*   **Power Systems (`power-systems.md`)**: Defines the "Inflation Control Valve" (Map Resets or New Dimensions) to ensure the protagonist's growth remains meaningful [[.claude/skills/webnovel-init/references/worldbuilding/power-systems.md:61-66]()] .
*   **Character Design (`character-design.md`)**: Uses the **D-F-W-N-C Model** (Desire, Flaw, Wound, Need, Change) to ensure character consistency during dialogue and psychological segments [[.claude/skills/webnovel-init/references/worldbuilding/character-design.md:9-25]()] .

**Sources:**
- [.claude/skills/webnovel-init/references/worldbuilding/power-systems.md:37-49]()
- [.claude/skills/webnovel-init/references/worldbuilding/character-design.md:42-63]()

---

