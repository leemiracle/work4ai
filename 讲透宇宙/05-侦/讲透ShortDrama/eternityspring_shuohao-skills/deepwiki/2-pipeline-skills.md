<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · page 2 Pipeline Skills · fetched 2026-11-12 -->

# Pipeline Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md

</details>



This section provides a high-level overview of the five production skills in `shuohao-skills`. Each skill operates as an autonomous agent pipeline that transforms source material into structured JSON artifacts and human-readable HTML reports. Downstream stages consume upstream artifacts to maintain narrative and visual continuity across the adaptation lifecycle.

For detailed specifications, refer to the child pages:
- [novel-outline — Adaptation Outline](#2.1)
- [novel-characters — Character Bible](#2.2)
- [novel-art — Scene & Prop Art Bible](#2.3)
- [novel-script — Screenplay Generation](#2.4)
- [novel-storyboard — Segments, Cuts & H3 Prompts](#2.5)

---

## Pipeline Architecture & Artifact Data Flow

The production pipeline flows unidirectionally from adaptation outline to final storyboard production packs. `outline.json` serves as the primary structural upstream artifact, which downstream skills consume via `seedFromOutline` procedures to pre-populate rosters and assets [README.md:17-24](), [CHANGELOG.md:46-48]().

```mermaid
graph TD
    Novel["NovelSource"] -->|novel-outline| OutlineJson["outline.json"]
    OutlineJson -->|novel-characters| CastJson["cast.json"]
    OutlineJson -->|novel-art| ArtJson["art.json"]
    OutlineJson -->|novel-script| ScriptJson["script.json"]
    CastJson -->|novel-script| ScriptJson
    ArtJson -->|novel-script| ScriptJson
    ScriptJson -->|novel-storyboard| StoryboardJson["storyboard.json"]
    StoryboardJson -->|export command| ProdPack["ProductionPack E01-01/"]

    sub-sections
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:17-24](), [README.md:143-158](), [CHANGELOG.md:46-73]()*

---

## Code Entity & Pipeline Space Mapping

To bridge natural language generation instructions with deterministic JavaScript code execution, each skill implements explicit validation functions, CLI commands, and schema loaders.

```mermaid
graph LR
    NLSpace["NaturalLanguageSpace"] -->|SKILL.md & prompt passes| Agent["LLMAgent"]
    Agent -->|JSON Output| CLI["NodeJS CLI scripts/*.mjs"]
    CLI -->|seedFromOutline / validateCast| CodeSpace["CodeEntitySpace"]
    
    subgraph CodeSpace
        OutlineScript["novel-outline.mjs"]
        CharScript["novel-characters.mjs"]
        ArtScript["novel-art.mjs"]
        ScriptScript["novel-script.mjs"]
        BoardScript["novel-storyboard.mjs"]
    end

    CLI --> OutlineScript
    CLI --> CharScript
    CLI --> ArtScript
    CLI --> ScriptScript
    CLI --> BoardScript
```
*Sources: [README.md:17-24](), [README.md:116-127]()*

---

## 2.1 novel-outline — Adaptation Outline

`novel-outline` processes raw novels into a standardized five-piece set: adaptation notes, character rosters, beat sheets, episodic summaries, and asset inventories (including narrative props) [README.md:17-19](), [CHANGELOG.md:46-65](). It enforces 14 deterministic quality gates via script checks [README.md:19](), [CHANGELOG.md:64]().

For deep dives into volume passes, outline passes, chunking strategies, and the complete 14 quality gates, see [novel-outline — Adaptation Outline](#2.1).

*Sources: [README.md:17-19](), [CHANGELOG.md:46-78]*

---

## 2.2 novel-characters — Character Bible

`novel-characters` builds character bibles containing visual prompts, voice parameters, character arcs, and model sheet specifications [README.md:20](), [CHANGELOG.md:80-111](). It natively consumes `outline.json` via its `seed` subcommand to synchronize character IDs and narrative tiers [README.md:20](), [CHANGELOG.md:80-101]().

For detailed CLI subcommands (`seed`, `chunk`, `merge`, `assemble`, `validate`, `render`), two-pass extraction logic, and HTML workbench features, see [novel-characters — Character Bible](#2.2).

*Sources: [README.md:20](), [CHANGELOG.md:80-117]*

---

## 2.3 novel-art — Scene & Prop Art Bible

`novel-art` generates art bibles for scenes and narrative props, defining consistency anchors, lighting variants, scale references, and white-plate prompts [README.md:21](), [CHANGELOG.md:46-78](). It synchronizes prop inventories directly from upstream outline metadata [CHANGELOG.md:48-73]().

For information regarding the 11 quality gates, prop-to-beat mappings, and HTML report layouts, see [novel-art — Scene & Prop Art Bible](#2.3).

*Sources: [README.md:21](), [CHANGELOG.md:46-78]*

---

## 2.4 novel-script — Screenplay Generation

`novel-script` writes production-ready screenplays featuring scene beat flows (alternating action and dialogue), deterministic runtime conversions based on speaking rates, cold-open hooks, and aggregated line books with text-to-speech (TTS) voice prompts [README.md:22]().

For details on the 10 validation gates, duration estimation algorithms, and line book generators, see [novel-script — Screenplay Generation](#2.4).

*Sources: [README.md:22]()*

---

## 2.5 novel-storyboard — Segments, Cuts & H3 Prompts

`novel-storyboard` translates scripts into granular shot lists, dividing scenes into segments ($\le 15$s) and hard-cut frames ($2\text{--}5$s) [README.md:23](). It manages MiniMax H3 prompt alignment, production pack exports (`manifest.json` and segment folders), and logs validation results to `.gates.jsonl` [README.md:145-156](), [CHANGELOG.md:190-205]().

For command-line references, shot recipes, and the 17 storyboard quality gates, see [novel-storyboard — Segments, Cuts & H3 Prompts](#2.5).

*Sources: [README.md:23](), [README.md:145-156](), [CHANGELOG.md:190-210]*

---

