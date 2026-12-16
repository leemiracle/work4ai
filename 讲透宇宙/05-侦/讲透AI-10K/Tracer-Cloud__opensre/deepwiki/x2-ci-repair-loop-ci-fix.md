<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · extra page CI Repair Loop & CI Fix · fetched 2026-11-19 -->

# CI Repair Loop & CI Fix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/prompts/action/active_skill.py](core/agent_harness/prompts/action/active_skill.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/test_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/test_workflow.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/test_scheduling_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/test_scheduling_workflow.py)
- [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md](core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md)
- [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/test_delegating_github_ci_workflow.py](core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/test_delegating_github_ci_workflow.py)
- [core/agent_harness/task_plan/evidence.py](core/agent_harness/task_plan/evidence.py)
- [docs/integrations/code/github-security-fix.mdx](docs/integrations/code/github-security-fix.mdx)
- [docs/interactive-shell-action-policy.md](docs/interactive-shell-action-policy.md)
- [integrations/git/local.py](integrations/git/local.py)
- [integrations/github/tools/ci_fix/SKILL.md](integrations/github/tools/ci_fix/SKILL.md)
- [integrations/github/tools/ci_fix/context.py](integrations/github/tools/ci_fix/context.py)
- [integrations/github/tools/ci_fix/errors.py](integrations/github/tools/ci_fix/errors.py)
- [integrations/github/tools/ci_fix/runner.py](integrations/github/tools/ci_fix/runner.py)
- [integrations/github/tools/ci_fix/ship.py](integrations/github/tools/ci_fix/ship.py)
- [integrations/github/tools/ci_fix/tool.py](integrations/github/tools/ci_fix/tool.py)
- [integrations/github/tools/ci_fix/verification.py](integrations/github/tools/ci_fix/verification.py)
- [integrations/github/tools/ci_repair_demo/cleanup.py](integrations/github/tools/ci_repair_demo/cleanup.py)
- [integrations/github/tools/ci_repair_demo/seed.py](integrations/github/tools/ci_repair_demo/seed.py)
- [integrations/github/tools/ci_repair_demo/tool.py](integrations/github/tools/ci_repair_demo/tool.py)
- [integrations/github/tools/ci_repair_loop/models.py](integrations/github/tools/ci_repair_loop/models.py)
- [integrations/github/tools/ci_repair_loop/schedule.py](integrations/github/tools/ci_repair_loop/schedule.py)
- [integrations/github/tools/ci_repair_loop/seeded.py](integrations/github/tools/ci_repair_loop/seeded.py)
- [integrations/github/tools/ci_repair_loop/storage.py](integrations/github/tools/ci_repair_loop/storage.py)
- [integrations/github/tools/ci_repair_loop/supervisor.py](integrations/github/tools/ci_repair_loop/supervisor.py)
- [integrations/github/tools/ci_repair_loop/telemetry.py](integrations/github/tools/ci_repair_loop/telemetry.py)
- [integrations/github/tools/ci_repair_loop/tool.py](integrations/github/tools/ci_repair_loop/tool.py)
- [integrations/github/tools/ci_repair_loop/worker.py](integrations/github/tools/ci_repair_loop/worker.py)
- [integrations/github/tools/ci_repair_run/tool.py](integrations/github/tools/ci_repair_run/tool.py)
- [integrations/github/tools/security_fix/branches.py](integrations/github/tools/security_fix/branches.py)
- [integrations/github/tools/security_fix/context.py](integrations/github/tools/security_fix/context.py)
- [integrations/github/tools/security_fix/errors.py](integrations/github/tools/security_fix/errors.py)
- [integrations/github/tools/security_fix/runner.py](integrations/github/tools/security_fix/runner.py)
- [integrations/github/tools/security_fix/ship.py](integrations/github/tools/security_fix/ship.py)
- [integrations/github/tools/security_fix/tool.py](integrations/github/tools/security_fix/tool.py)
- [integrations/github/tools/workflow/models.py](integrations/github/tools/workflow/models.py)
- [tests/core/agent/prompts/test_skills_demo.py](tests/core/agent/prompts/test_skills_demo.py)
- [tests/core/agent_harness/task_plan/test_plan_advance_journey.py](tests/core/agent_harness/task_plan/test_plan_advance_journey.py)
- [tests/integrations/github/test_ci_repair_demo.py](tests/integrations/github/test_ci_repair_demo.py)
- [tests/integrations/github/test_ci_repair_loop.py](tests/integrations/github/test_ci_repair_loop.py)
- [tests/integrations/github/test_ci_repair_root_cause.py](tests/integrations/github/test_ci_repair_root_cause.py)
- [tests/integrations/github/test_run_ci_repair_demo.py](tests/integrations/github/test_run_ci_repair_demo.py)
- [tests/integrations/test_git_commit_identity.py](tests/integrations/test_git_commit_identity.py)
- [tests/integrations/test_git_push_denied_hint.py](tests/integrations/test_git_push_denied_hint.py)
- [tests/tools/test_github_ci_fix.py](tests/tools/test_github_ci_fix.py)
- [tests/tools/test_github_ci_fix_verification.py](tests/tools/test_github_ci_fix_verification.py)
- [tests/tools/test_github_security_fix.py](tests/tools/test_github_security_fix.py)

