<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page skill-creator · fetched 2026-11-22 -->

# skill-creator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/skill-creator/skills/skill-creator/SKILL.md](plugins/skill-creator/skills/skill-creator/SKILL.md)
- [plugins/skill-creator/skills/skill-creator/agents/analyzer.md](plugins/skill-creator/skills/skill-creator/agents/analyzer.md)
- [plugins/skill-creator/skills/skill-creator/references/schemas.md](plugins/skill-creator/skills/skill-creator/references/schemas.md)
- [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py](plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py)
- [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py](plugins/skill-creator/skills/skill-creator/scripts/improve_description.py)
- [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py](plugins/skill-creator/skills/skill-creator/scripts/run_loop.py)

</details>



## Overview and Purpose

The `skill-creator` skill supports creating skills, improving existing skills, measuring their performance, and optimizing their descriptions for more accurate triggering. Its documented workflow moves from understanding the intended skill and drafting `SKILL.md` to running test prompts, reviewing results, revising the skill, and expanding the test set. Users can choose a lighter-weight approach when they do not want a full evaluation cycle. [plugins/skill-creator/skills/skill-creator/SKILL.md:6-28]()

The implementation includes an evaluation-and-improvement loop, a description-improvement script, and benchmark aggregation utilities. Its documentation also describes JSON formats for eval definitions, run outputs, iteration history, and benchmark results. [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:1-6](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:1-7](), [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:1-35](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:1-35]()

### Skill Creator Workflow

The skill’s guidance starts by identifying what the user wants the skill to do, when it should trigger, what output it should produce, and whether test cases are appropriate. After interviewing and researching, the workflow drafts the skill, evaluates results, and repeats improvements as needed. [plugins/skill-creator/skills/skill-creator/SKILL.md:10-26](), [plugins/skill-creator/skills/skill-creator/SKILL.md:45-71]()

**From User Intent to Skill Artifacts**
```mermaid
flowchart LR
    subgraph Natural["Natural Language Space"]
        Intent["User asks for a skill"]
        Workflow["User workflow, examples, and corrections"]
        Criteria["Trigger contexts and success criteria"]
        Review["User reviews evaluation results"]
    end
    subgraph Entities["Code Entity Space"]
        Skill["SKILL.md"]
        Evals["evals/evals.json"]
        Loop["scripts/run_loop.py"]
        Improve["scripts/improve_description.py"]
        Viewer["eval-viewer/generate_review.py"]
    end
    Intent --> Workflow
    Workflow --> Skill
    Criteria --> Evals
    Skill --> Loop
    Evals --> Loop
    Loop --> Viewer
    Review --> Improve
    Improve --> Skill
```
Sources: [plugins/skill-creator/skills/skill-creator/SKILL.md:10-28](), [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:1-6](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:1-7](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:7-36]()

### Skill Structure and Progressive Disclosure

A skill consists of a required `SKILL.md` and optional bundled resources such as `scripts/`, `references/`, and `assets/`. The guidance describes three loading levels: metadata, the skill body when the skill triggers, and bundled resources as needed. It recommends keeping `SKILL.md` under 500 lines and clearly directing readers to relevant resources. [plugins/skill-creator/skills/skill-creator/SKILL.md:71-99]()

The skill-creator frontmatter identifies the skill as `skill-creator` and describes the contexts in which it should be used, including creation, editing, evaluation, benchmarking, and description optimization. [plugins/skill-creator/skills/skill-creator/SKILL.md:1-4]()

Sources: [plugins/skill-creator/skills/skill-creator/SKILL.md:1-4](), [plugins/skill-creator/skills/skill-creator/SKILL.md:71-109]()

---

## Core Components and Data Flow

The provided scripts divide the work between defining eval inputs, running and tracking iterations, improving triggering descriptions, and aggregating benchmark outputs. The `run_loop.py` module imports `run_eval`, `improve_description`, `generate_html`, and `parse_skill_md`, connecting evaluation, description updates, report generation, and skill parsing. [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:18-21]()

