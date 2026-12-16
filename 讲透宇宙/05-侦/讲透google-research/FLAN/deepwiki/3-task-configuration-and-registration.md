<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 3 Task Configuration and Registration · fetched 2026-11-24 -->

# Task Configuration and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/task_configs.py](flan/v2/task_configs.py)
- [flan/v2/task_configs_v1.py](flan/v2/task_configs_v1.py)
- [flan/v2/tasks.py](flan/v2/tasks.py)

</details>



This document explains how tasks are configured and registered in the FLAN (Finetuned Language Net) framework. Task configuration defines the data sources, processing steps, and evaluation metrics for each task. Task registration makes these tasks available to the training and mixture creation systems. For information on how mixtures are created from these registered tasks, see [Mixture Creation](#5).

## 1. Overview of Task Configuration and Registration

The FLAN system provides a structured way to define training tasks and register them with the [SeqIO](https://github.com/google/seqio) library. This process involves:

1. Defining task configurations that specify data sources and processing steps
2. Registering these tasks with various template patterns and formats
3. Creating few-shot variations of the registered tasks
4. Building special handling for different task families (FLAN 2021, T0/P3, Natural Instructions, CoT, Dialog)

### Task Registration Flow

```mermaid
flowchart TD
    A["TaskConfig Definition"] --> B["Task Registration"] 
    B --> C1["Zero-shot Registration"]
    B --> C2["Few-shot Registration"]
    B --> C3["NIv2 Few-shot Registration"]
    C1 --> D["SeqIO TaskRegistry"]
    C2 --> D
    C3 --> D
    E["Template Patterns"] --> C1
    E --> C2
    E --> C3
    F["Few-shot Exemplars"] --> C2
    G["NIv2 Exemplars"] --> C3
```

Sources: [flan/v2/tasks.py:60-163](), [flan/v2/task_configs.py:30-42]()

## 2. TaskConfig Structure

The `TaskConfig` is the fundamental dataclass that defines how a task should be processed and evaluated.

### 2.1 TaskConfig Definition

```mermaid
classDiagram
    class TaskConfig {
        +seqio.DataSource source
        +List[Callable] preprocessors
        +Optional[Callable] postprocess_fn
        +List[Callable] metric_fns
        +int num_multi_shots
        +Optional[Mapping] source_args
    }
    
    TaskConfig -- seqio.DataSource : uses
    TaskConfig -- preprocessors : applies
    TaskConfig -- postprocess_fn : applies to output
    TaskConfig -- metric_fns : evaluates with
```

Each TaskConfig contains:

| Field | Description |
|-------|-------------|
| `source` | A SeqIO DataSource specifying the dataset source (TFDS, files, etc.) |
| `preprocessors` | List of functions to transform raw examples into model inputs/targets |
| `postprocess_fn` | Function to convert model output back to the format needed for evaluation |
| `metric_fns` | List of functions that compute evaluation metrics |
| `num_multi_shots` | Default number of examples to use in few-shot settings |
| `source_args` | Additional arguments for configuring the data source |

Sources: [flan/v2/task_configs_v1.py:35-46]()

### 2.2 Task Configuration Types

FLAN organizes tasks into several main categories:

```mermaid
flowchart TD
    A["ALL_CANDIDATE_TASK_CONFIGS"] --> B["FLAN_V0_TASK_CONFIGS"]
    A --> C["COT_TASK_CONFIGS"]
    A --> D["DIALOG_TASK_CONFIGS"]
    A --> E["T0_TASK_CONFIGS"]
    A --> F["NIV2_TASK_CONFIGS"]
    A --> G["COT_II_TASK_CONFIGS"]
    A --> H["DIALOG_II_TASK_CONFIGS"]
```

Sources: [flan/v2/task_configs.py:264-282]()

## 3. Task Registration Process

### 3.1 Zero-Shot Task Registration

The `register_zero_shot_task` function registers a task for zero-shot learning:

```mermaid
flowchart LR
    A["TaskConfig"] --> B["register_zero_shot_task"]
    C["Template Patterns"] --> B
    B --> D["Pattern Formatter"]
    D --> E["SeqIO TaskRegistry.add()"]
    F["Template Metadata"] --> E
    G["Tokenization"] --> E
```

Key steps:
1. For each task configuration, the system creates formatters based on template patterns
2. It adds template metadata to track template types
3. It registers the task with SeqIO using the configured preprocessors and formatters

Sources: [flan/v2/tasks.py:60-80]()

### 3.2 Few-Shot Task Registration Process

Few-shot registration is more complex, as it requires handling exemplars:

```mermaid
flowchart TD
    A["Base Task"] --> B["register_few_shot_version_of_task"]
    C["Number of Shots"] --> B
    D["Max Input Length"] --> B
    E["Template Formatting Options"] --> B
    B --> F["Few-Shot Task"]
    F --> G["SeqIO TaskRegistry"]
```

The few-shot registration process:
1. Starts with a registered base task
2. Specifies the number of shots (examples) to include
3. Adds constraints like maximum input length
4. Provides formatting parameters for the examples
5. Registers the new few-shot task with SeqIO

Sources: [flan/v2/tasks.py:194-217](), [flan/v2/tasks.py:237-261]()

### 3.3 NIv2 Few-Shot Task Registration

Natural Instructions v2 (NIv2) tasks use a special registration process:

```mermaid
flowchart LR
    A["NIv2 TaskConfig"] --> B["register_niv2_few_shot_task"]
    C["NIv2 Exemplar Lookups"] --> B
    D["Few-shot Patterns"] --> B
    B --> E["SeqIO TaskRegistry.add()"]
    F["Template Metadata"] --> E
    G["Exemplar Features"] --> E
    H["Pattern Formatters"] --> E
    I["Tokenization"] --> E
```

The NIv2 few-shot registration:
1. Uses pre-loaded exemplars stored in lookup tables
2. Adds these exemplars as features to each example
3. Applies template patterns and formatters
4. Registers the task with SeqIO

Sources: [flan/v2/tasks.py:84-103](), [flan/v2/tasks.py:300-328]()

## 4. Template Variations

FLAN uses multiple template variations for each task:

### 4.1 Template Categories

```mermaid
flowchart TD
    A["Template Variations"] --> B["Zero-shot\nwith options\n(zs_opt)"]
    A --> C["Zero-shot\nno options\n(zs_noopt)"]
    A --> D["Few-shot\nwith options\n(fs_opt)"]
    A --> E["Few-shot\nno options\n(fs_noopt)"]
```

For each task, FLAN registers multiple versions using different template types:
- Zero-shot with options: Input includes answer choices
- Zero-shot without options: Input does not include answer choices
- Few-shot with options: Input includes examples and answer choices
- Few-shot without options: Input includes examples but no answer choices

Sources: [flan/v2/tasks.py:110-124](), [flan/v2/tasks.py:175-183]()

### 4.2 Template Mixing

FLAN also creates mixed-template variations:

```mermaid
flowchart TD
    T["Task"] --> T1["Single Template\n(template_0, template_1, etc.)"]
    T --> T2["Mixed Templates\n(template_mix)"]
    T --> T3["Multiple Templates\n(template_0to10)"]
    T1 --> V1["Regular Task"]
    T2 --> V2["Mixed Template Task"]
    T3 --> V3["Multiple Template Task"]
    V1 --> FS1["Few-shot Variations"]
    V2 --> FS2["Few-shot Variations"]
    V3 --> FS3["Few-shot Variations"]
```

FLAN creates several template combinations:
1. Single templates (using just one template pattern)
2. Mixed templates (combining multiple templates)
3. Multiple templates (applying several templates to the same task)

Each of these can also have few-shot variations with different numbers of shots.

Sources: [flan/v2/tasks.py:219-235](), [flan/v2/tasks.py:263-298]()

## 5. Non-Deterministic Formatting

For certain tasks, FLAN creates variations with non-deterministic formatting:

### 5.1 Options and Dialog Formatting

```mermaid
flowchart TD
    A["Task with Options/Dialog"] --> B["Create Non-deterministic Copy"]
    B --> C["Replace format_options with\nformat_options_non_deterministic"]
    B --> D["Replace format_dialog with\nformat_dialog_non_deterministic"]
    C --> E["Register Task"]
    D --> E
```

For tasks that include multiple-choice options or dialog formatting, FLAN creates non-deterministic variations:
- Non-deterministic options: Randomizes the format of option strings
- Non-deterministic dialog: Randomizes the format of dialog strings

This helps the model generalize to different formatting styles.

Sources: [flan/v2/tasks.py:134-160](), [flan/v2/task_configs.py:283-290]()

## 6. Task Categories and Families

FLAN organizes tasks into several main families:

### 6.1 Task Family Organization

```mermaid
graph TD
    subgraph "Task Families"
        A["FLAN 2021 (FLAN_V0)"]
        B["Chain-of-Thought (CoT)"]
        C["Dialog Tasks"]
        D["T0/P3 Tasks"]
        E["Natural Instructions v2"]
    end
    
    subgraph "Template Types"
        F["Zero-shot with options"]
        G["Zero-shot without options"]
        H["Few-shot with options"]
        I["Few-shot without options"]
    end
    
    A --> F & G & H & I
    B --> F & H
    C --> F & H
    D --> F & G & H & I
    E --> H
```

Each task family has specific characteristics:
- **FLAN 2021**: Original FLAN tasks covering various formats
- **Chain-of-Thought (CoT)**: Tasks with reasoning traces
- **Dialog Tasks**: Conversational tasks
- **T0/P3 Tasks**: Tasks from the T0 instruction tuning dataset
- **Natural Instructions v2**: Tasks with natural language instructions

Sources: [flan/v2/task_configs.py:39-44](), [flan/v2/tasks.py:166-170](), [flan/v2/tasks.py:300-304]()

## 7. Example Task Registration

Let's examine the registration of a specific task type:

### 7.1 BoolQ Task Registration Flow

```mermaid
flowchart TD
    A["BoolQ TaskConfig"] --> B["Preprocessing with format_options"]
    B --> C["register_zero_shot_task"]
    C --> D["BoolQ_template_0_zero_shot"]
    C --> E["BoolQ_template_0to10_zero_shot"]
    C --> F["BoolQ_template_0to10_no_opt_zero_shot"]
    C --> G["BoolQ_template_0to10_non_deter_opt_zero_shot"]
    D & E & F & G --> H["register_few_shot_version_of_task"]
    H --> I["Few-shot variations\n(one_shot, two_shot, five_shot)"]
    I --> J["SeqIO TaskRegistry"]
```

This example shows:
1. Starting with a BoolQ TaskConfig
2. Creating different zero-shot variations with different templates
3. Creating few-shot versions of these tasks
4. Registering all variations with SeqIO

Sources: [flan/v2/task_configs_v1.py:113-121](), [flan/v2/tasks.py:106-145]()

## 8. NIv2 Exemplar Handling

Natural Instructions v2 tasks require special handling for few-shot examples:

### 8.1 NIv2 Exemplar Lookup System

```mermaid
flowchart TD
    A["NIv2 Few-shot Exemplars"] --> B["Load into Memory"]
    B --> C["Create TF Lookup Tables"]
    C --> D["_niv2_exemplar_inputs_lookup"]
    C --> E["_niv2_exemplar_targets_lookup"]
    D & E --> F["niv2_few_shot_exemplar_lookup_fn"]
    F --> G["Add Exemplars to Examples"]
    G --> H["Apply Template Patterns"]
    H --> I["Register with SeqIO"]
```

The NIv2 exemplar system:
1. Loads all exemplars into memory
2. Creates lookup tables for fast retrieval
3. Adds relevant exemplars to examples during preprocessing
4. Formats them according to the template patterns

Sources: [flan/v2/tasks.py:36-57](), [flan/v2/tasks.py:84-103]()

## 9. Summary

The FLAN task configuration and registration system provides a flexible framework for defining, processing, and evaluating diverse NLP tasks. Key components include:

1. **TaskConfig**: Defines data sources, processing steps, and evaluation metrics
2. **Registration Functions**: Register tasks with different template variations
3. **Template Patterns**: Format inputs and outputs in different ways
4. **Few-Shot Handling**: Add examples to inputs for few-shot learning
5. **Task Families**: Organize tasks by type and origin

This system enables FLAN to create a comprehensive mixture of tasks for instruction tuning, with consistent formatting and evaluation across diverse data sources.

---