</details>



## Purpose and Scope

This page covers the architecture, implementation details, and workflow choreography of OpenSRE's automated GitHub CI remediation pipeline. The pipeline detects, analyzes, edits, verifies, and ships code fixes for failing GitHub Actions pull requests and branch builds. 

The subsystem spans several functional modules:
- **`ci_repair_loop`**: Bounded background repair loops, durable run identities, process supervision, leasing storage, and telemetry [integrations/github/tools/ci_repair_loop/worker.py:1](), [integrations/github/tools/ci_repair_loop/supervisor.py:1](), [integrations/github/tools/ci_repair_loop/storage.py:1]().
- **`ci_repair_demo`**: Automated seeding and cleanup of disposable private repositories and failing pull request scenarios [integrations/github/tools/ci_repair_demo/seed.py:1](), [integrations/github/tools/ci_repair_demo/cleanup.py:1]().
- **`ci_repair_run`**: Single-shot root-cause diagnosis for CI failures [integrations/github/tools/ci_repair_run/tool.py:1]().
- **`ci_fix`**: The core action tool, worktree isolation, coding agent runner, check verification polling, and branch shipping [integrations/github/tools/ci_fix/runner.py:1](), [integrations/github/tools/ci_fix/verification.py:1](), [integrations/github/tools/ci_fix/ship.py:1]().
- **`security_fix`**: Automated vulnerability remediation workflow [integrations/github/tools/security_fix/runner.py:1]().
- **`onboarding-github-ci`**: Specialized agent skills that orchestrate the interactive setup and execution of the CI repair suites [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1]().

Sources: [integrations/github/tools/ci_repair_loop/worker.py:1](), [integrations/github/tools/ci_repair_loop/supervisor.py:1](), [integrations/github/tools/ci_repair_loop/storage.py:1](), [integrations/github/tools/ci_repair_demo/seed.py:1](), [integrations/github/tools/ci_repair_demo/cleanup.py:1](), [integrations/github/tools/ci_repair_run/tool.py:1](), [integrations/github/tools/ci_fix/runner.py:1](), [integrations/github/tools/ci_fix/verification.py:1](), [integrations/github/tools/ci_fix/ship.py:1](), [integrations/github/tools/security_fix/runner.py:1](), [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1]()

---

## Durable CI Repair Loop (`ci_repair_loop`)

The CI repair loop provides ongoing execution monitoring for pull requests. It ensures that a single active repair run persists across process restarts, enforcing strict resource reservation and deadlines.

### Data Models & State Management

Each repair lifecycle is represented by `RepairRun`, tracked via `RepairStatus` (`queued`, `running`, `succeeded`, `failed`, `timed_out`, `cancelled`), and stored durably on disk [integrations/github/tools/ci_repair_loop/models.py:18-77]():

```
+-----------------------------------------------------------------+
|                         RepairStatus                            |
|  QUEUED --> RUNNING --> [SUCCEEDED | FAILED | TIMED_OUT | CANCELLED]
+-----------------------------------------------------------------+
```

- `RepairRun` maintains fields such as `id`, `owner`, `repo`, `actor`, `actor_id`, `deadline`, `pr_number`, `attempts`, `fast_checks`, `seeded_head`, `coding_agent`, and a monotonic `phase_seconds` dictionary [integrations/github/tools/ci_repair_loop/models.py:27-77]().
- `RepairStore` manages thread-safe JSON serialization protected by file locking (`.execution.lock`) to prevent split-brain execution across concurrent worker processes [tests/integrations/github/test_ci_repair_loop.py:68-83]().

