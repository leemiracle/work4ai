<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 3 Task Configuration · fetched 2026-11-19 -->

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/tasks/README.md](lm_eval/tasks/README.md)
- [lm_eval/tasks/physics_gre/README.md](lm_eval/tasks/physics_gre/README.md)
- [lm_eval/tasks/physics_gre/_physics_gre_template_yaml](lm_eval/tasks/physics_gre/_physics_gre_template_yaml)
- [lm_eval/tasks/physics_gre/physics_gre.yaml](lm_eval/tasks/physics_gre/physics_gre.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_additional.yaml](lm_eval/tasks/physics_gre/physics_gre_additional.yaml)
- [lm_eval/tasks/physics_gre/physics_gre_all.yaml](lm_eval/tasks/physics_gre/physics_gre_all.yaml)
- [lm_eval/tasks/physics_gre/utils.py](lm_eval/tasks/physics_gre/utils.py)

</details>



## Purpose and Scope

This document provides a high-level guide to creating and configuring evaluation tasks in `lm-evaluation-harness`. Tasks define *what* to evaluate: which dataset to use, how to format prompts, which metrics to compute, and how to process results. The framework supports two primary approaches: **YAML-based configuration** (recommended for most tasks) and **Python class implementation** (for complex custom logic).

For details on the underlying task system architecture and how tasks are loaded, see [Task System and TaskManager](#2.3). For details on specific benchmark suites, see [Benchmark Suites](#7).

For deep dives into specific configuration aspects, refer to the following child pages:
- [YAML Task Configuration](#3.1) — Detailed YAML structure, `dataset_path`, and `output_type`.
- [Document Processing and Templates](#3.2) — Jinja2 templating, `!function` directives, and custom `process_docs`.
- [Task Groups and Inheritance](#3.3) — `GroupConfig`, task grouping, and YAML inheritance via `include`.
- [Configuration Generation Scripts](#3.4) — Programmatic config creation for large benchmark suites (e.g., MMLU, BBH).
- [Custom Python Tasks](#3.5) — Implementing custom `Task` classes beyond YAML capabilities.

Sources: [docs/task_guide.md:1-10](), [docs/new_task_guide.md:1-23]()

## Overview

The task configuration system is built around the `ConfigurableTask` class, which interprets YAML configuration files to define evaluation behavior. Tasks are discovered by the `TaskManager` at runtime by scanning the `lm_eval/tasks/` directory and any paths specified via `--include_path`.

### Task Configuration Flow

```mermaid
graph TB
    YAML["YAML Configuration File<br/>task_name.yaml"]
    UTILS["Python Utility Functions<br/>utils.py"]
    DS["HuggingFace Dataset"]
    
    TM["TaskManager<br/>Task discovery & indexing"]
    TC["TaskConfig Object<br/>Parsed configuration"]
    CT["ConfigurableTask Instance<br/>Runtime task object"]
    
    EVAL["Evaluator<br/>Execution"]
    
    YAML --> TM
    UTILS --> YAML
    TM --> TC
    TC --> CT
    DS --> CT
    CT --> EVAL
    
    subgraph "Configuration Phase"
        YAML
        UTILS
        TM
    end
    
    subgraph "Instantiation Phase"
        TC
        DS
        CT
    end
    
    subgraph "Execution Phase"
        EVAL
    end
```
Sources: [docs/new_task_guide.md:23-29](), [docs/task_guide.md:11-64](), [lm_eval/tasks/manager.py:1-40]()

## YAML Configuration Structure

### Basic Task Configuration

A minimal YAML task configuration contains parameters that map directly to the `TaskConfig` data structure. For example, template files like `_physics_gre_template_yaml` define reusable structures for datasets like Physics GRE [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-13]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task` | `str` | Yes | Unique name for the task (used in `--tasks` CLI argument) [docs/task_guide.md:19]() |
| `dataset_path` | `str` | Yes | HuggingFace dataset identifier or path [docs/task_guide.md:25]() |
| `dataset_name` | `str` | No | Dataset configuration/subset name [docs/task_guide.md:26]() |
| `output_type` | `str` | Yes | One of: `generate_until`, `loglikelihood`, `loglikelihood_rolling`, `multiple_choice` [docs/task_guide.md:54]() |
| `doc_to_text` | `str` | Yes | Template for input prompt [docs/task_guide.md:39]() |
| `doc_to_target` | `str` | Yes | Template for target output [docs/task_guide.md:40]() |
| `metric_list` | `list` | Yes | List of metrics to compute [docs/task_guide.md:53]() |

For details, see [YAML Task Configuration](#3.1).

Sources: [docs/task_guide.md:15-64](), [lm_eval/tasks/physics_gre/_physics_gre_template_yaml:1-13]()

### Dataset Configuration and Preprocessing

Tasks specify which dataset to load, how to split it, and optionally how to preprocess raw documents before template rendering. For instance, `process_docs` can be hooked using the `!function` directive to filter or reshape dataset examples, as seen in `physics_gre` utils [lm_eval/tasks/physics_gre/utils.py:10-38]():

```yaml
process_docs: !function utils.process_docs
```

For details, see [Document Processing and Templates](#3.2).

Sources: [docs/new_task_guide.md:39-68](), [lm_eval/tasks/physics_gre/utils.py:10-38]()

## Prompt Templates

### Prompt Template System

The evaluation harness uses core template fields to convert dataset documents into model inputs. These map into `Instance` objects used across evaluation backends.

```mermaid
graph LR
    DOC["Dataset Document<br/>{field1, field2, ...}"]
    
    subgraph "Template Rendering"
        DTT["doc_to_text<br/>Input prompt"]
        DTG["doc_to_target<br/>Target output"]
        DTC["doc_to_choice<br/>Answer choices<br/>(multiple_choice only)"]
    end
    
    subgraph "Model Interface"
        CTX["Context String"]
        CONT["Continuation String"]
        CHOICES["Choice Strings"]
    end
    
    DOC --> DTT
    DOC --> DTG
    DOC --> DTC
    
    DTT --> CTX
    DTG --> CONT
    DTG --> CHOICES
    DTC --> CHOICES
    
    CTX --> REQUEST["Instance Object<br/>args: (context, continuation)<br/>or args: (context, gen_kwargs)"]
    CONT --> REQUEST
    CHOICES --> REQUEST
```
Sources: [docs/new_task_guide.md:154-239](), [docs/task_guide.md:36-44](), [docs/model_guide.md:49-67]()

For advanced prompt templating using Jinja2 and few-shot configuration, see [Document Processing and Templates](#3.2).

Sources: [docs/new_task_guide.md:80-95](), [docs/task_guide.md:38-41]()

## Output Types and Metrics

The `output_type` field dictates which model method is invoked during evaluation [docs/model_guide.md:55-67](). Common output types include `generate_until` for free-form text generation and `loglikelihood` or `multiple_choice` for scoring fixed continuations or choice options.

Metrics are specified under `metric_list` in the YAML configuration, accompanied by aggregation methods (e.g., `mean`) and filters for post-processing model outputs [docs/task_guide.md:53-81]().

For details, see [YAML Task Configuration](#3.1).

Sources: [docs/task_guide.md:53-81](), [docs/model_guide.md:55-67]()

## Task Groups and Inheritance

### YAML Inheritance with `include`

Tasks can inherit shared configurations from base YAML templates (e.g., `include: _physics_gre_template_yaml`), reducing duplication across task variants [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3]().

### Task Groups

Groups combine multiple individual tasks or task subsets into a unified evaluation target under a `GroupConfig` or directory listing.

For details, see [Task Groups and Inheritance](#3.3).

Sources: [lm_eval/tasks/physics_gre/physics_gre.yaml:1-3](), [docs/task_guide.md:82-100]()

## Configuration Generation Scripts

For large benchmarks featuring dozens or hundreds of sub-tasks (such as MMLU, CMMLU, or BBH), the repository utilizes `_generate_configs.py` scripts to programmatically output standardized YAML task files.

For details, see [Configuration Generation Scripts](#3.4).

Sources: [README.md:100-108](), [lm_eval/tasks/README.md:1-18]()

## Custom Python Tasks

When YAML configurations and built-in template capabilities are insufficient for complex evaluation tasks (e.g., multi-turn conversational evaluation or custom metrics requiring raw generation interactions), users can implement custom `Task` Python classes.

For details, see [Custom Python Tasks](#3.5).

Sources: [docs/task_guide.md:101-120]()

---

