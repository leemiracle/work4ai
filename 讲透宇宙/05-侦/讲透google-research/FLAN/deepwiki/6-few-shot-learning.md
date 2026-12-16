<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 6 Few-Shot Learning · fetched 2026-11-24 -->

# Few-Shot Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/few_shot.py](flan/v2/few_shot.py)
- [flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip](flan/v2/niv2_few_shot_data/niv2_exemplars.jsonl-00000-of-00010.zip)

</details>



## Purpose and Scope

This document describes the Few-Shot Learning system in the FLAN (Finetuned Language Net) instruction tuning framework. Few-shot learning enables language models to perform tasks with only a small number of examples provided in the input context. This page explains how the FLAN framework implements and supports few-shot learning, including the task registration process, example selection, and preprocessing pipeline. For information about preprocessing in general, see [Data Preprocessing](#4), and for details about specific few-shot task configurations, see [Few-Shot Task Registration](#6.1).

## System Overview

The Few-Shot Learning system in FLAN is designed to transform regular tasks into few-shot versions by prepending example input-output pairs to the test input. This allows models to learn from in-context examples, which is especially valuable for tasks where limited training data is available.

```mermaid
flowchart TD
    BaseTask["Base Task"] --> |"register_few_shot_version_of_task()"| FSTask["Few-Shot Version of Task"]
    
    FSTask --> SeqIO["SeqIO TaskRegistry"]
    FewShotDataSource["FewshotDataSource"] --> FSTask
    
    subgraph "Few-Shot Processing"
        ExampleSelection["Example Selection"] --> FewShotFormatting["Few-Shot Formatting"]
        FewShotFormatting --> Pruning["Example Pruning"]
        Pruning --> TokenCounting["Token Counting"]
    end
    
    FewShotDataSource --> ExampleSelection
    
    subgraph "Configuration"
        ShotConfig["ShotConfig Enum"] --> |"Number of shots"| FSTask
        FormatOptions["Formatting Options"] --> |"Delimiters, prefixes"| FewShotFormatting
    end
    
    FSTask --> Mixtures["Mixture Creation"]
    
    style FewShotDataSource fill:#f9f
    style ShotConfig fill:#f9f
```

Sources: [flan/v2/few_shot.py:15-41](flan/v2/few_shot.py:15-41), [flan/v2/few_shot.py:102-109](flan/v2/few_shot.py:102-109)

## Core Components

### ShotConfig Enum

The `ShotConfig` enum defines the number of few-shot exemplars to include in the input prompt:

```mermaid
classDiagram
    class ShotConfig {
        ZERO = 0
        ONE = 1
        TWO = 2
        THREE = 3
        FIVE = 5
        TEN = 10
        MULTI = 'multi'
        name_suffix() str
    }
```

Each configuration represents a specific number of examples:
- `ZERO`: No examples (equivalent to zero-shot learning)
- `ONE`, `TWO`, `THREE`, `FIVE`, `TEN`: Exactly 1, 2, 3, 5, or 10 examples
- `MULTI`: Task-specific number of examples

The `name_suffix()` method provides a suffix for task naming conventions (e.g., `_one_shot`, `_two_shot`).

Sources: [flan/v2/few_shot.py:25-40](flan/v2/few_shot.py:25-40)

### Few-Shot Task Registration Function

The primary function for creating few-shot versions of tasks is `register_few_shot_version_of_task`, which takes a base task and registers a new version with few-shot capabilities:

```
register_few_shot_version_of_task(
    base_task_name: str,
    new_task_name: str,
    num_shots: int,
    x_y_delimiter: str = '\n\n',
    inputs_prefix: str = '',
    targets_prefix: str = '',
    example_separator: str = '\n\n\n',
    final_suffix: str = '',
    input_pattern: str = '{{inputs}}{final_suffix}',
    prune_exemplars: bool = False,
    max_input_length: Optional[int] = None,
    prune_based_on_template_idx: Optional[bool] = False,
    strip_targets: Optional[bool] = False,
)
```

This function serves as the main entry point for creating few-shot tasks in the FLAN system.

Sources: [flan/v2/few_shot.py:43-57](flan/v2/few_shot.py:43-57)

## Few-Shot Task Registration Process

The following diagram illustrates the process of registering a few-shot version of a task:

```mermaid
sequenceDiagram
    participant Caller
    participant Registry as "SeqIO TaskRegistry"
    participant FewShot as "register_few_shot_version_of_task"
    participant DataSource as "FewshotDataSource"
    participant Preproc as "Preprocessors"
    
    Caller->>FewShot: Call with base_task_name, num_shots
    FewShot->>Registry: Get base task
    Registry-->>FewShot: Return base task
    
    Note over FewShot: 1. Extract single example preprocessors
    Note over FewShot: 2. Remove tokenization steps
    Note over FewShot: 3. Add x-y delimiter
    
    FewShot->>DataSource: Create with original_source, num_shots
    Note over DataSource: Handles selection of few-shot examples
    
    FewShot->>Preproc: Configure few-shot preprocessors
    Note over Preproc: For formatting, pruning, tokenization
    
    FewShot->>Registry: Add new few-shot task
    Registry-->>Caller: Few-shot task registered
```

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

### Preprocessing Pipeline for Few-Shot Tasks

When registering a few-shot task, the function performs several key preprocessing steps:

1. **Extract Single Example Preprocessors**: The function first extracts the preprocessors from the base task that should be applied to individual examples.

2. **Remove Tokenization Steps**: Tokenization of individual examples is postponed until after few-shot examples are formed.

3. **Add X-Y Delimiter**: A delimiter is added between inputs and targets of each example.

4. **Create FewshotDataSource**: This specialized data source manages the selection of few-shot examples.

5. **Configure Full Example Preprocessors**: After few-shot examples are formed, additional preprocessors are applied, including:
   - Pruning examples by template index (if enabled)
   - Pruning examples by length (if enabled)
   - Filtering zero-shot examples from few-shot tasks
   - Formatting the few-shot examples with appropriate prefixes and separators
   - Reintroducing tokenization steps

Sources: [flan/v2/few_shot.py:60-167](flan/v2/few_shot.py:60-167)

## Example Formatting and Pruning

The few-shot learning system provides sophisticated capabilities for formatting and pruning examples:

```mermaid
flowchart TD
    InputEx["Input Examples"] --> FewShotDataSource["FewshotDataSource"]
    FewShotDataSource --> |"Select n examples"| SelectedEx["Selected Examples"]
    
    SelectedEx --> |"Format with prefixes"| FormattedEx["Formatted Examples"]
    FormattedEx --> |"Check template_idx"| TemplateCheck{"Prune by template?"}
    
    TemplateCheck -->|"Yes"| TemplatePrune["Prune by template_idx"]
    TemplateCheck -->|"No"| LengthCheck{"Prune by length?"}
    TemplatePrune --> LengthCheck
    
    LengthCheck -->|"Yes"| TokenCount["Count tokens"]
    LengthCheck -->|"No"| FilterZS["Filter zero-shot"]
    TokenCount --> LengthPrune["Prune by max_input_length"]
    LengthPrune --> FilterZS
    
    FilterZS --> FinalFormat["Final formatting"]
    FinalFormat --> TokenizeEx["Tokenize examples"]
    TokenizeEx --> ModelInput["Model-ready input"]
```

Sources: [flan/v2/few_shot.py:114-167](flan/v2/few_shot.py:114-167)

### Example Formatting Options

The few-shot system offers several parameters to customize how examples are formatted:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `x_y_delimiter` | `'\n\n'` | Delimiter between inputs and targets in each example |
| `inputs_prefix` | `''` | Prefix added to each input |
| `targets_prefix` | `''` | Prefix added to each target |
| `example_separator` | `'\n\n\n'` | Separator between examples |
| `final_suffix` | `''` | Suffix added to the final input |
| `input_pattern` | `'{{inputs}}{final_suffix}'` | Pattern for formatting the input |

These options allow for flexible formatting of few-shot examples to match various task requirements.

Sources: [flan/v2/few_shot.py:46-52](flan/v2/few_shot.py:46-52), [flan/v2/few_shot.py:134-138](flan/v2/few_shot.py:134-138)

### Example Pruning

The system provides two methods for pruning few-shot examples:

1. **Template-Based Pruning**: Prunes examples based on template indices to ensure consistent formatting.
   - Enabled by setting `prune_based_on_template_idx=True`

2. **Length-Based Pruning**: Prunes examples to prevent exceeding a maximum input length.
   - Enabled by setting `prune_exemplars=True` and providing `max_input_length`
   - Uses token counting to determine which examples to keep

Sources: [flan/v2/few_shot.py:114-128](flan/v2/few_shot.py:114-128)

## Integration with FLAN Architecture

The Few-Shot Learning system integrates with other components of the FLAN architecture:

```mermaid
flowchart TD
    TaskConfig["Task Configurations"] --> |"Define base tasks"| TaskReg["Task Registration"]
    FewShot["Few-Shot System"] --> |"Create few-shot tasks"| TaskReg
    
    TaskReg --> |"Register tasks"| SeqIO["SeqIO TaskRegistry"]
    SeqIO --> |"Provide tasks"| Mixtures["Mixture Creation"]
    
    Preproc["Preprocessors"] --> |"Format and tokenize"| FewShot
    FewShot --> |"Use for processing"| Preproc
    
    subgraph "Few-Shot Variants"
        FSO["Few-shot with options"]
        FSNO["Few-shot without options"]
    end
    
    FewShot --> FSO & FSNO
    FSO & FSNO --> Mixtures
    
    Mixtures --> Training["Model Training"]
```

The Few-Shot Learning system plays a critical role in the FLAN architecture by:

1. Creating few-shot versions of existing tasks
2. Supporting different few-shot configurations (1-shot, 2-shot, etc.)
3. Enabling template variations with and without options
4. Providing properly formatted examples for model training

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

## Usage Example

To create a few-shot version of a task, you would call the `register_few_shot_version_of_task` function with appropriate parameters:

```python
# Create a 3-shot version of a task
register_few_shot_version_of_task(
    base_task_name="my_base_task",
    new_task_name="my_base_task_three_shot",
    num_shots=3,
    inputs_prefix="Input: ",
    targets_prefix="Output: ",
    example_separator="\n\n",
    prune_exemplars=True,
    max_input_length=1024
)
```

This would register a new task called "my_base_task_three_shot" that includes 3 examples from the training set as few-shot exemplars.

Sources: [flan/v2/few_shot.py:43-181](flan/v2/few_shot.py:43-181)

---