Sources: [integrations/github/tools/ci_repair_loop/models.py:18-77](), [tests/integrations/github/test_ci_repair_loop.py:68-83]()

### Supervisor & Worker Architecture

The supervisor process (`integrations/github/tools/ci_repair_loop/supervisor.py`) polls scheduled tasks, claims repair runs via `RepairStore`, and spawns isolated worker subprocesses (`integrations/github/tools/ci_repair_loop/worker.py`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      Supervisor[""CI Repair Supervisor""]
      Worker[""Isolated Repair Worker""]
      Store[""Durable Execution Store""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      SuperviseMethod[""supervisor._supervise()""]
      RepairStoreMethod[""RepairStore.reserve()""]
      WorkerFn[""worker._repair()""]
      VerifyFn[""worker._verify_green()""]
    end

    Supervisor --> SuperviseMethod
    SuperviseMethod --> RepairStoreMethod
    SuperviseMethod --> WorkerFn
    WorkerFn --> VerifyFn
```

- `RepairStore.reserve()` enforces single-run invariants: if multiple threads or processes attempt to claim runs for different GitHub accounts or overlapping scopes, validation errors are raised [tests/integrations/github/test_ci_repair_loop.py:67-83]().
- `supervisor._supervise()` monitors worker execution against strict deadlines (e.g., 10-minute timeout budgets), issuing termination signals to worker trees if thresholds are breached [tests/integrations/github/test_ci_repair_loop.py:131-148]().
- `_verify_green()` checks PR status check rollups using `wait_for_pr_checks()` before marking an execution as successfully repaired [integrations/github/tools/ci_repair_loop/worker.py:110-147]().

Sources: [tests/integrations/github/test_ci_repair_loop.py:67-148](), [integrations/github/tools/ci_repair_loop/worker.py:110-147]()

---

## CI Repair Demo Seeding & Cleanup (`ci_repair_demo`)

To evaluate or onboard users without risking production codebases, OpenSRE includes a complete demo seeding and cleanup framework (`integrations/github/tools/ci_repair_demo/`).

### Seeding Workflow

The `seed_ci_repair_demo` tool creates or reuses a private demo repository (`opensre-ci-repair-demo-<suffix>`), commits a passing test suite on `main`, introduces a failing commit on `demo/failing-ci` (altering `calculator.py` subtraction logic), opens a pull request, and waits for GitHub Actions failure confirmation [integrations/github/tools/ci_repair_demo/seed.py:32-60], [integrations/github/tools/ci_repair_demo/tool.py:94-136]().

```
+-----------------------------------------------------------------+
|                    seed_ci_repair_demo                          |
|  1. Check/Create Private Repo (404-triggered)                   |
|  2. Commit Passing Base (calculator.py, test_calculator.py)     |
|  3. Commit Failing Delta (demo/failing-ci branch)               |
|  4. Open Pull Request & Wait for Actions Failure                |
+-----------------------------------------------------------------+
```

- `seed_demo()` checks repository existence and handles refusal exceptions (`DemoRefused`) when permissions or naming conventions are invalid [integrations/github/tools/ci_repair_demo/seed.py:117-156]().
- `finish_ci_repair_demo()` writes evidence bundles under `~/.opensre/demo-results/`, removes the associated scheduled task, and leaves the GitHub repository intact [integrations/github/tools/ci_repair_demo/tool.py:148-173]().

Sources: [integrations/github/tools/ci_repair_demo/seed.py:32-156](), [integrations/github/tools/ci_repair_demo/tool.py:94-173]()

---

## Root-Cause Analysis (`ci_repair_run`)

The `ci_repair_run` module provides root-cause investigation tools (`integrations/github/tools/ci_repair_run/tool.py`) that inspect failed GitHub Actions workflows, examine job log excerpts, and synthesize diagnostic summaries. It queries failing check annotations and parses stack traces without invoking full remediation loops.

Sources: [integrations/github/tools/ci_repair_run/tool.py:1]()

---

## CI Fix Engine, Verification & Shipping (`ci_fix`)

The `ci_fix` subsystem implements the core remediation engine used by both interactive shell users and background repair loops.

### Execution Flow & Verification Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      FixTool[""GitHub PR CI Fix Action Tool""]
      ContextGatherer[""Context Assembler""]
      CodingAgent[""Coding Agent Execution""]
      Verifier[""Check Poller & Verifier""]
      Shipper[""Branch Pusher""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      ToolFn[""fix_github_pr_ci()""]
      ContextFn[""gather_ci_fix_context()""]
      RunnerFn[""run_ci_fix()""]
      VerifyFn[""wait_for_pr_checks()""]
      ShipFn[""push_ci_fix()""]
    end

    FixTool --> ToolFn
    ToolFn --> ContextFn
    ContextFn --> RunnerFn
    RunnerFn --> VerifyFn
    VerifyFn --> ShipFn
```

- **Context Gathering**: `gather_ci_fix_context()` retrieves pull request metadata, head SHA, base branch, and failing checks (`FailingCheck` dataclass containing log excerpts and workflow run IDs) [integrations/github/tools/ci_fix/context.py:30-31](), [tests/tools/test_github_ci_fix.py:88-110]().
- **Noop Handling**: If an evaluated PR contains no failing checks, `fix_github_pr_ci` returns an early `noop` work outcome without invoking a coding agent [tests/tools/test_github_ci_fix.py:113-154]().
- **Worktree Isolation**: `create_branch_worktree()` establishes a isolated git workspace for agents to apply edits [integrations/github/tools/ci_fix/worktree.py:53]().
- **Verification**: `wait_for_pr_checks()` polls GitHub Actions check runs using configurable registration, settle, and poll intervals (`CheckState.PASSED`, `CheckState.FAILED`, `CheckState.TIMED_OUT`) [integrations/github/tools/ci_fix/verification.py:46-52]().
- **Shipping**: `push_ci_fix()` commits local changes and pushes to the PR branch head [integrations/github/tools/ci_fix/ship.py:40]().

Sources: [integrations/github/tools/ci_fix/context.py:30-31](), [integrations/github/tools/ci_fix/worktree.py:53](), [integrations/github/tools/ci_fix/verification.py:46-52](), [integrations/github/tools/ci_fix/ship.py:40](), [tests/tools/test_github_ci_fix.py:88-154]()

---

## Security Fix Subsystem (`security_fix`)

The `security_fix` package (`integrations/github/tools/security_fix/`) provides automated vulnerability remediation. It scans static analysis reports, CVE findings, or dependency alerts, isolates affected files in ephemeral worktrees, prompts coding agents to apply patches, and pushes secure updates via `push_security_fix` [integrations/github/tools/security_fix/runner.py:1](), [integrations/github/tools/security_fix/tool.py:1](), [integrations/github/tools/security_fix/ship.py:1]().

Sources: [integrations/github/tools/security_fix/runner.py:1](), [integrations/github/tools/security_fix/tool.py:1](), [integrations/github/tools/security_fix/ship.py:1]()

---

## Onboarding GitHub CI Skills (`onboarding-github-ci`)

The skills system drives agentic interactions during user onboarding. Located under `core/agent_harness/prompts/skills/onboarding-github-ci/`, three specialized child skills orchestrate the CI repair workflow [tests/core/agent/prompts/test_skills_demo.py:35-54]():

| Skill Name | Directory Prefix | Purpose |
| :--- | :--- | :--- |
| `analyzing-github-ci-performance` | `a-analyzing-github-ci-performance/` | Computes 30-day CI metrics tables, failure rates, and developer wait times [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md:1-22](). |
| `scheduling-github-ci-repairs` | `b-scheduling-github-ci-repairs/` | Sets up ongoing background monitoring of open PRs and configures local repair loops [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md:1-22](). |
| `delegating-github-ci-repairs` | `c-delegating-github-ci-repairs/` | Prepares hosted gateways and delegates bounded remote CI repairs to OpenSRE Cloud [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1-19](). |

- Each skill enforces explicit task progression via `update_plan` tool calls rather than brittle text headers [tests/core/agent/prompts/test_skills_demo.py:141-159]().
- Tests ensure that master menus route correctly to child skills without bypassing prerequisite checks [tests/core/agent/prompts/test_skills_demo.py:46-90]().

Sources: [tests/core/agent/prompts/test_skills_demo.py:35-159](), [core/agent_harness/prompts/skills/onboarding-github-ci/a-analyzing-github-ci-performance/SKILL.md:1-22](), [core/agent_harness/prompts/skills/onboarding-github-ci/b-scheduling-github-ci-repairs/SKILL.md:1-22](), [core/agent_harness/prompts/skills/onboarding-github-ci/c-delegating-github-ci-repairs/SKILL.md:1-19]()

---

