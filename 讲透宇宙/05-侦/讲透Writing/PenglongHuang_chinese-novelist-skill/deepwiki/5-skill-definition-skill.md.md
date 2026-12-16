<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 5 Skill Definition (SKILL.md) · fetched 2026-11-12 -->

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

