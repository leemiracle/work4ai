<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · extra page Prose Generation & Writing Craft · fetched 2026-11-12 -->

# 3.1.2 Prose Generation & Writing Craft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-long-write/references/cross-book-recall.md
- skills/story-long-write/references/dialogue-mastery.md
- skills/story-long-write/references/plot-emotion-system.md
- skills/story-long-write/references/reversal-toolkit.md
- skills/story-long-write/references/writing-craft.md
- skills/story-review/references/dialogue-mastery.md
- skills/story-setup/references/agent-references/dialogue-mastery.md
- skills/story-setup/references/agent-references/reversal-toolkit.md
- skills/story-setup/references/agent-references/writing-craft.md
- skills/story-setup/references/codex/agents/narrative-writer.toml
- skills/story-setup/references/opencode/agents/narrative-writer.md
- skills/story-setup/references/templates/agents/narrative-writer.md
- skills/story-short-analyze/references/output-contract.md
- skills/story-short-write/references/cross-book-recall.md
- skills/story-short-write/references/dialogue-mastery.md
- skills/story-short-write/references/output-contract.md
- skills/story-short-write/references/reversal-toolkit.md

</details>



This page documents the technical implementation and creative directives of the **narrative-writer** agent. It covers the end-to-end prose generation pipeline, focusing on the transition from structural outlines to immersive narrative text while enforcing strict "anti-AI" writing patterns and genre-specific craft standards.

## 1. Narrative Writer Agent Overview

The `narrative-writer` is a specialized sub-agent (typically powered by Claude 3.5 Sonnet) responsible for Phase 4 (Prose Writing) and Phase 5 (Refinement) of the writing lifecycle [skills/story-setup/references/templates/agents/narrative-writer.md:1-13](). It is designed to be a creative engine that prioritizes narrative craft over simple information summary.

### Key Constraints
*   **Outline Enforcement**: The agent must strictly consume the `大纲/细纲_第N章.md` file as its sole blueprint [skills/story-setup/references/templates/agents/narrative-writer.md:26-31]().
*   **Zero Creative Spawning**: It is forbidden from inventing new plot points, characters, or "golden fingers" not present in the outline [skills/story-setup/references/templates/agents/narrative-writer.md:32-34]().
*   **Meta-Information Isolation**: Technical metadata (e.g., "Chapter X", "Foreshadowing") must never leak into the prose narrative [skills/story-setup/references/templates/agents/narrative-writer.md:70-75]().

**Sources:** [skills/story-setup/references/templates/agents/narrative-writer.md:1-75](), [skills/story-setup/references/opencode/agents/narrative-writer.md:1-32]()

---

## 2. The Prose Generation Pipeline

The pipeline translates abstract plot units into concrete scenes using a "Three-Dimension Integration" method.

### 2.1 Three-Dimension Integration (揉进式)
Rather than sequential reporting (Event -> Perception -> Reaction), the system weaves these into a single continuous paragraph to avoid the "AI list" feel [skills/story-long-write/references/writing-craft.md:277-292]().

| Dimension | Technical Content | Implementation Requirement |
| :--- | :--- | :--- |
| **Occurrence (发生)** | The event itself | 1-2 sentences with one specific concrete detail. |
| **Perception (感知)** | Sensory details from the POV | Focus on 1 specific object or body part. |
| **Reaction (反应)** | Physical/Internal response | Concrete physical movement or a micro-psychological flash. |

### 2.2 Depth-Limited Omniscience (深度限知)
The system locks the "camera" inside the protagonist's body. It forbids:
*   **Camera Panning**: No "the whole room fell silent"; instead, "she heard her own heartbeat" [skills/story-long-write/references/writing-craft.md:260-269]().
*   **Future Spoilers**: No "little did he know"; the reader and character discover information simultaneously [skills/story-long-write/references/writing-craft.md:265]().

**Sources:** [skills/story-long-write/references/writing-craft.md:247-311](), [skills/story-setup/references/agent-references/writing-craft.md:247-311]()

---

## 3. Dialogue Mastery & Power Dynamics

Dialogue is treated as a tactical exchange rather than information delivery. The `dialogue-mastery.md` reference defines specific modes based on power dynamics [skills/story-long-write/references/dialogue-mastery.md:7-18]().

