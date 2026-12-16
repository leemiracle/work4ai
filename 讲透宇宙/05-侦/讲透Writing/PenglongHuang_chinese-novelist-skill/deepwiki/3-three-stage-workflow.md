<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 3 Three-Stage Workflow · fetched 2026-11-12 -->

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

