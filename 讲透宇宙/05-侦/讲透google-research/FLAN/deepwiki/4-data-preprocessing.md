<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 4 Data Preprocessing · fetched 2026-11-24 -->

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/preprocessors.py](flan/v2/preprocessors.py)
- [flan/v2/utils.py](flan/v2/utils.py)

</details>



## Purpose and Scope

This page documents the data preprocessing pipeline in the FLAN system. Data preprocessing is the critical bridge between raw datasets and model-ready training examples, responsible for transforming diverse data formats into consistent, properly formatted instruction-response pairs for instruction tuning. For information about task configuration that determines which preprocessors are applied to which data sources, see [Task Configuration and Registration](#3).

The FLAN preprocessing system supports a wide range of task types (multiple-choice, open-ended, dialog) and instruction formats (zero-shot, few-shot, with/without options) through a flexible composition of preprocessors.

## Preprocessing Pipeline Overview

The FLAN preprocessing pipeline transforms raw examples through several sequential stages before they become ready for model training:

```mermaid
flowchart LR
    Raw["Raw Examples"] --> BasicProc["Basic Preprocessing"]
    BasicProc --> TaskProc["Task-specific Processing"]
    TaskProc --> Formatting["Template Application"]
    Formatting --> Tokenize["Tokenization"]
    Tokenize --> Ready["Model-Ready Data"]
    
    subgraph "Few-Shot Processing"
        FewData["Few-shot Examples"] --> GetTokens["Count Tokens"]
        GetTokens --> PruneTemp["Prune by Template"]
        PruneTemp --> PruneLen["Prune by Length"]
        PruneLen --> FilterZS["Filter Zero-shot"]
        FilterZS --> FSReady["Few-shot Ready Data"]
    end
    
    TaskProc --> FewData
    FSReady --> Formatting
```

Sources: [flan/v2/preprocessors.py:513-569]()

The pipeline involves:

1. **Basic Preprocessing**: Handles common tasks like text normalization, cleaning, and formatting
2. **Task-specific Processing**: Applies specialized processing for different task types
3. **Template Application**: Applies prompt templates to format data as instructions
4. **Tokenization**: Converts text into tokens for model input
5. **Few-Shot Processing**: For few-shot tasks, handles example selection and pruning

## Preprocessor Types

FLAN provides various preprocessors to handle different data transformation needs:

```mermaid
classDiagram
    class BasicPreprocessors {
        tokenize()
        format_from_feature_dictionary()
        reformat_passthrough()
        concatenate()
        negate()
    }
    
    class TemplatePreprocessors {
        get_formatter()
        get_batch_formatter()
        batch_apply_template()
        reformat_batched_example()
    }
    
    class TaskSpecificPreprocessors {
        format_options()
        format_options_non_deterministic()
        format_dialog()
        format_dialog_non_deterministic()
        rank_classification_from_options()
    }
    
    class FewShotPreprocessors {
        get_fewshot_num_tokens()
        prune_fewshot_examples_by_template_idx()
        prune_fewshot_examples_by_length()
        filter_zero_shot_in_few_shot()
    }
    
    class UtilityPreprocessors {
        add_template_info()
        add_source_info()
        remove_trailing_spaces()
        shuffle_dataset()
        filter_non_strings()
        filter_long_strings()
    }
    
    BasicPreprocessors <|-- TemplatePreprocessors
    BasicPreprocessors <|-- TaskSpecificPreprocessors
    BasicPreprocessors <|-- FewShotPreprocessors
    BasicPreprocessors <|-- UtilityPreprocessors
```

Sources: [flan/v2/preprocessors.py:27-156](), [flan/v2/preprocessors.py:226-236](), [flan/v2/preprocessors.py:317-492]()

### Basic Preprocessors

The fundamental preprocessing functions include:

- **Tokenization**: Converts text strings into token IDs using a specific vocabulary
  - `tokenize`: Basic tokenization using the specified vocabulary
  - `FLAN_TOKENIZE` and `FLAN_TOKENIZE_LM`: Standard tokenization pipelines

- **Text Manipulation**:
  - `format_from_feature_dictionary`: Formats strings using template patterns
  - `concatenate`: Combines multiple fields into one
  - `negate`: Negates numeric fields (used for masking)

Sources: [flan/v2/preprocessors.py:35-59](), [flan/v2/preprocessors.py:62-154](), [flan/v2/preprocessors.py:196-214]()

### Template Application Preprocessors

These preprocessors manage the application of templates to examples:

```mermaid
flowchart TD
    subgraph "Template Application Process"
        Raw["Raw Example"] --> Remove["Remove Unbatchable Features"]
        Remove --> Batch["Batch Examples"]
        Batch --> Apply["Apply Templates"]
        Apply --> Unbatch["Unbatch Examples"]
        Unbatch --> Merge["Merge Back Unbatchable Features"]
        Merge --> Final["Final Formatted Example"]
    end
```

- **Template Formatters**:
  - `get_formatter`: Creates simple template formatters
  - `get_batch_formatter`: Creates formatters for handling multiple templates

- **Batch Processing**:
  - `batch_apply_template`: Efficiently applies templates to batches
  - `reformat_batched_example`: Formats batched examples with templates
  - `example_batch_to_list` and `example_list_to_batch`: Convert between batch and list formats

Sources: [flan/v2/preprocessors.py:226-393]()

## Task-Specific Preprocessors

FLAN provides specialized preprocessors for different task types:

### Multiple-Choice Processing

```mermaid
flowchart LR
    Ex["Example with Options"] --> Format["format_options/format_options_non_deterministic"]
    Format --> Formatted["Formatted Options with Prompts"]
    Formatted --> Eval["rank_classification_from_options (for evaluation)"]
    Eval --> RCEx["Rank Classification Example"]
```

Multiple-choice processing involves:

- `format_options`: Deterministically formats options
- `format_options_non_deterministic`: Formats options with random variations
- `rank_classification_from_options`: Prepares examples for rank-based classification evaluation

The system supports a variety of multiple-choice formats with configurable option formatting:

| Format Type | Example |
|-------------|---------|
| Letter format | (A) option1 (B) option2 |
| Numbered format | 1. option1 2. option2 |
| Bullet format | • option1 • option2 |

Sources: [flan/v2/preprocessors.py:157-177](), [flan/v2/preprocessors.py:395-447](), [flan/v2/preprocessors.py:588-658]()

### Dialog Processing

```mermaid
flowchart LR
    Ex["Example with Dialog"] --> Format["format_dialog/format_dialog_non_deterministic"]
    Format --> Formatted["Formatted Dialog with Speaker Attribution"]
```

Dialog processing functions:

- `format_dialog`: Deterministically formats dialog turns
- `format_dialog_non_deterministic`: Formats dialog with random variations in speaker attribution

Dialog formatting supports various speaker attribution styles:

| Format Type | Example |
|-------------|---------|
| Person style | Person 1: ... Person 2: ... |
| Agent style | User: ... Assistant: ... |
| Custom style | Speaker A: ... Speaker B: ... |

Sources: [flan/v2/preprocessors.py:663-726](), [flan/v2/preprocessors.py:1189-1311]()

## Few-Shot Learning Support

FLAN provides robust support for few-shot learning through specialized preprocessors:

```mermaid
flowchart TD
    Examples["Few-shot Examples"] --> Count["get_fewshot_num_tokens()"]
    Count --> PruneTemp["prune_fewshot_examples_by_template_idx()"]
    PruneTemp --> PruneLen["prune_fewshot_examples_by_length()"]
    PruneLen --> Filter["filter_zero_shot_in_few_shot()"]
    Filter --> Ready["Few-shot Ready Examples"]
```

Key few-shot preprocessors:

- `get_fewshot_num_tokens`: Counts tokens in few-shot examples to manage context length
- `prune_fewshot_examples_by_template_idx`: Ensures exemplars match the same template as the input
- `prune_fewshot_examples_by_length`: Removes excessive exemplars to fit within input length limits
- `filter_zero_shot_in_few_shot`: Filters out cases with no exemplars
- `niv2_few_shot_exemplar_lookup_fn`: Looks up exemplars from NIv2 dataset for few-shot tasks

Sources: [flan/v2/preprocessors.py:513-569](), [flan/v2/preprocessors.py:1489-1512]()

## Utility Preprocessors

FLAN includes various utility preprocessors for common data manipulation needs:

- **Metadata Addition**:
  - `add_template_info`: Adds template type metadata
  - `add_source_info`: Adds source and dataset metadata
  
- **Text Cleaning**:
  - `remove_trailing_spaces`: Trims whitespace and newlines
  - `remove_trailing_spaces_escape_newlines`: Removes trailing spaces while preserving newlines
  
- **Data Filtering**:
  - `filter_non_strings`: Removes examples with empty fields
  - `filter_long_strings`: Filters examples with excessively long fields
  
- **Dataset Manipulation**:
  - `shuffle_dataset`: Randomly shuffles dataset
  - `strip_field`: Removes whitespace from specified fields

Sources: [flan/v2/preprocessors.py:451-464](), [flan/v2/preprocessors.py:467-510](), [flan/v2/preprocessors.py:1546-1586]()

## Task-Specific Data Processors

FLAN includes specialized preprocessors for common datasets and benchmarks:

```mermaid
flowchart LR
    TFDS["TFDS Sources"] --> TaskPrep["Task-Specific Preprocessors"]
    TaskPrep --> Formatted["Formatted Examples"]
    
    subgraph "Task-Specific Preprocessors"
        QA["trivia_qa(), nq_open(), tydiqa()"]
        MC["boolq(), rte(), arc(), anli(), hellaswag()"]
        Dialog["wiki_dialog(), task_master(), qrecc()"]
        COT["simple_cot_tsv()"]
        Code["drrepair(), dmcc()"]
    end
```

Examples include:

- **Question Answering**: `trivia_qa`, `nq_open`, `tydiqa`
- **Multiple Choice**: `boolq`, `rte`, `arc`, `anli`, `hellaswag`
- **Dialog**: `wiki_dialog`, `task_master`, `qrecc`
- **Chain-of-Thought**: `simple_cot_tsv`, `strip_the_answer_is_in_cot`
- **Code**: `drrepair`, `dmcc`

Each preprocessor handles dataset-specific quirks to convert them into a consistent format appropriate for instruction tuning.

Sources: [flan/v2/preprocessors.py:780-1485]()

## Integration with Task Registration

The preprocessors are integrated into the task registration system through task configurations. Each task configuration specifies a sequence of preprocessors to be applied to the data:

```mermaid
flowchart LR
    Data["Data Source"] --> TaskConfig["Task Configuration"]
    TaskConfig --> TaskReg["Task Registration"]
    
    subgraph "Task Configuration"
        Source["Source Definition"]
        Preprocessors["Preprocessor Sequence"]
        Metrics["Metric Functions"]
    end
    
    Preprocessors --> P1["Basic Preprocessors"]
    Preprocessors --> P2["Task-Specific Preprocessors"]
    Preprocessors --> P3["Template Formatters"]
    Preprocessors --> P4["Tokenization"]
```

Preprocessors are typically composed in a pipeline, with each preprocessor taking the output of the previous one and producing input for the next one.

Sources: [flan/v2/utils.py:252-316]()

## Template Variations and Few-Shot Learning

FLAN supports various template variations for instruction tuning:

| Template Type | Description | Example |
|---------------|-------------|---------|
| Zero-shot with options | Presents options with the question | "Answer this question: [Question]? Options: A. [Option A], B. [Option B]" |
| Zero-shot without options | No options presented | "Answer this question: [Question]?" |
| Few-shot with options | Provides examples before question with options | "Example 1: [Q1] Options: [Options] Answer: [A1] Now answer: [Q] Options: [Options]" |
| Few-shot without options | Examples without options | "Example 1: [Q1] Answer: [A1] Now answer: [Q]" |

These template variations are achieved through the combination of various preprocessors and template functions.

Sources: [flan/v2/preprocessors.py:237-316]()

## Conclusion

The FLAN data preprocessing system provides a flexible and powerful framework for transforming diverse datasets into a consistent format for instruction tuning. Through a combination of basic preprocessors, template formatters, and task-specific processors, FLAN supports a wide range of instruction formats and task types, enabling effective instruction tuning of large language models.

---

