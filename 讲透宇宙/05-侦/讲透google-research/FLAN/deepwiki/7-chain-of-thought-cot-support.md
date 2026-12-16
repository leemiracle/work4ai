<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 7 Chain-of-Thought (CoT) Support · fetched 2026-11-24 -->

# Chain-of-Thought (CoT) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/cot_data/gsm8k_train.tsv](flan/v2/cot_data/gsm8k_train.tsv)
- [flan/v2/task_configs.py](flan/v2/task_configs.py)

</details>



Chain-of-Thought (CoT) is a key capability within the FLAN instruction tuning framework that enables models to generate step-by-step reasoning paths before producing final answers. This document covers the CoT implementation in FLAN v2, including dataset support, task configuration, and integration with the broader FLAN system. For information about Few-Shot learning capabilities, see [Few-Shot Learning](#6).

## 1. Overview of Chain-of-Thought

Chain-of-Thought support enables language models to explain their reasoning process, breaking down complex problems into intermediate steps before arriving at a final answer. In FLAN, CoT is implemented through specialized datasets where inputs are paired with not just answers but also reasoning steps.

```mermaid
flowchart LR
    subgraph "Chain-of-Thought Example"
        Input["Problem: If John has 5 apples and \ngives 2 to Mary, how many does he have left?"]
        Reasoning["Reasoning: John started with 5 apples. \nHe gave 2 apples to Mary. \nSo he has 5 - 2 = 3 apples left."]
        Answer["Answer: 3"]
        Input --> Reasoning --> Answer
    end
```

CoT enables models to learn explicit reasoning patterns, which can improve performance on complex tasks like mathematical word problems, logical reasoning, and multi-step inference.

Sources: [flan/v2/task_configs.py:74-104]()

## 2. CoT Datasets

FLAN incorporates several Chain-of-Thought datasets covering diverse reasoning tasks. These datasets are categorized into two types based on annotation quality:

1. **High-quality CoT datasets** (prefix: `cot_`)
2. **Lower-quality CoT datasets** (prefix: `stream_`)

### 2.1 Available CoT Datasets

| Dataset Name | Type | Description | Examples |
|--------------|------|-------------|----------|
| gsm8k | cot | Grade school math word problems | 7,473 |
| strategyqa | cot | Strategic reasoning questions | 2,061 |
| creak | cot | Commonsense reasoning | 6,915 |
| qasc | cot | Question answering | 1,084 |
| esnli | cot | Natural language inference with explanations | 36,174 |
| ecqa | cot | Commonsense question answering with explanations | 7,112 |
| sensemaking | cot | Common sense reasoning | 6,070 |
| aqua | stream | Algebraic word problems | 2,728 |
| qed | stream | Explanations for question answering | 5,154 |

The datasets are stored in TSV format with each example containing a problem statement, answer, and a reasoning path.

Sources: [flan/v2/task_configs.py:78-88](), [flan/v2/cot_data/gsm8k_train.tsv:1-20]()

### 2.2 CoT Dataset Structure

CoT datasets are structured as tab-separated values (TSV) files with three columns:

```
Question<tab>Answer<tab>Reasoning
```

For example, from the GSM8K dataset:

```
Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?	72	Natalia sold 48 / 2 = 24 clips in May. Natalia sold 48 + 24 = 72 clips altogether in April and May.
```

These datasets are designed to teach models to reproduce human-like reasoning paths.

Sources: [flan/v2/cot_data/gsm8k_train.tsv:1-3]()

## 3. CoT Task Configuration and Registration

CoT tasks are configured and registered in the FLAN system similar to other task types but with specific preprocessing requirements.

```mermaid
flowchart TB
    subgraph "CoT Task Registration Process"
        Data["CoT Dataset (.tsv)"]
        Config["Create TaskConfig"]
        Preproc["Add simple_cot_tsv preprocessor"]
        SourceInfo["Add source_info preprocessor"]
        Register["Register task in COT_TASK_CONFIGS"]
        
        Data --> Config
        Config --> Preproc
        Preproc --> SourceInfo
        SourceInfo --> Register
        
        subgraph "Optional Input Inversion"
            II_Copy["Copy task config"]
            II_SourceInfo["Update source_info with '_ii' suffix"]
            Register --> II_Copy
            II_Copy --> II_SourceInfo
            II_SourceInfo --> II_Register["Register in COT_II_TASK_CONFIGS"]
        end
    end
```

### 3.1 Task Configuration

CoT tasks are configured using the `TaskConfig` class with specialized preprocessors. For each dataset, a configuration is created that:

1. Defines the data source (path to TSV file)
2. Specifies the preprocessors for handling CoT data
3. Adds metadata about the source
4. Optionally creates an input-inverted version

A typical CoT task configuration looks like:

```python
COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"] = TaskConfig(
    source=seqio.TextLineDataSource(
        {"train": os.path.join(COT_DATA_PATH, f"{dataset_name}_train.tsv")},
        num_input_examples={"train": nlines}),
    preprocessors=[prep.simple_cot_tsv, cot_prep_fn],
    postprocess_fn=None,
    metric_fns=[],
)
```

Sources: [flan/v2/task_configs.py:90-98]()

### 3.2 Input Inversion

FLAN also supports "input inversion" for CoT tasks, where the model learns to generate questions given reasoning and answers. This provides additional training flexibility. Input inverted tasks are registered with the prefix `cot_input_inversion_`:

```python
cot_ii_tname = f"{cot_type}_input_inversion_{dataset_name}"
COT_II_TASK_CONFIGS[cot_ii_tname] = copy.deepcopy(COT_TASK_CONFIGS[f"{cot_type}_{dataset_name}"])
cot_ii_prep_fn = functools.partial(prep.add_source_info,
    task_name=f"{cot_type}_{dataset_name}_ii", task_source="CoT")
COT_II_TASK_CONFIGS[cot_ii_tname].preprocessors = COT_II_TASK_CONFIGS[cot_ii_tname].preprocessors[:-1] + [cot_ii_prep_fn]
```

Sources: [flan/v2/task_configs.py:99-104]()

## 4. CoT Preprocessing

Chain-of-Thought preprocessing in FLAN transforms the raw TSV data into the format needed for model training.

### 4.1 Simple CoT TSV Preprocessor

The main preprocessor for CoT data is `simple_cot_tsv`, which:

1. Parses the tab-separated entries
2. Extracts the question, answer, and reasoning path
3. Formats them according to FLAN's data structure

Additionally, each task receives a source info preprocessor (`add_source_info`) that adds metadata such as task name and source.

### 4.2 Preprocessor Data Flow

```mermaid
flowchart LR
    TSV["TSV File\n(Question, Answer, Reasoning)"] --> Parse["Parse Line"]
    Parse --> Extract["Extract Fields"]
    Extract --> Format["Format as FLAN Example"]
    Format --> Metadata["Add Source Metadata"]
    Metadata --> Final["Model-Ready Example"]
```

The preprocessed examples are then ready to be incorporated into different mixture templates, such as zero-shot or few-shot variations.

Sources: [flan/v2/task_configs.py:95]()

## 5. Integration with FLAN System

Chain-of-Thought capability is fully integrated with the broader FLAN instruction tuning system, enabling it to be part of different training mixtures.

### 5.1 CoT in FLAN Mixture Hierarchy

```mermaid
flowchart TD
    subgraph "FLAN Mixture Hierarchy"
        ALL["All Tasks"]
        
        ALL --> FLAN2021["FLAN 2021 Tasks"]
        ALL --> T0["T0/P3 Tasks"]
        ALL --> NIV2["Natural Instructions v2"]
        ALL --> COT["Chain-of-Thought Tasks"]
        ALL --> DIALOG["Dialog Tasks"]
        
        COT --> COT_HQ["High-Quality CoT\n(cot prefix)"]
        COT --> COT_LQ["Lower-Quality CoT\n(stream prefix)"]
        COT --> COT_II["Input Inverted CoT"]
        
        subgraph "Template Variations"
            ZS["Zero-shot"]
            FS["Few-shot"]
            OPT["With Options"]
            NOOPT["Without Options"]
        end
        
        COT_HQ & COT_LQ & COT_II --> ZS & FS & OPT & NOOPT
    end
```

CoT tasks can be used with different prompting templates (zero-shot, few-shot, with/without options) during mixture creation. The inclusion of CoT tasks in the FLAN mixture helps the model develop reasoning capabilities across different domains.

### 5.2 Task Mixing Process

After registration, CoT tasks become available for inclusion in FLAN's task mixtures:

1. CoT tasks are stored in the `COT_TASK_CONFIGS` and `COT_II_TASK_CONFIGS` dictionaries
2. These dictionaries are merged into `ALL_CANDIDATE_TASK_CONFIGS`
3. The mixture creation system selects tasks from this dictionary based on the desired mixture configuration
4. Tasks can be combined with different templates and rates to create the final training mixture

The system includes a special `cot_submix` that includes all Chain-of-Thought tasks grouped together.

Sources: [flan/v2/task_configs.py:267-270](), [flan/v2/task_configs.py:273-282]()

## 6. Use Cases and Benefits

Chain-of-Thought support in FLAN provides several key benefits:

1. **Improved reasoning capabilities**: Models learn to break down complex problems into steps
2. **Interpretability**: The reasoning paths make model thinking more transparent
3. **Versatility**: CoT can be applied to diverse reasoning tasks, from math to commonsense reasoning
4. **Instruction diversity**: Adds another dimension to FLAN's instruction tuning approach

The inclusion of both high-quality and lower-quality reasoning datasets provides robust training signal for models to develop step-by-step reasoning capabilities.

Sources: [flan/v2/task_configs.py:74-104]()

## Summary

Chain-of-Thought support is a crucial component of the FLAN instruction tuning framework, enabling models to learn explicit reasoning strategies. Through specialized datasets, task configurations, and preprocessing, FLAN incorporates CoT across various reasoning domains and integrates it seamlessly with the broader instruction tuning approach. The CoT capability contributes significantly to FLAN's effectiveness in training language models to solve complex reasoning tasks.

---

