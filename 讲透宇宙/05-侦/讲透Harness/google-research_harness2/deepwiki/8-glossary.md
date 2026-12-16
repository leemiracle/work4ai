<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/cli/judge.py](harness2/cli/judge.py)
- [harness2/core/judge.py](harness2/core/judge.py)
- [harness2/core/recursion.py](harness2/core/recursion.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_baseline_judge.py](tests/test_baseline_judge.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)

</details>



## Purpose and Scope
This page defines the foundational terminology, architectural abstractions, and core data structures used throughout the Harness² codebase. Each term is tied directly to its implementation, class definitions, and function signatures in the repository.

Sources: `README.md:19-33]`, `harness2/core/spec.py:15-20]()`

---

## 8.1 Architectural & Harness Definitions

* **Harness**: The software system wrapped around a language model that enables it to act as an agent, including prompts, tools, memory, skills, orchestration, and configuration files [README.md:19-21](). Represented programmatically as a file tree (`Tree = dict[str, str]`) [harness2/core/tree.py:31]() scoped to an editable surface.
* **Harnessing**: The iterative or recursive process of optimizing the harness surrounding fixed model weights to improve task execution [README.md:20-25]().
* **Surface / SurfaceSpec**: The definition of the editable components exposed by an agent framework, specifying file paths, capacity caps, frontmatter rules, and hook validations [harness2/core/tree.py:40-61]().
* **Guardrails**: One of the editable harness components controlling execution constraints, safety boundaries, and validation filters within the prompt/tool loop [README.md:70-73]().
* **Subagent**: A specialized downstream agent configuration that handles delegated work, defined in structural directories under agent frameworks [README.md:70-73](), [harness2/core/tree.py:69]().
* **Improvement Harness**: A persistent, evolving harness configuration updated via harnessing-level recursion to capture lessons and adopted edits across tasks [README.md:31-33]().

### Diagram: Natural Language Space to Code Entity Space - Harness Components

```mermaid
graph TD
    subgraph NaturalLanguage["NaturalLanguageSpace"]
    NL_Harness["HarnessSystem"]
    NL_Surface["EditableSurface"]
    NL_Component["HarnessComponents"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
    Code_Tree["dict[str, str] (harness2/core/tree.py:31)"]
    Code_SurfaceSpec["SurfaceSpec (harness2/core/tree.py:40-61)"]
    Code_ReadTree["read_tree() (harness2/core/tree.py:127-186)"]
    end

    NL_Harness --> Code_Tree
    NL_Surface --> Code_SurfaceSpec
    NL_Component --> Code_ReadTree
```

Sources: `README.md:19-73]`, `harness2/core/tree.py:31-61]`, `harness2/core/tree.py:127-186()`

---

## 8.2 Execution, Recursion & Budget Definitions

* **Propose–Probe–Compose**: The task-level recursion loop where candidate harness edits are proposed, probed for behavioral impact via identical execution contexts, and composed into a final refined harness [README.md:27-30]().
* **K ($k$):** The task-level recursion budget parameter controlling the number of base executions, candidates, and final steps [harness2/core/ledger.py:26-34]().
* **Mode**: The scheduling strategy for task-level recursion, supporting `agg` (parallel) and `seq` (sequential) execution modes [README.md:47-48](), [harness2/core/schedule.py:41-44](). The active namespace is instantiated via `Namespace` [harness2/core/schedule.py:85-94]().
* **Rollout**: A single execution of a solver agent on a task, encapsulated without score data inside `RunView` [harness2/core/spec.py:177-188]().
* **Probe**: An execution run used to evaluate the behavioral effects of proposed candidate edits [README.md:27-30]().
* **Composite**: The output of combining behavioral insights and edits from multiple probes into an upgraded harness [README.md:28-30]().
* **Stage**: An individual improvement phase within recursion tracking its label, dimension, tree state, and error metrics (`Stage`) [harness2/core/recursion.py:42-56](). Managed under task-level results via `ModeResult` [harness2/core/recursion.py:60-71]().
* **Ledger**: The budget accounting structure (`Ledger`) that tracks rollouts ($R = 4k$) and sessions ($P = 3k$) to enforce resource boundaries [harness2/core/ledger.py:15-132]().
* **Runmark**: Execution markers and run identifiers stored across stages and sessions to track provenance.
* **Scored / Judge**: Post-execution measurement of the chosen run's correctness via `Scored` [harness2/core/judge.py:38-51]() and `judge_one()` [harness2/core/judge.py:67-100]().

### Diagram: Natural Language Space to Code Entity Space - Recursion & Budget

```mermaid
graph TD
    subgraph NaturalLanguage["NaturalLanguageSpace"]
    NL_Recursion["ProposeProbeComposeLoop"]
    NL_Stage["ImprovementStage"]
    NL_Ledger["BudgetLedger"]
    NL_Rollout["AgentRolloutRunView"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
    Code_Recursion["recursion.py (harness2/core/recursion.py:15-19)"]
    Code_Stage["Stage (harness2/core/recursion.py:42-56)"]
    Code_Ledger["Ledger (harness2/core/ledger.py:15-132)"]
    Code_RunView["RunView (harness2/core/spec.py:177-188)"]
    end

    NL_Recursion --> Code_Recursion
    NL_Stage --> Code_Stage
    NL_Ledger --> Code_Ledger
    NL_Rollout --> Code_RunView
```

Sources: `README.md:27-48]`, `harness2/core/ledger.py:15-132]`, `harness2/core/recursion.py:15-56]`, `harness2/core/spec.py:177-188()`, `harness2/core/schedule.py:41-94]`, `harness2/core/judge.py:38-100()`

---

## 8.3 Benchmark & Seam Definitions

* **BenchSpec**: A static configuration object defining a benchmark and substrate pairing, including leak globs, prompt packs, and channel mappings (`BenchSpec`) [harness2/core/spec.py:133-150]().
* **Adapter**: The benchmark integration layer (`BenchmarkAdapter`) implementing the benchmark seam, isolating execution logic from core recursion rules [harness2/core/spec.py:15-20]().
* **Channel / ChannelSpec**: Specification for reaching a specific model via an execution channel (e.g., `opencode`, `claude_cli`) with associated effort and timeout bounds (`ChannelSpec`) [harness2/core/spec.py:37-49]().
* **Provenance**: The audit trail of edits, model calls, and workspace modifications linking candidate harnesses back to their originating proposal sessions.

Sources: `harness2/core/spec.py:15-49]`, `harness2/core/spec.py:133-150()`