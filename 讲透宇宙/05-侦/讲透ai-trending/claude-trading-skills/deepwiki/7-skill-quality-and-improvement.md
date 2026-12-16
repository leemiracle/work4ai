<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 7 Skill Quality and Improvement · fetched 2026-12-07 -->

# Skill Quality and Improvement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launchd/com.trade-analysis.skill-improvement.plist](launchd/com.trade-analysis.skill-improvement.plist)
- [scripts/run_skill_improvement.sh](scripts/run_skill_improvement.sh)
- [scripts/run_skill_improvement_loop.py](scripts/run_skill_improvement_loop.py)
- [scripts/tests/test_skill_improvement_loop.py](scripts/tests/test_skill_improvement_loop.py)
- [skills/backtest-expert/SKILL.md](skills/backtest-expert/SKILL.md)
- [skills/backtest-expert/references/methodology.md](skills/backtest-expert/references/methodology.md)
- [skills/backtest-expert/scripts/evaluate_backtest.py](skills/backtest-expert/scripts/evaluate_backtest.py)
- [skills/backtest-expert/scripts/tests/conftest.py](skills/backtest-expert/scripts/tests/conftest.py)
- [skills/backtest-expert/scripts/tests/test_evaluate_backtest.py](skills/backtest-expert/scripts/tests/test_evaluate_backtest.py)
- [skills/dual-axis-skill-reviewer/SKILL.md](skills/dual-axis-skill-reviewer/SKILL.md)
- [skills/dual-axis-skill-reviewer/references/llm_review_schema.md](skills/dual-axis-skill-reviewer/references/llm_review_schema.md)
- [skills/dual-axis-skill-reviewer/references/scoring_rubric.md](skills/dual-axis-skill-reviewer/references/scoring_rubric.md)
- [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/__init__.py](skills/dual-axis-skill-reviewer/scripts/tests/__init__.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/conftest.py](skills/dual-axis-skill-reviewer/scripts/tests/conftest.py)
- [skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py](skills/dual-axis-skill-reviewer/scripts/tests/test_run_dual_axis_review.py)

</details>



This page documents the two systems that maintain quality across all skills in the repository: the **Dual-Axis Skill Reviewer**, which produces reproducible quality scores, and the **Skill Improvement Loop**, which runs those scores on a schedule and applies automated fixes via pull requests.

For detailed documentation of the Dual-Axis Skill Reviewer as a standalone skill, see [7.1](#7.1). For the orchestration logic of the improvement loop, see [7.2](#7.2). For how skills are structured and packaged, see [1.1](#1.1).

---

## System Overview

The two systems form a closed feedback loop. The reviewer produces structured scores and improvement items; the loop consumes those scores, triggers the reviewer and an LLM agent for remediation, and opens pull requests when quality improves.

**Quality Feedback Loop**

```mermaid
flowchart TD
    sched["launchd scheduler\n(daily 05:00)"]
    loop["run_skill_improvement_loop.py\nrun()"]
    lock["acquire_lock()"]
    git["git_safe_check()"]
    state["load_state()\npick_next_skill()"]
    reviewer["run_dual_axis_review.py\nscore_skill()"]
    llm_review["run_llm_review()\nclaude -p"]
    merge["combine_reviews()"]
    threshold{"auto_review.score\n>= SCORE_THRESHOLD (90)?"}
    apply["apply_improvement()\nclaude -p --allowedTools Edit"]
    rescore["run_auto_score()\n(skip_tests=False)"]
    gate{"re_score > pre_score?"}
    pr["gh pr create"]
    summary["write_daily_summary()\nsave_state()"]

    sched --> loop
    loop --> lock
    lock --> git
    git --> state
    state --> reviewer
    reviewer --> llm_review
    llm_review --> merge
    merge --> threshold
    threshold -- "Yes" --> summary
    threshold -- "No" --> apply
    apply --> rescore
    rescore --> gate
    gate -- "Yes" --> pr
    gate -- "No" --> summary
    pr --> summary
```

Sources: [scripts/run_skill_improvement_loop.py:749-858](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-792]()

---

## Dual-Axis Skill Reviewer

The reviewer (`skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py`) evaluates a single `SKILL.md` file along two independent axes and produces a final weighted score.

### Auto-Axis: Deterministic Checks

The `score_skill()` function [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-792]() runs five rule-based checks against the skill's `SKILL.md` and its directory structure. No LLM is involved.

**Auto-Axis Score Components**

| Component | Max Points | What Is Checked |
|---|---|---|
| `metadata_use_case` | 20 | YAML frontmatter exists; `name` matches directory name |
| `workflow_coverage` | 25 | Required section headings present (5 pts each) |
| `execution_safety_reproducibility` | 25 | Bash examples, script path anchoring, `--output-dir` safety, API key setup |
| `supporting_artifacts` | 10 | Files exist: `references/*.md` (4), `scripts/*.py` (3), `tests/test_*.py` (3) |
| `test_health` | 20 | Tests discovered and executed via `run_tests()` |
| **Total** | **100** | |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:462-752](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:1-41]()