### Key Data Structures

| Artifact | Role and documented fields |
|---|---|
| `evals/evals.json` | Defines a skill’s eval prompts. Each eval can include an `id`, `prompt`, human-readable `expected_output`, input `files`, and verifiable `expectations`. [plugins/skill-creator/skills/skill-creator/references/schemas.md:7-36]() |
| `history.json` | Records Improve-mode progression, including the current best version and per-iteration parent, pass rate, grading result, and best-version status. [plugins/skill-creator/skills/skill-creator/references/schemas.md:39-82]() |
| `grading.json` | Records graded expectations and evidence, summary counts, execution metrics, timing, claims, user notes, and optional eval feedback. [plugins/skill-creator/skills/skill-creator/references/schemas.md:86-159]() |
| `metrics.json` | Records execution metrics such as tool calls, steps, created files, errors, and output and transcript sizes. [plugins/skill-creator/skills/skill-creator/references/schemas.md:163-193]() |
| `timing.json` | Documents timing and token fields for a run, including executor and grader timestamps and durations. The schema notes that subagent task timing should be saved when the task completes. [plugins/skill-creator/skills/skill-creator/references/schemas.md:197-214]() |
| `benchmark.json` | Describes benchmark metadata and run records, including skill and model identifiers, eval IDs, configurations, run numbers, and results. [plugins/skill-creator/skills/skill-creator/references/schemas.md:219-247]() |

Sources: [plugins/skill-creator/skills/skill-creator/references/schemas.md:7-36](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:39-82](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:86-214](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:219-247]()

### Iterative Improvement Logic

`run_loop.py` exposes `split_eval_set` and `run_loop`. `split_eval_set` separates positive and negative trigger cases, shuffles each group using a seed, and allocates a holdout portion to the test set. `run_loop` parses the skill, selects either the supplied description override or the original description, and splits the eval set when `holdout > 0`. [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:24-45](), [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:47-75]()

For each iteration, `run_loop` evaluates the combined train and test queries in one `run_eval` call, then separates results back into train and test groups by query. It records pass/fail summaries and iteration history. If a `live_report_path` is supplied, it writes an HTML report generated by `generate_html`. [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:79-151]()

**Evaluation Loop: Natural Language Inputs to Code Entities**
```mermaid
sequenceDiagram
    participant User as "User"
    participant EvalSet as "eval_set"
    participant Loop as "run_loop"
    participant Split as "split_eval_set"
    participant Eval as "run_eval"
    participant Skill as "parse_skill_md"
    participant Improve as "improve_description"
    participant Report as "generate_html"

    User->>Loop: "Provide evals and skill path"
    Loop->>Skill: "parse_skill_md(skill_path)"
    Loop->>Split: "split_eval_set(eval_set, holdout)"
    Split-->>Loop: "train_set and test_set"
    Loop->>Eval: "run_eval(train_set + test_set)"
    Eval-->>Loop: "results"
    Loop->>Loop: "Separate results and append history"
    Loop->>Report: "generate_html(partial_output)"
    Loop->>Improve: "Improve description using evaluation feedback"
    Improve-->>Loop: "Updated description"
```
Sources: [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:18-21](), [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:24-45](), [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:47-75](), [plugins/skill-creator/skills/skill-creator/scripts/run_loop.py:79-151]()

The `improve_description` function identifies failed positive triggers and false triggers from eval results, summarizes train and optional test scores, and builds a prompt containing the current description, failure examples, attempt history, and skill content. It calls Claude through `_call_claude`, which runs `claude -p` with the prompt on stdin and can pass a model selection. [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:20-47](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:50-90](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:91-148]()

The description-improvement prompt aims to generalize from failures rather than enumerate individual queries. It recommends imperative phrasing, user-intent focus, and distinctive wording, and notes a hard limit of 1024 characters. [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:127-142]()

Sources: [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:20-47](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:50-148]()

