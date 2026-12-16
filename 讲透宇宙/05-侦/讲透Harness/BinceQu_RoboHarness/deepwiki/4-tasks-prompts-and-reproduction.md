<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 4 Tasks, Prompts and Reproduction · fetched 2026-11-13 -->

# Tasks, Prompts and Reproduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/case-prompts.md](docs/case-prompts.md)

</details>



## Purpose and Scope

This page provides an overview of the benchmarking infrastructure in RoboHarness, encompassing task configuration schemas, archived agent prompts, local reproduction workflows, and validation reporting mechanisms. RoboHarness uses standardized BEHAVIOR-1K task definitions, fixed instance seeds, and step budgets to evaluate embodied control performance consistently [README.md:66-67](), [docs/case-prompts.md:1-15]().

As a parent page, this section outlines the high-level architecture of tasks, execution scripts, and validation routines. For comprehensive details, see the respective child pages:
- [Task Definitions and Prompt Archives](#4.1)
- [Reproduction Workflow](#4.2)
- [Validation and Provenance](#4.3)

Sources: [README.md:42-70](), [docs/case-prompts.md:1-29]()

---

## 4.1. Task Definitions and Prompt Archives

Task definitions map benchmark identifiers (such as `task00` through `task09`) to specific simulation parameters, including step budgets, instance identifiers, and random seeds [README.md:66](), [docs/case-prompts.md:13-16](). Accompanying these definitions are archived natural language prompts (`prompt/taskNN/`) curated for household manipulation scenarios [README.md:67](), [docs/case-prompts.md:3-6]().

For detailed information on the `tasks/task*.json` schema, byte-exactness requirements for prompt injection, and instance parameters, see [Task Definitions and Prompt Archives](#4.1).

### Task Definition to Code Entity Mapping

```mermaid
graph TD
    title["Task Definition and Prompt Mapping"]
    NaturalLanguageSpace1["HumanWrittenTaskInstructions"] -->|ArchivedIn| PromptArchive["prompt/taskNN/"]
    NaturalLanguageSpace2["BenchmarkTaskSpecification"] -->|ConfiguredIn| TaskConfig["tasks/task*.json"]
    TaskConfig -->|LoadedBy| RunnerCore["eval/runner/core.py"]
    PromptArchive -->|InjectedInto| AgentPlugin["harness/v1/claude_code/"]
```

Sources: [README.md:51-67](), [docs/case-prompts.md:1-29]()

---

## 4.2. Reproduction Workflow

To reproduce paper-reported metrics and evaluate individual tasks, RoboHarness provides streamlined execution entry points [README.md:39-40](), [docs/case-prompts.md:7-11](). The primary wrappers manage environment initialization, simulator provisioning, model server connectivity, and result aggregation [README.md:100-111]().

For details on executing `scripts/reproduce_task.sh`, managing `run.sh` parameters, inspecting run directory layouts (`summary.json`, `output/json`, `instance_XYZ`, `logs`), and handling fixed evaluation instances, see [Reproduction Workflow](#4.2).

Sources: [README.md:46](), [docs/case-prompts.md:7-11]()

---

## 4.3. Validation and Provenance

Validation reporting ensures that experimental outputs match established reference criteria. The framework verifies execution logs, computes Q-scores, and cross-references outcomes against stored baseline datasets [README.md:68-70]().

For deeper insights into validation reporting scripts (`scripts/report_validation.py`), evaluation documentation (`docs/validation.md`), historical logs, and exact-match tolerances, see [Validation and Provenance](#4.3).

### Reproduction and Validation Code Entity Mapping

```mermaid
graph TD
    title["Reproduction and Validation Pipeline"]
    NaturalLanguageSpace3["EvaluationExecutionGoal"] -->|TriggeredByScript| ReproduceScript["scripts/reproduce_task.sh"]
    ReproduceScript -->|InvokesLauncher| RunSh["run.sh"]
    RunSh -->|ProducesOutput| RunDirectory["run/instance_XYZ/"]
    RunDirectory -->|AuditedByScript| ReportValidation["scripts/report_validation.py"]
    ReportValidation -->|ValidatedAgainst| ReferenceResults["reference_results/"]
```

Sources: [README.md:46, 68-70](), [docs/case-prompts.md:7-11]()

---

