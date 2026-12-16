<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 4 Data Processing · fetched 2026-12-07 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes how raw question-answering (QA) datasets are transformed into the training format required by Tree-GRPO. The processing pipeline converts datasets from standard QA format into ReAct-style prompts with structured tags that enable the LLM agent to perform multi-step reasoning with external retrieval.

For information about downloading the wiki corpus and E5 index, see [Dataset Download](#4.1). For details on processing individual dataset types, see [QA Dataset Processing](#4.2).

## Overview

The data processing system transforms multiple QA datasets into a unified parquet format with ReAct-style prompts. The pipeline handles both single-hop datasets (where answers can be found in a single retrieval step) and multi-hop datasets (requiring multiple reasoning and retrieval steps). The processing preserves ground truth answers for reward calculation during reinforcement learning training.

```mermaid
graph TB
    subgraph "Input Sources"
        FlashRAG["FlashRAG_Dataset<br/>/mnt/workspace/common/datas/FlashRAG_Dataset"]
        SingleHop["Single-hop Datasets<br/>nq, triviaqa, popqa"]
        MultiHop["Multi-hop Datasets<br/>hotpotqa, 2wikimultihopqa<br/>musique, bamboogle"]
    end
    
    subgraph "Processing Scripts"
        TrainScript["qa_search_train_merge.py"]
        TestScript["qa_search_test_merge.py"]
        SingleShell["data_process_singlehop.sh"]
        MultiShell["data_process_multihop.sh"]
    end
    
    subgraph "Core Functions"
        MakePrefix["make_prefix()<br/>Creates ReAct template"]
        MakeMapFn["make_map_fn()<br/>Transforms dataset examples"]
    end
    
    subgraph "Output Files"
        TrainParquet["train.parquet<br/>Training dataset"]
        TestParquet["test.parquet<br/>Test dataset"]
    end
    
    FlashRAG --> SingleHop
    FlashRAG --> MultiHop
    
    SingleHop --> SingleShell
    MultiHop --> MultiShell
    
    SingleShell --> TrainScript
    SingleShell --> TestScript
    MultiShell --> TrainScript
    MultiShell --> TestScript
    
    TrainScript --> MakePrefix
    TrainScript --> MakeMapFn
    TestScript --> MakePrefix
    TestScript --> MakeMapFn
    
    MakePrefix --> TrainParquet
    MakePrefix --> TestParquet
    MakeMapFn --> TrainParquet
    MakeMapFn --> TestParquet
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11](), [scripts/data_process/data_process_multihop.sh:1-11](), [scripts/data_process/qa_search_train_merge.py:1-106](), [scripts/data_process/qa_search_test_merge.py:1-116]()

## Dataset Categories

The processing pipeline supports two categories of QA datasets, distinguished by their reasoning complexity:

| Category | Datasets | Processing Script | Description |
|----------|----------|-------------------|-------------|
| **Single-hop** | Natural Questions (nq)<br/>TriviaQA (triviaqa)<br/>PopQA (popqa) | `data_process_singlehop.sh` | Questions answerable with a single retrieval and reasoning step |
| **Multi-hop** | HotpotQA (hotpotqa)<br/>2WikiMultihopQA (2wikimultihopqa)<br/>MuSiQue (musique)<br/>Bamboogle (bamboogle) | `data_process_multihop.sh` | Questions requiring multiple retrieval and reasoning steps |

**Sources:** [scripts/data_process/data_process_singlehop.sh:5-10](), [scripts/data_process/data_process_multihop.sh:5-10]()

## ReAct Prompt Template

The core transformation applied by the processing pipeline is the conversion of raw questions into ReAct-style prompts. The `make_prefix` function generates a structured prompt that instructs the LLM agent on how to use specific XML-style tags for reasoning and information retrieval.

### Template Structure

```mermaid
graph LR
    Question["Raw Question"] --> MakePrefix["make_prefix()"]
    
    subgraph "Template Components"
        Instruction["Instruction:<br/>Answer the given question"]
        Think["Reasoning Tag:<br/>&lt;think&gt; ... &lt;/think&gt;"]
        Search["Search Tag:<br/>&lt;search&gt; query &lt;/search&gt;"]
        Info["Information Tag:<br/>&lt;information&gt; ... &lt;/information&gt;"]
        Answer["Answer Tag:<br/>&lt;answer&gt; ... &lt;/answer&gt;"]
    end
    
    MakePrefix --> Instruction
    MakePrefix --> Think
    MakePrefix --> Search
    MakePrefix --> Info
    MakePrefix --> Answer
    
    Instruction --> FormattedPrompt["Formatted Prompt"]
    Think --> FormattedPrompt
    Search --> FormattedPrompt
    Info --> FormattedPrompt
    Answer --> FormattedPrompt
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

### Template Content

The template generated by `make_prefix` with `template_type='base'` includes:

1. **Task instruction**: "Answer the given question."
2. **Reasoning requirement**: Agent must use `` tags for reasoning after receiving new information
3. **Search capability**: Agent can call search engine using `<search>` query `</search>` tags
4. **Information delivery**: Search results are returned between `<information>` and `</information>` tags
5. **Answer format**: Final answer must be wrapped in `<answer>` and `</answer>` tags with minimal explanation

**Example prompt format:**
```
Answer the given question. You must conduct reasoning inside  first every time you get new information. After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. You can search as many times as your want. If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: What is the capital of China?
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:30-36](), [scripts/data_process/qa_search_test_merge.py:32-36]()

## Data Transformation Pipeline

The transformation process converts raw dataset examples into a structured format suitable for reinforcement learning training. Both `qa_search_train_merge.py` and `qa_search_test_merge.py` follow the same transformation logic.

```mermaid
flowchart TD
    LoadDataset["Load Dataset<br/>datasets.load_dataset()"]
    
    SelectSplit["Select Split<br/>train/test/dev"]
    
    ProcessFn["process_fn()<br/>Transform each example"]
    
    subgraph "Transformation Steps"
        NormalizeQ["Normalize Question<br/>Strip whitespace<br/>Add '?' if missing"]
        CreatePrompt["Create Prompt<br/>make_prefix()"]
        ExtractGT["Extract Ground Truth<br/>golden_answers"]
        BuildData["Build Data Structure"]
    end
    
    MapDataset["Map Dataset<br/>dataset.map()"]
    
    ConcatDatasets["Concatenate Datasets<br/>datasets.concatenate_datasets()"]
    
    SaveParquet["Save to Parquet<br/>to_parquet()"]
    
    LoadDataset --> SelectSplit
    SelectSplit --> MapDataset
    MapDataset --> ProcessFn
    ProcessFn --> NormalizeQ
    NormalizeQ --> CreatePrompt
    CreatePrompt --> ExtractGT
    ExtractGT --> BuildData
    BuildData --> ConcatDatasets
    ConcatDatasets --> SaveParquet
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:57-105](), [scripts/data_process/qa_search_test_merge.py:57-115]()

