<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · extra page OSWorld-V2 Task Analysis and Trajectory Skills · fetched 2026-11-13 -->

# OSWorld-V2 Task Analysis and Trajectory Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/prompts/analyze-single-task.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/prompts/analyze-single-task.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/task-check-report.schema.json](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-task/task-check-report.schema.json)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/SKILL.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-full-run.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-full-run.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-single-traj.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/analyze-traj/prompts/analyze-single-traj.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/cua-harness.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/cua-harness.md)

</details>



This section documents the specialized skill sets integrated into the `OSWorldv2-harness` for both **Claude Code** and **Codex** agents. These skills facilitate automated validation of benchmark tasks and deep-dive analysis of agent trajectories to identify failure modes and strategy patterns.

## Overview of Skills Architecture

The harness provides two primary skill categories located in the `.claude/skills/` and `.codex/skills/` directories of the `OSWorld-V2` evaluation suite. These skills are designed to be used by LLM-based agents to perform meta-analysis on the benchmark itself or on the results of an evaluation run.

### Task Analysis Workflow (analyze-task)

The `analyze-task` skill is responsible for verifying the integrity of OSWorld tasks before or after execution. It focuses on feasibility (can the task be solved?) and evaluator correctness (does the scoring function work?).

**Natural Language to Code Entity Space: Task Analysis**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Is this task solvable?'"]
        Eval["'Is the evaluator buggy?'"]
    end

    subgraph "Code Entity Space"
        SKILL[".claude/skills/analyze-task/SKILL.md"]
        Prompt["prompts/analyze-single-task.md"]
        Schema["task-check-report.schema.json"]
        TaskClass["evaluation_examples/task_class/task_ID.py"]
        
        SKILL -->|Orchestrates| Prompt
        Prompt -->|Inspects| TaskClass
        Prompt -->|Validates Against| Schema
    end

    Task -.-> SKILL
    Eval -.-> SKILL
```

**Key Components:**
*   **Parallel Execution**: If multiple tasks are provided, the skill instructs the agent to use subagents to analyze them in parallel, saving reports under `check/<task_id>/` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md:8-10]().
*   **Feasibility Check**: Agents must reconstruct the "Agent-Visible Context," including downloaded files, launched apps, and environment modifications, to judge if the instruction is solvable [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:21-39]().
*   **Evaluator Validation**: Agents are required to generate test cases for the `evaluate` function, ensuring at least one case gets a full score and "doing nothing" results in zero [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:44-55]().
*   **Structured Reporting**: The skill enforces a strict JSON schema for machine readability and a Markdown format for human review [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json:1-11]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/SKILL.md:1-11](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/prompts/analyze-single-task.md:1-93](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-task/task-check-report.schema.json:1-268]()

---

## Trajectory Analysis (analyze-traj)

The `analyze-traj` skill processes the artifacts produced during a harness run to derive actionable insights into agent performance.

### Data Flow: From Trajectory to Insight

```mermaid
graph LR
    subgraph "Artifact Space"
        TRAJ["traj.jsonl"]
        LOGS["eval.log / setup.log"]
        IMG["step_*.png"]
        RES["result.json"]
    end

    subgraph "Skill Processing"
        Single["analyze-single-traj.md"]
        Full["analyze-full-run.md"]
    end

    subgraph "Output Space"
        TaskRep["analysis_task_ID.md"]
        RunRep["analysis_report.md"]
    end

    TRAJ & LOGS & IMG & RES --> Single
    Single --> TaskRep
    TaskRep --> Full
    Full --> RunRep
```

### Single Trajectory Analysis
The `analyze-single-traj.md` prompt guides the agent to:
1.  **Reconstruct Strategy**: Group `traj.jsonl` steps into logical phases rather than listing every click [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:77-80]().
2.  **Identify Failure Modes**: Distinguish between strategy errors, implementation bugs, and environment mismatches [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:86-90]().
3.  **Partial Reward Analysis**: Extract partial reward definitions from the task's Python class and map agent progress against them [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:94-97]().

### Full Run Synthesis
The `analyze-full-run.md` prompt aggregates individual task reports into a comprehensive `analysis_report.md`. It generates:
*   **Error Taxonomy**: Categories derived from actual task failures rather than generic labels [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:36-42]().
*   **Code vs GUI Comparison**: Analysis of which strategy (CLI tools vs. GUI interaction) proved more effective for specific task domains [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:49-53]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/SKILL.md:1-13](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-single-traj.md:1-112](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/analyze-traj/prompts/analyze-full-run.md:1-73]()

---

## CUA-Harness Reference Integration

The `cua-harness.md` reference provides the technical constraints and setup procedures required for the hybrid GUI+CLI experiments. This document is used by agents during the `setup-osworld` skill to ensure environment parity.

### Environment Constraints
*   **Release Alignment**: Must use release `osworld-v2-2026.06.24` for all core components [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:18-23]().
*   **Disk Configuration**: Requires a 120GB resized Docker QCOW2 image (`osworld-v2-ubuntu-x86-120G.qcow2`) to accommodate heavy runtime assets like Claude Code [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:49-59]().
*   **Runtime Assets**: Specifically checks for the presence of the `computer_mcp` server and `claudecode_patches` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:24-31]().

### Required Environment Variables
The reference document specifies mandatory variables that the agent must request from the user, including `AIHUB_ANTHROPIC_BASE_URL`, `LITELLM_API_KEY`, and image proxy templates [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:71-81]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/cua-harness.md:1-115]()

---

