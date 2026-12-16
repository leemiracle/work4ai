<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- NOTICE
- README.md
- README_ZH.md

</details>



`screenwriting-skills` is a collection of 26 agent skills distilled from 47 craft books and 23 published scripts, scores, and plays (spanning Chinese, American, British, Japanese, and Korean traditions) [README.md:1-5](). It is packaged as a dual-runtime plugin for **Claude Code** and **OpenAI Codex** adhering to the open `agentskills.io` standard [README.md:5-7](). 

The repository provides a structured, multi-layer framework for dramaturgy, television series production, traditional Chinese opera (banqiang and qupai systems), regional methodologies, and master corpora analysis. Because the core instruction set is shared between platforms, installing the plugin once makes all 26 skills natively available to both agent runtimes without duplication [README.md:7-8]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query / Prompt"]
        Intent["Screenwriting Task Intent"]
    end

    subgraph "CodeEntitySpace"
        PluginDir["plugins/screenwriting/"]
        SkillsDir["plugins/screenwriting/skills/"]
        Workflow["sw-workflow"]
        Layer1["Layer 1: General Dramaturgy\n(sw-story-structure, sw-dialogue, etc.)"]
        Layer2["Layer 2: Medium Layer\n(sw-series-structure, sw-chinese-opera-banqiang, etc.)"]
        Layer3["Layer 3: Tradition & Trade\n(sw-chinese-series-practice, etc.)"]
        Layer4["Layer 4: Master Corpora\n(chekhov-dramaturgy, ozu-screenplay-style)"]
    end

    UserQuery --> Intent
    Intent --> PluginDir
    PluginDir --> SkillsDir
    SkillsDir --> Workflow
    Workflow --> Layer1
    Workflow --> Layer2
    Workflow --> Layer3
    Workflow --> Layer4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:1-116](), [README_ZH.md:1-116]()

---

## Four-Layer Architecture

The 26 skills are organized into four distinct architectural layers [README.md:106-116](). Feature film projects utilize layers 1, 3, and 4, while series or stage works incorporate layer 2 to substitute film-specific structural units with medium-specific mechanics [README.md:108-109]().

```mermaid
graph TD
    subgraph "CodeEntitySpace_Layers"
        L1["Layer 1: General Dramaturgy\n(sw-premise-theme, sw-story-structure,\nsw-character-conflict, sw-dialogue,\nsw-scene-craft, sw-format-adaptation,\nsw-truby-anatomy, sw-genre-anatomy)"]
        L2["Layer 2: Medium Layer\n(sw-series-structure, sw-series-engine-bible,\nsw-writers-room, sw-sitcom-comedy,\nsw-chinese-opera-banqiang, sw-chinese-opera-qupai)"]
        L3["Layer 3: Tradition & Trade\n(sw-american-case-studies, sw-japanese-screenwriting,\nsw-korean-french-screenwriting,\nsw-chinese-series-practice, sw-industry-business)"]
        L4["Layer 4: Master Corpora\n(chekhov-dramaturgy, ozu-screenplay-style,\nsuccession-series-writing, sw-series-case-studies)"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:106-116](), [README_ZH.md:106-116]()

- **Layer 1 — General Dramaturgy:** Medium-agnostic craft foundations covering premise, theme, story structure, character development, conflict, dialogue, scene construction, formatting, Truby's organic story anatomy, and genre mechanics [README.md:111]().
- **Layer 2 — Medium Layer:** Medium-specific architectures for television series, half-hour comedies, writers' rooms, and traditional Chinese stage forms (the *Banqiang* and *Qupai* operatic systems, complete with case libraries) [README.md:112-113]().
- **Layer 3 — Tradition and Trade:** Regional writing paradigms (American, Japanese, Korean-French, and Mainland Chinese series production) alongside industry and business frameworks [README.md:114]().
- **Layer 4 — Master Corpora:** Author- and text-specific parsing skills derived from primary sources, including Chekhov, Ozu, *Succession*, and Asian series reference libraries [README.md:115]().

---

## 1.1. Installation and Invocation

For complete details on marketplace distribution, personal/project-level install paths for Claude Code (`~/.claude/skills`) and Codex (`~/.agents/skills`), and execution syntax (`/screenwriting:sw-dialogue`, `$sw-story-structure`), see the child page **Installation and Invocation** (TODO: link to child page).

Sources: [README.md:11-72](), [README_ZH.md:11-72]()

---

## 1.2. Multilingual Design and Terminology Anchoring

For details regarding the single Chinese source tree policy, runtime output-language matching, terminology mapping via `terms.md`, and the localized README family (`EN`, `ZH`, `JA`, `KO`, `FR`), see the child page **Multilingual Design and Terminology Anchoring** (TODO: link to child page).

Sources: [README.md:89-105](), [README_ZH.md:89-105]()

---

