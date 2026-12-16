<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 3 Command-Line Interface · fetched 2026-11-24 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)

</details>



The Command-Line Interface (CLI) layer of Harness² provides the entrypoints and shared plumbing required to orchestrate recursive agent harnessing sweeps, provision and check environments, and execute post-run judging and reporting. The CLI components translate user-facing flags into concrete benchmark adapters, schedule parallel or sequential execution modes, and maintain consistent on-disk conventions for logs, libraries, and summaries [harness2/cli/_common.py:15-19]().

For a high-level view, the CLI is structured around shared argument parsing and adapter factories defined in `harness2/cli/_common.py`, which feed specialized operational scripts and entrypoints such as `harness2.cli.judge` [harness2/cli/judge.py:15-31]().

Sources: [harness2/cli/__init__.py:1-15](), [harness2/cli/_common.py:15-19](), [harness2/cli/judge.py:15-31]()

---

## Shared CLI Plumbing and Conventions

The shared CLI infrastructure [harness2/cli/_common.py:15-19]() standardizes how benchmarks, substrates, and run identities are configured across all `harness2-*` commands. 

Key helpers provided in `harness2/cli/_common.py`:
- **Adapter Construction**: `make_adapter(bench, subset, substrate, split_file)` instantiates the correct benchmark adapter (`WbAdapter`, `JobBenchAdapter`, or `LabAdapter`) based on user flags [harness2/cli/_common.py:45-68]().
- **On-Disk Paths**: `runs_root_for()` and `library_root_for()` establish the canonical directory structures for scheduler state and experience libraries [harness2/cli/_common.py:70-88]().
- **Argument Parsers**: Reusable argument groups like `add_cell_args()` and `add_run_identity_args()` enforce uniform choices for benchmarks (`jb`, `wb`, `lab`), substrates (`oc`, `cx`), subsets (`office`, `web`, `code`), scaling factors (`--k`), and execution modes (`--mode`) [harness2/cli/_common.py:97-125]().

Diagram: CLI Shared Plumbing & Adapter Factory Architecture
```mermaid
graph TD
    CLIArgs["User CLI Arguments"] --> CommonPlumbing["harness2/cli/_common.py"]
    CommonPlumbing --> MakeAdapter["make_adapter()"]
    CommonPlumbing --> RunRoot["runs_root_for()"]
    CommonPlumbing --> LibRoot["library_root_for()"]
    
    MakeAdapter --> JobBenchAdapter["JobBenchAdapter"]
    MakeAdapter --> WbAdapter["WbAdapter"]
    MakeAdapter --> LabAdapter["LabAdapter"]
```
Sources: [harness2/cli/_common.py:45-125]()

---

## Command Execution & Judging Plumbing

CLI execution flows rely on core namespaces and runner schedulers to handle tasks, resumption, and scoring. For instance, evaluation results are gathered through `judge_selections()` and written via `judge.write()` [harness2/core/judge.py:103-171]().

Diagram: Natural Language Space to Code Entity Space for Judging
```mermaid
graph TD
    UserCommand["harness2-judge CLI"] --> MainFunc["harness2.cli.judge.main()"]
    MainFunc --> CollectSelections["collect_selections()"]
    MainFunc --> JudgeSelections["harness2.core.judge.judge_selections()"]
    JudgeSelections --> JudgeOne["harness2.core.judge.judge_one()"]
    JudgeOne --> ScoreAdapter["BenchmarkAdapter.score()"]
    JudgeOne --> ScoredClass["harness2.core.judge.Scored"]
    ScoredClass --> WriteCache["harness2.core.judge.write()"]
```
Sources: [harness2/core/judge.py:67-171](), [harness2/cli/judge.py:114-155]()

---

## Command Categories and Child Pages

The Harness² CLI operations are partitioned into distinct functional domains managed by dedicated child pages:

### Run, Sweep, and Bridge Commands
Orchestration of recursive agent harnesses across benchmark suites via sweep runners and bridge modules. 
- For details, see [Run, Sweep and Bridge Commands](#3.1).

### Setup and Check Commands
Environment provisioning, dependency verification, and preflight health checks via entrypoints like `harness2-setup` and `harness2-check`.
- For details, see [Setup and Check Commands](#3.2).

### Judge and Report Commands
Evaluation of completed rollouts and generation of aggregated performance metrics via `harness2-judge` and `harness2-report`.
- For details, see [Judge and Report Commands](#3.3).

Sources: [harness2/cli/_common.py:15-144](), [harness2/core/judge.py:103-171]()

---

