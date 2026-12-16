<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 4 Generated Output Files · fetched 2026-11-12 -->

# Generated Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/chapter-template.md
- references/character-template.md
- references/outline-template.md

</details>



This page documents the files the chinese-novelist skill produces at runtime: their directory layout, naming conventions, and the fields present in each file. It covers only the *output* of the skill, not the templates or reference guides that drive generation. For the templates that are used as structural bases for these files, see [Novel Templates](#6.1). For the automated process that creates and validates these files, see [Stage 3: Automated Chapter Generation](#3.3).

---

## Directory Layout

All output is written into a single directory created at the start of Stage 2:

```
novels/
└── [小说名称]/
    ├── 00-大纲.md
    ├── 01-人物档案.md
    ├── 第01章-[章节标题].md
    ├── 第02章-[章节标题].md
    └── ...
```

The directory name `[小说名称]` is the novel title chosen or derived during Stage 2 planning. All files for a single novel live at this flat level — there are no subdirectories.

**Directory creation** is the first action of Stage 2 ([SKILL.md:117]()).

**Diagram: Output File Relationships**

```mermaid
graph TD
    DIR["novels/小说名称/"]
    DIR --> OUTLINE["00-大纲.md"]
    DIR --> CHARS["01-人物档案.md"]
    DIR --> CH1["第01章-标题.md"]
    DIR --> CH2["第02章-标题.md"]
    DIR --> CHN["第NN章-标题.md"]

    OUTLINE -->|"chapter summaries appended after each chapter"| CH1
    OUTLINE -->|"TODO list updated during generation"| CH2
    CHARS -->|"character state tracked against"| CH1
    CHARS -->|"character state tracked against"| CH2
```

Sources: [README.md:113-121](), [SKILL.md:117-121]()

---

## `00-大纲.md` — Novel Outline

Created during Stage 2. Continuously updated throughout Stage 3 as each chapter completes.

**Template source:** `references/outline-template.md`

### Sections

| Section | Purpose | Updated when |
|---|---|---|
| 基本信息 | Novel metadata (genre, chapter count, word target, core conflict) | Written once in Stage 2 |
| TODO List | Three-state task tracker for all chapters | Each chapter creation cycle |
| 章节规划 | Table of all planned chapters with titles, core events, hooks, word counts, and status | Written in Stage 2; word count and status filled in during Stage 3 |
| 全书悬念线 | Main suspense thread, sub-threads, and the planned final reveal | Written in Stage 2 |
| 字数统计 | Running totals: completed chapters, cumulative character count, completion percentage | Updated after each chapter |
| 章节摘要 | Per-chapter prose summaries (300–500 characters), appended sequentially | Appended after each chapter completes |

### 基本信息 Fields

```markdown
## 基本信息
- **题材**：[悬疑/奇幻/言情/科幻等]
- **预计章节数**：[10-20] 章
- **目标字数**：每章 3000-5000 字，总计 [X] 万字
- **核心冲突**：[主角想要什么？什么阻止了他？]
```

Sources: [references/outline-template.md:1-7]()

### TODO List Structure

The TODO list uses Markdown checkbox syntax with three named subsections. The skill moves a chapter entry across sections as it progresses through Stage 3.

```markdown
## TODO List

### 待创作
- [ ] 第[X]章：[章节标题] - [核心事件]

### 进行中
- [ ] 第[X]章：[章节标题] - [核心事件]

### 已完成
- [x] 第[X]章：[章节标题] - [核心事件]（[字数]字）
```

The skill reads the TODO list at the start of every chapter to identify the current chapter and prior completed state ([SKILL.md:139-141]()).

Sources: [references/outline-template.md:9-20]()

### 章节规划 Table

```markdown
| 章节 | 标题 | 核心事件 | 悬念钩子 | 字数 | 状态 |
|-----|------|---------|---------|------|------|
| 第1章 | | | | | 待创作 |
```

The `状态` column cycles through `待创作` → `进行中` → `已完成`. The `字数` column is populated from the word count validation script output.

Sources: [references/outline-template.md:22-26]()

### 章节摘要 Entries

After each chapter is written and validated, a summary block is appended to `00-大纲.md` ([SKILL.md:169-170]()):

```markdown
### 第[X]章：[章节标题]
**摘要**：[300-500字概括本章核心内容、重要情节、人物变化、悬念揭示等]
```

These summaries serve as the "memory" mechanism: at the start of writing each chapter, the skill re-reads prior summaries from this file to maintain continuity.

Sources: [references/outline-template.md:40-47](), [SKILL.md:138-140]()

---

## `01-人物档案.md` — Character Archive

Created once during Stage 2 and treated as a reference throughout Stage 3.

**Template source:** `references/character-template.md`

### Tiers

Characters are grouped into three tiers with different field sets:

| Tier | Label | Field Depth |
|---|---|---|
| 主角 (Protagonist) | Full profile | All nine fields |
| 反派 (Antagonist) | Full profile | Same nine fields as protagonist |
| 配角 (Supporting) | Simplified | Condensed format |

### Full Profile Fields (主角 / 反派)

| Field | Chinese label | Description |
|---|---|---|
| Age / Role | 年龄/职业 | Numeric age and occupation or social position |
| Appearance | 外貌特征 | Physical description |
| Core personality | 性格核心 | Dominant personality trait(s) |
| Core values | 核心价值观 | What the character believes in |
| Greatest fear | 最大恐惧 | Psychological vulnerability |
| Fatal flaw | 致命缺陷 | Character weakness that drives conflict |
| Inner desire | 内心渴望 | Hidden or explicit goal |
| Background | 背景故事 | Relevant history |
| MBTI | MBTI | Personality type classification |

Sources: [references/character-template.md:1-18]()

### Supporting Character Format

Supporting roles use an abbreviated form with no fixed field list, indicated by `[简化格式]` in the template ([references/character-template.md:29-30]()). In practice, this typically includes name, role relationship to the protagonist, and one or two distinguishing traits.

**Diagram: character-template.md → 01-人物档案.md Structure**

```mermaid
graph LR
    subgraph "references/character-template.md"
        T_PROT["主角 section\n(9 fields)"]
        T_ANT["反派 section\n(same 9 fields)"]
        T_SUP["配角 section\n(simplified)"]
    end

    subgraph "novels/小说名称/01-人物档案.md"
        P1["主角 → [角色一姓名]\n年龄/职业, 外貌特征,\n性格核心, 核心价值观,\n最大恐惧, 致命缺陷,\n内心渴望, 背景故事, MBTI"]
        P2["主角 → [角色二姓名]\n(if dual protagonist)"]
        ANT["反派 → [角色姓名]\n(same 9 fields)"]
        SUP["配角 → [角色姓名]\n(condensed)"]
    end

    T_PROT --> P1
    T_PROT --> P2
    T_ANT --> ANT
    T_SUP --> SUP
```

Sources: [references/character-template.md:1-31](), [SKILL.md:119-120]()

---

## `第XX章-[章节标题].md` — Individual Chapter Files

One file per chapter, named with a zero-padded chapter number followed by the chapter title. Created sequentially during Stage 3.

**Template source:** `references/chapter-template.md`
**Naming example:** `第01章-最后一班列车.md`, `第12章-消失的证据.md`

### File Sections

Each chapter file has three sections separated by `---` horizontal rules:

**Diagram: chapter-template.md → Chapter File Structure**

```mermaid
graph TD
    TMPL["references/chapter-template.md"]

    TMPL --> SEC1["## 本章概要\nHeader metadata block"]
    TMPL --> SEC2["## 正文\nProse body text\n3000–5000 Chinese characters"]
    TMPL --> SEC3["## 章节备注\nPost-chapter notes"]

    SEC1 --> F1["核心事件 — one-sentence chapter summary"]
    SEC1 --> F2["承接上章 — how this chapter resolves prior hook"]
    SEC1 --> F3["悬念钩子 — this chapter's ending hook"]

    SEC3 --> N1["本章悬念 — brief description of ending hook"]
    SEC3 --> N2["下章预告 — optional 1-2 sentence preview"]
    SEC3 --> N3["伏笔标记 — foreshadowing notes if any were planted"]
```

Sources: [references/chapter-template.md:1-19]()

### 本章概要 (Chapter Header)

This metadata block appears before the prose body and is written *before* the main text is drafted. It records the plan for the chapter.

```markdown
## 本章概要
- **核心事件**：[一句话概括本章发生的事]
- **承接上章**：[回应上一章的悬念]
- **悬念钩子**：[本章结尾的钩子]
```

The `承接上章` field requires the author (or skill) to have read `00-大纲.md` for the prior chapter's hook before writing begins ([SKILL.md:138-141]()).

Sources: [references/chapter-template.md:3-6]()

### 正文 (Main Text Body)

The body is plain narrative prose written in Chinese. Length requirement: **3000–5000 Chinese characters**. The minimum of 3000 is enforced by `scripts/check_chapter_wordcount.py` before a chapter is marked complete. Chapters below the threshold are expanded using techniques from `references/content-expansion.md` before being re-validated.

The body text follows the structure enforced by `references/chapter-guide.md`: opening hook in the first 20%, development scenes, chapter climax, and ending hook.

Sources: [references/chapter-template.md:10-12](), [SKILL.md:147-153]()

### 章节备注 (Chapter Notes)

Written *after* the body is finalized. These fields inform the skill's consistency tracking:

```markdown
## 章节备注
- 本章悬念：[简述结尾钩子]
- 下章预告：[可选，1-2句话]
- 伏笔标记：[如果埋下伏笔，在此记录]
```

The `伏笔标记` field is particularly important for the consistency mechanism described in `references/consistency.md` — unresolved foreshadowing recorded here must be picked up in a later chapter.

Sources: [references/chapter-template.md:16-19]()

---

## File Lifecycle During Generation

**Diagram: File Creation and Update Timeline Across Stages**

```mermaid
sequenceDiagram
    participant S2 as "Stage 2 (Planning)"
    participant S3 as "Stage 3 (per chapter loop)"
    participant OUTLINE as "00-大纲.md"
    participant CHARS as "01-人物档案.md"
    participant CH as "第NN章-标题.md"
    participant WC as "check_chapter_wordcount.py"

    S2 ->> OUTLINE: "create: 基本信息, TODO List,\n章节规划, 全书悬念线, 字数统计"
    S2 ->> CHARS: "create: 主角, 反派, 配角 profiles"

    loop "for each chapter 1..N"
        S3 ->> OUTLINE: "read: TODO List + prior chapter summaries"
        S3 ->> OUTLINE: "update: mark chapter as 进行中"
        S3 ->> CH: "create: 本章概要 + 正文 + 章节备注"
        S3 ->> WC: "invoke: python check_chapter_wordcount.py <path>"
        WC -->> S3: "pass (≥3000) or fail (<3000)"
        S3 ->> OUTLINE: "append: 章节摘要 (300-500 chars)"
        S3 ->> OUTLINE: "update: TODO List → 已完成, 字数统计"
    end
```

Sources: [SKILL.md:115-170](), [README.md:113-121]()

---

## Summary Table

| File | Created in | Updated in | Template |
|---|---|---|---|
| `novels/[name]/` (directory) | Stage 2 | — | — |
| `00-大纲.md` | Stage 2 | Stage 3 (every chapter) | `references/outline-template.md` |
| `01-人物档案.md` | Stage 2 | Not modified after creation | `references/character-template.md` |
| `第NN章-标题.md` | Stage 3 (per chapter) | Stage 3 (if word count fails) | `references/chapter-template.md` |

Sources: [SKILL.md:117-121](), [SKILL.md:125-170]()

---

