<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 2 Skills & Commands · fetched 2026-11-19 -->

# Skills & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.openclaw/skills/ponytail-help/SKILL.md](.openclaw/skills/ponytail-help/SKILL.md)
- [.opencode/command/ponytail-review.md](.opencode/command/ponytail-review.md)
- [scripts/build-openclaw-skills.js](scripts/build-openclaw-skills.js)
- [skills/ponytail-help/SKILL.md](skills/ponytail-help/SKILL.md)
- [skills/ponytail/SKILL.md](skills/ponytail/SKILL.md)

</details>



The Ponytail ruleset is organized into six distinct "skills" that define the agent's behavior and constraints. These skills are exposed to the user and the agent through natural language triggers and structured slash-commands. This architecture ensures that the "Lazy Senior Dev" persona remains persistent, measurable, and easy to toggle across various AI host environments [skills/ponytail/SKILL.md:28-30]().

### Core Architecture Overview

Ponytail bridges the gap between high-level engineering philosophy and concrete code implementation by enforcing a specific decision hierarchy known as **The Ladder** [skills/ponytail/SKILL.md:32-42]().

| Skill | Primary Function | Command / Trigger |
|:---|:---|:---|
| **`ponytail`** | Core "Lazy Mode" behavior enforcement. | `/ponytail [lite\|full\|ultra]` |
| **`ponytail-review`** | Over-engineering specific code review. | `/ponytail-review` |
| **`ponytail-audit`** | Whole-repo over-engineering scan. | `/ponytail-audit` |
| **`ponytail-debt`** | Harvests `ponytail:` comments into a ledger. | `/ponytail-debt` |
| **`ponytail-gain`** | Benchmark scoreboard of measured impact. | `/ponytail-gain` |
| **`ponytail-help`** | One-shot reference and configuration guide. | `/ponytail-help` |

#### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent and commands flow into the core logic entities defined in the codebase.

**Intent Flow & Skill Mapping**
```mermaid
graph TD
    User["User / Agent Host"] -- "Command: /ponytail" --> P_Skill["Skill: ponytail"]
    User -- "Command: /ponytail-review" --> PR_Skill["Skill: ponytail-review"]
    User -- "Command: /ponytail-audit" --> PA_Skill["Skill: ponytail-audit"]
    User -- "Command: /ponytail-debt" --> PD_Skill["Skill: ponytail-debt"]

    subgraph "Code Entity Space (skills/)"
        P_Skill["skills/ponytail/SKILL.md"] --> Ladder["The Ladder Logic"]
        P_Skill --> Intensity["Intensity Levels (lite/full/ultra)"]
        PR_Skill["skills/ponytail-review/SKILL.md"] --> Tags["Tag Taxonomy (delete/stdlib/yagni/etc)"]
        PA_Skill["skills/ponytail-audit/SKILL.md"] --> Rank["Ranked Findings (Biggest Cut First)"]
        PD_Skill["skills/ponytail-debt/SKILL.md"] --> Harvest["Harvest ponytail: comments"]
    end

    subgraph "Execution Context (Command Definitions)"
        Ladder -.-> C_P[".opencode/command/ponytail.md"]
        PR_Skill -.-> C_PR[".opencode/command/ponytail-review.md"]
        PA_Skill -.-> C_PA[".openclaw/skills/ponytail-audit/SKILL.md"]
    end
```
Sources: [skills/ponytail/SKILL.md:2-12](), [skills/ponytail-help/SKILL.md:2-7](), [.opencode/command/ponytail-review.md:1-5](), [scripts/build-openclaw-skills.js:19-26]()

---

## 2.1 ponytail Skill (Lazy Senior Dev Mode)

The core `ponytail` skill transforms the agent into a "Lazy Senior Developer" who prioritizes efficiency and code deletion over feature accumulation [skills/ponytail/SKILL.md:22-24](). It is governed by **The Ladder**, a seven-step reflex for minimizing complexity:

1. **YAGNI**: Does it need to exist? [skills/ponytail/SKILL.md:36]()
2. **Existing Code**: Reuse helpers already in the codebase [skills/ponytail/SKILL.md:37]()
3. **Stdlib**: Does the standard library do it? [skills/ponytail/SKILL.md:38]()
4. **Native**: Is there a native platform feature? [skills/ponytail/SKILL.md:39]()
5. **Existing Deps**: Use what's already installed [skills/ponytail/SKILL.md:40]()
6. **One Line**: Can it be a one-liner? [skills/ponytail/SKILL.md:41]()
7. **Minimum Code**: Minimum code that works [skills/ponytail/SKILL.md:42]()

The skill supports three intensity levels: `lite`, `full` (default), and `ultra`, which determine how aggressively the agent challenges user requirements [skills/ponytail/SKILL.md:29-30](), [skills/ponytail/SKILL.md:79-84]().

