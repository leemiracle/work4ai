<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · extra page Step 3: Five-Dimensional Parallel Review · fetched 2026-11-12 -->

# Step 3: Five-Dimensional Parallel Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/evals/evals.json
- webnovel-writer/agents/reviewer.md
- webnovel-writer/references/outlining/plot-signal-vs-spoiler.md
- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/review/blocking-override-guidelines.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-review/evals/evals.json
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



## Purpose and Scope

Step 3 implements a mandatory multi-dimensional quality assurance gate in the chapter writing workflow. After draft generation (Step 2) and before polishing (Step 4), this step executes parallel review agents that analyze different quality dimensions of the generated chapter. This step is a **critical quality gate** that cannot be bypassed—the system determines which agents to run based on routing signals, and their metrics must be persisted to the database before the workflow can proceed.

For information about the overall chapter writing workflow, see webnovel-write. For the polishing process that follows this step, see Step 4: Polish Process.

## Architectural Position

Step 3 sits between content generation and content refinement in the dual-agent architecture. It transitions the chapter from a raw draft into a "reviewed draft" accompanied by a structured `review_metrics` entry in `index.db`.

**Workflow Sequence Diagram**

```mermaid
sequenceDiagram
    participant User
    participant Writer as "webnovel-write skill"
    participant Router as "Review Gate Router"
    participant ReviewerAgent as "reviewer (Unified Review Agent)"
    participant ReviewSchema as "review_schema.py"
    participant DB as "index.db (SQLStateManager)"
    
    User->>Writer: "Generate Chapter N"
    Writer->>Writer: "Generate Draft"
    
    Note over Writer,ReviewerAgent: Step 3: Five-Dimensional Parallel Review
    Writer->>ReviewerAgent: "Call reviewer agent with chapter text"
    ReviewerAgent->>ReviewerAgent: "Performs 5-dimensional checks"
    ReviewerAgent-->>Writer: "JSON Report (ReviewResult object)"
    
    Writer->>ReviewSchema: "Parse raw JSON into ReviewResult"
    ReviewSchema->>ReviewSchema: "Calculate overall_score, dimension_scores"
    Writer->>DB: "save-review-metrics (webnovel.py index)"
    DB-->>Writer: "Success"
    
    Writer-->>User: "Summary Table & Quality Verdict"
```

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:1-24](), [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:86-90]()

## Review Gate Routing Logic

The system uses a dynamic routing mechanism to decide which checkers to run. This prevents "reviewer fatigue" on minor chapters while ensuring heavy scrutiny for climax chapters.

### Routing Modes
- **Standard/`--fast`**: Uses `auto` routing. It always runs 3 core checkers and adds conditional checkers if specific signals are detected [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:12-13]().
- **`--minimal`**: Runs only the 3 core checkers regardless of signals [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:13-14]().

### Checker Selection
The previous architecture used separate agents for each dimension. In v6, a unified `reviewer` agent performs all 5 core checks. Other specialized agents like `high-point-checker` and `ooc-checker` are now integrated into the `reviewer` agent's process or are called as sub-components.

| Category | Agent Name | Trigger Condition |
| :--- | :--- | :--- |
| **Core** | `reviewer` (Unified) | Always. Performs checks for `setting`, `timeline`, `continuity`, `character`, `logic` [webnovel-writer/agents/reviewer.md:13-15](). |
| **Conditional** | `reader-pull-checker` | Non-transition chapters, open hooks, or explicit user request [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:34-37]() |
| **Conditional** | `high-point-checker` | Climax chapters, battle scenes, or big reveals [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:38-40]() |
| **Conditional** | `pacing-checker` | Chapter count >= 10, rhythm imbalance detected, or explicit request [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:41-44]() |

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:10-45](), [webnovel-writer/agents/reviewer.md:13-15]()

## The Checker Output Schema

The unified `reviewer` agent outputs a JSON object adhering to the `ReviewResult` schema defined in `scripts/data_modules/review_schema.py` and documented in `references/review-schema.md`. This schema replaces the older `checker-output-schema.md` and no longer includes an `overall_score` directly from the agent. Instead, it focuses on a structured list of issues and explicit conclusions for each dimension.

