<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- assets/beginning-01.png
- assets/ending-01.png
- assets/ending-02.png

</details>



This page describes the `chinese-novelist` skill: what it is, what it does, its supported configuration options, the writing principles it enforces, and a map of every file in the repository. For installation steps, see [Getting Started](#2). For the end-to-end creation workflow, see [Three-Stage Workflow](#3).

---

## What It Is

`chinese-novelist` is a Claude Code skill that automates the creation of complete, multi-chapter Chinese-language novels. It is defined in [SKILL.md:1-8]() as a machine-readable behavior specification that the Claude Code skill runtime loads and executes.

The skill is triggered by the phrase:

```
使用 chinese-novelist 帮我写一部小说
```

It takes the user through a structured three-stage process — configuration, planning, and automated chapter writing — producing a finished novel directory without requiring the user to stay present after confirming the plan.

Sources: [SKILL.md:1-8](), [README.md:24-26]()

---

## Key Capabilities

| Capability | Detail |
|---|---|
| **Genre support** | 8 genres: 悬疑推理, 现代言情, 古代言情, 奇幻玄幻, 科幻未来, 武侠仙侠, 历史架空, 都市现实 |
| **Chapter counts** | 10, 15, 20, 30, 50 chapters, or custom |
| **Word count target** | 3,000–5,000 Chinese characters per chapter (minimum enforced by script) |
| **Protagonist types** | Male lead, female lead, dual leads, ensemble cast |
| **Core personality archetypes** | 6 options (e.g. 热血正义, 冷静智慧, 成长逆袭) |
| **Core conflict types** | 7 options (e.g. 生死存亡, 查明真相, 复仇雪恨) |
| **Automated quality checks** | Consistency, word count validation, 13-point quality checklist |
| **AI-artifact removal** | Dedicated post-write polish step to remove AI-typical phrasing |

Sources: [SKILL.md:21-106](), [README.md:32-70]()

---

## Three Golden Rules

Every chapter produced by the skill is held to three invariant principles defined in [SKILL.md:174-178]():

| Rule | Meaning |
|---|---|
| **展示而非讲述** (Show, don't tell) | Express through action and dialogue; avoid direct assertion |
| **冲突驱动剧情** (Conflict drives plot) | Every chapter must contain a conflict or reversal |
| **悬念承上启下** (Suspense bridges chapters) | Every chapter must end with a hook into the next |

Additionally, the "first 20% rule" requires that the opening of each chapter create immediate conflict, enforced during the per-chapter writing step via `references/chapter-guide.md`.

Sources: [SKILL.md:174-178](), [SKILL.md:148-149]()

---

## Repository Component Map

**Repository structure and component relationships**

```mermaid
graph TD
    SKILLmd["SKILL.md
    Behavior specification
    (trigger, workflow, rules)"]
    READMEmd["README.md
    User-facing documentation"]

    subgraph refs["references/ — Writing Knowledge Base"]
        OT["outline-template.md"]
        CT["character-template.md"]
        CHT["chapter-template.md"]
        CG["chapter-guide.md"]
        HT["hook-techniques.md"]
        DW["dialogue-writing.md"]
        PS["plot-structures.md"]
        CB["character-building.md"]
        CE["content-expansion.md"]
        QC["quality-checklist.md"]
        CON["consistency.md"]
    end

    subgraph scripts["scripts/"]
        WC["check_chapter_wordcount.py"]
    end

    subgraph output["novels/[小说名称]/ — Generated Output"]
        O1["00-大纲.md"]
        O2["01-人物档案.md"]
        O3["第XX章-标题.md"]
    end

    SKILLmd -->|"reads during generation"| refs
    SKILLmd -->|"invokes"| WC
    SKILLmd -->|"produces"| output
    OT -->|"basis for"| O1
    CT -->|"basis for"| O2
    CHT -->|"basis for"| O3
    WC -->|"validates word count of"| O3
    CE -.->|"cited on failure by"| WC
```

Sources: [SKILL.md:116-165](), [README.md:113-121]()

---

## File Inventory

**All files in the repository and their roles**

```mermaid
graph LR
    subgraph root["Root"]
        S["SKILL.md
        Runtime behavior spec"]
        R["README.md
        Installation and usage guide"]
    end

    subgraph P2files["Phase 2 — Planning"]
        OTf["outline-template.md
        Outline schema"]
        CTf["character-template.md
        Character profile schema"]
        PSf["plot-structures.md
        8 narrative frameworks"]
        CBf["character-building.md
        Role design principles"]
    end

    subgraph P3files["Phase 3 — Chapter Writing"]
        CHTf["chapter-template.md
        Per-chapter file schema"]
        CGf["chapter-guide.md
        Opening hooks, chapter types"]
        HTf["hook-techniques.md
        10 chapter-ending hooks"]
        DWf["dialogue-writing.md
        Dialogue rules and patterns"]
        CEf["content-expansion.md
        7 expansion techniques"]
    end

    subgraph QAfiles["Quality Gates"]
        QCf["quality-checklist.md
        13-section review"]
        CONf["consistency.md
        Pre-write review protocol"]
        WCf["check_chapter_wordcount.py
        Unicode char counter"]
    end

    S -->|"references"| P2files
    S -->|"references"| P3files
    S -->|"invokes"| QAfiles
```

Sources: [README.md:210-225](), [SKILL.md:117-165]()

---

## Detailed File Reference Table

| File | Location | Purpose | When Consulted |
|---|---|---|---|
| `SKILL.md` | root | Machine-readable behavior spec for the Claude Code runtime | On skill invocation |
| `README.md` | root | User-facing docs and examples | Not consulted during generation |
| `outline-template.md` | `references/` | Schema for `00-大纲.md` | Phase 2 planning |
| `character-template.md` | `references/` | Schema for `01-人物档案.md` | Phase 2 planning |
| `chapter-template.md` | `references/` | Schema for each `第XX章` file | Phase 3, per chapter |
| `plot-structures.md` | `references/` | 8 narrative frameworks | Phase 2 planning |
| `character-building.md` | `references/` | Protagonist/antagonist/supporting design | Phase 2 planning |
| `chapter-guide.md` | `references/` | Opening hooks, chapter rhythm, structure | Phase 3, step 4 (pre-write) |
| `hook-techniques.md` | `references/` | 10 chapter-ending hook types | Phase 3, step 8 (post-write) |
| `dialogue-writing.md` | `references/` | Chinese dialogue formatting and voice rules | Phase 3, step 7 (writing) |
| `content-expansion.md` | `references/` | 7 techniques for expanding short chapters | Phase 3, triggered by `check_chapter_wordcount.py` failure |
| `quality-checklist.md` | `references/` | 13-section chapter review | Phase 3, step 10 (post-write) |
| `consistency.md` | `references/` | Pre-write review; character state tracking | Phase 3, step 10 (post-write) |
| `check_chapter_wordcount.py` | `scripts/` | Counts Chinese characters; enforces ≥3000 minimum | Phase 3, steps 9 and 12 |

Sources: [SKILL.md:136-165](), [README.md:210-225]()

---

## Output Structure

Every run produces a directory under `novels/[小说名称]/` containing:

```
novels/
└── [小说名称]/
    ├── 00-大纲.md          ← Story outline, chapter plan, suspense arc, TODO list
    ├── 01-人物档案.md      ← Protagonist, antagonist, supporting character profiles
    ├── 第01章-[title].md
    ├── 第02章-[title].md
    └── ...
```

The `00-大纲.md` file is both an output and a live working document: the skill reads it before writing each chapter to retrieve the prior chapter's summary and update the chapter's TODO status. See [Generated Output Files](#4) for full field documentation.

Sources: [README.md:113-121](), [SKILL.md:138-143](), [SKILL.md:169-170]()

---

## Relationship to Other Pages

| Topic | Page |
|---|---|
| Installing the skill and the trigger phrase | [Getting Started](#2) |
| The full three-stage workflow overview | [Three-Stage Workflow](#3) |
| The 5-question configuration prompts in detail | [Stage 1: 5-Question Configuration](#3.1) |
| How `00-大纲.md` and `01-人物档案.md` are generated | [Stage 2: Planning and Confirmation](#3.2) |
| Per-chapter writing loop and quality gates | [Stage 3: Automated Chapter Generation](#3.3) |
| Output file formats and field definitions | [Generated Output Files](#4) |
| `SKILL.md` structure and runtime contract | [Skill Definition (SKILL.md)](#5) |
| All 11 reference guides in `references/` | [Reference Guides](#6) |
| `check_chapter_wordcount.py` CLI and logic | [Word Count Validator](#7) |

---

