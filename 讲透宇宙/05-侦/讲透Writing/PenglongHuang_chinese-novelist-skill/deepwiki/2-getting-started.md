<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 2 Getting Started · fetched 2026-11-12 -->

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