For details on The Ladder and intensity levels, see [ponytail Skill (Lazy Senior Dev Mode)](#2.1).

Sources: [skills/ponytail/SKILL.md:22-42](), [skills/ponytail/SKILL.md:79-84]()

---

## 2.2 ponytail-review Skill

The `ponytail-review` skill provides a specialized code review mode focused exclusively on identifying and removing over-engineering [.opencode/command/ponytail-review.md:5](). Unlike standard reviews, it does not look for correctness bugs or security holes; it hunts for complexity and redundant abstractions.

Findings are presented in a strict one-line format using a specific tag taxonomy: `delete`, `stdlib`, `native`, `yagni`, and `shrink` [.opencode/command/ponytail-review.md:5](). The review concludes with the net lines removable.

For details on the tag taxonomy and scoring, see [ponytail-review Skill](#2.2).

Sources: [.opencode/command/ponytail-review.md:1-5]()

---

## 2.3 ponytail-help Skill & Quick Reference

The `ponytail-help` skill is a non-persistent, one-shot utility that displays a reference card for all available modes and commands [skills/ponytail-help/SKILL.md:11-13](). It explains how to:
* Switch levels using `/ponytail [level]` [skills/ponytail-help/SKILL.md:16-20]().
* Invoke specific utility skills like `/ponytail-audit` or `/ponytail-debt` [skills/ponytail-help/SKILL.md:26-33]().
* Deactivate the mode using "stop ponytail" or "normal mode" [skills/ponytail-help/SKILL.md:39-42]().
* Configure the default session mode via `PONYTAIL_DEFAULT_MODE` or `config.json` [skills/ponytail-help/SKILL.md:44-61]().

For details on configuration and the reference table, see [ponytail-help Skill & Quick Reference](#2.3).

Sources: [skills/ponytail-help/SKILL.md:11-71]()

---

## 2.4 ponytail-audit, ponytail-debt & ponytail-gain Skills

These three utility skills provide repository-wide analysis and tracking:

* **`ponytail-audit`**: Scans the entire tree for over-engineering, ranking findings by the size of the potential cut [scripts/build-openclaw-skills.js:22]().
* **`ponytail-debt`**: Harvests `ponytail:` shortcut comments into a tracked ledger [scripts/build-openclaw-skills.js:23]().
* **`ponytail-gain`**: Displays a scoreboard of measured impact from the benchmark medians [scripts/build-openclaw-skills.js:24]().

For details on these utility skills, see [ponytail-audit, ponytail-debt & ponytail-gain Skills](#2.4).

Sources: [scripts/build-openclaw-skills.js:19-26]()

---

## 2.5 Command Distribution (TOML & OpenCode MD)

To ensure portability, every skill is exposed as a file-based command for different agent hosts. This includes `.opencode/command/*.md` files for OpenCode and platform-specific skill manifests in `.openclaw/skills/` generated via `scripts/build-openclaw-skills.js` [scripts/build-openclaw-skills.js:2-8](). A specialized test suite ensures that the generated OpenClaw skills do not drift from the canonical source bodies and maintain valid metadata, such as description length constraints [scripts/build-openclaw-skills.js:37-41]().

For details on the distribution system, see [Command Distribution (TOML & OpenCode MD)](#2.5).

Sources: [scripts/build-openclaw-skills.js:1-60]()

---

### Command Interface Mapping

The following diagram maps the user-facing slash commands to their internal prompt definitions and the logic they trigger.

**Command to Implementation Mapping**
```mermaid
graph LR
    subgraph "User Interface"
        C1["/ponytail"]
        C2["/ponytail-review"]
        C3["/ponytail-audit"]
        C4["/ponytail-help"]
    end

    subgraph "Adapter Definitions"
        P1[".opencode/command/ponytail.md"]
        P2[".opencode/command/ponytail-review.md"]
        P3[".openclaw/skills/ponytail-audit/SKILL.md"]
        P4["skills/ponytail-help/SKILL.md"]
    end

    subgraph "Canonical Skill Logic (skills/)"
        S1["skills/ponytail/SKILL.md"]
        S2["skills/ponytail-review/SKILL.md"]
        S3["skills/ponytail-audit/SKILL.md"]
        S4["skills/ponytail-help/SKILL.md"]
    end

    C1 --> P1
    P1 --> S1
    C2 --> P2
    P2 --> S2
    C3 --> P3
    P3 --> S3
    C4 --> P4
    P4 --> S4
```
Sources: [skills/ponytail/SKILL.md:1-18](), [skills/ponytail-help/SKILL.md:1-7](), [.opencode/command/ponytail-review.md:1-5](), [scripts/build-openclaw-skills.js:19-26]()

---

