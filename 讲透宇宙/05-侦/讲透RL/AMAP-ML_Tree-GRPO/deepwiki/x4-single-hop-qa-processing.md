<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Single-hop QA Processing · fetched 2026-12-07 -->

# Single-hop QA Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes the processing pipeline for single-hop question answering datasets used in Tree-GRPO training. Single-hop QA tasks require retrieving information from a single source to answer a question, in contrast to multi-hop QA which requires reasoning across multiple information sources.

The three datasets processed here are:
- **Natural Questions (NQ)** - Questions from Google search queries with Wikipedia-based answers
- **TriviaQA** - Trivia questions with multiple supporting documents
- **PopQA** - Popular entity-focused questions

For multi-hop QA processing (HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle), see [Multi-hop QA Processing](#4.2.1).

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11]()

---

## Overview

The single-hop QA processing pipeline transforms raw question-answer pairs from Hugging Face datasets into structured parquet files with ReAct-style prompts. The system wraps each question in a template that instructs the LLM agent to use `<search>`, ` first every time you get new information. \
After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. \
You can search as many times as your want. \
If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: {question}\n
```

### Action Tags

| Tag Pair | Purpose | Example |
|----------|---------|---------|
| `` | Internal reasoning after receiving information | `` |
| `<search>...</search>` | Trigger retrieval server query | `<search>What is the capital of France?</search>` |
| `<information>...</information>` | Search engine response (auto-inserted) | `<information>Paris is the capital...</information>` |
| `<answer>...</answer>` | Final answer to question | `<answer>Paris</answer>` |

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

### Template Types

The system supports different template types via the `--template_type` argument:

- **`base`**: Works with any base model (default)
- Other types raise `NotImplementedError`

The template is noted to require coordination with reward computation in `reward_score/countdown.py` (see comment at [scripts/data_process/qa_search_train_merge.py:29]()).

**Sources:** [scripts/data_process/qa_search_train_merge.py:30-38]()

---

## Output Data Schema

### Parquet File Structure

Both training and test processors produce parquet files with the following schema:

```mermaid
classDiagram
    class ParquetRecord {
        +string data_source
        +list~dict~ prompt
        +string ability
        +dict reward_model
        +dict extra_info
    }
    
    class PromptMessage {
        +string role
        +string content
    }
    
    class RewardModel {
        +string style
        +dict ground_truth
    }
    
    class GroundTruth {
        +list~string~ target
    }
    
    class ExtraInfo {
        +string split
        +int index
    }
    
    ParquetRecord *-- PromptMessage : contains
    ParquetRecord *-- RewardModel : contains
    ParquetRecord *-- ExtraInfo : contains
    RewardModel *-- GroundTruth : contains
```

### Field Descriptions

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `data_source` | string | Dataset identifier | `"nq"`, `"triviaqa"`, `"popqa"` |
| `prompt` | list[dict] | Chat-style message with role and content | `[{"role": "user", "content": "..."}]` |
| `ability` | string | Task category | `"fact-reasoning"` |
| `reward_model.style` | string | Reward computation method | `"rule"` |
| `reward_model.ground_truth.target` | list[string] | Acceptable answers | `["Paris", "paris"]` |
| `extra_info.split` | string | Dataset split | `"train"`, `"test"` |
| `extra_info.index` | int | Example index in original dataset | `0`, `1`, `2`, ... |

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

### Example Record

Here's what a processed example looks like in the parquet file:

```python
{
    "data_source": "nq",
    "prompt": [
        {
            "role": "user",
            "content": "Answer the given question. You must conduct reasoning inside  first every time you get new information. After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. You can search as many times as your want. If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: What is the capital of France?\n"
        }
    ],
    "ability": "fact-reasoning",
    "reward_model": {
        "style": "rule",
        "ground_truth": {
            "target": ["Paris", "paris"]
        }
    },
    "extra_info": {
        "split": "train",
        "index": 0
    }
}
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-98]()

---

## Command-Line Interface

### Script Arguments

Both processing scripts accept the same command-line arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--local_dir` | string | `./data/nq_search` | Local directory for output parquet files |
| `--hdfs_dir` | string | `None` | Optional HDFS directory for remote storage |
| `--template_type` | string | `base` | Prompt template style |
| `--data_sources` | string | `nq` | Comma-separated dataset identifiers |

**Sources:** [scripts/data_process/qa_search_train_merge.py:43-48](), [scripts/data_process/qa_search_test_merge.py:43-48]()

### Usage Examples

**Training Data Processing:**
```bash
python qa_search_train_merge.py \
    --local_dir /path/to/output \
    --data_sources nq
```

**Test Data Processing:**
```bash
python qa_search_test_merge.py \
    --local_dir /path/to/output \
    --data_sources nq,triviaqa,popqa
```