### `ReviewIssue` Data Class
The `ReviewIssue` dataclass [webnovel-writer/scripts/data_modules/review_schema.py:53-61]() defines the structure for individual problems found by the reviewer.

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `severity` | `critical` / `high` / `medium` / `low` | ✅ | Severity of the issue. Valid values are defined in `VALID_SEVERITIES` [webnovel-writer/scripts/data_modules/review_schema.py:21](). |
| `category` | `continuity` / `setting` / `character` / `timeline` / `ai_flavor` / `logic` / `pacing` / `other` | ✅ | Classification of the issue. Valid values are defined in `VALID_CATEGORIES` [webnovel-writer/scripts/data_modules/review_schema.py:22-25](). |
| `location` | `string` | ✅ | Location of the issue (e.g., "第3段" or "具体引用"). |
| `description` | `string` | ✅ | Detailed description of the problem. |
| `evidence` | `string` | ❌ | Original text quote or data comparison that serves as proof. |
| `fix_hint` | `string` | ❌ | Suggestion for how to fix the issue. |
| `blocking` | `bool` | ❌ | Indicates if the issue blocks further progress. Defaults to `true` if `severity` is `critical` [webnovel-writer/scripts/data_modules/review_schema.py:68](). |

### `ReviewResult` Data Class
The `ReviewResult` dataclass [webnovel-writer/scripts/data_modules/review_schema.py:76-80]() encapsulates the entire review report for a chapter.

```json
{
  "chapter": 100,
  "issues": [
    {
      "severity": "critical",
      "category": "timeline",
      "location": "第3段",
      "description": "上章黄昏→本章晨光，无时间流逝交代",
      "evidence": "上章结尾：'夕阳西下'；本章开头：'晨光熹微'",
      "fix_hint": "增加时间过渡描写",
      "blocking": true
    },
    {
      "severity": "high",
      "category": "ai_flavor",
      "location": "第5段",
      "description": "连续使用'稳住心神'，AI痕迹重",
      "evidence": "'稳住心神'出现3次",
      "fix_hint": "替换为具体动作描写",
      "blocking": false
    }
  ],
  "issues_count": 2,
  "blocking_count": 1,
  "has_blocking": true,
  "dimension_results": [
    {"dimension": "setting", "conclusion": "pass"},
    {"dimension": "timeline", "conclusion": "发现1个问题：上章黄昏→本章晨光，无时间流逝交代"},
    {"dimension": "continuity", "conclusion": "pass"},
    {"dimension": "character", "conclusion": "pass"},
    {"dimension": "logic", "conclusion": "pass"}
  ],
  "summary": "2个问题：1个阻断，1个高优"
}
```
The `reviewer` agent is mandated to provide a conclusion for each of the five dimensions (`setting`, `timeline`, `continuity`, `character`, `logic`) in the `dimension_results` field, explicitly stating "pass" if no issues are found [webnovel-writer/agents/reviewer.md:68-73]().

The `parse_review_output` function [webnovel-writer/scripts/data_modules/review_schema.py:165-183]() is used to deserialize the raw JSON output from the agent into a `ReviewResult` object.

### Severity Levels
- `critical`: Must be fixed before proceeding to Step 4. `blocking` is automatically `true` [webnovel-writer/scripts/data_modules/review_schema.py:68]().
- `high`: High priority, should be fixed.
- `medium`: Suggested fix.
- `low`: Optional.

Sources: [webnovel-writer/references/review-schema.md:1-33](), [webnovel-writer/scripts/data_modules/review_schema.py:1-183]()

## Data Persistence: `review_metrics`

The system saves the aggregated review data into the `review_metrics` table in `index.db`. This is performed via the `webnovel.py index save-review-metrics` command [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:88-90](). The `ReviewResult.to_metrics_dict()` method [webnovel-writer/scripts/data_modules/review_schema.py:145-162]() converts the detailed `ReviewResult` into a format suitable for `index.db`.

### Database Schema (`index.db`)
The `review_metrics` table stores:
- `chapter`: The chapter number [webnovel-writer/scripts/data_modules/review_schema.py:149]().
- `start_chapter` / `end_chapter`: Integer range (typically the same as `chapter` for single-chapter reviews) [webnovel-writer/scripts/data_modules/review_schema.py:150-151]().
- `overall_score`: Float (0-100), derived from issue penalties [webnovel-writer/scripts/data_modules/review_schema.py:152]().
- `dimension_scores`: JSON dictionary of individual dimension scores (e.g., `{"setting": 90.0, "timeline": 65.0}`) [webnovel-writer/scripts/data_modules/review_schema.py:153]().
- `severity_counts`: JSON dictionary (e.g., `{"critical": 1, "high": 0, "medium": 0, "low": 0}`) [webnovel-writer/scripts/data_modules/review_schema.py:154]().
- `critical_issues`: List of descriptions for critical issues [webnovel-writer/scripts/data_modules/review_schema.py:155]().
- `report_file`: Path to the full review report [webnovel-writer/scripts/data_modules/review_schema.py:156]().
- `notes`: A single string containing a summary of issues, blocking status, and categories [webnovel-writer/scripts/data_modules/review_schema.py:157]().
- `issues_count`: Total number of issues [webnovel-writer/scripts/data_modules/review_schema.py:158]().
- `blocking_count`: Number of blocking issues [webnovel-writer/scripts/data_modules/review_schema.py:159]().
- `categories`: List of unique categories found in issues [webnovel-writer/scripts/data_modules/review_schema.py:160]().
- `timestamp`: ISO formatted timestamp of the review [webnovel-writer/scripts/data_modules/review_schema.py:161]().