### Dialogue Logic Flow
```mermaid
graph TD
    Start["Input: Outline Dialogue Beat"] --> Route{"Select Mode"}
    Route -- "Crushing/Face-slap" --> Mode1["Suppression Mode: Opponent long vs. Protagonist short"]
    Route -- "Reveal/Reversal" --> Mode2["Reversal Mode: Fact statement -> Silence"]
    Route -- "Relationship Break" --> Mode3["Heart-dead Mode: Progressively shorter replies"]
    
    Mode1 --> Rule["Rule: Power = Inverse of Word Count"]
    Mode2 --> Rule
    Mode3 --> Rule
    
    Rule --> Output["Output: Scripted Dialogue with Beats"]
```

### Power Scaling Rules
*   **Dominant Party**: Dialogue length $\le$ 10 characters; minimal action description [skills/story-long-write/references/dialogue-mastery.md:90]().
*   **Subordinate Party**: Dialogue length $\ge$ 20 characters; heavy action beats (trembling, biting lip) [skills/story-long-write/references/dialogue-mastery.md:91]().

**Sources:** [skills/story-long-write/references/dialogue-mastery.md:7-93](), [skills/story-short-write/references/dialogue-mastery.md:7-93]()

---

## 4. Reversal Toolkit (反转工具箱)

The system utilizes a structured reversal framework aligned with the `_meta.json.reversal_type` schema [skills/story-long-write/references/reversal-toolkit.md:1-5]().

| Reversal Type | Mechanism | Implementation Step |
| :--- | :--- | :--- |
| **Identity** | Character is not who they seem | Bury $\ge$ 3 behavioral clues before reveal [skills/story-long-write/references/reversal-toolkit.md:22-35](). |
| **Perspective** | Truth changes with POV | Narrator believes a partial truth; reveal missing link [skills/story-long-write/references/reversal-toolkit.md:51-74](). |
| **Cognitive** | Emotional flip (Hate to Debt) | Accumulate negative color, then reveal hidden sacrifice [skills/story-long-write/references/reversal-toolkit.md:143-166](). |

### The Red Herring Constraint
Misleading the reader must never involve lying. The system uses "Addition Paths" (overlaying false interpretations on true facts) or "Subtraction Paths" (hiding a crucial segment of information) [skills/story-long-write/references/reversal-toolkit.md:248-262]().

**Sources:** [skills/story-long-write/references/reversal-toolkit.md:1-265](), [skills/story-short-write/references/reversal-toolkit.md:1-200]()

---

## 5. Style Craft & Reader Contract

### 5.1 The 3-Time Object Rule (贯穿道具)
Key narrative units must feature 1-2 recurring objects that evolve in meaning:
1.  **Appearance 1**: Establish initial meaning (e.g., a gift) [skills/story-long-write/references/writing-craft.md:64]().
2.  **Appearance 2**: Meaning is subverted (e.g., the gift is fake) [skills/story-long-write/references/writing-craft.md:65]().
3.  **Appearance 3**: Emotional payoff/strike (e.g., the gift is destroyed) [skills/story-long-write/references/writing-craft.md:66]().

### 5.2 Opening Density
For long-form and short-form starts, the first 100 words must contain $\ge$ 3 distinct events (Event Density $\ge$ 3). Background exposition is strictly prohibited in the opening sentences [skills/story-long-write/references/writing-craft.md:154-165]().

### 5.3 Cross-Book Recall
When writing, the agent can recall stylistic and structural patterns from the `拆文库/` (Deconstruction Library).
*   **Primary Benchmark**: Used for prose style and anchor points [skills/story-long-write/references/cross-book-recall.md:9-16]().
*   **Secondary Benchmarks**: Used for settings/plot modules only, strictly forbidden from influencing prose style to prevent "style pollution" [skills/story-long-write/references/cross-book-recall.md:13-16]().

**Sources:** [skills/story-long-write/references/writing-craft.md:54-165](), [skills/story-long-write/references/cross-book-recall.md:1-50](), [skills/story-short-write/references/cross-book-recall.md:1-50]()

---

## 6. Output Verification & De-Slopping

Post-generation, the prose is passed through the **7-Gate Anti-AI Framework** (detailed in Section 3.3). The `narrative-writer` performs a silent pre-check:
1.  **Gate A**: Banned word replacement (e.g., replacing "fate's gears" or "tears welled up") [skills/story-setup/references/templates/agents/narrative-writer.md:159]().
2.  **Gate B**: Pattern breaking (removing parallel structures and hollow lyricism) [skills/story-setup/references/templates/agents/narrative-writer.md:160]().
3.  **Gate C**: Externalization (replacing emotion words with physical states) [skills/story-setup/references/templates/agents/narrative-writer.md:161]().

**Sources:** [skills/story-setup/references/templates/agents/narrative-writer.md:154-161](), [skills/story-setup/references/opencode/agents/narrative-writer.md:150-157]()

---

