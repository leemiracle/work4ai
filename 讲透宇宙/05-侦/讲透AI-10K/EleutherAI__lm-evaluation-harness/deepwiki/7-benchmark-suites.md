<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 7 Benchmark Suites · fetched 2026-11-19 -->

# Benchmark Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/benchmarks/README.md](lm_eval/tasks/benchmarks/README.md)
- [lm_eval/tasks/benchmarks/flan/flan_held_in.yaml](lm_eval/tasks/benchmarks/flan/flan_held_in.yaml)
- [lm_eval/tasks/benchmarks/flan/flan_held_out.yaml](lm_eval/tasks/benchmarks/flan/flan_held_out.yaml)
- [lm_eval/tasks/benchmarks/openllm.yaml](lm_eval/tasks/benchmarks/openllm.yaml)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)
- [tests/test_flan_config.py](tests/test_flan_config.py)

</details>



This document provides a high-level overview of the evaluation benchmarks and task suites available in `lm-evaluation-harness`. The framework catalogs over 1000 predefined tasks spanning multiple languages, domains, and evaluation paradigms.

As a parent page, this section summarizes the available benchmark families and links to detailed child pages. For information about creating custom tasks, see [Task Configuration](#3). For architectural details, see [Core Architecture](#2).

Sources: [lm_eval/tasks/README.md:1-10]()

## Benchmark Discovery

The framework provides a command-line interface and programmatic tools to discover available tasks and benchmarks. Users can inspect registered tasks using the `lm-eval` CLI or query the `TaskManager` class directly [lm_eval/tasks/README.md:3]().

```bash
# List all available tasks
lm-eval --tasks list

# Show details about a specific task
lm-eval --tasks list --task hellaswag
```

Task definitions reside in `lm_eval/tasks/`, organized by benchmark family via YAML configuration files, group configurations, and custom Python modules.

**Benchmark Discovery Flow**

```mermaid
graph TB
    CLI["lm-eval ls tasks"]
    TaskManager["TaskManager"]
    ScanDirs["Scan lm_eval/tasks/**"]
    
    subgraph "Task Sources"
        YAMLFiles["YAML Configs<br/>'hellaswag.yaml'<br/>'arc_easy.yaml'"]
        GroupFiles["Group Configs<br/>'mmlu.yaml'<br/>'legalbench.yaml'"]
        PythonTasks["Python Tasks<br/>'@register_task'"]
    end
    
    TaskIndex["_task_index<br/>Task name to config mapping"]
    OutputList["Task List Output<br/>Names, descriptions,<br/>languages"]
    
    CLI --> TaskManager
    TaskManager --> ScanDirs
    ScanDirs --> YAMLFiles
    ScanDirs --> GroupFiles
    ScanDirs --> PythonTasks
    YAMLFiles --> TaskIndex
    GroupFiles --> TaskIndex
    PythonTasks --> TaskIndex
    TaskIndex --> OutputList
```
Sources: [lm_eval/tasks/README.md:1-10]()

---

## Standard NLP Benchmarks (#7.1)

The harness includes core English benchmarks that serve as industry standards for language model evaluation, covering commonsense reasoning, reading comprehension, and knowledge retrieval.

For details, see [Standard NLP Benchmarks (#7.1)](./7.1.md).

Sources: [lm_eval/tasks/hellaswag/hellaswag.yaml:1-22](), [lm_eval/tasks/arc/arc_easy.yaml:1-23]()

---

## Multilingual Benchmarks (#7.2)

The framework supports extensive multilingual and cross-lingual evaluation suites, including localized versions of MMLU, regional benchmarks, and low-resource or ancient language evaluations.

For details, see [Multilingual Benchmarks (#7.2)](./7.2.md).

Sources: [lm_eval/tasks/README.md:10-20]()

---

## SCORE Robustness Framework (#7.3)

The **SCORE** framework measures model sensitivity to prompt perturbations, option order variations, and non-greedy decoding strategies.

For details, see [SCORE Robustness Framework (#7.3)](./7.3.md).

---

## Mathematical and Reasoning Benchmarks (#7.4)

Specialized suites test multi-step logical reasoning, arithmetic, and advanced competition-level mathematics using tailored response processing and symbolic validation.

For details, see [Mathematical and Reasoning Benchmarks (#7.4)](./7.4.md).

Sources: [lm_eval/tasks/README.md:15-15]()

---

## Safety and Ethics Benchmarks (#7.5)

Safety evaluations measure toxicity, bias, truthfulness, and alignment risks using datasets integrated with external scoring APIs or specialized classification filters.

For details, see [Safety and Ethics Benchmarks (#7.5)](./7.5.md).

---

## Code and Long-Context Benchmarks (#7.6)

Programming proficiency and long-sequence processing capabilities are evaluated through dedicated generation harnesses, execution sandboxes, and context-window length benchmarks.

For details, see [Code and Long-Context Benchmarks (#7.6)](./7.6.md).

---

## Unitxt and Specialized Task Integrations (#7.7)

Integrations with frameworks like **Unitxt** and domain-specific collections (such as **LegalBench**) provide standardized templates, dynamic recipe generation, and structured grouping hierarchies.

For details, see [Unitxt and Specialized Task Integrations (#7.7)](./7.7.md).

Sources: [lm_eval/tasks/legalbench/README.md:11-23]()

---

## Benchmark Organization: Groups vs. Tags

The harness organizes tasks using two main abstraction mechanisms:
1. **Groups (`GroupConfig`)**: Hierarchical structures defined in YAML that aggregate multiple subtasks and compute combined metrics.
2. **Tags**: Metadata labels attached to individual tasks for cross-cutting filtering.

**Natural Language Space to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        YAML["ConfigurableTask"]
        Utils["utils.py"]
        Group["GroupConfig"]
        Template["_template.yaml"]
    end

    subgraph "Natural Language Space"
        Suite["BenchmarkSuite"]
        Subtask["SubtaskEvaluation"]
        Logic["DatasetProcessingLogic"]
    end

    Group -- "aggregates" --> Suite
    YAML -- "defines" --> Subtask
    Utils -- "implements" --> Logic
    Template -- "inheritedBy" --> YAML
    Suite -- "contains" --> Subtask
    Subtask -- "uses" --> Logic
```
Sources: [lm_eval/tasks/arc/arc_challenge.yaml:1-3](), [lm_eval/tasks/legalbench/README.md:39-43]()

---

