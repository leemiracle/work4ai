<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 6 Reference Guides · fetched 2026-11-12 -->

# Reference Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/chapter-guide.md
- references/chapter-template.md
- references/character-building.md
- references/character-template.md
- references/consistency.md
- references/content-expansion.md
- references/dialogue-writing.md
- references/hook-techniques.md
- references/outline-template.md
- references/plot-structures.md
- references/quality-checklist.md

</details>



This page documents the `references/` directory — the skill's internal writing knowledge base. The eleven files it contains are consulted by the skill at specific steps during novel generation; they are never shown directly to the user. They serve as the authoritative rule set that governs how SKILL.md produces output.

For how the skill invokes these files step-by-step, see [Three-Stage Workflow](#3). For the output files these templates produce, see [Generated Output Files](#4). For the word count validator that cites `content-expansion.md` on failure, see [Word Count Validator](#7).

---

## Directory Contents

| File | Category | Purpose |
|---|---|---|
| `references/outline-template.md` | Template | Schema for `00-大纲.md` (outline, chapter plan, suspense arc, progress tracker) |
| `references/character-template.md` | Template | Schema for `01-人物档案.md` (protagonist, antagonist, supporting cast tiers) |
| `references/chapter-template.md` | Template | Per-chapter file structure (summary block, body, notes, inter-chapter links) |
| `references/plot-structures.md` | Writing Guide | Eight narrative frameworks with chapter-by-chapter breakdowns |
| `references/character-building.md` | Writing Guide | Character profile schema, protagonist/antagonist/supporting principles, depth techniques |
| `references/chapter-guide.md` | Writing Guide | Opening hook requirement ("前20%决定生死"), ten hook techniques, chapter type taxonomy |
| `references/dialogue-writing.md` | Writing Guide | Six dialogue purposes, Chinese formatting rules, voice differentiation, scene patterns |
| `references/hook-techniques.md` | Writing Guide | Ten chapter-ending hook types, inter-chapter suspense linking, forbidden suspense patterns |
| `references/consistency.md` | Quality & Consistency | Pre-write review process, character state tracking, suspense thread lifecycle |
| `references/quality-checklist.md` | Quality & Consistency | Thirteen-section review checklist, scoring rubric (scored /80) |
| `references/content-expansion.md` | Quality & Consistency | Seven expansion techniques invoked when a chapter is below the 3000-character minimum |

---

## How the Skill Reads These Files

SKILL.md references each file by relative path at a specific numbered step in the per-chapter loop. The table below maps those steps (from [SKILL.md:136-172]()) to the files read.

**Figure 1: Reference files mapped to workflow steps**

```mermaid
flowchart TD
    subgraph "Phase 2 — Planning"
        P2A["Step: Generate 00-大纲.md"]
        P2B["Step: Generate 01-人物档案.md"]
        OT["references/outline-template.md"]
        CT["references/character-template.md"]
        PS["references/plot-structures.md"]
        CB["references/character-building.md"]
        P2A -->|"uses"| OT
        P2A -->|"uses"| PS
        P2B -->|"uses"| CT
        P2B -->|"uses"| CB
    end

    subgraph "Phase 3 — Per-Chapter Loop"
        S4["Step 4: Design opening hook"]
        S6["Step 6: Create chapter file"]
        S7a["Step 7: Write body"]
        S7b["Step 7: Expand if short"]
        S8["Step 8: Set ending hook"]
        S9["Step 9: Word count check"]
        S10["Step 10: Consistency check"]
        S11["Step 11: Quality polish"]

        CG["references/chapter-guide.md"]
        ChT["references/chapter-template.md"]
        DW["references/dialogue-writing.md"]
        CE["references/content-expansion.md"]
        HT["references/hook-techniques.md"]
        WC["scripts/check_chapter_wordcount.py"]
        CONS["references/consistency.md"]
        QC["references/quality-checklist.md"]

        S4 -->|"10种开头技巧"| CG
        S6 -->|"file schema"| ChT
        S7a -->|"对话规范"| DW
        S7b -->|"扩充技巧"| CE
        S8 -->|"10种钩子类型"| HT
        S9 -->|"invokes"| WC
        WC -->|"cites on failure"| CE
        S10 -->|"一致性检查"| CONS
        S11 -->|"质量检查"| QC
    end
```

*Sources: [SKILL.md:136-172](), [README.md:211-225]()*

---

## Template Files vs. Writing Guides

The eleven files split into two functional groups.

**Figure 2: Template files produce output; writing guides constrain content**

```mermaid
graph LR
    subgraph "references/ — Templates"
        OT["references/outline-template.md"]
        CT["references/character-template.md"]
        ChT["references/chapter-template.md"]
    end

    subgraph "references/ — Writing Guides"
        CG["references/chapter-guide.md"]
        HT["references/hook-techniques.md"]
        DW["references/dialogue-writing.md"]
        PS["references/plot-structures.md"]
        CB["references/character-building.md"]
        CE["references/content-expansion.md"]
        CONS["references/consistency.md"]
        QC["references/quality-checklist.md"]
    end

    subgraph "novels/[name]/ — Output"
        O1["00-大纲.md"]
        O2["01-人物档案.md"]
        O3["第XX章-标题.md"]
    end

    OT -->|"structured basis for"| O1
    CT -->|"structured basis for"| O2
    ChT -->|"structured basis for"| O3

    CG -->|"constrains opening of"| O3
    HT -->|"constrains ending of"| O3
    DW -->|"constrains dialogue in"| O3
    CE -->|"expands body of"| O3
    CONS -->|"validates continuity of"| O3
    QC -->|"scores delivery of"| O3
    PS -->|"informs structure of"| O1
    CB -->|"informs character depth of"| O2
```

*Sources: [SKILL.md:117-122](), [SKILL.md:136-172](), [references/outline-template.md:1-47](), [references/character-template.md:1-30](), [references/chapter-template.md:1-20]()*

---

## File Groups

### Templates

These three files are used as fill-in schemas. The skill reads them and instantiates concrete output files from them.

| Template | Instantiated As | Key Sections |
|---|---|---|
| `references/outline-template.md` | `00-大纲.md` | Basic info, TODO list (待创作 / 进行中 / 已完成), chapter planning table, suspense arc, word count tracker, chapter summaries |
| `references/character-template.md` | `01-人物档案.md` | 主角 tier, 反派 tier, 配角 tier; each with age/occupation, appearance, personality core, values, fears, flaws, backstory, MBTI |
| `references/chapter-template.md` | `第XX章-标题.md` | 本章概要 block (core event, link to prior chapter, hook preview), 正文 (3000–5000 chars), 章节备注 (hook summary, next chapter preview, foreshadowing log) |

For full field documentation, see [Novel Templates](#6.1).

### Writing Guides

These files encode craft rules. The skill reads them at specific steps to constrain what it writes.

**`references/plot-structures.md`** — Consulted during Phase 2 planning. Provides eight narrative frameworks (Three-Act, Hero's Journey, Suspense, Romance, Thriller/Action, Twist, Multi-linear, Short Story) each with per-chapter breakdowns and recommended genres. See [Plot Structure Templates](#6.2).

**`references/character-building.md`** — Consulted during Phase 2 character generation. Provides the four-section profile schema, distinct requirements per character type, five depth techniques (contradiction, indirect revelation, unique voice, motivation rationalization, fatal flaw), and relationship design patterns. See [Character Development](#6.3).

**`references/chapter-guide.md`** — Read at Step 4 of every chapter loop ([SKILL.md:143]()). Establishes the "前20%决定生死" principle, lists ten opening hook techniques, documents fatal opening mistakes, defines the four-part chapter structure, and provides a chapter writing checklist. See [Chapter Writing Guide](#6.4).

**`references/dialogue-writing.md`** — Read at Step 7 during body writing ([SKILL.md:151]()). Defines six valid purposes for every dialogue line, Chinese punctuation formatting rules, dialogue tag guidelines, per-speaker paragraph separation, voice differentiation dimensions, subtext techniques, and four scene-type patterns (争吵, 告白, 审讯, 调情). See [Dialogue Writing](#6.5).

**`references/hook-techniques.md`** — Read at Step 8 for every chapter ending ([SKILL.md:152]()). Lists ten hook types (突然揭示, 紧急危机, 未完成的动作, 身份反转, 两难选择, 神秘物品, 时间限制, 承诺/威胁, 离奇消失, 言外之意), inter-chapter suspense strategies, four forbidden patterns, and a five-level intensity scale. See [Hook and Suspense Techniques](#6.6).

**`references/consistency.md`** — Read at Step 10 after each chapter is drafted ([SKILL.md:157]()). Mandates reading `00-大纲.md` summaries and the prior chapter file before writing, defines four character state attributes to track (位置, 情绪状态, 关系变化, 能力变化), and specifies suspense thread lifecycle rules. See [Consistency Mechanism](#6.7).

**`references/quality-checklist.md`** — Applied as a final review gate before marking a chapter complete. Contains thirteen review sections covering opening, content, character, dialogue, suspense, show-don't-tell, pacing, language, coherence, and genre-specific criteria. Includes a scoring rubric out of 80 points (>60 deliverable, >70 excellent). See [Quality Checklist](#6.8).

**`references/content-expansion.md`** — Invoked when `scripts/check_chapter_wordcount.py` reports a chapter below 3000 characters ([SKILL.md:153](), [SKILL.md:165]()). Provides seven techniques: scene detail, character inner activity, dialogue expansion, sensory experience, minor plotlines, pacing slowdown, environmental atmosphere. Governed by three principles: natural integration, maintain tension, advance main plot. See [Content Expansion Techniques](#6.9).

---

## Consultation Pattern Summary

**Figure 3: Timing of reference file reads within the per-chapter loop**

```mermaid
sequenceDiagram
    participant SKILL as "SKILL.md loop"
    participant CG as "chapter-guide.md"
    participant ChT as "chapter-template.md"
    participant DW as "dialogue-writing.md"
    participant CE as "content-expansion.md"
    participant HT as "hook-techniques.md"
    participant WC as "check_chapter_wordcount.py"
    participant CONS as "consistency.md"
    participant QC as "quality-checklist.md"

    SKILL->>CONS: "Step 10: pre-write review"
    SKILL->>CG: "Step 4: design opening hook"
    SKILL->>ChT: "Step 6: create chapter file"
    SKILL->>DW: "Step 7: write dialogue"
    SKILL->>WC: "Step 9: count characters"
    alt "< 3000 chars"
        WC-->>CE: "cite expansion hints"
        SKILL->>CE: "Step 7: expand content"
        SKILL->>WC: "Step 12: recheck"
    end
    SKILL->>HT: "Step 8: set ending hook"
    SKILL->>CONS: "Step 10: consistency check"
    SKILL->>QC: "Step 11: quality review"
```

*Sources: [SKILL.md:136-172](), [SKILL.md:180-195]()*

---

