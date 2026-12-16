<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 13 Memory, Skills, and Evolution · fetched 2026-11-19 -->

# Memory, Skills, and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RESEARCHCLAW_AGENTS.md](RESEARCHCLAW_AGENTS.md)
- [RESEARCHCLAW_CLAUDE.md](RESEARCHCLAW_CLAUDE.md)
- [researchclaw/evolution.py](researchclaw/evolution.py)
- [researchclaw/metaclaw_bridge/__init__.py](researchclaw/metaclaw_bridge/__init__.py)
- [researchclaw/metaclaw_bridge/config.py](researchclaw/metaclaw_bridge/config.py)
- [researchclaw/metaclaw_bridge/lesson_to_skill.py](researchclaw/metaclaw_bridge/lesson_to_skill.py)
- [researchclaw/metaclaw_bridge/session.py](researchclaw/metaclaw_bridge/session.py)
- [researchclaw/metaclaw_bridge/skill_feedback.py](researchclaw/metaclaw_bridge/skill_feedback.py)
- [researchclaw/metaclaw_bridge/stage_skill_map.py](researchclaw/metaclaw_bridge/stage_skill_map.py)

</details>



AutoResearchClaw is designed as a self-improving system that learns from every research run. It utilizes a multi-layered approach to persistence and evolution, ranging from short-term semantic memory to long-term skill acquisition via the MetaClaw integration. This architecture ensures that failures in one run become "lessons" that prevent similar mistakes in future iterations.

## Persistent Learning Architecture

The system bridges "Natural Language Space" (research ideas, peer reviews, failure post-mortems) and "Code Entity Space" (pipeline stages, skill files, and automated rewards) through three primary subsystems.

### System Interaction Overview

The following diagram illustrates how runtime results are transformed into persistent knowledge.

**Knowledge Evolution Flow**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        [execute_pipeline] -- "produces" --> [StageResult]
        [StageResult] -- "extracted_by" --> [extract_lessons]
        [extract_lessons] -- "saves_to" --> [EvolutionStore]
    end

    subgraph "Natural_Language_Space"
        [EvolutionStore] -- "provides" --> [build_overlay]
        [EvolutionStore] -- "analyzed_by" --> [convert_lessons_to_skills]
        [convert_lessons_to_skills] -- "generates" --> [SKILL_md_Files]
    end

    [build_overlay] -- "injects_into" --> [execute_stage]
    [SKILL_md_Files] -- "mapped_via" --> [STAGE_SKILL_MAP]
    [STAGE_SKILL_MAP] -- "guides" --> [execute_stage]
```
Sources: [researchclaw/evolution.py:7-25](), [researchclaw/evolution.py:173-188](), [researchclaw/metaclaw_bridge/lesson_to_skill.py:1-5]()

---

## Memory System

The Memory System provides semantic retrieval of past research experiences. It categorizes knowledge into three domains: **Ideation**, **Experimentation**, and **Writing**. 

Key features include:
*   **JSONL Persistence**: All memories and lessons are stored in append-only JSONL files within the `EvolutionStore` for transparency and recovery [researchclaw/evolution.py:11-13]().
*   **Vector Embeddings**: Uses semantic search to find relevant past experiments when starting new tasks.
*   **Time-Decay Weighting**: Prioritizes recent successful strategies while still retaining foundational "lessons" from older runs [researchclaw/evolution.py:4-5]().
*   **Pipeline Injection**: Memory is actively injected at critical decision points. The `build_overlay` function generates per-stage prompt text based on past `LessonEntry` data [researchclaw/evolution.py:13-14]().

For details, see [Memory System](#13.1).

---

## Skills Library

The Skills Library implements an `agentskills.io`-compatible system where specific "how-to" guides are maintained in Markdown format. Unlike general memory, skills are structured, curated instructions that the agent must follow. The system scans for `SKILL.md` files in `.claude/skills/` directories [researchclaw/evolution.py:40-43]().

| Component | Description | Code Entity |
|:---|:---|:---|
| **Skill Schema** | Metadata including name, category, and anti-patterns. | `SKILL.md` [researchclaw/metaclaw_bridge/lesson_to_skill.py:121-125]() |
| **Categories** | Writing, Domain, Experiment, Tooling. | `LESSON_CATEGORY_TO_SKILL_CATEGORY` [researchclaw/metaclaw_bridge/stage_skill_map.py:133-140]() |
| **SkillMatcher** | Logic to select skills based on current pipeline stage. | `STAGE_SKILL_MAP` [researchclaw/metaclaw_bridge/stage_skill_map.py:13-129]() |

For details, see [Skills Library](#13.2).

Sources: [researchclaw/metaclaw_bridge/stage_skill_map.py:131-140](), [researchclaw/metaclaw_bridge/lesson_to_skill.py:32-43](), [researchclaw/evolution.py:45-74]()

---

## MetaClaw Bridge and Cross-Run Learning

The MetaClaw Bridge is the primary engine for "Evolution." It manages the lifecycle of a research run as a continuous learning session, providing a feedback loop between pipeline outcomes and the skill library.

### Evolution and Feedback Loop
The `EvolutionStore` tracks `LessonEntry` objects which classify issues into categories like `SYSTEM`, `EXPERIMENT`, or `ANALYSIS` [researchclaw/evolution.py:77-86](). High-severity lessons (errors/critical) are automatically converted into new permanent skills via the `convert_lessons_to_skills` function [researchclaw/metaclaw_bridge/lesson_to_skill.py:137-156](). The `SkillFeedbackStore` correlates these skills with stage success to compute effectiveness stats [researchclaw/metaclaw_bridge/skill_feedback.py:71-95]().

### Process Reward Model (PRM) Gate
The `PRMConfig` defines settings for the "LLM-as-judge" quality controller. It supports majority-vote systems (configured via `votes`) and triggers at specific `gate_stages` such as 5, 9, 15, and 20 [researchclaw/metaclaw_bridge/config.py:9-19]().

**MetaClaw Integration Components**
```mermaid
graph LR
    subgraph "MetaClaw_Bridge"
        [MetaClawSession] -- "manages" --> [X-Session-Id]
        [PRMConfig] -- "configures" --> [Quality_Gate]
        [SkillFeedbackStore] -- "correlates" --> [SkillEffectivenessRecord]
    end

    subgraph "Evolution_Logic"
        [EvolutionStore] -- "stores" --> [LessonEntry]
        [convert_lessons_to_skills] -- "creates" --> [arc-skill-slug]
    end

    [X-Session-Id] --> [EvolutionStore]
    [SkillEffectivenessRecord] --> [SkillFeedbackStore]
```
Sources: [researchclaw/metaclaw_bridge/session.py:15-21](), [researchclaw/metaclaw_bridge/config.py:9-19](), [researchclaw/metaclaw_bridge/skill_feedback.py:18-27]()

For details, see [MetaClaw Bridge and Cross-Run Learning](#13.3).

---

## Subsystem Links

- **[Memory System](#13.1)**: Deep dive into the `EvolutionStore`, time-decay algorithms, and the three-category memory architecture.
- **[Skills Library](#13.2)**: Technical specification of the skill Markdown format, category taxonomy, and the `STAGE_SKILL_MAP` implementation.
- **[MetaClaw Bridge and Cross-Run Learning](#13.3)**: Details on the `MetaClawSession` lifecycle, the PRM majority-vote logic, and the automated `LessonToSkill` conversion pipeline.

---