The `overall_score` is calculated by applying penalties based on issue severity. For example, a `critical` issue incurs a 35.0 point penalty, `high` 15.0, `medium` 6.0, and `low` 2.0 [webnovel-writer/scripts/data_modules/review_schema.py:36-41](). This score is primarily for trend observation and sorting, not for gate decisions [webnovel-writer/references/review-schema.md:43]().

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:92-101](), [webnovel-writer/references/review-schema.md:34-55](), [webnovel-writer/scripts/data_modules/review_schema.py:145-162]()

## Key Review Agents

### Unified `reviewer` Agent
The `reviewer` agent [webnovel-writer/agents/reviewer.md:1-143]() is responsible for performing the five core review dimensions:
1.  **Setting Consistency**: Checks if character abilities match their current realm, location descriptions align with world-building, and item usage follows established rules [webnovel-writer/agents/reviewer.md:43-46]().
2.  **Timeline**: Verifies chapter time continuity, correct progression of countdowns/deadlines, and prevents characters from appearing in multiple locations simultaneously [webnovel-writer/agents/reviewer.md:48-51]().
3.  **Narrative Continuity**: Ensures previous chapter hooks are addressed, scene transitions are smooth, and emotional arcs are consistent [webnovel-writer/agents/reviewer.md:53-56]().
4.  **Character Consistency (OOC)**: Assesses dialogue style and behavior against established character traits and motivations, and checks if characters use information they shouldn't know [webnovel-writer/agents/reviewer.md:58-61]().
5.  **Logic**: Examines causal relationships, rational character motivations, and whether combat/conflict outcomes align with established power dynamics [webnovel-writer/agents/reviewer.md:63-66]().

The `reviewer` agent does not assign an overall score or provide general advice; it strictly identifies verifiable issues with evidence and suggests fixes [webnovel-writer/agents/reviewer.md:16-17](). It explicitly avoids evaluating writing quality or suggesting plot changes [webnovel-writer/agents/reviewer.md:76-79]().

### `append_ai_flavor_anti_patterns`
After the review, the `append_ai_flavor_anti_patterns` function [webnovel-writer/scripts/data_modules/review_schema.py:199-229]() processes `ai_flavor` issues. If an `ai_flavor` issue with `medium`, `high`, or `critical` severity is found, its `evidence` (or `description`) is extracted and added to the `.story-system/anti_patterns.json` file. This helps the system learn and avoid common AI-generated linguistic patterns in future drafts. Duplicates are automatically handled [webnovel-writer/scripts/data_modules/review_schema.py:210-213]().

Sources: [webnovel-writer/agents/reviewer.md:1-143](), [webnovel-writer/scripts/data_modules/review_schema.py:199-229]()

## Quality Gates (Blocking Issues)

The primary quality gate mechanism relies on the `blocking` field within `ReviewIssue` objects.
- If any issue has `blocking=true`, the workflow is halted. `critical` severity issues automatically set `blocking=true` [webnovel-writer/scripts/data_modules/review_schema.py:68]().
- The `has_blocking` property of `ReviewResult` [webnovel-writer/scripts/data_modules/review_schema.py:90]() indicates if any blocking issues exist.

Specific scenarios that are typically `blocking` and require user intervention are:
- **Setting Conflicts**: Discrepancies with established character abilities, world rules, or faction relationships [webnovel-writer/references/blocking-override-guidelines.md:24]().
- **Timeline Conflicts**: Inconsistencies in event order, time spans, or unexplained time jumps [webnovel-writer/references/blocking-override-guidelines.md:25]().
- **Factual Errors**: Revival of dead characters, reappearance of destroyed items [webnovel-writer/references/blocking-override-guidelines.md:26]().
- **Continuity Breaks**: Unexplained disconnections between the end of one chapter and the beginning of the next [webnovel-writer/references/blocking-override-guidelines.md:27]().

The system allows for overriding blocking issues in certain cases (e.g., pacing deviations, minor character style shifts, optional nodes not fully covered), but explicitly prohibits overriding issues related to core facts, settings, or timeline integrity [webnovel-writer/references/blocking-override-guidelines.md:29-34]().

Sources: [webnovel-writer/references/review-schema.md:28-33](), [webnovel-writer/references/blocking-override-guidelines.md:1-48](), [webnovel-writer/scripts/data_modules/review_schema.py:68](), [webnovel-writer/scripts/data_modules/review_schema.py:90]()

---