---

## Benchmarking and Metrics

The benchmark aggregation utility reads run-level `grading.json` outputs, extracts metrics, and summarizes performance across configurations. Its documented input layouts include eval directories directly under the benchmark directory and a legacy layout under `runs/`. [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:1-35]()

### `aggregate_benchmark.py`

| Function | Responsibility |
|---|---|
| `calculate_stats(values)` | Calculates mean, sample standard deviation, minimum, and maximum; returns zero-valued statistics for an empty input list. [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:45-64]() |
| `load_run_results(benchmark_dir)` | Chooses a supported directory layout, discovers eval and configuration directories, reads run-level `grading.json`, and extracts pass rates, counts, timing, tool calls, tokens, errors, expectations, and notes. [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:67-173]() |
| `aggregate_results(results)` | Begins the aggregation stage, collecting configurations to produce run summaries and deltas as described in the function documentation. [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:176-184]() |

The loader supports dynamically discovered configuration directory names rather than requiring only fixed names such as `with_skill` and `without_skill`. It skips directories without `run-*` children and warns when grading files are missing or invalid. [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:100-124]()

Sources: [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:1-35](), [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:45-64](), [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:67-173](), [plugins/skill-creator/skills/skill-creator/scripts/aggregate_benchmark.py:176-184]()

---

## Post-hoc Analysis Guidance

The `analyzer.md` prompt defines a post-hoc analysis role for explaining why a winner in a blind comparison performed better and producing actionable suggestions for improving the loser. It instructs the analyzer to inspect the comparison result, both skills, and both execution transcripts; compare instruction following and execution patterns; and prioritize suggestions by impact. [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:1-8](), [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:21-85]()

Its specified JSON output includes a comparison summary, winner strengths, loser weaknesses, instruction-following scores and issues, prioritized improvement suggestions, and transcript insights. The guidance emphasizes specificity, causation, objectivity, and whether a proposed change generalizes beyond the particular eval. [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:87-165]()

Sources: [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:1-8](), [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:21-85](), [plugins/skill-creator/skills/skill-creator/agents/analyzer.md:87-165]()

---

## Best Practices for Skill Creation

The skill’s authoring guidance recommends the following practices:

1. **Capture intent before drafting.** Identify the skill’s purpose, trigger contexts, output format, and whether test cases are suitable. Ask about edge cases, input/output formats, success criteria, and dependencies before writing test prompts. [plugins/skill-creator/skills/skill-creator/SKILL.md:47-60]()
2. **Put triggering guidance in the description.** The description is the primary triggering mechanism; it should state both what the skill does and when to use it. The guidance recommends wording that counters undertriggering. [plugins/skill-creator/skills/skill-creator/SKILL.md:62-69]()
3. **Use progressive disclosure.** Keep the main skill instructions focused and point to supporting references when needed; the guidance recommends keeping `SKILL.md` under 500 lines. [plugins/skill-creator/skills/skill-creator/SKILL.md:86-109]()
4. **Use verifiable eval expectations where appropriate.** The eval schema supports explicit expectations alongside prompts and human-readable expected outcomes. The skill guidance recommends test cases particularly for objectively verifiable tasks, while leaving the decision to the user. [plugins/skill-creator/skills/skill-creator/references/schemas.md:12-36](), [plugins/skill-creator/skills/skill-creator/SKILL.md:51-54]()
5. **Avoid overfitting description revisions.** The description improver prompt asks for general categories of relevant and irrelevant intent rather than a growing list of individual queries. [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:127-140]()

Sources: [plugins/skill-creator/skills/skill-creator/SKILL.md:47-60](), [plugins/skill-creator/skills/skill-creator/SKILL.md:62-69](), [plugins/skill-creator/skills/skill-creator/SKILL.md:86-109](), [plugins/skill-creator/skills/skill-creator/references/schemas.md:12-36](), [plugins/skill-creator/skills/skill-creator/scripts/improve_description.py:127-140]()

---

