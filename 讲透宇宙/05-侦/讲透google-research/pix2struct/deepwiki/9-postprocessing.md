<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 9 Postprocessing · fetched 2026-11-24 -->

# Postprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/postprocessors.py](pix2struct/postprocessors.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

The postprocessing system in Pix2Struct handles the transformation of raw model outputs into formats suitable for evaluation or downstream use. This document covers the postprocessors available in the codebase, their functions, and how they integrate with the task system.

Postprocessors serve as the bridge between the model's raw predictions and the structured format required for calculating metrics or presenting results to users. They handle various output transformation requirements based on the specific task being performed.

## Postprocessing System Overview

```mermaid
graph TD
    ModelOutput["Model Output"] --> PostprocessingLayer["Postprocessing Layer"]
    PostprocessingLayer --> ProcessedOutput["Processed Output"]
    
    subgraph "Postprocessors"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    PostprocessingLayer --> Postprocessors
    
    Tasks["Task Registration"] -.-> MultiTarget
    Tasks -.-> GroupTarget
```

Sources: [pix2struct/postprocessors.py:15-32](), [pix2struct/tasks.py:82-83]()

## Position in Processing Pipeline

The postprocessing step occupies a specific position in the overall Pix2Struct pipeline, coming after model inference but before metric calculation:

```mermaid
graph LR
    Input["Input Data"] --> Preprocessors["Preprocessors"]
    Preprocessors --> Model["Pix2Struct Model"]
    Model --> RawOutput["Raw Model Output"]
    RawOutput --> Postprocessors["Postprocessors"]
    Postprocessors --> ProcessedOutput["Processed Output"]
    ProcessedOutput --> Metrics["Evaluation Metrics"]
```

Sources: [pix2struct/tasks.py:59-83]()

## Available Postprocessors

Pix2Struct provides two core postprocessors implemented in `postprocessors.py`:

### 1. multi_target Postprocessor

The `multi_target` postprocessor handles examples that can have multiple valid reference outputs. It is the default postprocessor used for most Pix2Struct tasks.

Function signature:
```python
def multi_target(output, example=None, is_target=False)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| output    | Any  | The model's prediction |
| example   | Dict | The input example with its features |
| is_target | Bool | Flag indicating if processing a target (vs. prediction) |

Behavior:
- When `is_target=True`: Returns all "parse" entries from the example as a list of strings
- When `is_target=False`: Returns the model output unchanged

Sources: [pix2struct/postprocessors.py:19-22]()

### 2. group_target Postprocessor

The `group_target` postprocessor handles tasks where examples are grouped together for evaluation, such as in reference expression tasks.

Function signature:
```python
def group_target(output, example=None, is_target=False)
```

Behavior:
- When `is_target=True`: Returns a dictionary containing the group identifier and all parse entries
- When `is_target=False`: Returns the model output unchanged

Sources: [pix2struct/postprocessors.py:25-31]()

## Integration with Task System

```mermaid
graph TD
    TaskRegistry["SeqIO Task Registry"] --> Task["Pix2Struct Task"]
    
    Task --> Source["TFExampleDataSource"]
    Task --> TaskPreprocessors["Preprocessors"]
    Task --> TaskPostprocessor["Postprocessor"]
    Task --> TaskMetrics["Metric Functions"]
    
    subgraph "Postprocessors Module"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    TaskPostprocessor -->|Default| MultiTarget
    TaskPostprocessor -->|For refexp task| GroupTarget
    
    MultiTarget --> StandardMetrics["Standard Metrics Calculation"]
    GroupTarget --> GroupedMetrics["Group-Based Metrics Calculation"]
```

Sources: [pix2struct/tasks.py:59-83](), [pix2struct/tasks.py:171-182]()

Postprocessors are specified during task registration in the `add_pix2struct_task` function:

```python
def add_pix2struct_task(
    name: str,
    base_dir: str,
    train_file_pattern: str,
    valid_file_pattern: str,
    test_file_pattern: Optional[str] = None,
    metric_fns: Optional[List[seqio.dataset_providers.MetricFnCallable]] = None,
    postprocess_fn: Optional[Callable[..., Any]] = None):
  # ...
  seqio.TaskRegistry.add(
      # ...
      postprocess_fn=postprocess_fn or postprocessors.multi_target,
      # ...
  )
