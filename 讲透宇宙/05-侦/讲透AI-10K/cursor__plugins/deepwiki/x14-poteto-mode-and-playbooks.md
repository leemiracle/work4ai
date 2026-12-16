<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page poteto-mode and Playbooks · fetched 2026-11-19 -->

# poteto-mode and Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.mjs](harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.mjs)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/check-plan.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/github.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.test.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.test.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/policy.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/types.ts](harness/pstack/claude-code/skills/poteto-mode/scripts/watch-pr/types.ts)
- [harness/pstack/claude-code/skills/poteto-mode/scripts/worktree-audit.sh](harness/pstack/claude-code/skills/poteto-mode/scripts/worktree-audit.sh)
- [pstack/skills/benchmark-checklist/SKILL.md](pstack/skills/benchmark-checklist/SKILL.md)
- [pstack/skills/how/references/explorer-prompt.md](pstack/skills/how/references/explorer-prompt.md)
- [pstack/skills/poteto-mode/playbooks/authoring-a-skill.md](pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)
- [pstack/skills/poteto-mode/playbooks/autonomous-run.md](pstack/skills/poteto-mode/playbooks/autonomous-run.md)
- [pstack/skills/poteto-mode/playbooks/autopilot-full.md](pstack/skills/poteto-mode/playbooks/autopilot-full.md)
- [pstack/skills/poteto-mode/playbooks/autopilot-stack.md](pstack/skills/poteto-mode/playbooks/autopilot-stack.md)
- [pstack/skills/poteto-mode/playbooks/babysit.md](pstack/skills/poteto-mode/playbooks/babysit.md)
- [pstack/skills/poteto-mode/playbooks/bug-fix.md](pstack/skills/poteto-mode/playbooks/bug-fix.md)
- [pstack/skills/poteto-mode/playbooks/eval.md](pstack/skills/poteto-mode/playbooks/eval.md)
- [pstack/skills/poteto-mode/playbooks/feature.md](pstack/skills/poteto-mode/playbooks/feature.md)
- [pstack/skills/poteto-mode/playbooks/hillclimb.md](pstack/skills/poteto-mode/playbooks/hillclimb.md)
- [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md](pstack/skills/poteto-mode/playbooks/multi-phase-plan.md)
- [pstack/skills/poteto-mode/playbooks/opening-a-pr.md](pstack/skills/poteto-mode/playbooks/opening-a-pr.md)
- [pstack/skills/poteto-mode/playbooks/perf-issue.md](pstack/skills/poteto-mode/playbooks/perf-issue.md)
- [pstack/skills/poteto-mode/playbooks/refactoring.md](pstack/skills/poteto-mode/playbooks/refactoring.md)
- [pstack/skills/poteto-mode/playbooks/runtime-forensics.md](pstack/skills/poteto-mode/playbooks/runtime-forensics.md)
- [pstack/skills/poteto-mode/playbooks/session-pickup.md](pstack/skills/poteto-mode/playbooks/session-pickup.md)
- [pstack/skills/poteto-mode/playbooks/trace-forensics.md](pstack/skills/poteto-mode/playbooks/trace-forensics.md)
- [pstack/skills/poteto-mode/playbooks/worktree-cleanup.md](pstack/skills/poteto-mode/playbooks/worktree-cleanup.md)
- [pstack/skills/poteto-mode/scripts/check-plan.mjs](pstack/skills/poteto-mode/scripts/check-plan.mjs)
- [pstack/skills/poteto-mode/scripts/check-plan.test.ts](pstack/skills/poteto-mode/scripts/check-plan.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/fakes.test-helper.ts](pstack/skills/poteto-mode/scripts/watch-pr/fakes.test-helper.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/github.test.ts](pstack/skills/poteto-mode/scripts/watch-pr/github.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/github.ts](pstack/skills/poteto-mode/scripts/watch-pr/github.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/policy.test.ts](pstack/skills/poteto-mode/scripts/watch-pr/policy.test.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/policy.ts](pstack/skills/poteto-mode/scripts/watch-pr/policy.ts)
- [pstack/skills/poteto-mode/scripts/watch-pr/types.ts](pstack/skills/poteto-mode/scripts/watch-pr/types.ts)
- [pstack/skills/poteto-mode/scripts/worktree-audit.sh](pstack/skills/poteto-mode/scripts/worktree-audit.sh)
- [pstack/skills/principle-encode-lessons-in-structure/SKILL.md](pstack/skills/principle-encode-lessons-in-structure/SKILL.md)
- [pstack/skills/principle-exhaust-the-design-space/SKILL.md](pstack/skills/principle-exhaust-the-design-space/SKILL.md)
- [pstack/skills/principle-explain-the-number/SKILL.md](pstack/skills/principle-explain-the-number/SKILL.md)
- [pstack/skills/principle-guard-the-context-window/SKILL.md](pstack/skills/principle-guard-the-context-window/SKILL.md)
- [pstack/skills/principle-laziness-protocol/SKILL.md](pstack/skills/principle-laziness-protocol/SKILL.md)
- [pstack/skills/technical-writing/SKILL.md](pstack/skills/technical-writing/SKILL.md)
- [pstack/skills/why/references/sources/code-archaeology.md](pstack/skills/why/references/sources/code-archaeology.md)
- [pstack/skills/why/references/sources/databricks.md](pstack/skills/why/references/sources/databricks.md)
- [pstack/skills/why/references/sources/incident-postmortem.md](pstack/skills/why/references/sources/incident-postmortem.md)
- [pstack/skills/why/references/sources/sentry.md](pstack/skills/why/references/sources/sentry.md)
- [pstack/skills/why/references/sources/slack.md](pstack/skills/why/references/sources/slack.md)