**With HDFS Upload:**
```bash
python qa_search_train_merge.py \
    --local_dir /path/to/output \
    --hdfs_dir hdfs://path/to/remote \
    --data_sources nq
```

The HDFS functionality (lines 102-105 in both scripts) automatically copies processed files to a distributed filesystem if specified.

**Sources:** [scripts/data_process/data_process_singlehop.sh:4-10](), [scripts/data_process/qa_search_train_merge.py:102-105](), [scripts/data_process/qa_search_test_merge.py:112-115]()

---

## Dataset Concatenation

### Multi-Dataset Merging

For test data, the script processes multiple datasets and concatenates them:

```mermaid
graph TD
    subgraph "Per-Dataset Processing"
        NQ_DATA["NQ Dataset"] --> NQ_MAP["Apply process_fn"]
        TRIVIA_DATA["TriviaQA Dataset"] --> TRIVIA_MAP["Apply process_fn"]
        POP_DATA["PopQA Dataset"] --> POP_MAP["Apply process_fn"]
    end
    
    subgraph "Accumulation"
        NQ_MAP --> LIST["all_dataset list"]
        TRIVIA_MAP --> LIST
        POP_MAP --> LIST
    end
    
    subgraph "Concatenation"
        LIST --> CONCAT["datasets.concatenate_datasets()"]
    end
    
    subgraph "Output"
        CONCAT --> PARQUET["test.parquet"]
    end
```

The concatenation logic iterates through comma-separated data sources:

1. Parse `--data_sources` argument by splitting on commas ([scripts/data_process/qa_search_test_merge.py:51]())
2. Load each dataset from FlashRAG_Dataset ([scripts/data_process/qa_search_test_merge.py:54-69]())
3. Apply `process_fn` mapping with indices ([scripts/data_process/qa_search_test_merge.py:103]())
4. Append to `all_dataset` list ([scripts/data_process/qa_search_test_merge.py:104]())
5. Concatenate all datasets ([scripts/data_process/qa_search_test_merge.py:109]())
6. Write to parquet ([scripts/data_process/qa_search_test_merge.py:110]())

**Sources:** [scripts/data_process/qa_search_test_merge.py:51-110](), [scripts/data_process/qa_search_train_merge.py:52-100]()

---

## Integration with Training Pipeline

### Downstream Consumption

The processed parquet files are consumed by the RL training workflows described in section [6](#6). The data flows as follows:

```mermaid
flowchart LR
    subgraph "This Module Output"
        TRAIN_P["train.parquet<br/>(NQ)"]
        TEST_P["test.parquet<br/>(NQ+TriviaQA+PopQA)"]
    end
    
    subgraph "RL Training"
        LOADER["Data Loader"]
        TREEGRPO["Tree-GRPO Training"]
        GRPO["Baseline GRPO"]
    end
    
    subgraph "Evaluation"
        EVAL["Test Evaluation"]
    end
    
    TRAIN_P --> LOADER
    TEST_P --> LOADER
    
    LOADER --> TREEGRPO
    LOADER --> GRPO
    LOADER --> EVAL
```

The reward model configuration (`"style": "rule"`) indicates rule-based reward computation, which is implemented in the reward scoring modules referenced by the comment at [scripts/data_process/qa_search_train_merge.py:29]().

**Sources:** [scripts/data_process/qa_search_train_merge.py:80-82](), [scripts/data_process/qa_search_test_merge.py:90-92]()

---

## Key Implementation Details

### Function Closures for Dataset Mapping

Both scripts use a closure pattern to create dataset mapping functions:

```python
def make_map_fn(split):
    def process_fn(example, idx):
        # Transformation logic
        return data
    return process_fn

train_dataset = train_dataset.map(function=make_map_fn('train'), with_indices=True)
```

This pattern allows the inner `process_fn` to capture the `split` variable while receiving `example` and `idx` from the Hugging Face datasets `map()` method.

**Sources:** [scripts/data_process/qa_search_train_merge.py:62-93](), [scripts/data_process/qa_search_test_merge.py:72-103]()

### Index Tracking

Each example is assigned a unique identifier through the `extra_info` field, combining:
- **split**: The dataset split name (`"train"`, `"test"`, `"dev"`)
- **index**: The example's position in the original dataset (via `with_indices=True`)

This enables tracking individual examples through the training pipeline for debugging and analysis.

**Sources:** [scripts/data_process/qa_search_train_merge.py:84-87](), [scripts/data_process/qa_search_test_merge.py:94-97]()

### HDFS Integration

The scripts support optional HDFS upload for distributed storage:

```python
if hdfs_dir is not None:
    makedirs(hdfs_dir)
    copy(src=local_dir, dst=hdfs_dir)
```

This uses the `verl.utils.hdfs_io` module for filesystem operations compatible with Hadoop Distributed File System.

**Sources:** [scripts/data_process/qa_search_train_merge.py:102-105](), [scripts/data_process/qa_search_test_merge.py:112-115]()

---