**Required Section Headings for `workflow_coverage`**

The reviewer checks for any matching pattern from each group:

| Section | Accepted Headings |
|---|---|
| When to Use | `## When to Use`, `## When to Use This Skill` |
| Prerequisites | `## Prerequisites`, `## Input Requirements` |
| Workflow | `## Workflow`, `## Execution Workflow`, `## <X> Workflow` |
| Output | `## Output`, `## Output Files` |
| Resources | `## Resources`, `## Reference Documents`, `## Data Sources`, `## Available Reference Documentation` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:504-546]()

**`knowledge_only` Skill Classification**

A skill with zero `scripts/*.py` files but at least one `references/*.md` file is classified as `knowledge_only` by the `score_skill()` function. This avoids penalizing documentation-only skills for the absence of bash command examples and test files. Adjustments include:

- `execution_safety`: grants 8 points without requiring bash blocks
- `supporting_artifacts`: grants partial credit for missing scripts and tests
- `test_health`: marks as `not_applicable` and grants 12 points

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:460-461](), [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:32-40]()

**Test Discovery and Execution**

The `discover_test_dirs()` function looks for test files in two layouts:

```
skills/<name>/scripts/tests/test_*.py
skills/<name>/tests/test_*.py
```

`run_tests()` invokes `uv run --extra dev pytest` first, falling back to `sys.executable -m pytest` if `uv` is unavailable.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:187-251]()

### LLM-Axis: Qualitative Review

When `--emit-llm-prompt` is passed, `build_llm_prompt()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:323-388]() generates a structured prompt file listing the skill's files and auto-axis findings. An external LLM (Claude) reads the prompt and returns JSON following this schema:

```json
{
  "score": 0,
  "summary": "one-paragraph assessment",
  "findings": [
    {
      "severity": "high|medium|low",
      "path": "skills/<name>/file.ext",
      "line": 0,
      "message": "problem statement",
      "improvement": "concrete fix"
    }
  ]
}
```

The LLM review JSON is ingested via `load_llm_review()` using `--llm-review-json`.

Sources: [skills/dual-axis-skill-reviewer/references/llm_review_schema.md:1-32](), [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:262-302]()

### Score Combination

`combine_reviews()` [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]() computes the final score as a weighted average:

```
final_score = round(auto_score * auto_weight_norm + llm_score * llm_weight_norm)
```

Default weights are `--auto-weight 0.5` and `--llm-weight 0.5`. When no LLM review is provided, the auto score is used directly (`auto_weight = 1.0`).

Findings from both axes are merged and sorted by severity (`high → medium → low`). If `final_score < 90`, `improvement_items` are populated from the combined findings list.

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:391-439]()

### Score Threshold Policy

| Score Range | Status |
|---|---|
| 90–100 | Production-ready; no improvement required |
| 80–89 | Usable; targeted improvements recommended |
| 70–79 | Notable gaps; strengthen before regular use |
| < 70 | High risk; treat as draft |

Sources: [skills/dual-axis-skill-reviewer/references/scoring_rubric.md:22-27]()

### Report Outputs

Each run of `review_single_skill()` writes two files to `--output-dir` (default: `reports/`):

| File | Format | Contents |
|---|---|---|
| `skill_review_<name>_<timestamp>.json` | JSON | Full report with `auto_review`, `llm_review`, `final_review` |
| `skill_review_<name>_<timestamp>.md` | Markdown | Score breakdown, findings list, improvement items |
| `skill_review_prompt_<name>_<timestamp>.md` | Markdown | LLM prompt (only when `--emit-llm-prompt`) |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:863-929](), [skills/dual-axis-skill-reviewer/SKILL.md:93-97]()

**Reviewer Data Flow (Code Entities)**

```mermaid
flowchart LR
    SKILL_MD["SKILL.md\n(frontmatter + body)"]
    score_skill["score_skill()"]
    parse_frontmatter["parse_frontmatter()"]
    has_heading["has_heading()"]
    extract_bash_blocks["extract_bash_blocks()"]
    run_tests["run_tests()"]
    discover_test_dirs["discover_test_dirs()"]
    auto_review["auto_review dict\n(score, findings,\nscore_breakdown)"]
    build_llm_prompt["build_llm_prompt()"]
    prompt_file["skill_review_prompt_*.md"]
    load_llm_review["load_llm_review()\n--llm-review-json"]
    llm_json["llm_review dict"]
    combine_reviews["combine_reviews()"]
    final_review["final_review dict\n(score, weights,\nimprovement_items)"]
    json_report["skill_review_*.json"]
    md_report["skill_review_*.md"]

    SKILL_MD --> score_skill
    score_skill --> parse_frontmatter
    score_skill --> has_heading
    score_skill --> extract_bash_blocks
    score_skill --> run_tests
    run_tests --> discover_test_dirs
    score_skill --> auto_review
    auto_review --> build_llm_prompt
    build_llm_prompt --> prompt_file
    load_llm_review --> llm_json
    auto_review --> combine_reviews
    llm_json --> combine_reviews
    combine_reviews --> final_review
    final_review --> json_report
    final_review --> md_report