```

If no specific postprocessor is provided when registering a task, the system uses `multi_target` as the default.

Sources: [pix2struct/tasks.py:59-83]()

## Task-Specific Usage

### Default Usage with multi_target

Most Pix2Struct tasks use the default `multi_target` postprocessor:

- TextCaps
- Screen2Words
- DocVQA
- ChartQA
- AI2D
- Widget Captioning

For example:

```python
add_pix2struct_task(
    name="textcaps",
    base_dir=os.environ.get("PIX2STRUCT_DIR", "") + "/data",
    train_file_pattern="textcaps/processed/train.tfr*",
    valid_file_pattern="textcaps/processed/val.tfr*",
    test_file_pattern="textcaps/processed/test.tfr*")
```

In this example, no postprocessor is explicitly specified, so `multi_target` is used by default.

Sources: [pix2struct/tasks.py:105-111]()

### Specialized Usage with group_target

The `refexp` task explicitly uses the `group_target` postprocessor because it requires grouped evaluation:

```python
add_pix2struct_task(
    name="refexp",
    base_dir=os.environ.get("PIX2STRUCT_DIR", "") + "/data",
    train_file_pattern="refexp/processed/train.tfr*",
    valid_file_pattern="refexp/processed/val.tfr*",
    test_file_pattern="refexp/processed/test.tfr*",
    metric_fns=[functools.partial(
        metrics.instance_ranking_metrics,
        group_fn=lambda t: t["group_id"],
        correct_fn=lambda t: t["parse"][0] == "true",
        ranking_fn=lambda p, s: (p == "true", s * (1 if p == "true" else -1))
    )],
    postprocess_fn=postprocessors.group_target)
```

In this case:
1. The `group_target` postprocessor preserves the group ID and parse entries
2. The specialized metric function uses the group information to rank examples within each group

Sources: [pix2struct/tasks.py:171-182]()

## Relationship to Evaluation Metrics

The choice of postprocessor directly impacts how the model's outputs are evaluated:

```mermaid
graph TD
    ModelOutput["Model Raw Output"] --> Postprocessor["Postprocessor"]
    Postprocessor --> ProcessedOutput["Processed Output"]
    
    ProcessedOutput --> MetricFunctions["Metric Functions"]
    
    subgraph "Possible Metrics"
        StandardMetrics["pix2struct_metrics"]
        InstanceRanking["instance_ranking_metrics"]
    end
    
    MetricFunctions --> StandardMetrics
    MetricFunctions --> InstanceRanking
    
    subgraph "Postprocessor Types"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    MultiTarget --> StandardMetrics
    GroupTarget --> InstanceRanking
```

Sources: [pix2struct/tasks.py:82-83](), [pix2struct/tasks.py:176-182]()

The outputs from postprocessors are consumed by metric functions that calculate evaluation scores:

1. For standard tasks using `multi_target`, the default `pix2struct_metrics` are used
2. For the `refexp` task using `group_target`, specialized `instance_ranking_metrics` are used

## Customization

While the codebase provides two built-in postprocessors, custom postprocessors can be implemented and used for specific tasks by:

1. Creating a new function in `postprocessors.py` or another module
2. Specifying the custom postprocessor when registering a task

A custom postprocessor should follow the same function signature:

```python
def custom_postprocessor(output, example=None, is_target=False):
  # Custom processing logic
  return processed_output
```

## Summary

The postprocessing system in Pix2Struct provides flexible mechanisms for transforming model outputs into formats suitable for evaluation. The two main postprocessors (`multi_target` and `group_target`) handle different evaluation scenarios:

- `multi_target`: Handles standard tasks with potentially multiple valid outputs
- `group_target`: Handles tasks that require group-based evaluation

The system integrates seamlessly with the task registration process and metric calculation, ensuring that model outputs are properly formatted for their intended use.