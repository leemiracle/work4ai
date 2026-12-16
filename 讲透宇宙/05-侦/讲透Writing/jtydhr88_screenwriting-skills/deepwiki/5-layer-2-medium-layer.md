<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 5 Layer 2 — Medium Layer · fetched 2026-11-12 -->

# Layer 2 — Medium Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-hangdang.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference-shisanzhe.md
- plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md
- plugins/screenwriting/skills/sw-series-structure/SKILL.md

</details>



Layer 2 establishes medium-specific structural frameworks for television series and Chinese opera forms (Banqiang and Qupai systems). It defines how abstract general dramaturgy from Layer 1 translates into serialized broadcast constraints or formal theatrical mechanics without corrupting the underlying principles.

For details on individual medium modules, see the child pages:
- [Series and Television Skills](#5.1) — covering episode/season structure, series engines, franchise bibles, writers' rooms, and sitcom comedy.
- [Chinese Opera: Banqiang System](#5.2) — covering `banshi` metres, `shisanzhe` rhymes, `luogu` percussion, and `hangdang` role types.
- [Chinese Opera: Qupai System](#5.3) — covering `qupai` tune patterns, `taoshu` suites, and formal rules for `zaju`, `chuanqi`, and `kunqu`.

---

## Overview of Medium Layer Architecture

The Medium Layer bridges high-level narrative intent with distinct production formats. While Layer 1 provides medium-agnostic tools (e.g., premise, theme, core conflict), Layer 2 applies rigid structural boundaries enforced by broadcast windows, commercial breaks, or theatrical vocal systems.

```mermaid
graph TD
    A["Layer1_General_Dramaturgy"] --> B["Layer2_Medium_Layer"]
    B --> C["sw-series-structure"]
    B --> D["sw-series-engine-bible"]
    B --> E["sw-chinese-opera-banqiang"]
    B --> F["sw-chinese-opera-qupai"]
    C --> G["plugins/screenwriting/skills/sw-series-structure/SKILL.md"]
    E --> H["plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md"]
```

Sources: [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-16](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-43]()

---

## The Medium-Boundary Rule

A core function of Layer 2 is defining the **Medium-Boundary Table**, which dictates whether a general dramaturgy rule from Layer 1 applies directly, requires inversion, or is entirely invalid in a specific medium context (such as Chinese opera).

```mermaid
graph TD
    NL["Natural Language Concept"] --> MB["Medium Boundary Rule (sw-chinese-opera-banqiang/SKILL.md)"]
    MB --> ST["Structural Adaptations (zhang-guo p0223)"]
    MB --> LT["Technical Structures (fan p0318)"]
    MB --> RT["Runtime Enforcement"]
    RT --> CodeRef["plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69"]
```

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:44-69]()

---

## 5.1 Series and Television Skills

Television writing requires tighter structural packaging than feature films due to recurring character engines, act-out requirements, and episodic-to-seasonal arcs. 

- **Structure & Pacing**: Handled by `sw-series-structure`, which governs teasers, cold opens, act grids (4-act, 5-act, 6-act), cliffhangers, and A/B/C story weaving [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-48]().
- **Engines & Bibles**: Handled by `sw-series-engine-bible`, focusing on the core series engine, franchise elements, and bible generation.
- **Collaboration & Formats**: Handled by `sw-writers-room` for room dynamics and `sw-sitcom-comedy` for multi-cam/single-cam joke mechanics and pacing.

For details, see [Series and Television Skills](#5.1).

Sources: [plugins/screenwriting/skills/sw-series-structure/SKILL.md:1-48]()

---

## 5.2 Chinese Opera: Banqiang System

The Banqiang system (`sw-chinese-opera-banqiang`) governs vocal and dramatic construction for genres like Peking opera, Yu opera, and Yue opera, where sung passages rely on paired seven- or ten-character lines varied by metrical structure (`banshi`) rather than fixed tune patterns.

- **Technical Concepts**: Relies on `banshi` metres, `shisanzhe` rhyme dictionaries, `luogu` percussion markers, and `hangdang` role types.
- **Case Studies**: Supported by `sw-chinese-opera-banqiang-cases` for full-script structural breakdowns.

For details, see [Chinese Opera: Banqiang System](#5.2) and [Banqiang Case Library](#5.2.1).

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:1-70](), [plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md:1-30]()

---

## 5.3 Chinese Opera: Qupai System

The Qupai system (`sw-chinese-opera-qupai`) handles forms such as Yuan zaju, southern drama (`chuanqi`), and Kunqu, where lyrics are fitted into pre-existing melodic tune patterns (`qupai`) organized into suites (`taoshu`). 

- **Technical Concepts**: Focuses on `tizhi` (system/institution rules) and `jinji` (prohibitions) across traditional theatrical genres.
- **Case Studies**: Supported by `sw-chinese-opera-qupai-cases` for classical script analyses.

For details, see [Chinese Opera: Qupai System](#5.3) and [Qupai Case Library](#5.3.1).

Sources: [plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md:31-42]()

---