```

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:442-929]()

---

## Skill Improvement Loop

`scripts/run_skill_improvement_loop.py` is the orchestrator that runs daily, selects the next skill to review, applies scoring, optionally runs LLM review, and submits a pull request if the skill improves.

### Key Constants

| Constant | Value | Purpose |
|---|---|---|
| `SCORE_THRESHOLD` | 90 | Minimum auto score; below this triggers improvement |
| `HISTORY_LIMIT` | 60 | Maximum entries kept in state history |
| `LOG_RETENTION_DAYS` | 30 | Log files older than this are deleted |
| `CLAUDE_TIMEOUT` | 300 s | Timeout for LLM review call |
| `CLAUDE_BUDGET_REVIEW` | $0.50 | Budget cap for review invocation |
| `CLAUDE_BUDGET_IMPROVE` | $2.00 | Budget cap for improvement invocation |
| `IMPROVEMENT_TIMEOUT` | 600 s | Timeout for improvement call |

Sources: [scripts/run_skill_improvement_loop.py:29-36]()

### Lock and State Management

**Lock**: `acquire_lock()` writes the current PID to `logs/.skill_improvement.lock`. If the file exists and the PID is alive, the run exits immediately. Stale PIDs are cleaned up automatically.

**State**: `load_state()` and `save_state()` read and write `logs/.skill_improvement_state.json`. The state records `last_skill_index` (for round-robin) and a `history` array (capped at `HISTORY_LIMIT`).

Sources: [scripts/run_skill_improvement_loop.py:42-131]()

### Git Safety

`git_safe_check()` [scripts/run_skill_improvement_loop.py:69-111]() enforces three preconditions before any mutating operation:

1. Working tree is clean (`git status --porcelain` returns empty output)
2. Current branch is `main`
3. `git pull --ff-only` succeeds

If any check fails, the loop aborts without running improvement.

### Skill Selection

`discover_skills()` [scripts/run_skill_improvement_loop.py:137-146]() scans `skills/*/SKILL.md`, excludes `dual-axis-skill-reviewer` itself (`SELF_SKILL_NAME`), and returns a sorted list of skill names.

`pick_next_skill()` [scripts/run_skill_improvement_loop.py:149-154]() advances `last_skill_index` by one modulo the total skill count, implementing simple round-robin selection across runs.

Sources: [scripts/run_skill_improvement_loop.py:137-154]()

### Scoring and LLM Review

`run_auto_score()` [scripts/run_skill_improvement_loop.py:167-216]() invokes `run_dual_axis_review.py` as a subprocess (via `uv run` with fallback to `sys.executable`), then reads the most recent `reports/skill_review_<name>_*.json` file.

When `emit_prompt=True`, the reviewer generates an LLM prompt file. `run_llm_review()` [scripts/run_skill_improvement_loop.py:219-299]() then calls `claude -p --output-format json --json-schema <schema>` with the prompt as stdin. The response is parsed by `_extract_json_from_claude()`, which uses `json.JSONDecoder.raw_decode()` to extract the first valid JSON object containing a `score` field from potentially prose-wrapped output.

If the LLM review succeeds, the result is written to `reports/llm_review_<name>.json` and `run_auto_score()` is called again with `--llm-review-json` to produce a merged report.

**Improvement trigger**: The loop compares `auto_review.score` (not `final_review.score`) against `SCORE_THRESHOLD`. This prevents the LLM's higher qualitative score from masking deterministic check failures.

Sources: [scripts/run_skill_improvement_loop.py:167-299](), [scripts/run_skill_improvement_loop.py:811-813]()

### Improvement Application

`apply_improvement()` [scripts/run_skill_improvement_loop.py:362-590]() executes the following sequence when the auto score is below 90:

**Improvement Sequence**

```mermaid
sequenceDiagram
    participant loop as "run()"
    participant git as "git"
    participant claude as "claude -p\n--allowedTools Edit"
    participant reviewer as "run_auto_score()"
    participant ruff as "ruff check/format"
    participant precommit as "pre-commit"
    participant gh as "gh pr create"

    loop->>git: "checkout -b skill-improvement/<date>-<name>"
    loop->>claude: "improvement prompt\n(top 10 findings)"
    claude-->>loop: "edits applied"
    loop->>reviewer: "re-score (skip_tests=False)"
    reviewer-->>loop: "re_score"
    alt "re_score > pre_score"
        loop->>ruff: "check --fix + format"
        loop->>git: "add skills/<name>/"
        loop->>precommit: "run --files <staged>"
        loop->>git: "commit + push"
        loop->>gh: "pr create"
    else "re_score <= pre_score"
        loop->>git: "_rollback(): reset + checkout + clean + branch -D"
    end
    loop->>git: "checkout main"
```

Sources: [scripts/run_skill_improvement_loop.py:362-590]()

Key behaviors:

- **Branch naming**: `skill-improvement/<YYYY-MM-DD>-<skill-name>`
- **Duplicate PR guard**: `check_existing_pr()` queries `gh pr list --head <branch> --state open` before creating a new branch
- **Quality gate**: If `re_score <= pre_score` (auto score from `run_auto_score()`), changes are rolled back via `_rollback()` [scripts/run_skill_improvement_loop.py:602-633]()
- **Lint pass**: `ruff check --fix` and `ruff format` run before commit
- **Pre-commit**: Two-pass pre-commit execution; if the second pass still fails, the branch is rolled back

### Daily Summary and Housekeeping

`write_daily_summary()` appends a Markdown entry to `reports/skill-improvement-log/<YYYY-MM-DD>_summary.md` for each skill processed.

At the end of each run (non-dry-run mode):

- `cleanup_merged_branches()`: deletes local `skill-improvement/*` branches whose PRs are in `MERGED` or `CLOSED` state
- `rotate_logs()`: removes `.log` files in `logs/` older than `LOG_RETENTION_DAYS`

Sources: [scripts/run_skill_improvement_loop.py:653-734]()

### Scheduling via launchd

The loop is scheduled on macOS using a launchd agent defined in `launchd/com.trade-analysis.skill-improvement.plist`. It runs daily at 05:00 via the shell wrapper `scripts/run_skill_improvement.sh`.

| Property | Value |
|---|---|
| Label | `com.trade-analysis.skill-improvement` |
| Schedule | Daily at 05:00 |
| Stdout log | `logs/launchd_skill_improvement.log` |
| Stderr log | `logs/launchd_skill_improvement_error.log` |

```bash
# Install
cp launchd/com.trade-analysis.skill-improvement.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.trade-analysis.skill-improvement.plist

# Manual dry-run
bash scripts/run_skill_improvement.sh --dry-run
```

Sources: [launchd/com.trade-analysis.skill-improvement.plist:1-43](), [scripts/run_skill_improvement.sh:1-23]()

---

## Integration with CI

The CI pipeline (see [1.3](#1.3)) enforces quality independently of the improvement loop. The improvement loop operates post-merge on `main`, while CI acts as the merge gate.

**Responsibilities by System**

| Concern | CI Pipeline | Improvement Loop |
|---|---|---|
| Lint (`ruff`) | ✅ Blocks merge | ✅ Auto-fixes before commit |
| Tests (`pytest`) | ✅ Blocks merge | ✅ Re-runs after improvement |
| Security (`bandit`) | ✅ Blocks merge | ❌ Not involved |
| SKILL.md structure | ❌ Not checked | ✅ Auto-axis checks |
| Qualitative content | ❌ Not checked | ✅ LLM-axis review |
| Automated remediation | ❌ Not performed | ✅ PR via `claude -p` |

Sources: [skills/dual-axis-skill-reviewer/scripts/run_dual_axis_review.py:1-11](), [scripts/run_skill_improvement_loop.py:1-36]()

---