</details>



`poteto-mode` is the primary orchestrator skill within the `pstack` plugin (`pstack/skills/poteto-mode/SKILL.md`). It defines a high-rigor agentic style characterized by concise communication, deliberate subagent delegation, and strict adherence to a Principles Index [pstack/skills/poteto-mode/SKILL.md:1-11](). It functions as a meta-skill that classifies user requests and routes them into specialized execution strategies known as **Playbooks**.

---

## 1. Orchestration Architecture & Task Initialization

`poteto-mode` operates as a lead agent managing the task lifecycle, avoiding verbose low-value prose and enforcing verifiable technical outcomes [pstack/skills/poteto-mode/SKILL.md:3-11]().

### Task Initialization and Execution Flow
Every multi-step task follows a strict initialization sequence:
1. **Principle Grounding**: The agent starts with a todolist where the first item reads the Principles section in full [pstack/skills/poteto-mode/SKILL.md:15-16]().
2. **Playbook Selection**: The agent identifies the task type and invokes the corresponding playbook script or file [pstack/skills/poteto-mode/SKILL.md:19-32]().
3. **Subagent Delegation**: Complex implementation or exploration is delegated to subagents using model routing [pstack/README.md:30-31]().
4. **Verification**: Work is verified on the matching surface (CLI, UI, etc.) using specific control skills like `control-cli` or `control-ui` [pstack/skills/poteto-mode/SKILL.md:30-32]().

### Subagent Architecture
The system uses a hierarchical delegation model where the lead agent invokes the `Task` tool to spawn subagents [pstack/skills/how/SKILL.md:36]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Lead Agent** | Orchestrates playbooks, performs final review, and manages user interaction. | `poteto-mode` (`pstack/skills/poteto-mode/SKILL.md`) [pstack/skills/poteto-mode/SKILL.md:2-9]() |
| **Worker Agent** | Executes specific file edits or perf attempts; configured per playbook. | Subagent (`grok-4.7-xhigh-fast`) (`pstack/skills/poteto-mode/playbooks/feature.md`) [pstack/skills/poteto-mode/playbooks/feature.md:12-13]() |
| **Specialized Skills** | Analytical engines invoked by the lead (e.g., `how`, `architect`, `why`, `interrogate`). | `pstack/skills/*` (`pstack/README.md`) [pstack/README.md:97-98]() |

**Diagram: Orchestration Data Flow (Natural Language to Code Entity Space)**
```mermaid
graph TD
    User["UserPrompt"] --> Poteto["poteto-mode (pstack/skills/poteto-mode/SKILL.md)"]
    Poteto --> Classifier{"TaskClassification"}
    
    subgraph PlaybookSpace ["Playbook Execution (pstack/skills/poteto-mode/playbooks/)"]
        Classifier --> BugFix["bug-fix.md"]
        Classifier --> Feature["feature.md"]
        Classifier --> Refactor["refactoring.md"]
        Classifier --> Hillclimb["hillclimb.md"]
    end
    
    subgraph ToolSpace ["Subagent & Skill Invocation"]
        BugFix --> Subagent["Subagent (grok-4.7-xhigh-fast)"]
        Feature --> Architect["architect (pstack/skills/architect/SKILL.md)"]
        Refactor --> How["how (pstack/skills/how/SKILL.md)"]
        Hillclimb --> Why["why (pstack/skills/why/SKILL.md)"]
    end
    
    Subagent --> Verifier["control-cli / control-ui"]
    Verifier --> Final["poteto-mode: Final Reply"]
```
Sources: [pstack/skills/poteto-mode/SKILL.md:15-32](), [pstack/skills/poteto-mode/playbooks/feature.md:12-13](), [pstack/README.md:30-31](), [pstack/skills/how/SKILL.md:15-16]()

