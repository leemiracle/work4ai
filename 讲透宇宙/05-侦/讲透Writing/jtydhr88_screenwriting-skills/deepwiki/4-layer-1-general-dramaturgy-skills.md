<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 4 Layer 1 — General Dramaturgy Skills · fetched 2026-11-12 -->

# Layer 1 — General Dramaturgy Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-premise-theme/SKILL.md
- plugins/screenwriting/skills/sw-scene-craft/SKILL.md
- plugins/screenwriting/skills/sw-story-structure/SKILL.md

</details>



Layer 1 serves as the medium-agnostic foundation of the `screenwriting-skills` plugin architecture. These core dramaturgy skills operate independently of specific execution mediums (such as television series or Chinese opera stage plays), establishing the universal narrative mechanics, structural paradigms, character psychological tracking, and scene-level dynamics required for any dramatic work. 

For technical details, reference tables, and comprehensive case breakdowns, see the respective child pages: [Premise, Theme and Story Structure](#4.1), [Character, Conflict, Dialogue and Scene Craft](#4.2), and [Truby Anatomy, Genre Anatomy and Format/Adaptation](#4.3).

### Diagram: Layer 1 Skill Chaining to Code Entities

Title: Layer 1 Dramaturgy Execution Pipeline

```mermaid
graph TD
    A["UserPrompt"] --> B["sw-premise-theme"]
    B --> C["sw-story-structure"]
    C --> D["sw-scene-craft"]
    B -.-> E["plugins/screenwriting/skills/sw-premise-theme/SKILL.md"]
    C -.-> F["plugins/screenwriting/skills/sw-story-structure/SKILL.md"]
    D -.-> G["plugins/screenwriting/skills/sw-scene-craft/SKILL.md"]
```
Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:1-12`, `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-15`, `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:1-12`

---

## 4.1 Premise, Theme and Story Structure

The foundational phase of script development translates abstract ideas into rigorous logical frameworks. Covered by `sw-premise-theme` and `sw-story-structure`, this domain establishes the controlling idea, the dialectical premise, the central conflict axis, and macro-structural act boundaries. 

The premise functions as the "tyrant" of the narrative, dictating allowable character choices and necessary turning points [plugins/screenwriting/skills/sw-premise-theme/SKILL.md:16-25]. Story structure merges Syd Field's paradigm, Blake Snyder's Save the Cat beat sheet, Robert McKee's value-based scene-sequence-act hierarchy, and traditional Chinese dramatic structures like *起承转合* [plugins/screenwriting/skills/sw-story-structure/SKILL.md:10-20]. 

For logline formulation, thematic attitude shifts, beat sheet reference tables, and turning point diagnostics, see [Premise, Theme and Story Structure](#4.1).

Sources: `plugins/screenwriting/skills/sw-premise-theme/SKILL.md:1-50`, `plugins/screenwriting/skills/sw-story-structure/SKILL.md:1-60`

---

## 4.2 Character, Conflict, Dialogue and Scene Craft

Once macro-structures are defined, Layer 1 drills into micro-level dramatic execution via `sw-character-conflict`, `sw-dialogue`, and `sw-scene-craft`. This triad governs the internal contradiction between a character's conscious desire and unconscious error-driven misbelief, alongside external opposition webs and subtextual dialogue layers.

Scenes are treated as "micro-stories" where every unit must execute a value turn, advance an objective, and utilize concrete action over static exposition [plugins/screenwriting/skills/sw-scene-craft/SKILL.md:14-22]. Tactical choices, beat sequencing, prop integration, and suspense-delay mechanics ensure that narrative momentum never stalls.

For detailed want/need matrices, conflict typology, dialogue types, and scene-design step-by-step rules, see [Character, Conflict, Dialogue and Scene Craft](#4.2).

Sources: `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:1-50`

---

## 4.3 Truby Anatomy, Genre Anatomy and Format/Adaptation

To handle specialized design and structural variety, Layer 1 incorporates advanced structural models and industrial translation modules. Managed via `sw-truby-anatomy`, `sw-genre-anatomy`, and `sw-format-adaptation`, this tier provides John Truby's 22-step organic story development, genre-specific beat systems, standard script formatting rules, and source-to-script adaptation mechanics.

These skills bridge abstract narrative engineering with format-compliant delivery, ensuring genre conventions (such as thriller, romance, or procedural beats) are systematically satisfied while adapting source material into viable dramatic scripts.

For Truby's 22 steps, genre case libraries, and adaptation guidelines, see [Truby Anatomy, Genre Anatomy and Format/Adaptation](#4.3).

### Diagram: Adaptation and Genre Pipeline Architecture

Title: Structural Adaptation Routing

```mermaid
graph TD
    A["SourceMaterial"] --> B["sw-format-adaptation"]
    C["GenreSpec"] --> D["sw-genre-anatomy"]
    B --> E["ScreenplayOutput"]
    D --> E
    B -.-> F["plugins/screenwriting/skills/sw-format-adaptation/SKILL.md"]
    D -.-> G["plugins/screenwriting/skills/sw-genre-anatomy/SKILL.md"]
```
Sources: `plugins/screenwriting/skills/sw-story-structure/SKILL.md:10-15`, `plugins/screenwriting/skills/sw-scene-craft/SKILL.md:10-15`

---