### Processing Function Implementation

The `make_map_fn` function creates a closure that captures the dataset split name and returns a processing function applied to each dataset example:

**Key transformation steps** ([scripts/data_process/qa_search_train_merge.py:64-89]()):

1. **Question normalization** (lines 65-67): Strip whitespace and ensure question ends with '?'
2. **Prompt generation** (line 68): Apply `make_prefix` to create ReAct-style prompt
3. **Solution extraction** (lines 69-71): Extract `golden_answers` as ground truth
4. **Data structure creation** (lines 73-88): Build dictionary with standardized fields

**Sources:** [scripts/data_process/qa_search_train_merge.py:62-91](), [scripts/data_process/qa_search_test_merge.py:72-101]()

## Output Data Format

The processed parquet files contain datasets with a standardized schema designed for the veRL reinforcement learning framework. Each example in the output parquet file is a dictionary with the following structure:

### Schema Definition

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | string | Source dataset name (e.g., "nq", "hotpotqa") |
| `prompt` | list[dict] | Chat-formatted prompt with role and content |
| `ability` | string | Task category, set to "fact-reasoning" |
| `reward_model` | dict | Reward configuration with style and ground truth |
| `extra_info` | dict | Metadata including split and index |

### Detailed Field Structures

**`prompt` field structure** ([scripts/data_process/qa_search_train_merge.py:75-78]()):
```python
[{
    "role": "user",
    "content": "<ReAct-formatted question with instructions>"
}]
```

**`reward_model` field structure** ([scripts/data_process/qa_search_train_merge.py:80-83]()):
```python
{
    "style": "rule",  # Indicates rule-based reward function
    "ground_truth": {
        "target": ["answer1", "answer2", ...]  # List of acceptable answers
    }
}
```