---

## 2. Comprehensive Playbook Catalog

Playbooks are structured markdown files providing step-by-step instructions for specific engineering scenarios. They enforce the `sequence-verifiable-units` principle, ensuring every change is justified by evidence and verified before completion [pstack/skills/poteto-mode/playbooks/feature.md:15-16]().

### Bug Fix (`bug-fix.md`)
Focuses on scientific reproduction and binary-searching root causes. Every shipped line traces to runtime evidence [pstack/skills/poteto-mode/playbooks/bug-fix.md:3-5]().
* **Key Step**: Reproduce it yourself on the matching surface via the control skill; do not hand the repro to the user [pstack/skills/poteto-mode/playbooks/bug-fix.md:7-8]().
* **Execution**: Binary-search the cause, plan the fix (with `architect` if cross-boundary), delegate implementation using the configured bug-fix model (`grok-4.7-xhigh-fast`), and verify on the same surface [pstack/skills/poteto-mode/playbooks/bug-fix.md:8-10]().

Sources: [pstack/skills/poteto-mode/playbooks/bug-fix.md:1-15]()

### Feature (`feature.md`)
Standard workflow for adding new capabilities. You own the design, plan, review, and verify while delegating implementation [pstack/skills/poteto-mode/playbooks/feature.md:1-3]().
* **Key Step**: Run `how` over the affected subsystem, run `architect` for parallel design exploration, and write a throughput checkpoint [pstack/skills/poteto-mode/playbooks/feature.md:5-7]().
* **Delegation**: Delegate to subagents using `grok-4.7-xhigh-fast` or via the `arena` skill when alternatives exist [pstack/skills/poteto-mode/playbooks/feature.md:12-13]().

Sources: [pstack/skills/poteto-mode/playbooks/feature.md:1-21]()

### Refactoring (`refactoring.md`)
Structural changes without behavior changes. The structure changes, the behavior does not [pstack/skills/poteto-mode/playbooks/refactoring.md:1-3]().
* **Key Step**: Pin the behavior contract first with a characterization test or equivalence harness before moving structure [pstack/skills/poteto-mode/playbooks/refactoring.md:7-8]().
* **Success Metric**: Must reduce reader load (`principle-minimize-reader-load`) [pstack/skills/poteto-mode/playbooks/refactoring.md:13-14]().

Sources: [pstack/skills/poteto-mode/playbooks/refactoring.md:1-16]()

