# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



This page covers installation of the chinese-novelist skill into Claude Code and the conditions under which the skill is invoked. For a detailed description of what the skill does once activated, see the [Three-Stage Workflow](#3).

---

## Prerequisites

| Requirement | Details |
|---|---|
| **Claude Code** | The skill runs inside the Claude Code environment. It uses Claude Code's `AskUserQuestion` tool for interactive prompts. |
| **Python 3** | Required to run `scripts/check_chapter_wordcount.py`, which validates chapter word counts during generation. |
| **Write access** | The skill creates a `novels/` directory in the working directory where Claude Code is running. |

Sources: [SKILL.md:1-9](), [SKILL.md:153-165](), [README.md:136-144]()

---

## Installation

Copy the entire repository directory into Claude Code's skills folder:

```
~/.claude/skills/chinese-novelist/
```

After installation, the directory layout under that path should be:

**Installed directory layout:**

```mermaid
graph TD
    ROOT["~/.claude/skills/chinese-novelist/"]
    ROOT --> SKILL_F["SKILL.md"]
    ROOT --> README_F["README.md"]
    ROOT --> REFS["references/"]
    ROOT --> SCRIPTS["scripts/"]
    REFS --> T1["outline-template.md"]
    REFS --> T2["character-template.md"]
    REFS --> T3["chapter-template.md"]
    REFS --> G1["chapter-guide.md"]
    REFS --> G2["hook-techniques.md"]
    REFS --> G3["dialogue-writing.md"]
    REFS --> G4["character-building.md"]
    REFS --> G5["plot-structures.md"]
    REFS --> G6["content-expansion.md"]
    REFS --> G7["quality-checklist.md"]
    REFS --> G8["consistency.md"]
    SCRIPTS --> PY["check_chapter_wordcount.py"]
```

Sources: [README.md:136-144]()

Alternatively, the skill can be installed through Claude Code's built-in skill management interface, which reads `SKILL.md` to register the skill under the name `chinese-novelist`.

---

## Skill Identity and Trigger Conditions

The skill is identified and loaded from the metadata block at the top of `SKILL.md`.

**How SKILL.md metadata maps to Claude Code behavior:**

```mermaid
graph LR
    SKILL_MD["SKILL.md"]

    subgraph META["Metadata Block (lines 1-9)"]
        NAME["name:\nchinese-novelist"]
        TRIGGER["metadata.trigger:\n创作中文小说 / 分章节故事 / 长篇小说创作"]
        DESC_FIELD["description (inline trigger list):\n写小说 / 创作故事 / 分章节写作 / 连续剧情 / 章节悬念 / 长篇小说"]
    end

    SKILL_MD --> META
    NAME --> RUNTIME["Claude Code Runtime\n(skill registration)"]
    TRIGGER --> RUNTIME
    DESC_FIELD --> RUNTIME
    RUNTIME --> ACTIVATE["Skill activated"]
```

Sources: [SKILL.md:1-9]()

### Trigger phrases

The `metadata.trigger` field in `SKILL.md` lists the canonical trigger keywords:

```
trigger: 创作中文小说、分章节故事、长篇小说创作
```

The `description` field in `SKILL.md` also specifies the user-intent phrases that should route to this skill:

> 当用户要求：写小说、创作故事、分章节写作、连续剧情、章节悬念、长篇小说时使用。

The recommended invocation phrase from `README.md` is:

```
使用 chinese-novelist 帮我写一部小说
```

This phrase directly names the skill (`chinese-novelist`) and is the most reliable way to activate it.

Sources: [SKILL.md:1-9](), [README.md:24-26]()

---

## What Happens After Invocation

Once triggered, the skill runs a three-stage workflow entirely within Claude Code without requiring further setup from the user.

**Invocation to output, at a glance:**

```mermaid
flowchart LR
    USER["User types trigger phrase"]
    P1["Stage 1: 5-Question Configuration\n(AskUserQuestion tool)"]
    P2["Stage 2: Planning & Confirmation\n(generates 00-大纲.md, 01-人物档案.md)"]
    P3["Stage 3: Automated Chapter Generation\n(writes 第XX章-标题.md per chapter)"]
    OUT["novels/[小说名称]/ directory"]

    USER --> P1 --> P2 --> P3 --> OUT
```

| Stage | User action required | Key files involved |
|---|---|---|
| Stage 1 | Answer 5 questions | `SKILL.md` (question definitions) |
| Stage 2 | Confirm or revise the plan | `references/outline-template.md`, `references/character-template.md` |
| Stage 3 | None — can leave the session | `references/chapter-guide.md`, `scripts/check_chapter_wordcount.py`, `references/content-expansion.md` |

For the detailed description of each stage, see [Three-Stage Workflow](#3).

Sources: [SKILL.md:13-130](), [README.md:28-108]()

---

# Page: Three-Stage Workflow

# Three-Stage Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



This page provides an end-to-end orientation to the complete novel creation workflow as defined in [SKILL.md:13-131](). It describes the sequence of phases, what triggers each transition, which files are involved, and what the user experiences at each step.

For details on individual phases, see the sub-pages:
- Stage 1 configuration questions → [Stage 1: 5-Question Configuration](#3.1)
- Planning document generation → [Stage 2: Planning and Confirmation](#3.2)
- Per-chapter creation loop → [Stage 3: Automated Chapter Generation](#3.3)

For the output file formats produced by this workflow, see [Generated Output Files](#4). For the reference guides consulted during generation, see [Reference Guides](#6).

---

## Workflow Overview

The entire workflow is specified in [SKILL.md:13-131]() under `## 核心流程`. It is a strictly sequential three-phase process. The user only interacts directly during Phase 1 and Phase 2; Phase 3 runs autonomously until all chapters are complete.

**Workflow: End-to-End Novel Creation**

```mermaid
flowchart TD
    TRIGGER["User invokes skill\n'使用 chinese-novelist 帮我写一部小说'"]

    subgraph P1["SKILL.md — 第一阶段：5问确认"]
        AUQ["AskUserQuestion tool\n(5 sequential prompts)"]
        PARAMS["Collected parameters:\n题材 / 主角 / 性格 / 核心冲突 / 章节数"]
        AUQ --> PARAMS
    end

    subgraph P2["SKILL.md — 第二阶段：规划 + 二次确认"]
        FOLDER["Create novels/[小说名称]/"]
        OUTLINE["Write 00-大纲.md\n← references/outline-template.md"]
        CHARS["Write 01-人物档案.md\n← references/character-template.md"]
        SHOW["Display plan summary to user"]
        WAIT{"User confirms?"}
        FOLDER --> OUTLINE --> CHARS --> SHOW --> WAIT
        WAIT -->|"修改意见"| OUTLINE
    end

    subgraph P3["SKILL.md — 第三阶段：疯狂创作"]
        LOOP["For each chapter 1..N"]
        WRITE["Write 第XX章-标题.md\n← references/chapter-template.md"]
        WC1["scripts/check_chapter_wordcount.py"]
        EXPAND["Expand\n← references/content-expansion.md"]
        POLISH["Deep polish / AI-artifact removal"]
        WC2["scripts/check_chapter_wordcount.py (re-check)"]
        QC["references/quality-checklist.md\nreferences/consistency.md"]
        SUMMARY["Update 00-大纲.md\n(chapter summary + TODO status)"]
        DONE["✅ 第X章完成"]

        LOOP --> WRITE --> WC1
        WC1 -->|"< 3000 chars"| EXPAND --> WRITE
        WC1 -->|"pass"| POLISH --> WC2
        WC2 -->|"pass"| QC --> SUMMARY --> DONE --> LOOP
    end

    TRIGGER --> P1
    PARAMS --> P2
    WAIT -->|"确认 / 开始"| P3
    P3 --> END["novels/[小说名称]/ complete"]
```

Sources: [SKILL.md:13-196](), [README.md:28-208]()

---

## Phase Summaries

### Stage 1 — 5-Question Configuration

Defined in [SKILL.md:15-109](). The skill uses the `AskUserQuestion` tool to ask five questions in sequence. Each answer is recorded as a named parameter. No files are written during this phase.

| Question | Parameter recorded | Example value |
|---|---|---|
| Q1 — 题材 | `题材` | `悬疑推理` |
| Q2 — 主角设定 | `主角`, `职业/身份` | `男性主角`, `侦探` |
| Q3 — 主角性格 | `性格` | `冷静智慧` |
| Q4 — 核心冲突 | `核心冲突` | `查明真相` |
| Q5 — 章节数量 | `章节数` | `20` |

Once all five answers are collected, execution advances to Stage 2. See [Stage 1: 5-Question Configuration](#3.1) for the full option lists.

Sources: [SKILL.md:15-109](), [README.md:33-70]()

---

### Stage 2 — Planning and Confirmation

Defined in [SKILL.md:113-121](). The skill creates the output directory and two planning documents, then pauses for user approval.

**Stage 2: Files Produced and Templates Used**

```mermaid
flowchart LR
    subgraph "Input Parameters"
        P["题材 / 主角 / 性格\n核心冲突 / 章节数"]
    end

    subgraph "references/ — Templates"
        OT["outline-template.md"]
        CT["character-template.md"]
    end

    subgraph "novels/[小说名称]/"
        OUT1["00-大纲.md\n(outline + chapter plan)"]
        OUT2["01-人物档案.md\n(character profiles)"]
    end

    subgraph "User Interaction"
        DISP["Plan summary displayed"]
        CONF{"Confirm or revise?"}
    end

    P --> OUT1
    P --> OUT2
    OT -->|"structure"| OUT1
    CT -->|"structure"| OUT2
    OUT1 --> DISP
    OUT2 --> DISP
    DISP --> CONF
    CONF -->|"revise"| OUT1
    CONF -->|"confirmed"| NEXT["→ Stage 3"]
```

The plan summary shown to the user includes: genre, protagonist, core conflict, chapter count, the full chapter-by-chapter breakdown, and the main cast (protagonist, antagonist, key supporting characters). See [Stage 2: Planning and Confirmation](#3.2) for detail on the template fields.

Sources: [SKILL.md:113-121](), [README.md:72-101]()

---

### Stage 3 — Automated Chapter Generation

Defined in [SKILL.md:125-170](). Once the user confirms the plan, Phase 3 begins. The skill iterates through all N chapters without any further user interaction. For each chapter it executes a four-step sub-process.

**Stage 3: Per-Chapter Loop and Referenced Files**

```mermaid
flowchart TD
    subgraph "Step 1 — Pre-Write Analysis"
        S1A["Read 00-大纲.md\n(TODO list + prior summaries)"]
        S1B["references/chapter-guide.md\n(opening hook design)"]
        S1C["Mark chapter 'in progress'\nin 00-大纲.md"]
        S1A --> S1B --> S1C
    end

    subgraph "Step 2 — Drafting"
        S2A["Create 第XX章-标题.md\n← references/chapter-template.md"]
        S2B["Write body\nreferences/dialogue-writing.md"]
        S2C["Set ending hook\nreferences/hook-techniques.md"]
        S2D["scripts/check_chapter_wordcount.py\n(first pass — min 3000 chars)"]
        S2E["references/content-expansion.md\n(if < 3000 chars)"]
        S2A --> S2B --> S2C --> S2D
        S2D -->|"fail"| S2E --> S2A
    end

    subgraph "Step 3 — Post-Write Optimization"
        S3A["references/consistency.md\n(continuity check)"]
        S3B["Deep polish / remove AI artifacts"]
        S3C["scripts/check_chapter_wordcount.py\n(second pass)"]
        S3A --> S3B --> S3C
        S3C -->|"fail"| S2E
    end

    subgraph "Step 4 — Close Out"
        S4A["Write chapter summary\nto 00-大纲.md (300–500 chars)"]
        S4B["Mark chapter 'complete'\nin 00-大纲.md TODO list"]
        S4A --> S4B
    end

    S1C --> S2A
    S2D -->|"pass"| S3A
    S3C -->|"pass"| S4A
```

The word count check ([SKILL.md:153]()), is the only automated gate. A chapter that fails (`< 3000` Chinese characters) must be expanded using `references/content-expansion.md` and rewritten before continuing. See [Stage 3: Automated Chapter Generation](#3.3) and [Word Count Validator](#7) for details.

Sources: [SKILL.md:133-170](), [README.md:103-108](), [README.md:195-207]()

---

## Stage Transition Summary

| Transition | Trigger | Blocking condition |
|---|---|---|
| Stage 1 → Stage 2 | All 5 `AskUserQuestion` answers collected | Any question unanswered |
| Stage 2 → Stage 3 | User replies `确认` or `开始` | Pending revision request |
| Chapter N → Chapter N+1 | `check_chapter_wordcount.py` passes (≥ 3000 chars) | Word count below threshold |
| Stage 3 → Complete | All N chapters finished | Any incomplete chapter |

Sources: [SKILL.md:109](), [SKILL.md:121](), [SKILL.md:127-129](), [SKILL.md:153](), [SKILL.md:165]()

---

## Output After Completion

When Stage 3 finishes, the `novels/[小说名称]/` directory contains:

```
novels/
└── [小说名称]/
    ├── 00-大纲.md          ← outline + chapter summaries + TODO list
    ├── 01-人物档案.md      ← character profiles
    ├── 第01章-[title].md
    ├── 第02章-[title].md
    └── 第NN章-[title].md
```

The user is shown progress indicators (`✅ 第X章完成（XXXX字）`) as each chapter is finalized. See [Generated Output Files](#4) for the internal structure of each file type.

Sources: [README.md:112-121](), [README.md:199-206](), [SKILL.md:117-119]()

---

# Page: Stage 1: 5-Question Configuration

# Stage 1: 5-Question Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



This page documents the first phase of the skill workflow: the structured 5-question sequence that collects all parameters needed to configure a novel before any content is generated. This phase is entirely interactive — no files are created and no content is written until it completes. For what happens after the questions are answered, see the planning phase documentation in [Stage 2: Planning and Confirmation](#3.2).

---

## Purpose

Stage 1 exists to collect five distinct configuration parameters from the user before any planning or writing begins. These parameters — genre, protagonist type, protagonist personality, core conflict, and chapter count — fully determine the shape of the novel. The answers are recorded as named variables in the skill's working state and passed directly into Stage 2.

The questions are asked **one at a time** using the `AskUserQuestion` tool, in a fixed order, with predefined option lists for each. The user selects from the options using arrow keys; free-text entry is only available for the chapter count via the "自定义" (custom) option.

Sources: [SKILL.md:15-109]()

---

## Question Sequence Overview

**Sequence diagram: 5-question flow**

```mermaid
sequenceDiagram
    participant "User"
    participant "AskUserQuestion Tool"
    participant "SKILL.md State"

    "AskUserQuestion Tool"->>"User": "Q1 — 题材 (Genre)"
    "User"->>"AskUserQuestion Tool": "Selection"
    "AskUserQuestion Tool"->>"SKILL.md State": "题材 = [selection]"

    "AskUserQuestion Tool"->>"User": "Q2 — 主角设定 (Protagonist Type)"
    "User"->>"AskUserQuestion Tool": "Selection"
    "AskUserQuestion Tool"->>"SKILL.md State": "主角 = [selection]"
    Note over "AskUserQuestion Tool","SKILL.md State": "Optional follow-up: 职业/身份"

    "AskUserQuestion Tool"->>"User": "Q3 — 主角性格 (Personality)"
    "User"->>"AskUserQuestion Tool": "Selection"
    "AskUserQuestion Tool"->>"SKILL.md State": "性格 = [selection]"

    "AskUserQuestion Tool"->>"User": "Q4 — 核心冲突 (Core Conflict)"
    "User"->>"AskUserQuestion Tool": "Selection"
    "AskUserQuestion Tool"->>"SKILL.md State": "核心冲突 = [selection]"

    "AskUserQuestion Tool"->>"User": "Q5 — 章节数量 (Chapter Count)"
    "User"->>"AskUserQuestion Tool": "Selection or custom number"
    "AskUserQuestion Tool"->>"SKILL.md State": "章节数 = [selection]"

    "SKILL.md State"->>"SKILL.md State": "Transition to Phase 2"
```

Sources: [SKILL.md:15-109]()

---

## The Five Questions in Detail

### Question 1 — Genre (`题材`)

| Option (Chinese) | Description |
|---|---|
| 悬疑推理 | Detective, crime-solving, mystery |
| 现代言情 | Urban, workplace, romance |
| 古代言情 | Imperial court, martial world, time-travel |
| 奇幻玄幻 | Magic, alternate worlds, cultivation |
| 科幻未来 | Technology, space, post-apocalyptic |
| 武侠仙侠 | Martial sects, immortal cultivation |
| 历史架空 | Alternate history, court politics, war |
| 都市现实 | Everyday life, social realism, coming-of-age |

**State recorded:** `题材 = [user selection]`

The genre selection is the primary determinant of which plot structure template from `references/plot-structures.md` will be applied in Stage 2, and which genre-specific quality checks in `references/quality-checklist.md` will be active during Stage 3.

Sources: [SKILL.md:21-37]()

---

### Question 2 — Protagonist Type (`主角设定`)

| Option (Chinese) | Description |
|---|---|
| 男性主角（独角戏） | Single male protagonist |
| 女性主角（独角戏） | Single female protagonist |
| 双主角（男女双线） | Dual protagonists, two narrative threads |
| 群像戏（多线叙事） | Ensemble cast, multiple narrative threads |

**State recorded:** `主角 = [user selection]`

This question has an **optional follow-up**: if the selection requires more specificity (e.g., a single protagonist who needs a profession or identity), the skill may ask an additional free-text question to collect `职业/身份` (occupation/identity). That supplementary answer is also recorded in state.

**State recorded (if follow-up):** `职业/身份 = [user answer]`

The protagonist type directly controls how many character profiles are created in `01-人物档案.md` during Stage 2, and whether `references/character-template.md` is instantiated once or multiple times.

Sources: [SKILL.md:40-54]()

---

### Question 3 — Core Personality (`主角性格`)

| Option (Chinese) | Description |
|---|---|
| 热血正义 | Proactive, brave, principled |
| 冷静智慧 | Rational, strategic, high-IQ |
| 温暖治愈 | Kind, gentle, empathetic |
| 高冷孤傲 | Aloof, independent, powerful |
| 阴暗腹黑 | Scheming, calculating, revenge-driven |
| 成长逆袭 | Underdog to powerhouse, level-up arc |

**State recorded:** `性格 = [user selection]`

This feeds the character profile fields in `references/character-template.md` and influences the behavioral pattern sections that `references/character-building.md` instructs the skill to fill in.

Sources: [SKILL.md:57-71]()

---

### Question 4 — Core Conflict (`核心冲突`)

| Option (Chinese) | Description |
|---|---|
| 生死存亡 | Survival crisis, escape |
| 查明真相 | Finding answers, uncovering secrets |
| 爱情阻碍 | Pursuing love against obstacles |
| 复仇雪恨 | Revenge plot, justice |
| 权力争夺 | Competing for power or resources |
| 成长突破 | Self-improvement, realizing potential |
| 守护保护 | Protecting people or things of importance |

**State recorded:** `核心冲突 = [user selection]`

The core conflict selection is used in Stage 2 to anchor the chapter breakdown in `00-大纲.md`. It also determines the dominant tension type that `references/hook-techniques.md` and `references/plot-structures.md` will be applied against during Stage 3.

Sources: [SKILL.md:73-88]()

---

### Question 5 — Chapter Count (`章节数`)

| Option | Approximate Word Count |
|---|---|
| 10章 | ~30,000 – 50,000 characters |
| 15章 | ~45,000 – 75,000 characters |
| 20章 | ~60,000 – 100,000 characters |
| 30章 | ~90,000 – 150,000 characters |
| 50章 | ~150,000 – 250,000 characters |
| 自定义 | User enters a specific number |

**State recorded:** `章节数 = [user selection or custom number]`

Word count estimates are based on the 3,000–5,000 Chinese characters per chapter target enforced by `scripts/check_chapter_wordcount.py`. The "自定义" option is the only place in Stage 1 where the user provides a free-text (numeric) answer rather than selecting from a list.

Sources: [SKILL.md:90-106]()

---

## State Variables After Stage 1 Completes

**Diagram: parameters collected in Stage 1 and their consumers in later stages**

```mermaid
graph TD
    subgraph "Stage 1 — SKILL.md Lines 15-109"
        V1["题材"]
        V2["主角"]
        V3["职业/身份 (optional)"]
        V4["性格"]
        V5["核心冲突"]
        V6["章节数"]
    end

    subgraph "Stage 2 — Planning Files"
        OT["00-大纲.md\n(outline-template.md)"]
        CT["01-人物档案.md\n(character-template.md)"]
    end

    subgraph "Stage 3 — Per-Chapter Loop"
        PS["plot-structures.md"]
        CB["character-building.md"]
        HT["hook-techniques.md"]
        WC["check_chapter_wordcount.py\n(uses 章节数 for loop bound)"]
        QC["quality-checklist.md\n(genre-specific section)"]
    end

    V1 -->|"plot structure selection"| OT
    V1 -->|"genre-specific checks"| QC
    V1 -->|"framework selection"| PS
    V2 -->|"protagonist count and type"| CT
    V3 -->|"identity fields"| CT
    V4 -->|"personality and behavior fields"| CT
    V4 -->|"character arc design"| CB
    V5 -->|"conflict arc in chapter plan"| OT
    V5 -->|"hook tension type"| HT
    V6 -->|"chapter plan row count"| OT
    V6 -->|"loop upper bound"| WC
```

Sources: [SKILL.md:109-121](), [SKILL.md:133-172]()

---

## Transition to Stage 2

After all five answers are collected, [SKILL.md:109]() states:

> **5问收集完成后**然后进入"第二阶段：规划"。

No files are created during Stage 1. All collected values exist only in the skill's working state. The transition is automatic — Stage 2 begins immediately using the recorded variables to generate `00-大纲.md` and `01-人物档案.md`. See [Stage 2: Planning and Confirmation](#3.2) for how these files are produced.

Sources: [SKILL.md:109]()

---

# Page: Stage 2: Planning and Confirmation

# Stage 2: Planning and Confirmation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/character-template.md
- references/outline-template.md
- references/plot-structures.md

</details>



## Purpose and Scope

This page describes what happens immediately after Stage 1 completes: how the skill uses the five collected parameters to produce the project's two planning documents, what summary is displayed to the user, and how the confirmation/revision loop works before Stage 3 begins.

For details on the five questions that produce the input parameters, see page [3.1](#3.1). For the chapter-by-chapter writing loop that follows confirmation, see page [3.3](#3.3).

---

## Overview

Stage 2 is defined in [SKILL.md:113-121](). Once all five parameters are recorded from Stage 1, the skill executes three actions without further prompting:

1. Creates the output directory.
2. Generates the outline file (`00-大纲.md`) from `references/outline-template.md`.
3. Generates the character archive (`01-人物档案.md`) from `references/character-template.md`.

It then displays a condensed summary to the user and waits for either confirmation or a revision request before proceeding to Stage 3.

Sources: [SKILL.md:113-121]()

---

## Inputs to Stage 2

All five parameters recorded during Stage 1 feed directly into the planning documents.

| Parameter | Variable recorded | Used in |
|---|---|---|
| Genre | `题材` | `00-大纲.md` basic info, plot structure selection |
| Protagonist type | `主角` + `职业/身份` | `01-人物档案.md` protagonist section |
| Personality | `性格` | `01-人物档案.md` protagonist profile |
| Core conflict | `核心冲突` | `00-大纲.md` core conflict field, chapter planning |
| Chapter count | `章节数` | `00-大纲.md` chapter plan table (rows 1..N) |

Sources: [SKILL.md:36-106]()

---

## File and Directory Creation

**Stage 2: File Creation Sequence**

```mermaid
sequenceDiagram
    participant skill as "SKILL.md (Stage 2)"
    participant fs as "novels/[小说名称]/"
    participant ot as "references/outline-template.md"
    participant ct as "references/character-template.md"
    participant outline as "00-大纲.md"
    participant chars as "01-人物档案.md"

    skill->>fs: "create directory novels/[小说名称]/"
    skill->>ot: "read template schema"
    ot-->>skill: "outline structure"
    skill->>outline: "write 00-大纲.md (filled with user params)"
    skill->>ct: "read template schema"
    ct-->>skill: "character profile schema"
    skill->>chars: "write 01-人物档案.md (protagonist, antagonist, supporting)"
    skill->>skill: "display summary to user"
    skill->>skill: "await confirmation"
```

Sources: [SKILL.md:117-121](), [references/outline-template.md:1-48](), [references/character-template.md:1-31]()

---

## `00-大纲.md` — Outline File

The outline is generated by filling in `references/outline-template.md` with the user's chosen parameters. The template has the following top-level sections:

**Outline Template Structure (`references/outline-template.md`)**

```mermaid
flowchart TD
    root["00-大纲.md"]
    root --> basic["## 基本信息\ntitle, genre, chapter count,\ntarget word count, core conflict"]
    root --> todo["## TODO List\n待创作 / 进行中 / 已完成\n(one entry per chapter)"]
    root --> plan["## 章节规划\ntable: 章节 | 标题 | 核心事件 |\n悬念钩子 | 字数 | 状态"]
    root --> arcs["## 全书悬念线\n主线悬念 / 支线悬念 / 终极揭秘"]
    root --> stats["## 字数统计\ncompleted chapters, total chars, % done"]
    root --> summaries["## 章节摘要\nappended after each chapter is written\n(300–500 chars per chapter)"]
```

At Stage 2, only the **基本信息**, **TODO List** (all chapters in 待创作), **章节规划** (all rows populated), and **全书悬念线** are filled in. The **章节摘要** section starts empty and is progressively appended during Stage 3.

The chapter planning table ([references/outline-template.md:23-26]()) expands to N rows, where N equals the user's chosen chapter count. Each row contains:

| Column | Content at Stage 2 |
|---|---|
| 章节 | Chapter number (第1章, 第2章, …) |
| 标题 | Chapter title generated by AI |
| 核心事件 | Key event for that chapter |
| 悬念钩子 | Planned suspense hook |
| 字数 | Blank (filled in Stage 3) |
| 状态 | `待创作` |

Sources: [references/outline-template.md:1-48](), [SKILL.md:118]()

---

## `01-人物档案.md` — Character Archive

Generated from `references/character-template.md`, this file contains profiles for all major characters. The template defines three tiers:

**Character Archive Structure (`references/character-template.md`)**

```mermaid
flowchart TD
    root["01-人物档案.md"]
    root --> protagonist["## 主角\n(one or more entries\ndepending on 主角 parameter)"]
    root --> antagonist["## 反派\n(at least one entry)"]
    root --> supporting["## 配角\n(supporting characters)"]

    protagonist --> pfields["- 年龄/职业\n- 外貌特征\n- 性格核心\n- 核心价值观\n- 最大恐惧\n- 致命缺陷\n- 内心渴望\n- 背景故事\n- MBTI"]
    antagonist --> afields["[same schema as 主角]"]
    supporting --> sfields["[simplified schema]"]
```

The protagonist section is directly shaped by the Stage 1 parameters: `主角` (type and identity/occupation) and `性格` (personality) populate the corresponding fields. The antagonist and supporting cast are generated by the AI to fit the chosen genre and core conflict.

Sources: [references/character-template.md:1-31](), [SKILL.md:119]()

---

## Plan Summary Display

After both files are written, the skill displays a condensed summary for user review. The format (as documented in [README.md:77-101]()) shows:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
规划完成！请确认以下内容：

基本信息
  题材：[genre]
  主角：[protagonist type + identity]
  核心冲突：[conflict]
  章节数：[N]章

章节规划
  第1章：[title] - [core event]
  第2章：[title] - [core event]
  ...

主要角色
  主角：[name] - [brief description]
  反派：[name] - [brief description]
  关键配角：[name] - [role]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

回复"确认"或"开始" → 立即进入疯狂创作模式
提出修改意见 → 调整后重新确认
```

This is a **display only** — no further file writes occur at this point. The user reads from `00-大纲.md` and `01-人物档案.md` content that has already been persisted.

Sources: [README.md:72-101](), [SKILL.md:121]()

---

## Confirmation and Revision Loop

**Stage 2: Confirmation State Machine**

```mermaid
stateDiagram-v2
    [*] --> "FilesGenerated": "outline + character archive written"
    "FilesGenerated" --> "SummaryDisplayed": "display plan summary to user"
    "SummaryDisplayed" --> "AwaitingResponse": "skill waits"
    "AwaitingResponse" --> "Stage3": "user replies 确认 or 开始"
    "AwaitingResponse" --> "RevisionRequested": "user provides revision feedback"
    "RevisionRequested" --> "FilesGenerated": "regenerate 00-大纲.md and/or 01-人物档案.md"
```

There is no limit on the number of revision cycles. The loop repeats until the user explicitly confirms. The skill does not proceed to Stage 3 autonomously.

Sources: [SKILL.md:121](), [README.md:99-101]()

---

## Reference Materials Consulted

During Stage 2, the skill reads two template files and may also consult `references/plot-structures.md` when constructing the chapter plan for the chosen genre.

| File | Purpose in Stage 2 |
|---|---|
| `references/outline-template.md` | Schema for `00-大纲.md`: section layout, chapter table columns, suspense arc fields |
| `references/character-template.md` | Schema for `01-人物档案.md`: field sets for protagonist, antagonist, supporting tiers |
| `references/plot-structures.md` | Genre-specific chapter breakdowns used when populating the chapter planning table |

`references/plot-structures.md` contains eight named structures (Three-Act, Hero's Journey, Suspense, Romance, Thriller/Action, Twist, Multi-linear, Short Story) each with chapter-by-chapter breakdowns. The AI selects the most appropriate structure based on the `题材` and `核心冲突` parameters to populate the chapter event column in `00-大纲.md`.

For a detailed description of each plot structure, see page [6.2](#6.2). For the full field definitions of both templates, see page [6.1](#6.1).

Sources: [references/plot-structures.md:1-260](), [references/outline-template.md:1-48](), [references/character-template.md:1-31]()

---

## Handoff to Stage 3

Upon user confirmation, the skill enters Stage 3 with two guaranteed preconditions:

- `novels/[小说名称]/00-大纲.md` exists and contains a full chapter plan (all rows in 待创作 state).
- `novels/[小说名称]/01-人物档案.md` exists and contains profiles for all named characters.

Stage 3's per-chapter loop reads `00-大纲.md` before writing each chapter ([SKILL.md:139-140]()) to pick up the chapter plan and any summaries already appended. See page [3.3](#3.3) for that process.

Sources: [SKILL.md:125-140]()

---

# Page: Stage 3: Automated Chapter Generation

# Stage 3: Automated Chapter Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- references/chapter-template.md
- references/consistency.md
- references/content-expansion.md
- references/quality-checklist.md
- scripts/check_chapter_wordcount.py

</details>



## Purpose and Scope

This page documents the per-chapter creation loop that executes after the user confirms the plan at the end of Stage 2. It covers every step the skill performs for each chapter: the pre-writing analysis, drafting, word count validation, content expansion fallback, quality and consistency review, and the final outline update. For the planning phase that produces the outline and character files before this stage runs, see [Stage 2: Planning and Confirmation](#3.2). For the `check_chapter_wordcount.py` script in isolation, see [Word Count Validator](#7).

---

## Overview

Once the user confirms the plan, the skill enters what SKILL.md calls **疯狂创作 (frenzied creation) mode**. The defining constraint of this mode is stated plainly in [SKILL.md:127-129]():

> **重要：全程无需再次向用户确认，必须逐一章创作**
> 按顺序逐章创作，每章执行完整的创作流程，完成一章后自动继续下一章，直到所有章节完成。

The loop runs from chapter 1 through N without any user interaction. Each chapter goes through a fixed four-phase process before the loop advances to the next chapter.

---

## The Per-Chapter Loop

**Per-chapter creation loop — phases and key operations**

```mermaid
flowchart TD
    START["Start: chapter N"] --> PHASE1

    subgraph PHASE1["Phase 1: Pre-Write Analysis"]
        A1["Read 00-大纲.md\n(TODO list + completed summaries)"]
        A2["Read previous chapter summary"]
        A3["Mark chapter N as 进行中 in 00-大纲.md"]
        A4["Design opening hook\n(ref: chapter-guide.md — 10 techniques)"]
        A5["Plan 3–5 scenes for chapter"]
        A1 --> A2 --> A3 --> A4 --> A5
    end

    PHASE1 --> PHASE2

    subgraph PHASE2["Phase 2: Drafting"]
        B1["Create 第XX章-标题.md\nfrom chapter-template.md"]
        B2["Write body (target: 3000–5000 chars)\ncheck opening 20% for immediate conflict"]
        B3["Apply dialogue-writing.md rules"]
        B4["Set ending hook\n(ref: hook-techniques.md — 10 types)"]
        B5["python check_chapter_wordcount.py path/to/chapter"]
        B6{"word_count >= 3000?"}
        B7["Expand using content-expansion.md\nthen rewrite"]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
        B6 -->|"fail"| B7 --> B2
    end

    PHASE2 --> PHASE3

    subgraph PHASE3["Phase 3: Post-Write Polish"]
        C1["Consistency check\n(ref: consistency.md)"]
        C2["Deep polish — remove AI writing patterns\n(word choice, cadence, sensory detail)"]
        C3["python check_chapter_wordcount.py path/to/chapter"]
        C4{"word_count >= 3000?"}
        C5["Expand again using content-expansion.md"]
        C1 --> C2 --> C3 --> C4
        C4 -->|"fail"| C5 --> C2
    end

    PHASE3 --> PHASE4

    subgraph PHASE4["Phase 4: Wrap-Up"]
        D1["Write 300–500 char summary\ninto 00-大纲.md"]
        D2["Mark chapter N as 完成 in 00-大纲.md"]
        D1 --> D2
    end

    PHASE4 --> END{"More chapters?"}
    END -->|"yes"| START
    END -->|"no"| DONE["Novel complete\n✅ novels/小说名称/"]
```

Sources: [SKILL.md:125-170](), [README.md:103-108]()

---

## Phase 1: Pre-Write Analysis

Before writing a single character, the skill performs a structured review to maintain continuity.

| Step | Action | Why |
|------|--------|-----|
| Read `00-大纲.md` | Scan the TODO list and all completed chapter summaries | Prevents plot contradictions with prior chapters |
| Read previous chapter summary | Focus specifically on the last entry | Ensures the opening responds to the prior chapter's hook |
| Update TODO list | Change current chapter status to **进行中** | Tracks progress in the shared outline file |
| Design opening hook | Apply techniques from `chapter-guide.md` | The first 20% must contain immediate conflict |
| Plan 3–5 scenes | Lay out scene structure before writing | Ensures the chapter has enough material to hit the word count |

The "first 20% must be compelling" rule is a hard constraint, not an aspiration. It is referenced explicitly in [SKILL.md:148-149]().

Sources: [SKILL.md:137-145](), [references/consistency.md:1-10]()

---

## Phase 2: Drafting

**File and reference dependencies during drafting**

```mermaid
graph LR
    subgraph "Output Files"
        OF1["00-大纲.md\n(read for context)"]
        OF2["第XX章-标题.md\n(created in this phase)"]
    end

    subgraph "Reference Guides"
        R1["chapter-template.md\n(file structure template)"]
        R2["chapter-guide.md\n(10 opening hook techniques)"]
        R3["dialogue-writing.md\n(formatting + voice rules)"]
        R4["hook-techniques.md\n(10 ending hook types)"]
        R5["content-expansion.md\n(7 expansion techniques)"]
    end

    subgraph "Validator"
        V1["check_chapter_wordcount.py\ncheck_chapter(file_path, min_words=3000)"]
    end

    OF1 -->|"context for continuity"| OF2
    R1 -->|"structures"| OF2
    R2 -->|"informs opening"| OF2
    R3 -->|"governs dialogue"| OF2
    R4 -->|"informs ending"| OF2
    V1 -->|"validates"| OF2
    R5 -.->|"fallback if word_count < 3000"| OF2
```

Sources: [SKILL.md:146-153](), [references/chapter-template.md:1-20]()

### Chapter File Structure

Every chapter is created from [references/chapter-template.md](), which has three top-level sections:

```
# 第[X]章：[章节标题]

## 本章概要
- 核心事件
- 承接上章
- 悬念钩子

---

## 正文
[body — 3000–5000 chars minimum]

---

## 章节备注
- 本章悬念
- 下章预告 (optional)
- 伏笔标记
```

The `## 本章概要` section is filled before writing the body. The `## 章节备注` records the ending hook and any foreshadowing embedded in the chapter, making it easy to track unresolved threads across the novel.

Sources: [references/chapter-template.md:1-20]()

---

## Word Count Validation

Word count is checked **twice per chapter**: once at the end of drafting (step 9) and again after the deep-polish pass (step 12). Both checks use the same script invocation.

```
python scripts/check_chapter_wordcount.py <章节文件路径>
```

The script's `check_chapter` function ([scripts/check_chapter_wordcount.py:55-82]()) does the following:

1. Calls `extract_content_from_chapter` to skip the chapter heading line (lines starting with `#` containing `章`) so headings do not inflate the count.
2. Calls `count_chinese_words` which strips Markdown markup, then counts characters matching the Unicode range `[\u4e00-\u9fff]`.
3. Compares the result against `min_words` (default `3000`).
4. Returns a result dict with keys: `file`, `exists`, `word_count`, `status` (`'pass'` or `'fail'`), `message`.

**Validation outcome table:**

| `status` | Condition | Action |
|----------|-----------|--------|
| `'pass'` | `word_count >= 3000` | Proceed to next phase |
| `'fail'` | `word_count < 3000` | Apply `content-expansion.md` techniques and rewrite |

When the script is run via `--all`, it calls `check_all_chapters` ([scripts/check_chapter_wordcount.py:85-99]()) which globs `第*.md` in the specified directory and runs `check_chapter` on each.

Sources: [SKILL.md:153](), [SKILL.md:165](), [scripts/check_chapter_wordcount.py:20-82]()

---

## Content Expansion Fallback

When a chapter fails the word count check, the skill consults `references/content-expansion.md` before rewriting. The file defines seven techniques:

| # | Technique | What to add |
|---|-----------|-------------|
| 1 | **场景细节描写** | Room layout, lighting, scent, object texture, character movement through space |
| 2 | **人物内心活动** | Hesitation, memory flashbacks (1–2 paragraphs), anxiety, internal moral debate |
| 3 | **对话扩展** | Subtext, back-and-forth probing, tangents that get pulled back to topic |
| 4 | **感官体验** | All five senses: visual, auditory, tactile, olfactory, gustatory |
| 5 | **次要情节线** | Supporting character mini-arcs, foreshadowing setup, relationship micro-shifts |
| 6 | **节奏放慢** | Slow down action sequences, emotional pivots, revelation moments |
| 7 | **环境烘托** | Weather mood, cultural detail, period-accurate background texture |

The script's failure output also prints a concise version of this list as expansion hints ([scripts/check_chapter_wordcount.py:137-143]()), along with a direct reference to `references/content-expansion.md`.

Three governing principles constrain how these techniques are applied ([references/content-expansion.md:63-67]()):
- Expansion must serve the story, not just add bulk (**自然融入**).
- Tension must be preserved even during descriptive passages (**保持张力**).
- All expansion must ultimately advance the main plot (**推进主线**).

Sources: [references/content-expansion.md:1-67](), [scripts/check_chapter_wordcount.py:137-143]()

---

## Phase 3: Post-Write Polish

After the draft passes the word count check, two further quality operations are applied.

### Consistency Check

The skill reads `references/consistency.md`, which defines four character-state attributes to verify before finalizing each chapter:

| Attribute | What to check |
|-----------|---------------|
| **位置变化** | Where is the character currently? Does it follow from last chapter? |
| **情绪状态** | Is the current emotional state consistent with recent events? |
| **关系变化** | Has a relationship shift been properly signaled? |
| **能力变化** | Has the character acquired new skills or information? |

Beyond character state, consistency checking also enforces suspense-thread rules: each chapter must address at least one existing unresolved suspense thread, and no thread should be silently dropped ([references/consistency.md:29-33]()).

### Deep Polish (Removing AI Writing Patterns)

After consistency, a specific stylistic polish pass is applied. The targets are defined in [SKILL.md:159-165]():

| Pattern to remove | Replacement approach |
|-------------------|---------------------|
| Over-decorated adjectives (`璀璨`, `瑰丽`, `绚烂`) | Delete or replace with concrete description |
| Abstract emotional statements (`心中涌起复杂的情感`) | Rewrite as specific action or dialogue |
| Four-character chengyu clusters (`心潮澎湃、热血沸腾`) | Break up with varied sentence rhythm |
| Formal written-register dialogue | Replace with character-specific colloquial voice |
| Uniform sentence length | Alternate long and short sentences |
| Abstract descriptions | Replace with specific visual/auditory/olfactory detail |

Sources: [SKILL.md:155-165](), [references/consistency.md:1-41]()

---

## Quality Checklist Application

`references/quality-checklist.md` is applied as a final review gate. It is structured as 13 sections covering:

| Section | Key checks |
|---------|-----------|
| 基础要素 | Title present, word count in range, chapter structurally complete |
| 开头检查 | Hook in first 3 paragraphs, connection to prior chapter |
| 情节推进 | Core event present, main plot advanced, logic self-consistent |
| 冲突与张力 | Explicit conflict, tension variation, at least one twist |
| 人物检查 | Behavior consistent with profile, characters react, voice distinct |
| 对话检查 | Every line has purpose, subtext present, tags used correctly |
| 悬念检查 | Ending hook present and credible, setup for next chapter |
| 展示而非讲述 | Emotions shown via action, no adjective summaries |
| 节奏检查 | Varied sentence length, no wall-of-text paragraphs |
| 语言检查 | No AI-marker words (`此外`, `然而`, `强调`), precise word choice |
| 连贯性检查 | Prior suspense addressed, timeline consistent |
| 类型特定检查 | Genre-specific criteria (e.g., logic gaps for mystery, world rule consistency for fantasy) |
| 交付前最终检查 | Proofreading, punctuation, paragraph formatting |

The checklist also includes a scoring rubric: eight dimensions rated 1–10, with a maximum of 80. Chapters scoring above 60 are considered deliverable; above 70 is rated excellent ([references/quality-checklist.md:248-263]()).

Sources: [references/quality-checklist.md:1-263]()

---

## Phase 4: Wrap-Up and Progress Reporting

After quality checks pass, two final writes occur before the chapter is considered complete:

1. **Summary written to `00-大纲.md`** — A 300–500 character summary of the chapter's events is appended to the outline. This summary is what Phase 1 of the *next* chapter will read ([SKILL.md:169]()).
2. **Status updated in TODO list** — The chapter entry in `00-大纲.md` is changed from `进行中` to `完成`.

The user sees a single progress line per completed chapter:

```
✅ 第1章完成（3247字）
✅ 第2章完成（3582字）
✅ 第3章完成（3412字）
```

This is the only output produced between chapters. The user does not need to monitor the session.

Sources: [SKILL.md:169-170](), [README.md:199-204]()

---

## Three Golden Rules Enforced Throughout

SKILL.md declares three constraints that must hold in every chapter, applied across all four phases ([SKILL.md:174-178]()):

| Rule | Requirement |
|------|-------------|
| **展示而非讲述** | Convey character states through action and dialogue, never direct assertion |
| **冲突驱动剧情** | Every chapter must contain a conflict or reversal |
| **悬念承上启下** | Every chapter must end with a hook into the next |

These rules are also enforced structurally by the `chapter-template.md` (which has a dedicated `悬念钩子` field in `## 本章概要`) and by the `quality-checklist.md` (which has dedicated sections for conflict, suspense, and show-don't-tell).

Sources: [SKILL.md:174-178](), [references/chapter-template.md:5-6](), [references/quality-checklist.md:118-134](), [references/quality-checklist.py:138-157]()

---

# Page: Generated Output Files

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

# Page: Skill Definition (SKILL.md)

# Skill Definition (SKILL.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md

</details>



`SKILL.md` is the machine-readable behavior specification that the Claude Code skill runtime loads to govern how the `chinese-novelist` skill operates. It defines the trigger conditions, the three-stage creation workflow, the per-chapter creation loop, the three golden rules, and all references to supporting files in `references/`. It is the authoritative source of AI behavior — not a user guide.

For user-facing documentation (installation steps, example outputs, the trigger phrase), see the README, covered in page [1](). For the reference guides that `SKILL.md` reads during generation, see page [6](). For the word count validator that `SKILL.md` invokes, see page [7]().

---

## File Structure

`SKILL.md` is divided into two top-level sections:

| Section | Lines | Purpose |
|---|---|---|
| YAML frontmatter | [SKILL.md:1-9]() | Skill identity and trigger metadata |
| Markdown body | [SKILL.md:11-196]() | Procedural workflow instructions for the AI |

---

## YAML Frontmatter

The frontmatter block at [SKILL.md:1-9]() is consumed by the Claude Code skill runtime to register the skill and determine when to activate it.

```
name: chinese-novelist
description: ...
metadata:
  trigger: 创作中文小说、分章节故事、长篇小说创作
  source: 基于小说创作最佳实践设计
```

| Field | Value | Role |
|---|---|---|
| `name` | `chinese-novelist` | Unique skill identifier; used in the trigger phrase `使用 chinese-novelist 帮我写一部小说` |
| `description` | Multi-line string | Human-readable summary of capabilities; also informs the runtime about the skill's scope |
| `metadata.trigger` | `创作中文小说、分章节故事、长篇小说创作` | Keyword list the runtime uses for fuzzy activation matching |
| `metadata.source` | `基于小说创作最佳实践设计` | Attribution note; no runtime effect |

The `description` field also lists the user intent patterns that should activate the skill [SKILL.md:4-5]():

> 当用户要求：写小说、创作故事、分章节写作、连续剧情、章节悬念、长篇小说时使用。

Sources: [SKILL.md:1-9]()

---

## SKILL.md vs README.md

These two files describe the same workflow, but serve different audiences and are consumed differently.

**Diagram: SKILL.md and README.md — Audience and Consumer**

```mermaid
graph TD
    SKILLMD["SKILL.md"]
    READMEMD["README.md"]

    subgraph "Runtime Consumers"
        RUNTIME["Claude Code skill runtime\n(loads frontmatter + body)"]
        AI["AI model\n(follows procedural instructions in body)"]
    end

    subgraph "Human Consumers"
        USER["End user\n(reads examples, installation steps)"]
        DEV["Developer\n(reads to understand trigger conditions)"]
    end

    SKILLMD -->|"frontmatter: registers skill"| RUNTIME
    SKILLMD -->|"body: governs AI behavior"| AI
    READMEMD -->|"quick start, examples, output samples"| USER
    READMEMD -->|"reference table of guides"| DEV
```

Sources: [SKILL.md:1-9](), [README.md:1-230]()

---

## Trigger Conditions

Activation is controlled by two mechanisms:

1. **Explicit trigger phrase** — `使用 chinese-novelist 帮我写一部小说`, which directly names the skill by its `name` field value.
2. **Fuzzy keyword matching** — The runtime matches user input against the `metadata.trigger` keywords and the intent patterns in `description`.

The recognized intent patterns from [SKILL.md:4-5]() are:

- 写小说
- 创作故事
- 分章节写作
- 连续剧情
- 章节悬念
- 长篇小说

Sources: [SKILL.md:1-9]()

---

## Three-Stage Workflow Definition

The body of `SKILL.md` is the full procedural specification of the three-stage workflow. Each stage is a numbered section with imperative instructions for the AI model.

**Diagram: SKILL.md Workflow Sections Mapped to File Lines**

```mermaid
flowchart TD
    subgraph "SKILL.md body"
        S1["第一阶段：5问确认\nLines 15–109\nAskUserQuestion × 5"]
        S2["第二阶段：规划 + 二次确认\nLines 113–121\nCreate novels dir, 00-大纲.md, 01-人物档案.md"]
        S3["第三阶段：疯狂创作\nLines 125–130\nLoop: write all chapters without re-confirming"]
        LOOP["逐章创作流程\nLines 133–171\n4-step per-chapter loop"]
        RULES["三大黄金法则\nLines 174–195\n3 rules + script usage"]
    end

    S1 --> S2 --> S3 --> LOOP --> RULES
```

Sources: [SKILL.md:13-196]()

---

### Stage 1: 5-Question Configuration (Lines 15–109)

The skill is instructed to use the `AskUserQuestion` tool to collect five parameters sequentially. Each question has a fixed option set and maps to a named variable that the AI records for use in Stage 2.

| Question | Variable recorded | Options count |
|---|---|---|
| 题材与风格 (Genre) | `题材 = [选择]` | 8 |
| 主角设定 (Protagonist type) | `主角 = [选择]` + `职业/身份 = [回答]` | 4 + free text |
| 主角性格 (Personality) | `性格 = [选择]` | 6 |
| 核心冲突 (Core conflict) | `核心冲突 = [选择]` | 7 |
| 章节数量 (Chapter count) | `章节数 = [选择]` | 5 + custom |

The instruction at [SKILL.md:17]() explicitly requires using `AskUserQuestion` tool — not free-form conversation — ensuring structured, parseable responses.

Sources: [SKILL.md:15-109]()

---

### Stage 2: Planning and Confirmation (Lines 113–121)

After the 5 questions, `SKILL.md` instructs the AI to perform three actions in sequence [SKILL.md:115-121]():

1. Create `novels/[小说名称]/` directory
2. Generate `00-大纲.md` using `references/outline-template.md`
3. Generate `01-人物档案.md` using `references/character-template.md`

The AI must then display a summary and **wait for user confirmation** before proceeding. If the user requests revisions, the AI cycles back through generation.

Sources: [SKILL.md:113-121]()

---

### Stage 3: Automated Chapter Generation (Lines 125–130)

Stage 3 begins only after user confirmation. The critical constraint is stated at [SKILL.md:127]():

> **重要：全程无需再次向用户确认，必须逐一章创作**

This means once Stage 3 starts, the AI runs the per-chapter loop autonomously until all `章节数` chapters are complete.

Sources: [SKILL.md:125-130]()

---

## Per-Chapter Creation Loop

The most detailed section of `SKILL.md` is the four-step per-chapter loop at [SKILL.md:133-171](). This defines the exact sequence of actions the AI must execute for every chapter.

**Diagram: Per-Chapter Loop — Steps Mapped to Referenced Files**

```mermaid
flowchart TD
    subgraph "Step 1: 写前分析 (Lines 137–144)"
        A1["Read 00-大纲.md TODO list"]
        A2["Read previous chapter summary from 00-大纲.md"]
        A3["Update 00-大纲.md: mark chapter as 进行中"]
        A4["Design opening hook\n→ references/chapter-guide.md"]
        A5["Plan 3–5 scenes"]
        A1 --> A2 --> A3 --> A4 --> A5
    end

    subgraph "Step 2: 撰写 (Lines 146–153)"
        B1["Create chapter file\n→ references/chapter-template.md"]
        B2["Write body: 3000–5000 Chinese chars\n→ references/dialogue-writing.md\n→ references/content-expansion.md"]
        B3["Set ending hook\n→ references/hook-techniques.md"]
        B4["Word count check #1\n→ scripts/check_chapter_wordcount.py"]
        B1 --> B2 --> B3 --> B4
    end

    subgraph "Step 3: 撰写后优化 (Lines 155–165)"
        C1["Consistency check\n→ references/consistency.md"]
        C2["Deep polish: remove AI-style artifacts"]
        C3["Word count check #2\n→ scripts/check_chapter_wordcount.py"]
        C1 --> C2 --> C3
    end

    subgraph "Step 4: 最后收尾 (Lines 167–170)"
        D1["Write 300–500 char summary to 00-大纲.md"]
        D2["Update 00-大纲.md TODO: mark chapter as 完成"]
        D1 --> D2
    end

    A5 --> B1
    B4 -->|"< 3000 chars: expand using content-expansion.md"| B2
    C3 -->|"< 3000 chars: expand using content-expansion.md"| B2
    B4 -->|"pass"| C1
    D2 --> NEXT["Next chapter"]
```

Sources: [SKILL.md:133-171]()

---

### Word Count Validation Calls

`SKILL.md` mandates that `scripts/check_chapter_wordcount.py` is called **twice** per chapter — once after initial writing (step 2) and once after the deep polish pass (step 3):

- [SKILL.md:153]() — first call after writing
- [SKILL.md:165]() — second call after polishing

Both calls use the same invocation pattern:

```
python scripts/check_chapter_wordcount.py <章节文件路径>
```

The minimum threshold is 3000 Chinese characters. Chapters below this threshold must be expanded using `references/content-expansion.md` before proceeding.

The `SKILL.md` body also documents additional CLI modes at [SKILL.md:182-195]():

| Mode | Command |
|---|---|
| Single file check | `python scripts/check_chapter_wordcount.py novels/小说名/第01章.md` |
| Batch directory check | `python scripts/check_chapter_wordcount.py --all novels/小说名/` |
| Custom minimum | `python scripts/check_chapter_wordcount.py novels/小说名/第01章.md 3500` |

Sources: [SKILL.md:153](), [SKILL.md:165](), [SKILL.md:180-195]()

---

### Deep Polish Step

Step 3 includes a unique instruction not present in any reference guide: the "去除AI味" (remove AI style) pass at [SKILL.md:159-164](). This is inline within `SKILL.md` rather than delegated to a reference file. The specific directives are:

| Problem | Directive |
|---|---|
| Overly ornate adjectives | Remove 璀璨, 瑰丽, 绚烂 and similar AI-favored words |
| Abstract emotional statements | Replace with specific actions or dialogue |
| Four-character idiom clusters | Break up 心潮澎湃, 热血沸腾 patterns |
| Formal dialogue register | Replace with character-specific colloquial voice |
| Monotone sentence structure | Alternate long and short sentences |
| Vague description | Replace with concrete sensory details |

Sources: [SKILL.md:158-164]()

---

## Three Golden Rules

`SKILL.md` encodes three constraints that apply globally across all three stages, not just per-chapter [SKILL.md:174-178]():

| Rule (Chinese) | Rule (English) | Mechanism |
|---|---|---|
| 展示而非讲述 | Show, don't tell | Show through action and dialogue; no direct statement of character state |
| 冲突驱动剧情 | Conflict drives plot | Every chapter must contain a conflict or plot turn |
| 悬念承上启下 | Suspense bridges chapters | Every chapter ending must include a hook |

These rules are enforced by a combination of explicit instructions in the per-chapter loop (the opening hook design step, the ending hook step) and the reference guides the AI is directed to consult.

Sources: [SKILL.md:174-178]()

---

## Reference File Dependency Map

`SKILL.md` explicitly links to the following files in `references/` using relative links. Each link appears at a specific point in the workflow, telling the AI *when* to consult each guide.

**Diagram: SKILL.md Reference File Dependencies by Workflow Step**

```mermaid
graph LR
    subgraph "Stage 2"
        OT["references/outline-template.md"]
        CT["references/character-template.md"]
    end

    subgraph "Stage 3 — Step 1"
        CG["references/chapter-guide.md"]
    end

    subgraph "Stage 3 — Step 2"
        CHTMPL["references/chapter-template.md"]
        DW["references/dialogue-writing.md"]
        CE["references/content-expansion.md"]
        HT["references/hook-techniques.md"]
    end

    subgraph "Stage 3 — Step 3"
        CONS["references/consistency.md"]
    end

    subgraph "Stage 3 — Steps 2 & 3"
        WC["scripts/check_chapter_wordcount.py"]
    end

    SKILLMD["SKILL.md"]

    SKILLMD -->|"generates 00-大纲.md"| OT
    SKILLMD -->|"generates 01-人物档案.md"| CT
    SKILLMD -->|"opening hook design"| CG
    SKILLMD -->|"chapter file structure"| CHTMPL
    SKILLMD -->|"dialogue formatting"| DW
    SKILLMD -->|"expand short content"| CE
    SKILLMD -->|"ending hook"| HT
    SKILLMD -->|"post-write consistency"| CONS
    SKILLMD -->|"enforce 3000-char minimum"| WC
    CE -.->|"cited on validation failure"| WC
```

Sources: [SKILL.md:118-119](), [SKILL.md:142](), [SKILL.md:147-152](), [SKILL.md:157](), [SKILL.md:153](), [SKILL.md:165](), [SKILL.md:195]()

---

# Page: Reference Guides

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

# Page: Novel Templates

# Novel Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/chapter-template.md
- references/character-template.md
- references/outline-template.md

</details>



This page documents the three structural template files in `references/` that define the schema for every file the skill produces. These templates are consulted during Stage 2 (planning) and Stage 3 (chapter generation) of the workflow to ensure consistent document structure across all generated output.

- For how the generated files are laid out on disk, see [Generated Output Files](#4).
- For the workflow phases that consume these templates, see [Three-Stage Workflow](#3).
- For the writing guides that govern *content* (not structure), see [Reference Guides](#6).

---

## How Templates Map to Output Files

Each template in `references/` corresponds directly to one category of output file in `novels/[小说名称]/`.

| Template File | Output File | Created In |
|---|---|---|
| `references/outline-template.md` | `00-大纲.md` | Stage 2 |
| `references/character-template.md` | `01-人物档案.md` | Stage 2 |
| `references/chapter-template.md` | `第XX章-标题.md` (each chapter) | Stage 3 |

**Template instantiation flow:**

```mermaid
flowchart LR
    subgraph "references/"
        OT["outline-template.md"]
        CT["character-template.md"]
        CHT["chapter-template.md"]
    end

    subgraph "novels/[小说名称]/"
        O["00-大纲.md"]
        C["01-人物档案.md"]
        CH1["第01章-标题.md"]
        CH2["第02章-标题.md"]
        CHN["第NN章-标题.md"]
    end

    OT -->|"instantiated once\n(Stage 2)"| O
    CT -->|"instantiated once\n(Stage 2)"| C
    CHT -->|"instantiated per chapter\n(Stage 3)"| CH1
    CHT -->|"instantiated per chapter\n(Stage 3)"| CH2
    CHT -->|"instantiated per chapter\n(Stage 3)"| CHN
```

Sources: `references/outline-template.md`, `references/character-template.md`, `references/chapter-template.md`

---

## Outline Template (`outline-template.md`)

**File:** `references/outline-template.md`

This template structures `00-大纲.md`, the master planning document for the novel. It is populated during Stage 2 using the five configuration answers from Stage 1.

### Sections

[references/outline-template.md:1-48]()

The template is divided into five top-level sections:

| Section | Heading | Purpose |
|---|---|---|
| Basic Info | `## 基本信息` | Genre, chapter count, word count target, core conflict |
| TODO List | `## TODO List` | Kanban-style chapter progress tracker with three states |
| Chapter Plan | `## 章节规划` | Table with one row per chapter |
| Suspense Threads | `## 全书悬念线` | Novel-wide plot thread registry |
| Word Count Stats | `## 字数统计` | Running completion metrics |
| Chapter Summaries | `## 章节摘要` | 300–500 character summary block per chapter |

### Basic Info Fields

[references/outline-template.md:3-7]()

```
- 题材        Genre label
- 预计章节数   Planned chapter count
- 目标字数     Per-chapter range (3000–5000) + total word count goal
- 核心冲突     One-sentence statement of protagonist's want and obstacle
```

### TODO List Structure

[references/outline-template.md:9-19]()

The TODO list uses Markdown checkbox syntax with three sub-sections:

- `### 待创作` — chapters not yet started (`- [ ]`)
- `### 进行中` — chapter currently being drafted (`- [ ]`)
- `### 已完成` — completed chapters with actual word count in parentheses (`- [x]`)

The `check_chapter_wordcount.py` script provides the word count figure that gets written into the completed entries. See [Word Count Validator](#7).

### Chapter Plan Table

[references/outline-template.md:21-26]()

Each row tracks one chapter across six columns:

| Column | Content |
|---|---|
| `章节` | Chapter number (第N章) |
| `标题` | Chapter title |
| `核心事件` | One-line description of the key event |
| `悬念钩子` | The hook at the chapter's end |
| `字数` | Word count (filled in post-generation) |
| `状态` | `待创作` / `进行中` / `已完成` |

### Suspense Thread Registry

[references/outline-template.md:28-31]()

Three labeled entries track the novel's overall mystery structure:

- `主线悬念` — the central unresolved question
- `支线悬念` — secondary suspense threads
- `终极揭秘` — the final revelation

These fields are used by `consistency.md` during Stage 3 to ensure no thread is silently dropped. See [Consistency Mechanism](#6.7).

### Word Count Statistics Block

[references/outline-template.md:33-36]()

Three counters updated after each chapter completes:

- `已完成章节数` — count of finished chapters
- `累计字数` — total character count so far
- `完成进度` — percentage complete

### Chapter Summary Blocks

[references/outline-template.md:40-47]()

Appended sequentially as chapters are written. Each block contains:

- A `### 第[X]章：[标题]` heading
- A `**摘要**` field: 300–500 characters covering key events, character changes, and suspense reveals

These summaries are the primary input for the pre-writing consistency review defined in `consistency.md`.

---

## Character Template (`character-template.md`)

**File:** `references/character-template.md`

This template structures `01-人物档案.md`, the character registry. It separates characters into three tiers.

[references/character-template.md:1-31]()

### Character Tiers

```mermaid
graph TD
    subgraph "01-人物档案.md  (character-template.md)"
        P["## 主角\n(Protagonist)"]
        A["## 反派\n(Antagonist)"]
        S["## 配角\n(Supporting)"]

        P --> P1["### [角色一姓名]\nFull field set"]
        P --> P2["### [角色二姓名]\nFull field set"]
        A --> A1["### [角色姓名]\n同主角格式\n(Same full field set)"]
        S --> S1["### [角色姓名]\n简化格式\n(Reduced field set)"]
    end
```

Sources: `references/character-template.md`

### Full Field Set (Protagonists and Antagonists)

[references/character-template.md:5-15](), [references/character-template.md:22-25]()

Both `## 主角` and `## 反派` entries use the same nine fields:

| Field | Label | Description |
|---|---|---|
| `年龄/职业` | Age / Occupation | Basic identification |
| `外貌特征` | Physical appearance | Visual distinguishing traits |
| `性格核心` | Core personality | Dominant behavioral disposition |
| `核心价值观` | Core values | Guiding principles |
| `最大恐惧` | Greatest fear | Primary vulnerability |
| `致命缺陷` | Fatal flaw | Internal weakness that drives conflict |
| `内心渴望` | Inner desire | What the character truly wants |
| `背景故事` | Backstory | Relevant history |
| `MBTI` | MBTI type | Personality classification |

The antagonist entry uses the directive `[同主角格式]` (same format as protagonist), meaning the same nine fields apply.

### Reduced Field Set (Supporting Characters)

[references/character-template.md:27-30]()

Supporting characters use `[简化格式]` — a condensed set of fields. The template does not enumerate them explicitly; the skill selects the most relevant subset of the full nine fields based on the character's role.

For detailed guidance on *what content* to write in these fields, see [Character Development](#6.3).

---

## Chapter Template (`chapter-template.md`)

**File:** `references/chapter-template.md`

This template is instantiated once per chapter during Stage 3. It defines the structure of every `第XX章-标题.md` file.

[references/chapter-template.md:1-20]()

### Section Structure

```mermaid
flowchart TD
    subgraph "第XX章-标题.md  (chapter-template.md)"
        H["# 第\[X\]章：\[章节标题\]"]
        H --> SUM["## 本章概要\n核心事件 · 承接上章 · 悬念钩子"]
        SUM --> DIV1["---"]
        DIV1 --> BODY["## 正文\n3000–5000 characters\n(minimum 2500)"]
        BODY --> DIV2["---"]
        DIV2 --> NOTES["## 章节备注\n本章悬念 · 下章预告 · 伏笔标记"]
    end
```

Sources: `references/chapter-template.md`

### `## 本章概要` Fields

[references/chapter-template.md:3-6]()

Three fields that situate the chapter within the larger narrative:

| Field | Label | Content |
|---|---|---|
| `核心事件` | Core event | One sentence describing what happens in this chapter |
| `承接上章` | Continuation | Explicit reference to the hook set at the end of the previous chapter |
| `悬念钩子` | Suspense hook | The hook that will end this chapter |

The `承接上章` field enforces inter-chapter continuity. The `consistency.md` review process checks that each chapter's opening resolves the prior chapter's `悬念钩子` entry. See [Consistency Mechanism](#6.7).

### `## 正文` Body

[references/chapter-template.md:10-12]()

The prose body. The template specifies:

- Target range: **3000–5000** Chinese characters
- Hard minimum: **2500** characters (template-level lower bound)
- Enforced minimum: **3000** characters (validation threshold used by `check_chapter_wordcount.py`)

If the generated body falls below 3000 characters, `check_chapter_wordcount.py` fails the chapter and triggers the content expansion process defined in `content-expansion.md`. See [Content Expansion Techniques](#6.9) and [Word Count Validator](#7).

### `## 章节备注` Fields

[references/chapter-template.md:16-19]()

Three metadata fields written after the prose body:

| Field | Label | Content |
|---|---|---|
| `本章悬念` | Chapter suspense | Brief restatement of the ending hook |
| `下章预告` | Next chapter preview | Optional 1–2 sentence teaser |
| `伏笔标记` | Foreshadowing marker | Records any planted foreshadowing for later tracking |

The `伏笔标记` field feeds into the suspense thread tracking described in `consistency.md`. Any foreshadowing recorded here must be resolved in a later chapter or carried in the `## 全书悬念线` registry of the outline.

---

## Cross-Template Linking Fields

The templates are designed so that specific fields in one template echo fields in another, creating a chain of inter-document consistency.

```mermaid
flowchart LR
    subgraph "outline-template.md"
        OS["章节规划 table\n悬念钩子 column"]
        OSum["章节摘要\n**摘要** block"]
        OThread["全书悬念线\n主线悬念 · 支线悬念"]
    end

    subgraph "chapter-template.md  (previous chapter)"
        PrevHook["## 章节备注\n本章悬念"]
        PrevFB["## 章节备注\n伏笔标记"]
    end

    subgraph "chapter-template.md  (current chapter)"
        CurSummary["## 本章概要\n承接上章"]
        CurHook["## 本章概要\n悬念钩子"]
        CurBody["## 正文"]
    end

    PrevHook -->|"resolved by"| CurSummary
    CurHook -->|"written into"| OS
    CurBody -->|"summarized into"| OSum
    PrevFB -->|"tracked in"| OThread
```

Sources: `references/outline-template.md`, `references/chapter-template.md`

---

# Page: Plot Structure Templates

# Plot Structure Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/plot-structures.md

</details>



`references/plot-structures.md` is the skill's catalogue of pre-defined narrative frameworks. During Phase 2 (planning), the skill consults this file to select and apply an appropriate chapter-level plot structure when generating `00-大纲.md`. The file defines eight macro-level story structures and one micro-level single-chapter template.

This page covers narrative structure only. For the template schemas that the outline and character files use as their data format, see [Novel Templates](#6.1). For the chapter-level writing rules that govern how individual chapters are drafted, see [Chapter Writing Guide](#6.4).

---

## Role in the Workflow

The skill reads `references/plot-structures.md` during Stage 2 alongside `references/outline-template.md`. The selected structure determines the chapter breakdown embedded in `00-大纲.md`. The micro-level single-chapter template in this file complements the per-chapter structure defined in `references/chapter-template.md`.

**Diagram: plot-structures.md integration with planning artifacts**

```mermaid
flowchart TD
    Q1["Q1: genre answer\n(from Stage 1)"]
    Q5["Q5: chapter count answer\n(from Stage 1)"]
    PS["references/plot-structures.md\n\ncontains 8 structures\n+ chapter internal template\n+ selection guide table"]
    OT["references/outline-template.md\nschema for 00-大纲.md"]
    SKILL["SKILL.md\nreads references/ during planning"]
    OUTLINE["novels/[name]/00-大纲.md\ngenerated outline file"]
    CG["references/chapter-guide.md\nper-chapter writing rules"]
    CT["references/chapter-template.md\nper-chapter file schema"]

    Q1 --> SKILL
    Q5 --> SKILL
    SKILL -->|"selects structure from"| PS
    SKILL -->|"uses schema from"| OT
    PS -->|"chapter breakdown populates"| OUTLINE
    OT -->|"fields schema populates"| OUTLINE
    PS -->|"单章内部结构 informs"| CT
    CT -->|"used during"| CG
```

Sources: [references/plot-structures.md:1-5](), [references/plot-structures.md:249-259]()

---

## Structure Selection Guide

The file ends with a summary table mapping genre to recommended structure and chapter count range. This is the primary decision rule the skill uses to choose a framework.

| Genre (故事类型) | Recommended Structure | Chapter Range |
|---|---|---|
| 冒险/奇幻 (Adventure/Fantasy) | Hero's Journey (英雄之旅) | 8–12 |
| 侦探/悬疑 (Detective/Suspense) | Suspense Structure (悬疑结构) | 8–10 |
| 言情 (Romance) | Romance Structure (言情结构) | 6–10 |
| 动作/惊悚 (Action/Thriller) | Thriller Structure (惊悚结构) | 5–8 |
| 心理/反转 (Psychological/Twist) | Twist Structure (反转结构) | 6–8 |
| 多主角 (Multi-protagonist) | Multi-linear Narrative (多线叙事) | 10–15 |
| 微型小说 (Flash fiction) | 3-Chapter Quick Structure | 3 |

Sources: [references/plot-structures.md:249-259]()

**Diagram: Genre input to structure file section mapping**

```mermaid
graph LR
    subgraph "Stage 1 Q1 answers"
        G1["冒险/奇幻"]
        G2["侦探/推理"]
        G3["现代言情"]
        G4["动作/惊悚"]
        G5["心理悬疑"]
        G6["多主角剧情"]
    end

    subgraph "references/plot-structures.md sections"
        S1["英雄之旅\n(Hero's Journey)\nline 43"]
        S2["悬疑小说结构\n(Suspense Novel Structure)\nline 66"]
        S3["言情小说结构\n(Romance Structure)\nline 97"]
        S4["惊悚/动作结构\n(Thriller/Action)\nline 127"]
        S5["反转结构\n(Twist-Based)\nline 151"]
        S6["多线叙事结构\n(Multi-linear)\nline 173"]
        S0["三幕式结构\n(Three-Act Structure)\nline 5"]
    end

    G1 --> S1
    G2 --> S2
    G3 --> S3
    G4 --> S4
    G5 --> S5
    G6 --> S6
    G1 -.->|"fallback"| S0
    G2 -.->|"fallback"| S0
```

Sources: [references/plot-structures.md:249-259](), [references/plot-structures.md:5-6](), [references/plot-structures.md:43-45]()

---

## Three-Act Structure (三幕式结构)

The default "most classic" framework. Described as suitable for most short fiction.

[references/plot-structures.md:5-41]()

| Act | % of total | Chapters | Key Event |
|---|---|---|---|
| Act 1 — Setup (设置) | ~25% | Ch. 1–3 | Inciting Incident; protagonist resists, then commits |
| Act 2 — Confrontation (对抗) | ~50% | Ch. 4–8 | New world, midpoint revelation, complications escalate |
| Act 3 — Resolution (结局) | ~25% | Ch. 9–11 | All seems lost → Climax → New normal |

**Sample suspense hooks per act (from the file):**

- Act 1: `"门开了，进来的人是三年前死去的人。"` / `"她收到的信件，署名是自己。"`
- Act 2: `"导师竟然是幕后黑手。"` / `"唯一的盟友失踪了。"`

---

## Hero's Journey (英雄之旅)

Based on Joseph Campbell's monomyth. Recommended for adventure and fantasy genres.

[references/plot-structures.md:43-64]()

| Stage # | Stage Name | Chapter | Content |
|---|---|---|---|
| 1 | 平凡世界 | Ch. 1 | Ordinary world introduction |
| 2 | 冒险召唤 | Ch. 1–2 | Inciting event |
| 3 | 拒绝召唤 | Ch. 2 | Protagonist hesitates |
| 4 | 遇见导师 | Ch. 2–3 | Mentor / equipment obtained |
| 5 | 跨越门槛 | Ch. 3 | Leaves comfort zone |
| 6 | 考验盟友敌人 | Ch. 4–5 | New world exploration |
| 7 | 接近洞穴 | Ch. 5–6 | Preparing for major challenge |
| 8 | 苦难煎熬 | Ch. 6–7 | Near-death / major failure |
| 9 | 奖赏 | Ch. 7–8 | Gains power or information |
| 10 | 返回之路 | Ch. 8 | Return journey obstructed |
| 11 | 复活 | Ch. 9 | Final ordeal / transformation |
| 12 | 满载而归 | Ch. 10 | Returns with the prize |

---

## Suspense Novel Structure (悬疑小说结构)

Tailored for detective, mystery, and thriller genres. Each chapter entry includes a dedicated suspense hook question.

[references/plot-structures.md:66-94]()

| Act | Chapters | Key Event | Hook Question |
|---|---|---|---|
| Act 1 — 谜题出现 | Ch. 1 | Body/incident discovered | 谁干的？ |
| Act 1 | Ch. 2 | Detective takes the case | 为什么这个案子特殊？ |
| Act 1 | Ch. 3 | Initial investigation, clue found | 线索指向谁？ |
| Act 2 — 调查深入 | Ch. 4 | Suspects interrogated | 谁在撒谎？ |
| Act 2 | Ch. 5 | New clue, unexpected direction | 我们是不是一开始就错了？ |
| Act 2 | Ch. 6 | Second incident, pattern emerges | 这是连环案件？ |
| Act 2 | Ch. 7 | Detective endangered | 侦探会成为下一个目标吗？ |
| Act 3 — 真相揭示 | Ch. 8 | Major breakthrough / reversal | 我们信任的人有问题？ |
| Act 3 | Ch. 9 | Final confrontation | 真相是什么？代价是什么？ |
| Act 3 | Ch. 10 | Case closed, lingering question | 真的结束了吗？ |

---

## Romance Structure (言情小说结构)

[references/plot-structures.md:97-124]()

The structure tracks both plot events and emotional beats (情感节点) in parallel.

| Act | Chapters | Event | Emotional Beat |
|---|---|---|---|
| Act 1 — 相遇 | Ch. 1 | Introduce protagonist A | Reader empathizes with A |
| Act 1 | Ch. 2 | Introduce protagonist B | Reader empathizes with B |
| Act 1 | Ch. 3 | A and B meet (bad first impression) | Destined together but conflicted |
| Act 2 — 发展 | Ch. 4–5 | Forced proximity, learning each other | Attraction discovered |
| Act 2 | Ch. 6 | Attraction grows, intimate moment | Drawing closer |
| Act 2 | Ch. 7–8 | Misunderstanding / secret / obstacle | Pushed apart |
| Act 2 | Ch. 9 | Crisis, relationship breaks | Seems hopeless |
| Act 3 — 和解 | Ch. 10 | Realizes true love, overcomes obstacle | Climax |
| Act 3 | 终章 | Together, new life shown | Resolution |

---

## Thriller / Action Structure (惊悚/动作结构)

Optimized for fast pacing. Defined as a 5–6 chapter short-form structure.

[references/plot-structures.md:127-148]()

```
第1章: 危机出现   → hook: 主角被追杀/威胁
第2章: 应对计划   → hook: 计划失败，情况恶化
第3章: 追逐/对抗  → hook: 被逼入绝境
第4章: 逆转机会   → hook: 发现新希望，但时间紧迫
第5章: 最终对抗   → hook: 生死一瞬
第6章: 结局       → 展示后果
```

**Defining characteristics of this structure:**
- Every chapter contains action
- High event density
- Sustained time pressure
- Escalating suspense intensity

---

## Twist Structure (反转结构 / Twist-Based)

Recommended for psychological thriller and suspense. Each "reversal" must be logically traceable from earlier planted clues.

[references/plot-structures.md:151-170]()

```
第1-2章:  建立"真实"情况
第3-4章:  出现疑点，但不明显
第5-6章:  第一次小反转（重新理解）
第7-8章:  第二次反转（再次反转）
第9-10章: 最终反转（一切颠覆）
```

**Key rules:**
- Plant apparently innocent clues early
- Each twist must be logically consistent upon re-reading
- Avoid 机械降神 (deus ex machina)

---

## Multi-linear Narrative Structure (多线叙事结构)

For complex plots with multiple protagonists. Two sub-patterns are defined.

[references/plot-structures.md:173-202]()

**Pattern A — Cross-cutting (交叉剪辑模式):**

```
第1章: 主角A故事
第2章: 主角B故事
第3章: 主角A故事（推进）
第4章: 主角B故事（推进）
第5章: 线索交汇
...
```

**Pattern B — Timeline shifting (时间线模式):**

```
第1章: 现在（时间A）
第2章: 过去（时间A-5年）
第3章: 现在（时间A+1天）
第4章: 过去（时间A-5年+1月）
...
```

**Convergence rules (收敛原则):**
- All narrative lines must eventually converge
- Events that appear unrelated early must become related
- Convergence should produce an "aha" effect (原来如此)

---

## Short Story Quick Structure (短篇小说快速结构)

Two compact structures for very short fiction, optimized for 3-chapter and 5-chapter counts respectively.

[references/plot-structures.md:206-225]()

**3-Chapter Micro Structure:**

```
第1章: 激励事件 + 决定行动
第2章: 尝试 + 失败 + 升级
第3章: 最终尝试 + 成功/失败 + 结局
```

**5-Chapter Standard Structure:**

```
第1章: 现状 + 激励事件
第2章: 拒绝 + 跨越门槛
第3章: 挑战 + 盟友/敌人
第4章: 低谷 + 觉醒
第5章: 高潮 + 结局
```

---

## Single-Chapter Internal Structure Template (章节情节模板)

Beyond macro-level story structure, the file also defines the standard internal proportion template for an individual chapter. This template is the bridge between `plot-structures.md` and `references/chapter-template.md`.

[references/plot-structures.md:228-246]()

**Valid chapter structure:**

```
开头 (10%): 钩子 + 上下文连接
发展 (60%): 事件推进 + 冲突
高潮 (20%): 本章最高点
结尾 (10%): 悬念钩子 + 下章铺垫
```

**Anti-pattern (invalid chapter structure):**

```
开头: 漫长铺垫/背景说明
中间: 日常活动/对话流水账
结尾: 平淡结束/无悬念
```

**Diagram: Valid vs. invalid chapter proportion allocation**

```mermaid
block-beta
    columns 4
    block:valid["Valid structure (单章内部结构)"]
        columns 1
        A["开头 Hook + Context (10%)"]
        B["发展 Events + Conflict (60%)"]
        C["高潮 Chapter Peak (20%)"]
        D["结尾 Suspense Hook (10%)"]
    end
    block:invalid["Anti-pattern (无效章节结构)"]
        columns 1
        E["开头: 漫长铺垫/背景说明"]
        F["中间: 日常活动/对话流水账"]
        G["结尾: 平淡结束/无悬念"]
    end
```

Sources: [references/plot-structures.md:228-246]()

---

## Structure Comparison Overview

**Diagram: All eight structures mapped to their file sections and genre targets**

```mermaid
graph TD
    subgraph "references/plot-structures.md"
        S1["三幕式结构\nline 5-41\n通用/default"]
        S2["英雄之旅\nline 43-64\n冒险/奇幻"]
        S3["悬疑小说结构\nline 66-94\n侦探/推理/惊悚"]
        S4["言情小说结构\nline 97-124\n言情"]
        S5["惊悚/动作结构\nline 127-148\n动作/惊悚"]
        S6["反转结构\nline 151-170\n心理/悬疑"]
        S7["多线叙事结构\nline 173-202\n多主角"]
        S8["短篇快速结构\nline 206-225\n微型/短篇"]
        S9["章节情节模板\nline 228-246\n(all structures)"]
    end

    SKILL["SKILL.md\n(Phase 2 planning)"]
    OUTLINE["novels/[name]/00-大纲.md"]
    CHAPTERS["novels/[name]/第XX章-标题.md"]

    SKILL -->|"reads"| S1
    SKILL -->|"reads"| S2
    SKILL -->|"reads"| S3
    SKILL -->|"reads"| S4
    SKILL -->|"reads"| S5
    SKILL -->|"reads"| S6
    SKILL -->|"reads"| S7
    SKILL -->|"reads"| S8
    S1 -->|"chapter plan → "| OUTLINE
    S2 -->|"chapter plan → "| OUTLINE
    S3 -->|"chapter plan → "| OUTLINE
    S4 -->|"chapter plan → "| OUTLINE
    S5 -->|"chapter plan → "| OUTLINE
    S6 -->|"chapter plan → "| OUTLINE
    S7 -->|"chapter plan → "| OUTLINE
    S8 -->|"chapter plan → "| OUTLINE
    S9 -->|"internal structure informs"| CHAPTERS
```

Sources: [references/plot-structures.md:1-260]()

---

# Page: Character Development

# Character Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/character-building.md
- references/character-template.md

</details>



This page documents the character-building principles encoded in [references/character-building.md](). It covers the four-section character profile schema, role-specific requirements for protagonists, antagonists, and supporting characters, five depth techniques, relationship design patterns, and character consistency checks.

The **schema** described here is used as a reference when the skill generates `01-人物档案.md` during Stage 2 planning. The structural template (field names and file layout) for that output file is documented separately in [Novel Templates (6.1)](#6.1). For how character profiles feed into per-chapter writing, see [Consistency Mechanism (6.7)](#6.7).

---

## Character Profile Schema

Every major character is built from four sections. These map directly to the field groups defined in [references/character-building.md:9-43]().

| Section | Fields | Purpose |
|---|---|---|
| **基本信息** (Basic Info) | `姓名`, `年龄`, `职业`, `外貌特征` | Identity anchor; 2–3 distinctive physical traits only |
| **性格核心** (Core Personality) | `核心价值观`, `最大恐惧`, `致命缺陷`, `内心渴望` | Drives all decisions and conflicts |
| **背景故事** (Background) | `成长环境`, `创伤经历`, `关键记忆`, `秘密` | Explains current behavior; source of trauma arcs |
| **行为模式** (Behavioral Patterns) | `说话方式`, `肢体语言`, `社交风格`, `压力反应` | Makes the character recognizable scene-to-scene |

> **Note on appearance**: The guide explicitly limits physical description to 2–3 notable traits and discourages generic descriptions (`避免泛泛而谈`).

The `character-template.md` output file uses a simplified version of this schema — protagonist entries carry all fields, antagonist entries mirror the protagonist format, and supporting characters use a condensed format [references/character-template.md:1-31]().

**Sources:** [references/character-building.md:6-43](), [references/character-template.md:1-31]()

---

## Character Types and Requirements

**Diagram: Role-specific requirements mapped to file sections**

```mermaid
graph TD
    CB["references/character-building.md"]

    CB --> PROT["主角 Protagonist\n[Lines 49-63]"]
    CB --> ANTAG["反派 Antagonist\n[Lines 65-77]"]
    CB --> SUPP["配角 Supporting\n[Lines 79-91]"]

    PROT --> P1["明确目标\n(clear goal)"]
    PROT --> P2["强大动机\n(strong motivation)"]
    PROT --> P3["可共情性\n(reader empathy)"]
    PROT --> P4["成长空间\n(arc / change)"]

    ANTAG --> A1["强大可信\n(credible threat)"]
    ANTAG --> A2["有自己的逻辑\n(internal justification)"]
    ANTAG --> A3["与主角有深层联系\n(deep connection to protagonist)"]
    ANTAG --> A4["揭示主题\n(challenges protagonist beliefs)"]

    SUPP --> S1["明确作用\n(defined function)"]
    SUPP --> S2["删除只是存在的角色\n(no decorative roles)"]
    SUPP --> S3["避免刻板印象\n(avoid stereotypes)"]
```

**Sources:** [references/character-building.md:49-91]()

---

### Protagonist Archetypes

[references/character-building.md:57-63]() defines four prototype categories:

| Archetype (类型) | Traits (特征) | Narrative Function (故事作用) |
|---|---|---|
| 英雄型 | 勇敢、正义、利他 | Defeats external threat |
| 成长型 | From weak to strong | Overcomes internal flaw |
| 反英雄型 | Morally grey, complex | Challenges conventional morality |
| 平凡型 | Ordinary person in extraordinary situation | High reader identification |

---

### Antagonist Motivation Types

[references/character-building.md:73-77]() lists four valid motivation patterns. All share the property that the antagonist believes their actions are justified:

- **理想主义扭曲** — "Greater good requires sacrifice"
- **过去创伤** — World has wronged them; they seek revenge
- **权力渴望** — Entitlement-based ambition
- **与主角相同目标** — Same objective, incompatible methods (creates thematic depth)

---

### Supporting Character Functions

[references/character-building.md:82-86]() classifies supporting roles by narrative function:

| Type (功能类型) | Role |
|---|---|
| 导师型 | Guides protagonist; transmits information |
| 盟友型 | Assists protagonist; provides emotional support |
| 搞笑型 | Relieves tension; provides comedic relief |
| 爱情型 | Creates romantic subplot; raises personal stakes |
| 叛徒型 | Produces betrayal and plot turns |

**Sources:** [references/character-building.md:49-91]()

---

## Five Depth Techniques

These techniques are applied during chapter writing to create believable characters. They are defined in [references/character-building.md:95-148]().

**Diagram: Depth techniques and their implementation patterns**

```mermaid
flowchart LR
    subgraph techniques["references/character-building.md — 人物深度塑造技巧"]
        T1["1. 矛盾性\nContradiction\n[Lines 97-106]"]
        T2["2. 侧面揭示\nIndirect Revelation\n[Lines 108-116]"]
        T3["3. 声音独特性\nUnique Voice\n[Lines 118-127]"]
        T4["4. 动机合理化\nMotivation Rationalization\n[Lines 129-136]"]
        T5["5. 缺陷致命化\nFatal Flaw\n[Lines 138-148]"]
    end

    T1 -->|"example"| E1["Violent gangster\nwho cares for stray cats"]
    T2 -->|"show not tell"| E2["他捏碎手中的纸杯\nnot 他很愤怒"]
    T3 -->|"differentiators"| E3["Word choice · Sentence length\nInterruption · Metaphor use\nEmotional expression style"]
    T4 -->|"escalation"| E4["'I want to destroy the world' → flat\n'Humanity is a virus' → philosophical"]
    T5 -->|"classic patterns"| E5["傲慢→underestimates enemy\n信任问题→refuses help\n完美主义→misses window\n复仇心→loses reason"]
```

**Sources:** [references/character-building.md:95-148]()

---

### Indirect Revelation (侧面揭示) Reference Table

The guide provides explicit correct/incorrect pairs [references/character-building.md:111-116]():

| ❌ Direct Statement (直接陈述) | ✅ Behavioral Show (侧面展示) |
|---|---|
| 他很愤怒 | 他捏碎手中的纸杯 |
| 她很紧张 | 她反复调整眼镜位置 |
| 他很傲慢 | 他从不直视下属的眼睛 |
| 她很善良 | 她偷偷喂流浪狗三年 |

---

### Fatal Flaw Patterns (缺陷致命化)

[references/character-building.md:142-148]() documents how each flaw type manifests as a concrete plot failure:

| Flaw (缺陷) | Resulting Failure (导致的失败) |
|---|---|
| 傲慢 (Arrogance) | Underestimates opponent; falls into trap |
| 信任问题 (Trust issues) | Refuses help; becomes isolated |
| 完美主义 (Perfectionism) | Fails to act in time; misses opportunity |
| 复仇心 (Vengeance drive) | Gets manipulated; loses rationality |

**Sources:** [references/character-building.md:138-148]()

---

## Relationship Design

### Relationship Types

[references/character-building.md:154-161]() rates five relationship archetypes by dramatic potential:

| Relationship (关系) | Dramatic Potential | Recommended Genre |
|---|---|---|
| 亦敌亦友 (Frienemy) | High | Suspense, Action |
| 禁忌之爱 (Forbidden love) | High | Romance, Tragedy |
| 师徒关系 (Mentor/Apprentice) | Medium | Coming-of-age |
| 兄弟竞争 (Sibling rivalry) | Medium | Family drama |
| 陌生人联盟 (Stranger alliance) | Medium | Adventure, Suspense |

---

### Relationship Arc Template

The guide defines a six-point relationship progression template [references/character-building.md:166-173]():

```
第一章：陌生人          (Strangers)
第三章：不情愿的盟友    (Reluctant allies)
第五章：建立信任        (Trust established)
第七章：背叛/考验       (Betrayal / Test)
终章：  真正的友谊（或决裂）  (True bond — or break)
```

Relationships are also revealed in three layers [references/character-building.md:175-180]():

- **表层 (Surface)** — visible interactions
- **中层 (Middle)** — shared experiences
- **深层 (Deep)** — true feelings / secrets

**Sources:** [references/character-building.md:152-180]()

---

## Character Consistency Checks

[references/character-building.md:184-197]() defines a mandatory consistency check applied whenever a character acts. This check is also referenced by the per-chapter review process described in [Consistency Mechanism (6.7)](#6.7) and [Quality Checklist (6.8)](#6.8).

**Four check questions:**

1. Does this action align with their `核心价值观` (core values)?
2. Given their `背景故事` (background), would they react this way?
3. How does their `最大恐惧` (greatest fear) affect this decision?
4. What mistake would their `致命缺陷` (fatal flaw) cause here?

**Handling out-of-character behavior:**

If a character acts against their established personality, the guide requires [references/character-building.md:194-197]():

- An in-story explanation must exist
- The explanation must appear in the same chapter or the next
- Out-of-character behavior may signal intentional growth (character overcoming a flaw)

**Sources:** [references/character-building.md:184-197]()

---

## Character Introduction Design

[references/character-building.md:201-220]() specifies how characters should be introduced on their first appearance.

**Diagram: Introduction method comparison**

```mermaid
flowchart LR
    subgraph valid["有效出场方式 (Valid Introduction)"]
        V1["行动中\nIn action\n→ reveals capability or character"]
        V2["冲突中\nIn conflict\n→ establishes relationship or opposition immediately"]
        V3["误解中\nIn misunderstanding\n→ builds suspense"]
    end

    subgraph avoid["避免 (Avoid)"]
        A1["镜子自照\nMirror self-description"]
        A2["姓名+年龄+职业\nResumé-style introduction"]
        A3["无意义的日常活动\nMeaningless daily routine"]
    end
```

The guide provides two side-by-side examples [references/character-building.md:217-220]():

| ❌ Ineffective | ✅ Effective |
|---|---|
| 李明，28岁，是一名侦探。他走进办公室。 | 李明跨过警戒线，警官试图拦住他。"市刑警队，李明。"他亮出证件，径直走向尸体。 |
| 美丽的女孩坐在窗边，她叫小红。 | 她已经三天没睡了，咖啡杯里的液体在颤抖。当门铃响起时，她几乎把杯子摔在地上。 |

**Sources:** [references/character-building.md:201-220]()

---

## How This Guide Is Used During Generation

**Diagram: character-building.md in the generation pipeline**

```mermaid
flowchart TD
    CB["references/character-building.md"]
    CT["references/character-template.md"]

    subgraph phase2["Phase 2 — Planning (Stage 2)"]
        GEN["Skill generates\n01-人物档案.md"]
        CB -->|"profile schema\n(4 sections)"| GEN
        CT -->|"file structure\n(主角/反派/配角 blocks)"| GEN
    end

    subgraph phase3["Phase 3 — Chapter Writing (Stage 3)"]
        CHAP["Chapter draft written"]
        CONS["consistency.md check:\ncharacter state tracking"]
        QC["quality-checklist.md:\ncharacter section review"]

        CHAP --> CONS
        CONS -->|"references"| CB
        CHAP --> QC
        QC -->|"depth technique checks"| CB
    end

    GEN -->|"character profiles\nfeed into"| phase3
```

The `character-building.md` guide is consulted at two points:

1. **Stage 2** — when generating `01-人物档案.md`, the skill applies the four-section profile schema and role-specific requirements.
2. **Stage 3** — each chapter draft is reviewed against the consistency check questions and depth technique standards defined in this guide.

For the full per-chapter quality review process, see [Quality Checklist (6.8)](#6.8). For the pre-write character state tracking step, see [Consistency Mechanism (6.7)](#6.7).

**Sources:** [references/character-building.md:1-220](), [references/character-template.md:1-31]()

---

# Page: Chapter Writing Guide

# Chapter Writing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/chapter-guide.md
- references/chapter-template.md

</details>



This page documents `references/chapter-guide.md`, the skill's internal guide for constructing individual chapters. It covers the core opening principle, ten hook techniques, the four-part chapter structure, chapter type taxonomy, rhythm control rules, and the self-review checklist applied during Stage 3 generation.

For the structural template (section headings, field names) used to write each chapter file, see the Chapter Template section in [Novel Templates (6.1)](#6.1). For techniques that extend a chapter that has failed the word count check, see [Content Expansion Techniques (6.9)](#6.9). For the chapter-ending hook types specifically, see [Hook and Suspense Techniques (6.6)](#6.6).

---

## Role in the Generation Pipeline

`chapter-guide.md` is a reference document consumed by the skill during Stage 3. For every chapter in the loop, the skill reads this guide alongside `chapter-template.md`, `hook-techniques.md`, `dialogue-writing.md`, and `consistency.md` before drafting content.

**Chapter Generation — Reference File Consumption**

```mermaid
flowchart LR
    subgraph "Stage 3 Loop (per chapter)"
        DRAFT["Draft chapter\n(chapter-template.md fields)"]
        CHECK["check_chapter_wordcount.py\n>= 3000 chars?"]
        QC["quality-checklist.md\nconsistency.md review"]
        DONE["章节完成"]
    end

    subgraph "references/ — Guides Read During Draft"
        CG["chapter-guide.md\nStructure · hooks · rhythm"]
        HT["hook-techniques.md\nEndng hook types"]
        DW["dialogue-writing.md\nDialogue rules"]
        CE["content-expansion.md\nExpansion fallback"]
    end

    CG --> DRAFT
    HT --> DRAFT
    DW --> DRAFT
    DRAFT --> CHECK
    CHECK -->|"fail"| CE --> DRAFT
    CHECK -->|"pass"| QC --> DONE
```

Sources: `references/chapter-guide.md`, `references/chapter-template.md`

---

## The Core Principle: First 20% Determines Success or Failure

[references/chapter-guide.md:5-16]()

The guide's central rule is that **a reader decides whether to continue reading within the first 20% of a chapter**. All structural guidance in the file is downstream of this principle.

The first 20% must satisfy all four of these criteria:

| Criterion | Description |
|---|---|
| **即时紧张感** (Immediate tension) | Reader immediately perceives crisis or conflict |
| **重大事件** (Major event) | Something happens that advances the plot |
| **情感冲击** (Emotional impact) | Reader experiences strong emotion: curiosity, shock, or anxiety |
| **继续阅读的欲望** (Desire to continue) | Reader urgently wants to know what happens next |

Sources: [references/chapter-guide.md:5-16]()

---

## Fatal Opening Mistakes

[references/chapter-guide.md:18-28]()

The guide defines six opening patterns that must be avoided. These are enforced through the chapter writing checklist (see below).

| Error Type (错误类型) | Example | Why Fatal |
|---|---|---|
| Weather description (天气描写) | "那天天气晴朗，万里无云..." | Unrelated to story; reader has no patience |
| Daily routine (日常流程) | "李明醒来，刷牙洗脸..." | Boring; no conflict |
| Chapter recap (回顾上章) | "上一章我们说到..." | Reader already knows; wastes time |
| Slow setup (缓慢铺垫) | "先介绍一下这个城市的背景..." | Information dump; no action |
| Bland dialogue (平淡对话) | "你好，你好吗？我很好。" | Meaningless exchange; no tension |
| Over-explanation (过度解释) | "这是因为，所以，然后..." | Telling rather than showing |

Sources: [references/chapter-guide.md:18-28]()

---

## Ten Opening Hook Techniques

[references/chapter-guide.md:31-122]()

The guide provides ten named techniques for constructing a first-20% hook. Any single technique or combination may be used.

**Opening Hook Techniques — Names and Mechanisms**

```mermaid
flowchart TD
    subgraph "chapter-guide.md — 十种强力开头技巧"
        H1["1. 行动中开场\nIn Media Res\nStart at conflict/action peak"]
        H2["2. 反常情境\nAbnormal Situation\nScene that defies logic"]
        H3["3. 震撼对话\nShocking Dialogue\nOpening line causes emotional impact"]
        H4["4. 倒计时开场\nCountdown\nTime pressure established immediately"]
        H5["5. 重大发现\nMajor Discovery\nKey clue or truth revealed"]
        H6["6. 危机时刻\nCrisis Moment\nCharacter faces maximum danger"]
        H7["7. 谜团浮现\nMystery Surfaces\nInexplicable phenomenon appears"]
        H8["8. 背叛开场\nBetrayal Opening\nTrust collapse in first scene"]
        H9["9. 重大选择\nHigh-Stakes Choice\nCharacter forced into moral dilemma"]
        H10["10. 结局预告\nForeshadowed Ending\nFlash-forward then retrograde"]
    end
```

| # | Chinese Name | Mechanism | Effectiveness Reason |
|---|---|---|---|
| 1 | 行动中开场 | Start at the peak of conflict/action | Immediate tension; reader wants to know why |
| 2 | 反常情境 | Present a scene that defies logic | Curiosity; reader wants an explanation |
| 3 | 震撼对话 | Open with a shocking line of dialogue | Emotional impact and instant suspense |
| 4 | 倒计时开场 | Establish time pressure immediately | Urgency; reader wants to know if deadline is met |
| 5 | 重大发现 | Reveal a critical clue or truth | Major reversal; reframes prior events |
| 6 | 危机时刻 | Character faces their greatest danger | High stakes; reader cares about survival |
| 7 | 谜团浮现 | Introduce an inexplicable phenomenon | Mystery; reader wants to solve it |
| 8 | 背叛开场 | Trust collapses in the opening scene | Emotional shock; character in dire position |
| 9 | 重大选择 | Force the character into a moral dilemma | Ethical tension; reader wants to see the choice |
| 10 | 结局预告 | Flash-forward, then retrograde narration | Anticipation of disaster; reader wants to see how |

Sources: [references/chapter-guide.md:31-122]()

---

## Standard Four-Part Chapter Structure

[references/chapter-guide.md:125-164]()

Every chapter produced by the skill follows a four-part structure with defined proportional lengths. This maps directly onto the `chapter-template.md` file layout.

**Four-Part Structure — Proportions and Code Mapping**

```mermaid
flowchart LR
    subgraph "chapter-guide.md — 标准章节结构"
        P1["1. 开头钩子\nOpening Hook\n前 20%\n(first 20%)"]
        P2["2. 发展推进\nDevelopment\n中间 50-60%\n(middle 50-60%)"]
        P3["3. 高潮时刻\nClimax\n后 15-20%\n(last 15-20%)"]
        P4["4. 结尾钩子\nEnding Hook\n最后 5-10%\n(final 5-10%)"]
    end

    subgraph "chapter-template.md — Fields"
        F1["## 本章概要\n- 核心事件\n- 承接上章\n- 悬念钩子"]
        F2["## 正文\n[3000-5000 字]"]
        F3["## 章节备注\n- 本章悬念\n- 下章预告\n- 伏笔标记"]
    end

    P1 -->|"drives 承接上章 field"| F1
    P2 -->|"primary body"| F2
    P3 -->|"primary body"| F2
    P4 -->|"drives 悬念钩子 / 本章悬念 fields"| F1
    P4 -->|"drives 本章悬念 field"| F3
```

### Part 1 — Opening Hook (前 20%)

[references/chapter-guide.md:127-135]()

Must contain all of the following:
- Immediate conflict or crisis
- Major event or information reveal
- Strong emotional impact
- Action scene

One or more of the ten techniques listed above must be applied.

### Part 2 — Development (中间 50–60%)

[references/chapter-guide.md:137-150]()

The chapter's core content. Must advance the plot or deepen character.

Valid advancement types:

| Type | Description |
|---|---|
| 新信息揭示 | Reader or protagonist gains important information |
| 关系变化 | Character relationships shift |
| 问题升级 | Situation worsens; new crisis appears |
| 角色成长 | Protagonist gains new skill or understanding |

**Avoid in development:**
- Pure scene description (scenery, room layout) with no plot function
- Character interactions unrelated to plot
- Repetition of previously established dialogue

### Part 3 — Climax (后 15–20%)

[references/chapter-guide.md:152-159]()

The chapter's emotional or action peak. One of three types:

| Type (高潮类型) | Examples |
|---|---|
| 动作高潮 (Action climax) | Fight, chase, confrontation |
| 情感高潮 (Emotional climax) | Major discovery, betrayal, confession, sacrifice |
| 心理高潮 (Psychological climax) | Protagonist's internal turning point |

### Part 4 — Ending Hook (最后 5–10%)

[references/chapter-guide.md:161-163]()

Leaves unresolved tension to pull readers into the next chapter. The guide delegates the full taxonomy of hook types to `hook-techniques.md`. See [Hook and Suspense Techniques (6.6)](#6.6).

The ending hook value is recorded in the `悬念钩子` field of `## 本章概要` and the `本章悬念` field of `## 章节备注` in `chapter-template.md`.

Sources: [references/chapter-guide.md:125-164](), [references/chapter-template.md:1-19]()

---

## Chapter Type Classifications

[references/chapter-guide.md:167-193]()

Each chapter falls into one of four functional types. The type determines the chapter's primary obligation.

```mermaid
flowchart TD
    subgraph "chapter-guide.md — 章节类型分类"
        T1["情节推进章\nPlot Advancement\nMust have clear event progression\nor information reveal"]
        T2["人物深化章\nCharacter Deepening\nReveal background, motivation,\nor internal conflict\n⚠️ Must tie to main plot"]
        T3["氛围营造章\nAtmosphere Building\nFocus: sensory description\nand rhythm control"]
        T4["过渡衔接章\nTransition / Bridge\nConnect two major events\n⚠️ Keep concise, avoid drag"]
    end
```

| Type | Purpose | Key Constraint |
|---|---|---|
| 情节推进章 | Advance main plot | Must include a clear event or reveal |
| 人物深化章 | Deepen reader understanding of a character | Must connect to main plot — not a standalone character bio |
| 氛围营造章 | Build specific mood or tension | Emphasis on sensory writing and pacing |
| 过渡衔接章 | Bridge two major events | Must stay concise; drag is a failure mode |

Sources: [references/chapter-guide.md:167-193]()

---

## Rhythm Control

[references/chapter-guide.md:196-220]()

### Tension Curve

A single chapter should not maintain a single tension level throughout. The guide prescribes a rising wave pattern:

```
紧张 → 缓解 → 新紧张 → 更紧张
(tense → release → new tension → higher tension)
```

**Example sequence from the guide:**

| Phase | Event |
|---|---|
| 紧张 | Protagonist is being pursued |
| 缓解 | Hides in a safe house; brief respite |
| 新紧张 | Discovers the safe house has been compromised |
| 更紧张 | Must escape immediately |

### Information Density

[references/chapter-guide.md:214-220]()

Two density modes must alternate within a chapter:

| Mode | Associated Content Types |
|---|---|
| **高密度** (High density) | Action scenes, heavy dialogue, rapid events |
| **低密度** (Low density) | Inner monologue, environmental description, emotional settling |

**Rule:** Sustained high density causes reader fatigue. Sustained low density causes reader boredom. Alternation is required.

Sources: [references/chapter-guide.md:196-220]()

---

## Chapter Length and Content Density

[references/chapter-guide.md:223-232]()

The guide provides a reference table mapping word count ranges to expected content density:

| Chapter Length (字数) | Core Events | Scenes |
|---|---|---|
| 800–1500 | 1 main event | 1–2 scenes |
| 1500–3000 | 1–2 main events | 2–3 scenes |
| 3000–5000 | 2–3 main events | 3–5 scenes |

The skill targets 3000–5000 characters per chapter, enforced by `check_chapter_wordcount.py` with a minimum threshold of 3000. See [Word Count Validator (7)](#7).

**Rule:** Every chapter must contain at least one non-removable core event. If an event can be cut without affecting story comprehension, it should be removed.

Sources: [references/chapter-guide.md:223-232]()

---

## Chapter Writing Checklist

[references/chapter-guide.md:235-262]()

After drafting each chapter, the skill applies this self-review checklist. It is divided into an opening check (highest priority) and a content check.

### Opening Check (⚠️ Most Critical)

These items are checked first. Any "no" answer requires a rewrite of the opening.

- [ ] Is the first 20% extremely engaging? (If not, rewrite)
- [ ] Is conflict or tension established in the first paragraph?
- [ ] Is there a major event or information reveal?
- [ ] Is there a strong emotional impact?
- [ ] Will the reader urgently want to know what happens next?
- [ ] Are all "fatal mistakes" avoided? (weather, routine, recap, etc.)

### Opening Self-Test Questions

If the answer to any of these is "no", the opening must be rewritten:

1. After reading the first three paragraphs, will the reader want to continue?
2. Is there conflict or crisis in the opening?
3. Is there a surprise or reversal in the opening?
4. Does the opening produce a strong emotion in the reader?
5. Does the opening avoid flat routine, weather, or background exposition?

### Content Check

- [ ] Does this chapter advance the main plot or deepen a character?
- [ ] Is there conflict or a turning point?
- [ ] Does dialogue advance the plot or reveal character?
- [ ] Are key facts shown rather than told?
- [ ] Does the ending leave a suspense hook?
- [ ] Are foreshadowing elements planted for the next chapter?

This checklist runs at the end of Stage 3's per-chapter loop, after the word count check passes, alongside `quality-checklist.md` and `consistency.md`. See [Stage 3: Automated Chapter Generation (3.3)](#3.3) for the full loop context.

Sources: [references/chapter-guide.md:235-262]()

---

# Page: Dialogue Writing

# Dialogue Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/dialogue-writing.md

</details>



`references/dialogue-writing.md` is the skill's internal reference guide for writing dialogue within generated chapters. It is consulted during Phase 3 (Stage 3: Automated Chapter Generation) alongside the other writing guides. It defines the rules the skill applies when producing any spoken exchange in a chapter file.

For the chapter-level structural rules (opening hooks, chapter types, rhythm), see [Chapter Writing Guide](#6.4). For quality review that includes a dialogue-specific checklist section, see [Quality Checklist](#6.8).

---

## Role in the Generation Pipeline

**Diagram: Where `dialogue-writing.md` Fits in Chapter Generation**

```mermaid
flowchart LR
    SKILL["SKILL.md"]
    DW["references/dialogue-writing.md"]
    CG["references/chapter-guide.md"]
    QC["references/quality-checklist.md"]
    CHAPTER["novels/[小说名称]/第XX章-标题.md"]

    SKILL -->|"reads during writing"| DW
    SKILL -->|"reads during writing"| CG
    SKILL -->|"applied after draft"| QC
    DW -->|"shapes dialogue in"| CHAPTER
```

Sources: [references/dialogue-writing.md:1-3]()

---

## Six Valid Purposes for Dialogue

Every line of dialogue in the skill's output must serve at least one of six defined purposes. Lines that serve none are considered invalid and should be removed or rewritten.

| Purpose | Chinese Term | Example |
|---|---|---|
| Advance plot | 推动情节 | `"我找到凶器了，在河边的草丛里。"` |
| Reveal character | 揭示人物 | `"我不信任警察，他们从来不帮我这样的人。"` |
| Create conflict | 制造冲突 | `"你骗了我。你从头到尾都在骗我。"` |
| Convey information | 传达信息 | `"炸弹将在三点引爆。"` |
| Express emotion | 表达情感 | `"我...我不知道该说什么。"` |
| Build suspense | 制造悬念 | `"你知道那天晚上真正发生了什么吗？"` |

An exchange that serves none of these purposes — such as a filler greeting sequence — is explicitly labeled a **无效对话 (invalid dialogue)** in the guide.

Sources: [references/dialogue-writing.md:7-26]()

---

## Conciseness and Realism Rules

Two core stylistic rules apply to all dialogue:

**1. Conciseness:** Characters speak in minimal, direct phrases. Redundant constructions are trimmed.

| Verbose | Concise |
|---|---|
| `"我想告诉你的是，我认为我们应该立刻离开这里。"` | `"我们得马上走。"` |
| `"我非常抱歉，但我真的不知道你刚才说的那件事的答案。"` | `"我不知道。"` |
| `"如果你不介意的话，我能不能请你帮我把那个东西递给我？"` | `"递给我那个。"` |

**2. Realism:** Real speech is incomplete. The guide mandates natural inclusion of:

- Interruptions (`打断`)
- Hesitation (`迟疑`)
- Topic shifts (`话题转移`)
- Unfinished sentences (`话没说完`)
- Implication over explicit statement (`暗示而非明说`)

Sources: [references/dialogue-writing.md:27-52]()

---

## Chinese Formatting Conventions

### Punctuation Format

The guide specifies three base patterns for Chinese dialogue punctuation:

```
"说话内容，" 他说。
"说话内容？" 她问。
"说话内容！" 他大喊。
```

For multi-line dialogue from a single speaker:

```
"第一句话，"他说，"第二句话。"

"第一句话。
第二句话，"他说，"第三句话。"
```

For dialogue-action combinations:

```
"说话内容。" 他做了动作。
他做了动作。"说话内容。"
```

### Dialogue Tag Rules

| Rule | Preferred | Avoid |
|---|---|---|
| Neutral verbs | `"说"`, `"问"` | `"宣称"`, `"吐露"` |
| Adverb modifiers | Action beats instead | `"愤怒地说"`, `"高兴地同意道"` |
| Omission | Drop tag when speaker is clear | Tagging every line |

**Examples of adverb-to-action-beat rewrites:**

| With Adverb Modifier | With Action Beat |
|---|---|
| `"你骗了我，"他愤怒地说。` | `"你骗了我。"他的声音在颤抖。` |
| `"好的，"她高兴地同意道。` | `她眼睛亮了。"好的。"` |
| `"我不知道，"他悲伤地回答。` | `他低下头。"我不知道。"` |

Tag placement positions: `[标签]"对话。"` / `"对话。"[标签]` / `"对话，"[标签]"对话。"`

### Per-Speaker Paragraph Rule

Each new speaker starts a new paragraph. Mixing speakers in one paragraph is flagged as incorrect:

```
正确:
"第一句，"甲说。
"第二句，"乙回答。

错误:
"第一句，"甲说。"第二句，"乙回答。
```

Sources: [references/dialogue-writing.md:55-110]()

---

## Character Voice Differentiation

Every character must have a distinct speaking style. The guide defines five dimensions of differentiation:

| Dimension | Description | Examples |
|---|---|---|
| 用词 (Vocabulary) | Formality level, dialect, jargon | formal / slang / regional / technical |
| 句式 (Sentence structure) | Length and complexity | long / short / fragmented |
| 停顿 (Pausing) | Fluency and rhythm | smooth / hesitant / frequently interrupted |
| 语气 (Tone) | Emotional register | gentle / intense / sarcastic / flat |
| 习惯语 (Verbal tics) | Recurring phrases or habits | catchphrases, filler words |

**Diagram: Character Archetypes Mapped to Voice Patterns**

```mermaid
graph TD
    subgraph VoiceTypes["Character Voice Archetypes in dialogue-writing.md"]
        PROF["教授型 (Professor)"]
        STREET["街头混混型 (Street tough)"]
        SHY["害羞内向型 (Shy/introverted)"]
        ARROGANT["傲慢自大型 (Arrogant)"]
    end

    subgraph Features["Linguistic Features"]
        LONG["Long, structured sentences\nwith numbered points"]
        SLANG["Slang, profanity,\ncolloquial contractions"]
        STUTTER["Ellipses, self-interruption,\nunfinished phrases"]
        CONDESCEND["Declarative statements,\ndismissive vocabulary"]
    end

    PROF --> LONG
    STREET --> SLANG
    SHY --> STUTTER
    ARROGANT --> CONDESCEND
```

Sources: [references/dialogue-writing.md:114-141]()

---

## Subtext Techniques

The guide defines **潜台词 (subtext)** as the principle that a character's real meaning sits beneath the surface of their words. Four explicit techniques are provided:

**Diagram: Subtext Technique Patterns**

```mermaid
flowchart LR
    subgraph Techniques["Subtext Techniques in dialogue-writing.md"]
        T1["话题转移\n(Topic deflection)"]
        T2["反问而非回答\n(Counter-question)"]
        T3["谈论其他事物\n(Oblique reference)"]
        T4["沉默和动作\n(Silence and action)"]
    end

    T1 -->|"question asked"| T1E["\"你爱我吗？\"\n→ \"明天有雨。\""]
    T2 -->|"question asked"| T2E["\"你杀了他吗？\"\n→ \"你觉得像我这样的人会做那种事？\""]
    T3 -->|"emotion unexpressed"| T3E["\"你想我吗？\"\n→ \"我妈昨天打电话来了。\""]
    T4 -->|"response denied"| T4E["\"你愿意原谅我吗？\"\n→ [继续看杂志，翻了一页]"]
```

| Direct Statement | Subtext Version |
|---|---|
| `"我很生气。"` | `"没事。我挺好的。真的。"` |
| `"我喜欢你。"` | `"你今天看起来...不错。"` |
| `"我不信任你。"` | `"谢谢你告诉我。我会记住的。"` |
| `"我想离开。"` | `"这个地方空气不太好。"` |

Sources: [references/dialogue-writing.md:144-182]()

---

## Dialogue-Action Integration

The guide specifies three integration patterns for combining speech with physical action:

**1. Consistent action (reinforces speech):**
> `"我爱你。"她紧紧抱住他，眼泪流下来。`

**2. Contradictory action (reveals hidden truth):**
> `"我完全支持你。"他目光看向别处，手在口袋里握紧拳头。`

**3. Action as rhythm interrupt:**
> `"我本来想告诉你，"他停下脚步，转过身，"但我想你已经知道了。"`

**4. Action replacing dialogue tag entirely:**
> `"你在撒谎。"她拍案而起.`
> `"坐下。"他头也不抬。`

Sources: [references/dialogue-writing.md:185-214]()

---

## Four Scene Type Patterns

The guide prescribes distinct structural signatures for four high-frequency scene types:

**Diagram: Scene Type Characteristics**

```mermaid
graph TD
    subgraph SceneTypes["Scene Types — dialogue-writing.md"]
        ARG["争吵场景\n(Argument)"]
        CONF["告白场景\n(Confession)"]
        INT["审讯场景\n(Interrogation)"]
        FLIRT["调情场景\n(Flirting)"]
    end

    ARG -->|"features"| ARGE["Short sentences\nInterruptions\nRepetition for emphasis\nEmotional escalation"]
    CONF -->|"features"| CONFE["Hesitation\nPauses\nSearching for words\nSincerity or awkwardness"]
    INT -->|"features"| INTE["Question control\nInformation asymmetry\nPressure building\nManipulative dialogue"]
    FLIRT -->|"features"| FLIRTE["Double meanings\nTesting/probing\nPhysical proximity implied\nIndirect suggestion"]
```

Sources: [references/dialogue-writing.md:218-280]()

---

## Common Dialogue Problems

The guide enumerates five anti-patterns to avoid:

| Problem | Description | Correction |
|---|---|---|
| **信息倾倒** (Info-dumping) | Characters explain things both already know | Reveal information through natural plot events |
| **所有人说话一样** (Uniform voice) | Characters are indistinguishable by speech | Assign each character unique vocabulary, rhythm, tone |
| **过度礼貌** (Excessive politeness) | Speech is unrealistically courteous | Use blunter, more natural phrasing |
| **无意义的闲聊** (Meaningless small talk) | Weather, meals, and filler with no narrative function | Cut unless it reveals character or advances plot |
| **说教** (Moralizing) | Characters deliver long philosophical speeches | Replace with conflict and action to show viewpoint |

Sources: [references/dialogue-writing.md:283-304]()

---

## Dialogue Self-Review Checklist

After writing a dialogue passage, the guide provides a 7-item self-check:

| # | Check |
|---|---|
| 1 | Does every line of dialogue have a purpose? |
| 2 | If removed, would the plot be affected? (lines that pass this test may be cut) |
| 3 | Can the speaker be identified without reading the tag? |
| 4 | Is there subtext present? |
| 5 | Is the pacing appropriate (fast/slow)? |
| 6 | Does the dialogue match the character's personality? |
| 7 | Are dialogue tags used correctly? |

This checklist is also implicitly covered by the **Dialogue** section of [Quality Checklist](#6.8), which applies after each chapter draft in Stage 3.

Sources: [references/dialogue-writing.md:306-317]()

---

# Page: Hook and Suspense Techniques

# Hook and Suspense Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/chapter-guide.md
- references/hook-techniques.md

</details>



This page documents `references/hook-techniques.md`, which defines the ten standard chapter-ending hook patterns, inter-chapter suspense linking strategies, forbidden suspense anti-patterns, and the five-level suspense intensity scale. These techniques are applied during Phase 3 (automated chapter generation) to ensure each chapter ends with a compelling reason for the reader to continue.

This page covers chapter-*ending* hooks specifically. For chapter-*opening* techniques, see [6.4](#6.4). For the quality gate that verifies suspense is applied correctly, see [6.8](#6.8). For how suspense threads are tracked across chapters, see [6.7](#6.7).

---

## Role in the Generation Pipeline

`hook-techniques.md` is one of the reference guides consumed by the skill during Stage 3. It is also cross-referenced from `references/chapter-guide.md` in the standard chapter structure section ([references/chapter-guide.md:161-163]()).

**Title: How `hook-techniques.md` fits into Stage 3 chapter generation**

```mermaid
flowchart TD
    LOOP["For each chapter 1..N"]
    WRITE["Write chapter body\n(chapter-guide.md)"]
    ENDING["Apply chapter ending hook\n(hook-techniques.md)"]
    CHECK["check_chapter_wordcount.py\n>= 3000 chars?"]
    QC["quality-checklist.md\nconsistency.md review"]
    DONE["Chapter complete"]

    LOOP --> WRITE --> ENDING --> CHECK
    CHECK -->|"pass"| QC --> DONE --> LOOP
    CHECK -->|"fail"| EXPAND["content-expansion.md"] --> WRITE
```

Sources: `references/chapter-guide.md`, `references/hook-techniques.md`

---

## Ten Classic Chapter-Ending Hooks

These ten patterns are defined in [references/hook-techniques.md:5-126]() and are designed to be applied at the end of every chapter to compel continued reading.

| # | Hook Name (Chinese) | Core Mechanism | Key Elements |
|---|---|---|---|
| 1 | 突然揭示 (Sudden Reveal) | Disclose a fact that reframes the entire chapter | Unexpected, changes established understanding, poses a "why" |
| 2 | 紧急危机 (Urgent Crisis) | Character faces imminent danger requiring immediate action | Time pressure, explicit threat, serious consequences |
| 3 | 未完成的动作 (Interrupted Action) | An action is cut off mid-execution | Action in progress, unknown outcome, new variable introduced |
| 4 | 身份反转 (Identity Reversal) | A character is revealed to be someone other than assumed | Mistaken identity, relationship redefined, motivation reinterpreted |
| 5 | 两难选择 (Dilemma) | Character must choose between two bad options; chapter ends before the choice | Both options are costly, decision is forced, high stakes |
| 6 | 神秘物品/线索 (Mysterious Object/Clue) | Discovery of an important item whose significance is unclear | Meaning unknown, implies threat, provokes curiosity |
| 7 | 时间限制 (Time Limit) | A countdown or deadline is introduced | Explicit time limit, insufficient resources, known consequence |
| 8 | 承诺/威胁 (Promise/Threat) | Someone makes a commitment or threat that alters expectations | Clear stated intent, threat of harm or exposure, time frame given |
| 9 | 离奇消失 (Inexplicable Disappearance) | A person or object vanishes in an impossible way | Impossible action, no explanation, loss of safety |
| 10 | 言外之意 (Implication) | A seemingly normal statement contains a hidden, alarming meaning | Surface appears normal, concealed information, requires interpretation |

Sources: [references/hook-techniques.md:7-126]()

**Title: Hook type categorized by primary effect on reader**

```mermaid
graph LR
    subgraph "Curiosity-Driven"
        H6["神秘物品/线索\n(hook 6)"]
        H10["言外之意\n(hook 10)"]
        H9["离奇消失\n(hook 9)"]
    end

    subgraph "Urgency-Driven"
        H2["紧急危机\n(hook 2)"]
        H7["时间限制\n(hook 7)"]
        H3["未完成的动作\n(hook 3)"]
    end

    subgraph "Revelation-Driven"
        H1["突然揭示\n(hook 1)"]
        H4["身份反转\n(hook 4)"]
        H8["承诺/威胁\n(hook 8)"]
    end

    subgraph "Choice-Driven"
        H5["两难选择\n(hook 5)"]
    end
```

Sources: [references/hook-techniques.md:7-126]()

---

## Inter-Chapter Suspense Linking

Beyond single-chapter hooks, `hook-techniques.md` defines three strategies for maintaining suspense continuity across chapters ([references/hook-techniques.md:129-161]()).

### Foreshadowing and Echoing (伏笔与呼应)

Plant a detail early, suppress its apparent importance, then reveal its significance later. Three echoing patterns:

| Technique | Description |
|---|---|
| Symmetric scene | Similar situation reused with a different outcome |
| Repeated dialogue | Same line appears in a new context with new meaning |
| Object return | A previously introduced item reappears at a critical moment |

### Suspense Escalation (悬念升级)

Each subsequent hook should be stronger or deeper than the previous one. The rule: *后续悬念应比前一个更强或更深入*.

**Title: Escalating suspense thread example from `hook-techniques.md`**

```mermaid
flowchart LR
    C1["第一章\n谁偷了文件？"]
    C2["第二章\n小偷是主角的同事"]
    C3["第三章\n同事是卧底特工"]
    C4["第四章\n特工知道主角的秘密身份"]

    C1 -->|"escalates"| C2 -->|"escalates"| C3 -->|"escalates"| C4
```

Sources: [references/hook-techniques.md:143-152]()

### Multi-Thread Suspense (多线悬念)

The story maintains up to four concurrent suspense threads ([references/hook-techniques.md:154-161]()):

| Thread Type | Chinese | Focus |
|---|---|---|
| Main-plot suspense | 主线悬念 | The central mystery of the novel |
| Character suspense | 人物悬念 | A character's true identity or motive |
| Relationship suspense | 关系悬念 | What will happen between two characters |
| Time suspense | 时间悬念 | A countdown or impending deadline |

**Title: Multi-thread suspense types mapped to `hook-techniques.md` categories**

```mermaid
graph TD
    subgraph "hook-techniques.md: 多线悬念"
        MT["Multi-thread Suspense"]
        T1["主线悬念\nMain-plot thread"]
        T2["人物悬念\nCharacter thread"]
        T3["关系悬念\nRelationship thread"]
        T4["时间悬念\nTime thread"]
        MT --> T1
        MT --> T2
        MT --> T3
        MT --> T4
    end

    subgraph "Hook types that feed each thread"
        T1 --> H1["突然揭示 (1)\n神秘物品 (6)"]
        T2 --> H4["身份反转 (4)\n言外之意 (10)"]
        T3 --> H5["两难选择 (5)\n承诺/威胁 (8)"]
        T4 --> H7["时间限制 (7)\n紧急危机 (2)"]
    end
```

Sources: [references/hook-techniques.md:154-161]()

---

## Forbidden Suspense Patterns

`hook-techniques.md` defines four anti-patterns to avoid ([references/hook-techniques.md:164-182]()):

| # | Pattern Name | Description | Wrong Example | Correct Example |
|---|---|---|---|---|
| 1 | 虚假悬念 (False Suspense) | Tension is created but resolves as a misunderstanding | Footsteps heard → it was the cat | Footsteps heard → the pursuer was already dead |
| 2 | 机械降神 (Deus ex Machina) | An unestablished solution appears suddenly | She suddenly remembered she knew martial arts | She recalled the self-defense her father taught (established in Chapter 5) |
| 3 | 过度留白 (Excessive Ambiguity) | Too many unanswered questions accumulate | — | Every chapter answers at least one old suspense before raising a new one |
| 4 | 低风险钩子 (Low-Risk Hook) | The chapter-ending event is not important enough | He doesn't know what to eat for dinner | His dinner was poisoned |

Sources: [references/hook-techniques.md:164-182]()

---

## Suspense Intensity Levels

`hook-techniques.md` defines a five-level intensity scale to guide placement of different hook types throughout the novel ([references/hook-techniques.md:185-196]()):

| Level | Type | Reader Reaction | Recommended Placement |
|---|---|---|---|
| 1 | 好奇悬念 (Curiosity) | "This is interesting" | Middle chapters |
| 2 | 关切悬念 (Concern) | "What happens next?" | Middle chapters |
| 3 | 迫切悬念 (Urgency) | "He must act immediately" | Climax chapters |
| 4 | 生存悬念 (Survival) | "Will he survive?" | Climax / pre-finale chapters |
| 5 | 终极悬念 (Ultimate) | "What does everything mean?" | Final chapter of the novel |

The governing principle from the guide: *故事中悬念强度应总体上升，但可以波动* — overall intensity rises across the novel but may fluctuate.

**Title: Suspense intensity arc across a novel's chapter span**

```mermaid
xychart-beta
    title "Suspense Intensity Arc"
    x-axis ["Ch 1", "Ch 5", "Ch 10", "Ch 15", "Ch 20", "Ch 25", "Ch 30"]
    y-axis "Intensity Level (1-5)" 1 --> 5
    line [1, 2, 2, 3, 3, 4, 5]
```

Sources: [references/hook-techniques.md:185-196]()

---

## Relationship to Other Reference Files

**Title: `hook-techniques.md` dependencies and downstream consumers**

```mermaid
graph TD
    HT["references/hook-techniques.md\n悬念设置技巧"]

    CG["references/chapter-guide.md\n结尾钩子 section (line 161-163)"]
    CONS["references/consistency.md\nSuspense thread lifecycle"]
    QC["references/quality-checklist.md\nSuspense review section"]

    CG -->|"cross-references for ending hooks"| HT
    HT -->|"threads tracked by"| CONS
    HT -->|"verified by"| QC
```

Sources: [references/chapter-guide.md:161-163](), [references/hook-techniques.md:1-4]()

---

# Page: Consistency Mechanism

# Consistency Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/consistency.md
- references/outline-template.md

</details>



This page documents the rules and procedures encoded in `references/consistency.md`() that the skill applies to maintain narrative coherence across chapters. The mechanism covers what the AI must review before writing each chapter, which character attributes to track, how suspense threads must be managed, and a final per-chapter checklist.

This page is specifically about the consistency rules applied during chapter generation. For the broader quality review process applied at the same stage, see [Quality Checklist](#6.8). For a description of how these checks fit into the chapter generation loop, see [Stage 3: Automated Chapter Generation](#3.3).

---

## Purpose and Scope

Long-form generation risks introducing contradictions between chapters: characters teleport locations, forget earlier knowledge, or leave unresolved plot threads dangling. `consistency.md` is a reference document that the skill consults before writing each chapter to prevent these problems. It defines:

- A mandatory pre-writing review sequence
- Four character state attributes that must be tracked
- Rules governing suspense thread lifecycle
- A five-item final checklist

---

## Pre-Writing Review

Before drafting any chapter, the skill must execute a three-step review sequence.

**Pre-Writing Review Steps**

```mermaid
flowchart TD
    START["Start new chapter N"]
    STEP1["Step 1: Read all completed chapter summaries\nin 00-大纲.md"]
    STEP2["Step 2: Read previous chapter file\n(第N-1章-标题.md)\nto identify current suspense hooks"]
    STEP3["Step 3: Check character state\n(location · emotion · relationships · abilities)"]
    WRITE["Begin writing chapter N"]

    START --> STEP1 --> STEP2 --> STEP3 --> WRITE
```

Sources: [references/consistency.md:5-10]()

The chapter summaries consulted in Step 1 are stored in the `## 章节摘要` section of `00-大纲.md` [references/outline-template.md:40-47](). Each summary is a 300–500 character synopsis appended after each chapter is completed.

---

## Character State Tracking

The mechanism tracks four distinct state attributes for each character across chapters.

| Attribute | Chinese Label | What it Tracks |
|---|---|---|
| Location | 位置变化 | Where the character physically is |
| Emotional State | 情绪状态 | Current mood or psychological condition |
| Relationships | 关系变化 | How the character's relationship with other characters has shifted |
| Abilities | 能力变化 | New skills, knowledge, or information the character has acquired |

Sources: [references/consistency.md:19-26]()

These four attributes are checked in Step 3 of the pre-writing review and must remain consistent with what was established in prior chapters. An ability acquired in Chapter 3 must not be absent in Chapter 7; a relationship broken in Chapter 5 must not appear intact in Chapter 8 without an in-story explanation.

**Character State Data Flow**

```mermaid
flowchart LR
    subgraph "Prior Chapter Files"
        PREV["第N-1章-标题.md\n(previous chapter body)"]
        OUTLINE["00-大纲.md\n章节摘要 sections"]
    end

    subgraph "consistency.md — State Attributes"
        LOC["位置变化\n(Location)"]
        EMO["情绪状态\n(Emotional State)"]
        REL["关系变化\n(Relationships)"]
        ABL["能力变化\n(Abilities)"]
    end

    subgraph "Current Chapter Write"
        NEWCHAP["第N章-标题.md\n(new chapter)"]
    end

    OUTLINE -->|"read summaries"| LOC
    OUTLINE -->|"read summaries"| EMO
    OUTLINE -->|"read summaries"| REL
    OUTLINE -->|"read summaries"| ABL
    PREV -->|"read for current hooks"| LOC
    PREV -->|"read for current hooks"| EMO

    LOC --> NEWCHAP
    EMO --> NEWCHAP
    REL --> NEWCHAP
    ABL --> NEWCHAP
```

Sources: [references/consistency.md:19-26](), [references/outline-template.md:40-47]()

---

## Threading Continuity

Beyond state attributes, the mechanism requires that the prose of each new chapter actively weave prior events back into the narrative. This is described in the `## 穿针引线` section of `consistency.md`.

[references/consistency.md:13-18]()

Three threading requirements apply:

1. **Foreshadowing callbacks** — Any foreshadowing or clue planted in an earlier chapter must be acknowledged or advanced.
2. **Natural event references** — Prior events must be mentioned in a way that flows naturally within the chapter prose, not as mechanical recaps.
3. **Behavioral consistency** — Character actions in the current chapter must align with established personality and prior decisions.

---

## Suspense Thread Lifecycle

`consistency.md` defines a strict lifecycle for suspense threads to prevent them from being introduced and then silently dropped.

**Suspense Thread Rules**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Open": "Suspense thread introduced"
    "Open" --> "Escalated": "Upgrade or raise stakes\n(each chapter)"
    "Open" --> "Resolved": "Respond to thread\n(at least 1 per chapter)"
    "Escalated" --> "Resolved": "Answer provided"
    "Resolved" --> [*]

    note right of "Open"
        Never leave a thread
        unacknowledged
    end note
```

Sources: [references/consistency.md:28-33]()

The three rules governing suspense threads:

| Rule | Requirement |
|---|---|
| Respond to old suspense | Each chapter must address at least one previously open thread |
| Introduce or escalate | Each chapter must either raise a new suspense point or upgrade an existing one |
| Never abandon | No unresolved thread may be silently dropped |

---

## Consistency Checklist

The final section of `consistency.md` is a five-item checklist applied before a chapter is marked complete.

[references/consistency.md:34-41]()

| # | Check | Description |
|---|---|---|
| 1 | Character behavior | Actions match the character's established personality settings |
| 2 | Foreshadowing loop closure | Earlier foreshadowing has a response; logic is closed |
| 3 | Pacing distribution | High and low tension points are distributed reasonably |
| 4 | Timeline continuity | No erroneous time jumps |
| 5 | Scene transition | Scene changes are justified; characters do not appear without explanation |

---

## Integration with the Chapter Generation Loop

The consistency mechanism is one of two quality gates applied at the end of every chapter in the Stage 3 loop, alongside `quality-checklist.md`.

**Consistency Mechanism in Stage 3**

```mermaid
flowchart TD
    WRITE["Write 第N章-标题.md"]
    WC["check_chapter_wordcount.py\n≥ 3000 Chinese characters?"]
    EXPAND["Content expansion\n(content-expansion.md)"]
    CONS["consistency.md review\n• Pre-write already done\n• Apply 5-item checklist"]
    QUAL["quality-checklist.md\n13-section review"]
    DONE["✅ Chapter N complete\nAppend summary to 00-大纲.md"]

    WRITE --> WC
    WC -->|"fail"| EXPAND --> WRITE
    WC -->|"pass"| CONS
    CONS --> QUAL
    QUAL --> DONE
    DONE -->|"next chapter"| WRITE
```

Sources: [references/consistency.md:1-41]()

The pre-writing review (Steps 1–3) is executed at the **start** of each iteration, before any prose is generated. The five-item checklist is applied **after** word count validation passes, just before `quality-checklist.md` is applied.

For the content expansion step that precedes the consistency check, see [Content Expansion Techniques](#6.9). For the quality checklist applied immediately after, see [Quality Checklist](#6.8).

---

# Page: Quality Checklist

# Quality Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/consistency.md
- references/quality-checklist.md

</details>



`references/quality-checklist.md` is the final review gate applied to every chapter before it is marked complete in Stage 3. It defines 13 structured review sections covering plot, character, dialogue, suspense, language quality, and genre-specific concerns, plus a numeric scoring rubric. The skill applies this checklist automatically after the word count check passes.

For the consistency checks that run *before* chapter writing begins (pre-write review, character state tracking, suspense thread continuity), see [Consistency Mechanism](#6.7). For the word count validation that precedes this checklist, see [Word Count Validator](#7). For the chapter writing principles that inform the checklist items, see [Chapter Writing Guide](#6.4).

---

## Role in Stage 3

**Quality checklist position in the chapter generation loop:**

```mermaid
flowchart TD
    WRITE["Write chapter file\n第XX章-标题.md"]
    WC["check_chapter_wordcount.py\n(minimum 3000 chars)"]
    EXPAND["content-expansion.md\n(7 expansion techniques)"]
    QC["quality-checklist.md\n13-section review"]
    CONS["consistency.md\n5-item consistency check"]
    DONE["Chapter marked complete ✅"]

    WRITE --> WC
    WC -->|"< 3000 chars"| EXPAND
    EXPAND --> WRITE
    WC -->|"pass"| QC
    QC --> CONS
    CONS --> DONE
```

Sources: [references/quality-checklist.md:1-3](), [references/consistency.md:34-41]()

---

## The 13 Review Sections

The checklist is divided into 13 named sections. The table below maps each section to its line range in the source file and summarizes its focus.

| # | Section (Chinese) | Section (English) | Items | Source Lines |
|---|---|---|---|---|
| 1 | 整体检查 — 基础要素 | Overall — Fundamentals | Title relevance, word count category, narrative completeness, time/place clarity | [references/quality-checklist.md:6-25]() |
| 2 | 开头检查 | Opening | Hook within first 3 paragraphs, connection to prior chapter, no info-dump | [references/quality-checklist.md:28-41]() |
| 3 | 内容检查 — 情节推进 | Content — Plot Advancement | Core event present, main plot moved forward, causal logic | [references/quality-checklist.md:44-61]() |
| 4 | 内容检查 — 冲突与张力 | Content — Conflict & Tension | Identifiable conflict type, tension variation, twist or new information | [references/quality-checklist.md:62-75]() |
| 5 | 人物检查 | Character | Behavioral consistency, reactive agency, distinct voice, show-don't-tell for traits | [references/quality-checklist.md:78-95]() |
| 6 | 对话检查 | Dialogue | Purposeful lines, conciseness, subtext, correct tag usage | [references/quality-checklist.md:98-115]() |
| 7 | 悬念检查 | Suspense | Chapter-ending hook, intensity calibration, no false suspense, setup for next chapter | [references/quality-checklist.md:118-134]() |
| 8 | 展示而非讲述检查 | Show Don't Tell | Emotion via body reaction, specificity over adjectives, no skipped key scenes | [references/quality-checklist.md:137-157]() |
| 9 | 节奏检查 | Pacing | Sentence length variation, paragraph sizing, information density alternation | [references/quality-checklist.md:160-173]() |
| 10 | 语言检查 | Language Quality | No AI-writing markers, reduced 的-density, precise vocabulary | [references/quality-checklist.md:176-191]() |
| 11 | 连贯性检查 | Cross-Chapter Coherence | Prior suspense responded to, foreshadowing progressed, timeline consistent | [references/quality-checklist.md:193-206]() |
| 12 | 类型特定检查 | Genre-Specific | Per-genre sub-checks (mystery, romance, fantasy/sci-fi, action) | [references/quality-checklist.md:209-234]() |
| 13 | 交付前最终检查 | Final Pre-Delivery | Proofread, punctuation, dialogue tags, paragraph formatting, continuation continuity | [references/quality-checklist.md:237-244]() |

Sources: [references/quality-checklist.md:1-244]()

---

## Section Details

### 1. Overall Fundamentals

Three structural requirements and one orientation requirement:

- **Title**: relevant to content, engaging without over-revealing.
- **Word count category**: the checklist defines three tiers (short 800–1500, standard 1500–3000, long 3000–5000). Note that the skill's minimum for automated generation is 3000 characters enforced by `check_chapter_wordcount.py`; the checklist's tiers apply to manual use or specific chapter designations.
- **Completeness**: opening, development, climax — not a fragment.
- **Orientation**: reader knows when and where; transitions are marked.

Sources: [references/quality-checklist.md:6-25]()

### 2. Opening

Corresponds directly to the principles in `chapter-guide.md`. The first 3 paragraphs must establish action, conflict, or suspense. Two anti-patterns are explicitly prohibited: opening with weather descriptions, and opening with daily routine sequences.

Sources: [references/quality-checklist.md:28-41]()

### 3–4. Content (Plot & Conflict)

Plot advancement requires that *something undeletable happens* — the chapter cannot be a pure transition. Three acceptable forms of advancement:

- New information revealed
- Character relationships altered
- Conflict escalated

Conflict must be typed (person vs. person, person vs. environment, person vs. self) and tension must not be flat.

Sources: [references/quality-checklist.md:44-75]()

### 5. Character

**Character section mapped to code entities:**

```mermaid
graph LR
    CHAR_CHECK["質量検查 — 人物检查\nquality-checklist.md:78-95"]
    CB["character-building.md\ncharacter principles"]
    CT["character-template.md\ncharacter profile schema"]
    OUTFILE["01-人物档案.md\ncharacter archive output"]

    CHAR_CHECK -->|"validates behavior against"| CT
    CHAR_CHECK -->|"applies depth principles from"| CB
    CT -->|"schema used to generate"| OUTFILE
    OUTFILE -->|"reference during chapter write"| CHAR_CHECK
```

Four character checks: behavioral consistency with established profile, active reaction to events (not passive prop), differentiated spoken voice, and trait revelation through action/dialogue rather than direct statement.

Sources: [references/quality-checklist.md:78-95](), [references/consistency.md:19-25]()

### 6. Dialogue

Each line must serve at least one of: plot advancement, character revelation, or conflict creation. Lines like "你好" or "吃了吗" are explicitly flagged as invalid. Subtext is required — not all intent should be spoken directly. Dialogue tags (标签) should be omitted when the speaker is clear and should not carry excessive adverbs. See [Dialogue Writing](#6.5) for the full dialogue system.

Sources: [references/quality-checklist.md:98-115]()

### 7. Suspense

Suspense check items cross-reference `hook-techniques.md`. The ending hook is mandatory; intensity must be calibrated to the chapter's position in the story arc (climax chapters require stronger hooks). Two prohibited suspense patterns appear here:

- **机械误会** (mechanical misunderstanding): manufactured false suspense from characters failing to communicate.
- **无意义的"突然"** (meaningless "sudden"): using the word "suddenly" with no earned buildup.

See [Hook and Suspense Techniques](#6.6) for the full taxonomy of valid hook types.

Sources: [references/quality-checklist.md:118-134]()

### 8. Show Don't Tell

The checklist includes a lookup table of prohibited "telling" patterns with direct substitutions:

| Telling (avoid) | Showing (use) |
|---|---|
| 他很愤怒 ("he was angry") | 他握紧拳头，指节发白 ("he clenched his fists, knuckles white") |
| 她很美丽 ("she was beautiful") | 他凝视着她，忘记说话 ("he stared at her, forgetting to speak") |
| 他很紧张 ("he was nervous") | 他反复调整领带 ("he kept adjusting his tie") |
| 房间很乱 ("the room was messy") | 衣服扔在沙发上，外卖盒堆在桌上 (clothes on sofa, takeout boxes on table) |
| 他很富有 ("he was wealthy") | 他从口袋里掏出一叠现金 ("he pulled a thick stack of cash from his pocket") |

Three self-check questions accompany the table: direct emotion statement → replace with physical response; adjective summary → replace with specific description; skipped key scene → add showing.

Sources: [references/quality-checklist.md:137-157]()

### 9. Pacing

Three pacing dimensions checked:

- **Sentence length**: no three consecutive sentences of the same length.
- **Paragraph length**: avoid "walls of text"; action scenes use short paragraphs.
- **Information density**: alternation between high-density (action/dialogue) and low-density (description/interiority).

Sources: [references/quality-checklist.md:160-173]()

### 10. Language Quality

The language section specifically targets AI-generated text markers. Three categories:

1. **AI vocabulary**: words like 此外 ("furthermore"), 然而 ("however"), 强调 ("emphasize") are listed as signals of AI-style writing to eliminate.
2. **的-density**: consecutive 的 particles degrade readability; simplify modifier structures.
3. **Vague vocabulary**: words like 一些 ("some"), 某种 ("a certain kind") should be replaced with specific terms.

Sources: [references/quality-checklist.md:176-191]()

### 11. Cross-Chapter Coherence

This section overlaps in intent with `consistency.md` but operates as a post-write check rather than a pre-write review. Three items:

- Prior chapter's suspense/hook has been addressed.
- Earlier foreshadowing has been advanced or is imminently due for resolution.
- Timeline is internally consistent (no temporal contradictions).

**Relationship between quality-checklist.md and consistency.md:**

```mermaid
graph TD
    PRE["Pre-Write Phase\nconsistency.md"]
    WRITE["Chapter Writing"]
    POST["Post-Write Phase\nquality-checklist.md"]

    PRE -->|"1. Read 00-大纲.md summaries\n2. Read prior chapter hook\n3. Check character state"| WRITE
    WRITE -->|"Apply 13-section review"| POST
    POST -->|"Section 11: 连贯性检查\nValidates cross-chapter continuity"| CONFIRM["Chapter Accepted ✅"]
    POST -->|"Section 12: 类型特定检查\nGenre-specific items"| CONFIRM
    POST -->|"Section 13: 交付前最终检查\nFinal proofread"| CONFIRM
```

Sources: [references/quality-checklist.md:193-206](), [references/consistency.md:1-41]()

### 12. Genre-Specific

Four genre tracks, each with three checks:

| Genre | Check 1 | Check 2 | Check 3 |
|---|---|---|---|
| 悬疑类 (Mystery) | Clue revealed | New puzzle introduced | Logic has no holes |
| 言情类 (Romance) | Relationship progressed | Emotional tension present | Reader cares about the pairing |
| 奇幻/科幻类 (Fantasy/Sci-Fi) | World-building consistent | Rules not violated | Exposition not excessive |
| 动作类 (Action) | Action scene spatially clear | Pacing is fast | Geography is explicit |

The genre used is determined in Stage 1 (Q1 — 题材). See [Stage 1: 5-Question Configuration](#3.1).

Sources: [references/quality-checklist.md:209-234]()

### 13. Final Pre-Delivery

Six mechanical checks applied as a final pass:

1. Full read-through, no typos (错别字)
2. Punctuation correct
3. Dialogue tags correct
4. Paragraph breaks clear
5. Formatting consistent
6. If continuation chapter: cross-chapter continuity confirmed

Sources: [references/quality-checklist.md:237-244]()

---

## Quality Scoring Rubric

After all checklist sections pass, the skill self-scores the chapter across 8 dimensions on a 1–10 scale each, for a maximum of 80 points.

| Dimension (Chinese) | Dimension (English) | Question |
|---|---|---|
| 开头吸引力 | Opening appeal | Did the first 3 paragraphs hook the reader? |
| 情节推进 | Plot advancement | Did the chapter advance the main plot? |
| 人物塑造 | Character development | Consistent behavior with depth? |
| 对话质量 | Dialogue quality | Natural dialogue that drives plot? |
| 悬念设置 | Suspense setup | Does the ending hook make the reader want more? |
| 节奏控制 | Pacing control | Balanced tension and release? |
| 展示而非讲述 | Show don't tell | Action/dialogue over direct statement? |
| 语言质量 | Language quality | No AI markers, precise vocabulary? |
| **总分** | **Total** | **Maximum: 80** |

**Delivery thresholds:**

- **> 60 / 80**: Acceptable for delivery (可交付)
- **> 70 / 80**: Excellent (优秀)

Sources: [references/quality-checklist.md:248-263]()

---

## Integration Map

**How `quality-checklist.md` connects to other reference files:**

```mermaid
graph TD
    QC["quality-checklist.md\n(13-section review + scoring)"]

    S1["Section 2: 开头检查"]
    S2["Section 5: 人物检查"]
    S3["Section 6: 对话检查"]
    S4["Section 7: 悬念检查"]
    S5["Section 11: 连贯性检查"]
    S6["Section 12: 类型特定检查"]

    CG["chapter-guide.md\nhook techniques, chapter structure"]
    CB["character-building.md\ncharacter consistency rules"]
    DW["dialogue-writing.md\ndialogue formatting and purpose rules"]
    HT["hook-techniques.md\n10 suspense techniques"]
    CONS["consistency.md\ncross-chapter continuity"]
    PS["plot-structures.md\ngenre-specific structures"]

    QC --> S1 --> CG
    QC --> S2 --> CB
    QC --> S3 --> DW
    QC --> S4 --> HT
    QC --> S5 --> CONS
    QC --> S6 --> PS
```

Sources: [references/quality-checklist.md:1-263](), [references/consistency.md:1-41]()

---

# Page: Content Expansion Techniques

# Content Expansion Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- references/content-expansion.md
- scripts/check_chapter_wordcount.py

</details>



This page documents `references/content-expansion.md`, the skill's internal guide for expanding chapter content that falls below the 3,000-character minimum. It covers the seven expansion techniques defined in that file, the three governing principles, and exactly when and how this guide is invoked during automated chapter generation.

For the word count validation script that triggers this guide, see [Word Count Validator](#7). For the quality checklist applied alongside expansion, see [Quality Checklist](#6.8). For the overall chapter generation loop that coordinates both, see [Stage 3: Automated Chapter Generation](#3.3).

---

## When This Guide Is Invoked

Content expansion is a fallback step in the Stage 3 generation loop. When `check_chapter_wordcount.py` reports a chapter below the threshold, the skill consults `references/content-expansion.md` to expand that chapter before re-validating.

**Trigger flow diagram:**

```mermaid
flowchart TD
    WRITE["Write chapter file"]
    CHECK["check_chapter_wordcount.py\ncount_chinese_words()"]
    PASS{"word_count >= min_words\n(default 3000)?"}
    QC["Apply quality-checklist.md\n& consistency.md"]
    DONE["Chapter marked complete"]
    EXPAND["Consult references/content-expansion.md\nApply expansion techniques"]

    WRITE --> CHECK
    CHECK --> PASS
    PASS -->|"pass"| QC
    PASS -->|"fail"| EXPAND
    EXPAND --> WRITE
    QC --> DONE
```

The script itself prints a direct reference to this guide on failure:

[scripts/check_chapter_wordcount.py:143]()

```
参考: references/content-expansion.md
```

Sources: `scripts/check_chapter_wordcount.py`, `references/content-expansion.md`

---

## The Seven Expansion Techniques

`references/content-expansion.md` defines seven numbered techniques. Each targets a different dimension of prose depth.

| # | Technique | Chinese Name | What to Add |
|---|-----------|--------------|-------------|
| 1 | Scene Detail | 场景细节描写 | Room layout, lighting, smell, texture, character movement through space |
| 2 | Character Inner Activity | 人物内心活动 | Hesitation, memory flashbacks (1–2 paragraphs), worry, moral inner debate |
| 3 | Dialogue Expansion | 对话扩展 | Character personality, subtext, back-and-forth probing, natural tangents |
| 4 | Sensory Experience | 感官体验 | All five senses: visual, auditory, tactile, olfactory, gustatory |
| 5 | Minor Plotlines | 次要情节线 | Supporting character stories, hidden threads, foreshadowing, subtle relationship shifts |
| 6 | Pacing Slowdown | 节奏放慢 | Decompose action beats, draw out emotional turns, extend tense confrontations |
| 7 | Environmental Atmosphere | 环境烘托 | Weather, social context, cultural details, era-specific traits |

Sources: [references/content-expansion.md:5-61]()

---

## Technique Details

### 1. Scene Detail (场景细节描写)

Replace summary statements with specific, grounded description.

- **Instead of:** "他走进房间" (he entered the room)
- **Expand with:** the room's layout, light quality, smell, the texture of objects, and how the character moves through the space

[references/content-expansion.md:5-11]()

---

### 2. Character Inner Activity (人物内心活动)

Surface internal states rather than narrating them from the outside.

- Moments of hesitation and conflict
- Past memory flashbacks, kept to 1–2 paragraphs to avoid pacing drag
- Anticipation or dread about future events
- Explicit moral or ethical inner debate

[references/content-expansion.md:13-19]()

---

### 3. Dialogue Expansion (对话扩展)

Dialogue that only moves the plot is too thin. Expand by adding:

- Personality and speech pattern differentiation (see [Dialogue Writing](#6.5) for voice rules)
- Subtext and implication beneath the surface exchange
- Back-and-forth testing and probing between characters
- Occasional off-topic tangents that feel realistic before returning to the main thread

[references/content-expansion.md:21-27]()

---

### 4. Sensory Experience (感官体验)

Engage all five senses systematically:

| Sense | Examples |
|-------|----------|
| Visual (视觉) | Colors, light/shadow, shapes |
| Auditory (听觉) | Sounds, music, silence |
| Tactile (触觉) | Temperature, texture, pain |
| Olfactory (嗅觉) | Smells, fragrance, rot |
| Gustatory (味觉) | Food, drink, blood |

[references/content-expansion.md:29-36]()

---

### 5. Minor Plotlines (次要情节线)

Weave secondary material into the main thread:

- Brief episodes from supporting characters
- Advancement of a hidden storyline
- Planting foreshadowing for later chapters
- Small, observable shifts in character relationships

[references/content-expansion.md:38-44]()

---

### 6. Pacing Slowdown (节奏放慢)

At high-stakes moments, slow the narrative clock:

- Break action sequences into individual beats
- Show the process of an emotional shift rather than stating the result
- Draw out the moment of revelation or discovery
- Extend tense standoffs across more prose

[references/content-expansion.md:46-52]()

---

### 7. Environmental Atmosphere (环境烘托)

Use setting to mirror or contrast emotional states:

- Weather and ambient mood
- Social or political backdrop
- Cultural customs and rituals
- Period-specific details for historical or genre fiction

[references/content-expansion.md:54-61]()

---

## The Three Governing Principles

All seven techniques are constrained by three principles defined at the end of `references/content-expansion.md`. These prevent the guide from being used to pad chapters with irrelevant content.

```mermaid
flowchart LR
    subgraph "Expansion Principles"
        P1["**自然融入**\nNatural Integration\nContent must serve the story,\nnot be filler"]
        P2["**保持张力**\nMaintain Tension\nExpanded scenes must retain\nconflict and stakes"]
        P3["**推进主线**\nAdvance Main Plot\nAll expansion must ultimately\npoint toward the core storyline"]
    end

    P1 --> P2 --> P3
```

[references/content-expansion.md:62-66]()

| Principle | Chinese | Rule |
|-----------|---------|------|
| Natural Integration | 自然融入 | Expansion must serve the story, not add filler |
| Maintain Tension | 保持张力 | Even expanded scenes must retain conflict |
| Advance Main Plot | 推进主线 | All additions must ultimately point toward the core storyline |

---

## Relationship to the Validator Script

The diagram below maps the expansion guide's content directly to the code entities in `check_chapter_wordcount.py` that trigger its use.

```mermaid
flowchart TD
    subgraph "scripts/check_chapter_wordcount.py"
        MAIN["main()"]
        CHECK_CHAPTER["check_chapter(file_path, min_words)"]
        CHECK_ALL["check_all_chapters(directory, pattern, min_words)"]
        EXTRACT["extract_content_from_chapter(file_path)"]
        COUNT["count_chinese_words(text)"]
        PRINT_RESULTS["print_results(results, min_words)"]
        HINT["Failure hint output\nlines 138-143"]
    end

    subgraph "references/content-expansion.md"
        CE_FILE["content-expansion.md\ncited on failure"]
        T1["Technique 1: 场景细节描写"]
        T2["Technique 2: 人物内心活动"]
        T3["Technique 3: 对话扩展"]
        T4["Technique 4: 感官体验"]
        T5["Technique 5: 次要情节线"]
        T6["Technique 6: 节奏放慢"]
        T7["Technique 7: 环境烘托"]
    end

    MAIN --> CHECK_CHAPTER
    MAIN --> CHECK_ALL
    CHECK_CHAPTER --> EXTRACT
    EXTRACT --> COUNT
    COUNT -->|"< 3000 chars"| PRINT_RESULTS
    PRINT_RESULTS --> HINT
    HINT -->|"参考:"| CE_FILE
    CE_FILE --> T1
    CE_FILE --> T2
    CE_FILE --> T3
    CE_FILE --> T4
    CE_FILE --> T5
    CE_FILE --> T6
    CE_FILE --> T7
```

Sources: [scripts/check_chapter_wordcount.py:102-144](), [references/content-expansion.md:1-66]()

---

## Inline Hints Printed by the Validator

When `print_results()` detects failing chapters, it outputs a short summary of expansion strategies and cites the guide. These hints are a condensed version of the full technique list:

[scripts/check_chapter_wordcount.py:137-143]()

| Printed Hint | Corresponding Technique |
|---|---|
| 添加细节描写（环境、心理、动作） | Techniques 1, 2, 7 |
| 增加对话场景 | Technique 3 |
| 扩展人物内心活动 | Technique 2 |
| 补充背景故事 | Technique 5 |
| 参考: references/content-expansion.md | Full guide |

Sources: [scripts/check_chapter_wordcount.py:137-143]()

---

# Page: Word Count Validator

# Word Count Validator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/content-expansion.md
- scripts/check_chapter_wordcount.py

</details>



This page documents `scripts/check_chapter_wordcount.py`, the Python utility that enforces the minimum chapter length requirement during Stage 3 of the novel generation workflow. It covers the script's CLI interface, its two operating modes, the character counting algorithm, content extraction logic, the result data structure, and the output it produces.

For the Stage 3 loop that invokes this script, see [Stage 3: Automated Chapter Generation](#3.3). For the content expansion techniques referenced in the script's failure output, see [Content Expansion Techniques](#6.9).

---

## Role in the Workflow

The validator is invoked **twice per chapter** during Stage 3: once immediately after the chapter is drafted, and again after the polishing pass. If either check returns a word count below the minimum threshold, the skill must apply content expansion techniques and rewrite before continuing.

**Invocation points in `SKILL.md`:**

| Step | SKILL.md location | Purpose |
|------|-------------------|---------|
| After initial draft | [SKILL.md:153]() | Catch under-length chapters before polishing |
| After polishing pass | [SKILL.md:165]() | Confirm polishing did not reduce content below threshold |

**Diagram: Script Position in Chapter Production Pipeline**

```mermaid
flowchart TD
    WRITE["Write chapter body\n(3000–5000 Chinese chars target)"]
    CHECK1["check_chapter_wordcount.py\n&lt;chapter_file&gt;"]
    EXPAND["Apply content-expansion.md\ntechniques, rewrite"]
    POLISH["Polishing pass\n(remove AI-style artifacts)"]
    CHECK2["check_chapter_wordcount.py\n&lt;chapter_file&gt;"]
    DONE["Chapter complete"]

    WRITE --> CHECK1
    CHECK1 -->|"status == 'fail'"| EXPAND
    EXPAND --> WRITE
    CHECK1 -->|"status == 'pass'"| POLISH
    POLISH --> CHECK2
    CHECK2 -->|"status == 'fail'"| EXPAND
    CHECK2 -->|"status == 'pass'"| DONE
```

Sources: [SKILL.md:153](), [SKILL.md:165](), [scripts/check_chapter_wordcount.py:1-10]()

---

## CLI Interface

The script is invoked via the command line and supports two modes, selected by whether the first argument is `--all`.

```
# Single-file mode
python scripts/check_chapter_wordcount.py <file_path> [min_words]

# Batch mode
python scripts/check_chapter_wordcount.py --all <directory> [min_words]
```

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `file_path` | Yes (single mode) | — | Path to a `.md` chapter file |
| `--all` | Yes (batch mode) | — | Flag to enable directory scan |
| `directory` | Yes (batch mode) | — | Directory containing chapter files |
| `min_words` | No | `3000` | Minimum Chinese character count to pass |

Examples from the usage string [SKILL.md:185-192]():

```bash
python scripts/check_chapter_wordcount.py novels/故事/第01章.md
python scripts/check_chapter_wordcount.py novels/故事/第01章.md 3500
python scripts/check_chapter_wordcount.py --all novels/故事
python scripts/check_chapter_wordcount.py --all novels/故事 3500
```

Sources: [scripts/check_chapter_wordcount.py:146-174](), [SKILL.md:183-193]()

---

## Function Map

**Diagram: Functions and Their Relationships**

```mermaid
flowchart TD
    main["main()"]
    check_chapter["check_chapter(\nfile_path, min_words=3000\n) -> dict"]
    check_all["check_all_chapters(\ndirectory, pattern, min_words\n) -> list"]
    extract["extract_content_from_chapter(\nfile_path: Path\n) -> str"]
    count["count_chinese_words(\ntext: str\n) -> int"]
    print_results["print_results(\nresults: list, min_words\n)"]

    main -->|"--all flag"| check_all
    main -->|"single file"| check_chapter
    check_all -->|"iterates glob results"| check_chapter
    check_chapter --> extract
    extract --> count
    main --> print_results
    check_all --> print_results
```

Sources: [scripts/check_chapter_wordcount.py:20-174]()

---

## Content Extraction: `extract_content_from_chapter`

[scripts/check_chapter_wordcount.py:35-52]()

The function reads the file and locates the first heading line (`#...`) that also contains the character `章` (chapter). Everything after that line is treated as the body content to be measured.

**Algorithm:**

1. Read entire file as UTF-8 text.
2. Split into lines.
3. Scan lines for the first line starting with `#` and containing `章`.
4. Record `content_start = i + 1` (the line immediately after the heading).
5. Return `'\n'.join(lines[content_start:])`.

This means the chapter title itself is excluded from the word count. All subsequent content — including section metadata at the end of the chapter template — is included. This reflects the expectation that chapter files follow the structure defined by `references/chapter-template.md`.

Sources: [scripts/check_chapter_wordcount.py:35-52]()

---

## Character Counting: `count_chinese_words`

[scripts/check_chapter_wordcount.py:20-32]()

The function counts **CJK Unified Ideographs** only — punctuation, Latin characters, numbers, and spaces are excluded. The approach is:

1. Strip Markdown formatting syntax from the text.
2. Apply a regex to find all characters in the Unicode range `\u4e00`–`\u9fff`.
3. Return the length of the resulting list.

### Markdown Stripping Rules

| Construct | Regex pattern | Effect |
|-----------|---------------|--------|
| Headings | `#{1,6}\s*` | Removes `#` symbols |
| Bold | `\*\*(.*?)\*\*` | Keeps inner text |
| Italic | `\*(.*?)\*` | Keeps inner text |
| Strikethrough | `~~(.*?)~~` | Keeps inner text |
| Inline code | `` `(.*?)` `` | Keeps inner text |
| Links | `\[(.*?)\]\(.*?\)` | Keeps link label text |

After stripping, the character count regex is:

```python
chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
```

This range corresponds to the CJK Unified Ideographs block, which covers standard simplified and traditional Chinese characters used in prose.

Sources: [scripts/check_chapter_wordcount.py:20-32]()

---

## Single-File Check: `check_chapter`

[scripts/check_chapter_wordcount.py:55-82]()

`check_chapter(file_path, min_words=3000)` returns a result dictionary for one file.

### Result Dictionary Schema

| Key | Type | Values | Description |
|-----|------|--------|-------------|
| `file` | `str` | Any path string | Resolved file path |
| `exists` | `bool` | `True` / `False` | Whether the file was found on disk |
| `word_count` | `int` | ≥ 0 | Count of Chinese characters in body content |
| `status` | `str` | `'pass'` / `'fail'` / `'error'` | Validation outcome |
| `message` | `str` | Human-readable | Word count result or error description |

**Status assignment:**

```
status = 'pass' if word_count >= min_words else 'fail'
```

If the file does not exist, `exists` is set to `False`, `status` to `'error'`, and `word_count` to `0`.

Sources: [scripts/check_chapter_wordcount.py:55-82]()

---

## Batch Mode: `check_all_chapters`

[scripts/check_chapter_wordcount.py:85-99]()

`check_all_chapters(directory, pattern='第*.md', min_words=3000)` scans a directory for chapter files and runs `check_chapter` on each.

- Files are found using `Path.glob(pattern)`, where the default pattern `第*.md` matches the naming convention for chapter files (e.g., `第01章-标题.md`).
- Results are sorted by filename before processing.
- Returns a `list` of result dictionaries, one per matched file.

Sources: [scripts/check_chapter_wordcount.py:85-99]()

---

## Output: `print_results`

[scripts/check_chapter_wordcount.py:102-143]()

`print_results(results, min_words=3000)` formats a report to stdout.

### Per-Chapter Output

| Condition | Icon | Detail |
|-----------|------|--------|
| File not found | `❌` | Error message from `result['message']` |
| `status == 'pass'` | `✅` | `字数: N (✓ 达标)` |
| `status == 'fail'` | `⚠️` | `字数: N (✗ 不足，需要至少 M 字)` |

### Summary Line

```
总计: N 章 | P 章达标 | F 章不足 | 总字数: T
```

### Failure Hint Block

When any chapter fails, the script prints a list of expansion techniques and a reference to the content expansion guide:

```
⚠️  有 F 章内容不足 M 字，建议使用扩充技巧:
   - 添加细节描写（环境、心理、动作）
   - 增加对话场景
   - 扩展人物内心活动
   - 补充背景故事

   参考: references/content-expansion.md
```

This directly links the tool's output to the `references/content-expansion.md` guide (see [Content Expansion Techniques](#6.9) for full documentation of those techniques).

Sources: [scripts/check_chapter_wordcount.py:102-143]()

---

## Platform Compatibility

The script includes a Windows compatibility fix at startup [scripts/check_chapter_wordcount.py:13-17]():

```python
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
```

This re-wraps `stdout` and `stderr` as UTF-8 streams to prevent encoding errors when printing Chinese characters on Windows terminals that default to a different code page.

Sources: [scripts/check_chapter_wordcount.py:13-17]()

---

## Summary Diagram: Data Flow Through the Validator

```mermaid
flowchart LR
    FILE["Chapter .md file\nnovels/[name]/第XX章-title.md"]

    subgraph "extract_content_from_chapter()"
        READLINE["Read file as UTF-8"]
        SCAN["Scan lines for\nfirst '#' + '章' heading"]
        SLICE["Slice content after heading line"]
    end

    subgraph "count_chinese_words()"
        STRIP["Strip Markdown syntax\n(headings, bold, italic, links...)"]
        REGEX["findall r'[\\u4e00-\\u9fff]'"]
        COUNT["Return len(matches)"]
    end

    subgraph "check_chapter()"
        COMPARE["word_count >= min_words?"]
        DICT["Return result dict\n{file, exists, word_count, status, message}"]
    end

    PRINT["print_results()\nFormatted report + expansion hints"]

    FILE --> READLINE --> SCAN --> SLICE --> STRIP --> REGEX --> COUNT --> COMPARE --> DICT --> PRINT
```

Sources: [scripts/check_chapter_wordcount.py:20-82](), [scripts/check_chapter_wordcount.py:102-143]()