**`extra_info` field structure** ([scripts/data_process/qa_search_train_merge.py:84-87]()):
```python
{
    "split": "train",  # or "test", "dev"
    "index": 42        # Example index in original dataset
}
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

## Processing Workflow Execution

The shell scripts orchestrate the processing of multiple datasets through the Python scripts. Each script processes datasets for its category (single-hop or multi-hop) for both training and testing splits.

### Single-hop Processing Workflow

```mermaid
sequenceDiagram
    participant Shell as data_process_singlehop.sh
    participant TrainPy as qa_search_train_merge.py
    participant TestPy as qa_search_test_merge.py
    participant FlashRAG as FlashRAG_Dataset
    participant Output as Parquet Files
    
    Shell->>TrainPy: Execute with DATA=nq
    TrainPy->>FlashRAG: Load nq dataset
    FlashRAG-->>TrainPy: Return train split
    TrainPy->>TrainPy: Transform examples
    TrainPy->>Output: Write train.parquet
    
    Shell->>TestPy: Execute with DATA=nq,triviaqa,popqa
    TestPy->>FlashRAG: Load nq dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>FlashRAG: Load triviaqa dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>FlashRAG: Load popqa dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>TestPy: Concatenate datasets
    TestPy->>Output: Write test.parquet
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:4-10]()

### Multi-hop Processing Workflow

The multi-hop processing follows the same pattern but with different dataset selections:

- **Training data**: HotpotQA only ([scripts/data_process/data_process_multihop.sh:5-6]())
- **Test data**: HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle ([scripts/data_process/data_process_multihop.sh:9-10]())

**Sources:** [scripts/data_process/data_process_multihop.sh:4-10]()

## Dataset Split Selection

The processing scripts intelligently select the appropriate split from each source dataset based on availability:

```mermaid
graph TD
    LoadDS["Load Dataset"]
    
    CheckTest{"'test' split<br/>exists?"}
    CheckDev{"'dev' split<br/>exists?"}
    
    UseTest["Use test split"]
    UseDev["Use dev split"]
    UseTrain["Use train split"]
    
    LoadDS --> CheckTest
    CheckTest -->|Yes| UseTest
    CheckTest -->|No| CheckDev
    CheckDev -->|Yes| UseDev
    CheckDev -->|No| UseTrain
```

This fallback mechanism ensures compatibility with datasets that use different split naming conventions ([scripts/data_process/qa_search_test_merge.py:61-69]()).

**Sources:** [scripts/data_process/qa_search_test_merge.py:61-69]()

## File Output and Storage

The processing scripts write parquet files to local directories and optionally copy them to HDFS for distributed storage:

**Local output** ([scripts/data_process/qa_search_train_merge.py:96-100]()):
- Training data: `{local_dir}/train.parquet`
- Test data: `{local_dir}/test.parquet`

**Optional HDFS copy** ([scripts/data_process/qa_search_train_merge.py:102-105]()):
- If `--hdfs_dir` is provided, creates directory and copies local files to HDFS using `verl.utils.hdfs_io` utilities

**Sources:** [scripts/data_process/qa_search_train_merge.py:96-105](), [scripts/data_process/qa_search_test_merge.py:106-115]()

## Configuration and Usage

### Command-line Arguments

Both processing scripts accept the following arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--local_dir` | `./data/nq_search` | Local directory for output parquet files |
| `--hdfs_dir` | `None` | Optional HDFS directory for distributed storage |
| `--template_type` | `base` | ReAct template type (currently only 'base' supported) |
| `--data_sources` | `nq` | Comma-separated list of dataset names |

**Sources:** [scripts/data_process/qa_search_train_merge.py:43-48](), [scripts/data_process/qa_search_test_merge.py:43-48]()

### Example Invocation

**Single-hop training data:**
```bash
python scripts/data_process/qa_search_train_merge.py \
    --local_dir /path/to/data \
    --data_sources nq
```

**Multi-hop test data:**
```bash
python scripts/data_process/qa_search_test_merge.py \
    --local_dir /path/to/data \
    --data_sources hotpotqa,2wikimultihopqa,musique,bamboogle
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11](), [scripts/data_process/data_process_multihop.sh:1-11]()

## Integration with Training Pipeline

The processed parquet files serve as input to the Tree-GRPO and baseline GRPO training workflows. The standardized format enables:

1. **Prompt delivery**: The `prompt` field provides the ReAct-formatted question to the LLM agent
2. **Reward calculation**: The `reward_model.ground_truth` field enables automatic answer verification
3. **Dataset tracking**: The `data_source` and `extra_info` fields support analysis and debugging
4. **Batch processing**: Parquet format enables efficient data loading in the veRL framework

For details on how this data is consumed during training, see [Training Workflows](#6).

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

---