### Perf Issue (`perf-issue.md`)
Measurement-driven optimization where you own the measurement story [pstack/skills/poteto-mode/playbooks/perf-issue.md:1-3]().
* **Key Step**: Capture a baseline trace via a control skill, generate hypotheses from performance mantras (Don't do it, Do it but don't do it again, Do it less, Do it later, Do it when they're not looking, Do it concurrently, Do it cheaper), and tie every fix to a measurement [pstack/skills/poteto-mode/playbooks/perf-issue.md:5-15]().

Sources: [pstack/skills/poteto-mode/playbooks/perf-issue.md:1-25]()

### Prototype (`prototype.md`)
Speed-oriented exploration for empirical forks or UI layouts. A throwaway instrument where speed over polish and code quality do not matter [pstack/skills/poteto-mode/playbooks/prototype.md:1-5]().
* **Key Step**: Build throwaway code in an isolated scratch directory, test variations behind a switcher, and hand the chosen direction to `Feature` or `architect` [pstack/skills/poteto-mode/playbooks/prototype.md:7-13]().

Sources: [pstack/README.md:53-77]()

### Investigation
Read-only requests answering "how does X work?" using `how` and `why` skills [pstack/skills/poteto-mode/SKILL.md:20-21]().

Sources: [pstack/README.md:53-77]()

### Autonomous Run (`autonomous-run.md`)
Defines an exit condition (tests green, repro fixed, etc.) and drives toward it without stopping, utilizing `/loop` and self-correcting drift [pstack/skills/poteto-mode/playbooks/autonomous-run.md:1-11]().

Sources: [pstack/skills/poteto-mode/playbooks/autonomous-run.md:1-13]()

### Session Pickup (`session-pickup.md`)
Resumes work from a prior agent's transcript (`agent-transcripts/`) or branch, reconstructing operational state without re-running prior work [pstack/skills/poteto-mode/playbooks/session-pickup.md:1-9]().

Sources: [pstack/README.md:53-77]()

### Trace Forensics & Runtime Forensics
Diagnosing captured profiling artifacts or investigating live symptoms (leaks, spins) via runtime instrumentation [pstack/README.md:59-61]().

Sources: [pstack/README.md:53-77]()

### Eval
Testing how a skill or prompt change affects agent behavior in a blinded evaluation setup [pstack/README.md:66-67]().

Sources: [pstack/README.md:53-77]()

### Opening a PR (`opening-a-pr.md`)
Invoked at the end of every code-changing playbook.
* **Key Steps**: Work from a git worktree off main, run `/deslop` and `/no-comments`, write conventional commit messages (`type(scope): subject`), use structured PR sections (`## Why`, `## What changed`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`), and resolve the forge (`origin pr` or `gh`) [pstack/skills/poteto-mode/playbooks/opening-a-pr.md:1-31]().

Sources: [pstack/skills/poteto-mode/playbooks/opening-a-pr.md:1-34]()

### Authoring a Skill (`authoring-a-skill.md`)
Writing or editing a `SKILL.md` file using the `create-skill` skill [pstack/skills/poteto-mode/SKILL.md:26-27]().

Sources: [pstack/README.md:53-77]()

### Multi-Phase Plan (`multi-phase-plan.md`)
Orchestrating large changes spanning many files and phases. The plan is a deliverable checked by `check-plan.mjs` and verified through swarm lanes [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-16]().

Sources: [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-58]()

### Pause Safely
Suspending in-flight work cleanly so it can be resumed later [pstack/README.md:74-75]().

Sources: [pstack/README.md:53-77]()

### Hillclimb (`hillclimb.md`)
Sustained, iterative improvement of a measurable metric against a target using a `decision.tsv` log and single-change iterations [pstack/skills/poteto-mode/playbooks/hillclimb.md:1-21]().

Sources: [pstack/skills/poteto-mode/playbooks/hillclimb.md:1-21]()

### Babysit (`babysit.md`)
Driving a PR or stack to merge-ready by handling CI checks, review comments, and rebases [pstack/README.md:67-68]().

Sources: [pstack/README.md:53-77]()

### Shipping (`shipping.md`)
Independently verifying a green stack, then landing the contiguous verified run [pstack/README.md:68-69]().

Sources: [pstack/README.md:53-77]()

### Orchestrate (`orchestrate.md`)
Standing project management for multi-day tasks and fleets of subagents [pstack/README.md:70-71]().

Sources: [pstack/README.md:53-77]()

### Autopilot Full & Autopilot Stack (`autopilot-full.md`, `autopilot-stack.md`)
Running independent PRs to merge (`autopilot-full`) or building linear verified base-branch stacks for operator review (`autopilot-stack`) [pstack/skills/poteto-mode/playbooks/autopilot-full.md:1-25](), [pstack/skills/poteto-mode/playbooks/autopilot-stack.md:1-8]().

Sources: [pstack/skills/poteto-mode/playbooks/autopilot-full.md:1-25](), [pstack/skills/poteto-mode/playbooks/autopilot-stack.md:1-8]()

### Worktree Cleanup (`worktree-cleanup.md`)
Reclaiming disk space by pruning merged/abandoned worktrees and stale simulators [pstack/README.md:76-77]().

Sources: [pstack/README.md:53-77]()

---

## 3. Plan Validation (`check-plan.mjs`)

For plans generated via `multi-phase-plan.md`, the repository includes a validation script `pstack/skills/poteto-mode/scripts/check-plan.mjs`.

### Validation Workflow
1. **Script Execution**: Invoked as `node pstack/skills/poteto-mode/scripts/check-plan.mjs <plan.md>` [pstack/skills/poteto-mode/scripts/check-plan.mjs:31-35]().
2. **Rule Enforcement**: The script parses markdown files, checks heading structures, enforces sub-blocks (`Depends on.`, `Files.`, `Build.`, `You see.`, `Verify, unit.`, `Verify, live.`, `Verify, perf.`, `Review gate.`, `Merge.`), checks required text markers, and flags curly quotes, long dashes, or mid-sentence colons [pstack/skills/poteto-mode/scripts/check-plan.mjs:5-154]().
3. **Correction**: The agent must fix every line printed by `check-plan.mjs` before handing the plan back to the operator, embodying the `encode-lessons-in-structure` principle [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:10-11]().

**Diagram: Plan Authoring and Validation Lifecycle (Natural Language to Code Entity Space)**
```mermaid
graph TD
    PlanDraft["MultiPhasePlan (playbooks/multi-phase-plan.md)"] --> ScriptRun["checkPlanScript (pstack/skills/poteto-mode/scripts/check-plan.mjs)"]
    ScriptRun --> ValidationCheck{"ValidationPassed"}
    ValidationCheck -- "No" --> FixErrors["Fix Heading / Verification Blocks"]
    FixErrors --> ScriptRun
    ValidationCheck -- "Yes" --> OperatorGo["Hand back to Operator for Go"]
    OperatorGo --> Autopilot["Autopilot Execution (playbooks/autopilot-full.md / playbooks/autopilot-stack.md)"]
```
Sources: [pstack/skills/poteto-mode/playbooks/multi-phase-plan.md:1-12](), [pstack/skills/poteto-mode/scripts/check-plan.mjs:1-155]()

---

## 4. Worktree Audit and Management Scripts (`worktree-audit.sh`)

To support multi-branch and multi-PR agent operations without accumulating stale state, `pstack` provides `pstack/skills/poteto-mode/scripts/worktree-audit.sh`.

### Audit Workflow and Bucketing
1. **Read-Only Inspection**: Evaluates all git worktrees in a repository by size, age, commit timestamp, merge status against a base ref (`origin/HEAD`, `origin/main`, etc.), uncommitted WIP or scratch files, remote tracking branch state, associated PR state, and recent agent chat transcripts under `~/.cursor/projects/` [pstack/skills/poteto-mode/scripts/worktree-audit.sh:1-128]().
2. **Bucket Classification**: Classifies each worktree into actionable buckets (`hold-wip`, `hold-open-pr`, `verify-recent-chat`, `safe`, `review`) to guide human-gated pruning [pstack/skills/poteto-mode/scripts/worktree-audit.sh:122-128]().

Sources: [pstack/skills/poteto-mode/scripts/worktree-audit.sh:1-134]()

---

## 5. Watch-PR Scripts and Policy Architecture

The `pstack/skills/poteto-mode/scripts/watch-pr/` module provides automated PR monitoring and compliance checking.

### Key Components
* `policy.ts`: Implements rules for PR readiness, CI status checks, review approval requirements, and merge readiness gating.
* `github.ts`: Interfaces with GitHub CLI (`gh`) and Origin tools to fetch PR details, check check-runs, and inspect review statuses.
* `types.ts`: TypeScript type definitions for PR objects, watch states, and policy verdicts.
* Test files (`policy.test.ts`, `github.test.ts`) ensure policy compliance under simulated CI failures and review states.

Sources: [pstack/skills/poteto-mode/scripts/watch-pr/policy.ts](), [pstack/skills/poteto-mode/scripts/watch-pr/github.ts]()

---

## 6. Model Configuration and Interrogate Integration

The `setup-pstack` skill configures models for specific roles within the orchestrator [pstack/skills/setup-pstack/SKILL.md:2-4](). Configuration is stored in `~/.cursor/rules/pstack-models.mdc` [pstack/skills/setup-pstack/SKILL.md:28-31]().

| Role Label | Purpose | Default Model(s) |
| :--- | :--- | :--- |
| `feature`, `refactoring` | Mechanical implementation | `grok-4.7-xhigh-fast` [pstack/skills/setup-pstack/SKILL.md:39]() |
| `bug-fix`, `perf-issue` | High-precision fixes | `grok-4.7-xhigh-fast` [pstack/skills/setup-pstack/SKILL.md:40-41]() |
| `judgment and prose` | Writing replies and verdicts | `claude-fable-5-thinking-max` [pstack/skills/setup-pstack/SKILL.md:43]() |
| `how critics` | Parallel architectural review | Panel: Fable, Sol, Grok, Opus [pstack/skills/setup-pstack/SKILL.md:47]() |
| `architect runners` | Design bakeoffs in Arena | Panel: Fable, Sol, Grok, Opus [pstack/skills/setup-pstack/SKILL.md:55]() |

Sources: [pstack/skills/setup-pstack/SKILL.md:8-10](), [pstack/skills/setup-pstack/SKILL.md:30-57]()

---

