<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · page 4 Research, Analytics and Planning · fetched 2026-12-01 -->

# Research, Analytics and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-audit/SKILL.md](skills/ig-audit/SKILL.md)
- [skills/ig-viral/SKILL.md](skills/ig-viral/SKILL.md)

</details>



## Purpose and Scope

The Research, Analytics, and Planning subsystem provides the measurement-side infrastructure for the `instagram-agent-skill` pack. Rather than relying on vanity metrics or platform defaults, these skills evaluate content performance through normalized statistical measures—primarily the **outlier multiple** (views divided by an account's recent median) [skills/ig-viral/SKILL.md:30-34](). 

This parent page outlines the high-level architecture connecting competitive research (`ig-viral`), post-mortem analytics (`ig-audit`), profile scoring (`ig-profile`), and forward-looking scheduling (`ig-plan`). For comprehensive technical details, consult the respective child pages:
- For swipe files and outlier ranking, see [ig-viral and swipe.py](#4.1).
- For post-mortem metrics and hook-vs-profile diagnosis, see [ig-audit: Post-Mortem Metrics](#4.2).
- For the profile rubric and scoring workflow, see [ig-profile and rubric.json](#4.3).
- For weekly scheduling and target generation, see [ig-plan: Weekly Scheduling](#4.4).

Sources: `skills/ig-viral/SKILL.md:1-34](), `skills/ig-audit/SKILL.md:1-47]()

---

## Architecture: Natural Language Space to Code Entity Space

The measurement skills bridge natural language queries (e.g., "what's working right now") with local Python utilities (`swipe.py`, `hookscore.py`) and structured markdown outputs (`swipe.md`). 

```mermaid
graph TD
    UserQuery["User Prompt: 'Find viral videos' / 'Audit my content'"] --> SkillRouting["Skill Invocation: /ig-viral or /ig-audit"]
    SkillRouting --> ScriptExecution["Python Engine: swipe.py / hookscore.py"]
    ScriptExecution --> DataStore["Artifacts: captured.tsv & swipe.md"]
    DataStore --> Downstream["Downstream Action: /ig-reel & /ig-plan"]

    sub-class1["Natural Language Space"]
    sub-class2["Code Entity Space"]
```
*Figure 1: Translation of natural language analytical requests into local execution scripts and structured outputs.*

Sources: `skills/ig-viral/SKILL.md:1-23](), `skills/ig-audit/SKILL.md:1-105]()

---

## 4.1 ig-viral and swipe.py

The `ig-viral` skill handles competitive research by capturing top-performing reels within a niche, normalizing their view counts against account medians, and generating structured swipe files [skills/ig-viral/SKILL.md:13-34](). 

The core computation relies on `swipe.py`, which parses captured TSV data (`captured.tsv`), computes outlier multiples, matches hook formulas using defined patterns, and writes clean markdown summaries to `~/.claude/instagram/swipe.md` [skills/ig-viral/SKILL.md:20-22](), [skills/ig-viral/SKILL.md:107-120](). For detailed workflows, schema definitions, and alternative data ingestion via `yt_dlp`, see [ig-viral and swipe.py](#4.1).

Sources: `skills/ig-viral/SKILL.md:1-174]()

---

## 4.2 ig-audit: Post-Mortem Metrics

The `ig-audit` skill examines an account's recent posting history to determine what content succeeded, why it worked, and what patterns to abandon [skills/ig-audit/SKILL.md:4-15](). It shifts focus from raw view counts to normalized metrics such as outlier multiples, non-follower reach shares, 3-second hold percentages, sends per reach, and follows per reach [skills/ig-audit/SKILL.md:32-44]().

```mermaid
graph LR
    InputData["User Insights / Retention Graph"] --> MetricNorm["Normalize Metrics: Outlier Multiple & Hold@3s"]
    MetricNorm --> Diagnosis{"Diagnose Bottleneck"}
    Diagnosis -->|Low Views / Low Hold| HookProb["Hook Problem: Fix /ig-reel"]
    Diagnosis -->|High Reach / Low Follows| ProfileProb["Profile Problem: Fix /ig-profile"]

    sub-process["ig-audit Diagnostic Pipeline"]
```
*Figure 2: Analytical decision tree separating hook failures from profile conversion roadblocks.*

A critical architectural distinction in `ig-audit` separates hook problems from profile problems: a reel generating views with zero follows indicates a profile breakdown rather than a flawed hook [skills/ig-audit/SKILL.md:67-73](). For a complete breakdown of post-mortem metrics and diagnostic outputs, see [ig-audit: Post-Mortem Metrics](#4.2).

Sources: `skills/ig-audit/SKILL.md:1-105]()

---

## 4.3 ig-profile and rubric.json

When an audit reveals that content successfully attracts non-followers but fails to convert them into profile visits or follows, the system routes the user to `ig-profile` [skills/ig-audit/SKILL.md:67-73](). 

This skill evaluates account architecture using a 12-part rubric defined in `rubric.json`, assessing elements such as the bio value proposition, profile grid crop alignment, and highlight structure. For details on scoring criteria and optimization workflows, see [ig-profile and rubric.json](#4.3).

Sources: `skills/ig-audit/SKILL.md:67-73]()

---

## 4.4 ig-plan: Weekly Scheduling

Insights gathered from `ig-audit` and `ig-viral` feed directly into `ig-plan` [skills/ig-audit/SKILL.md:102-104]() to construct forward-looking weekly posting schedules and engagement quotas. 

By grounding future content in empirical evidence rather than arbitrary defaults, `ig-plan` ensures that the creation subsystem (`ig-reel`, `ig-carousel`, etc.) focuses on verified hook formulas and high-performing content themes. For specifics on schedule generation algorithms and output formats, see [ig-plan: Weekly Scheduling](#4.4).

Sources: `skills/ig-audit/SKILL.md:102-104]()

---

