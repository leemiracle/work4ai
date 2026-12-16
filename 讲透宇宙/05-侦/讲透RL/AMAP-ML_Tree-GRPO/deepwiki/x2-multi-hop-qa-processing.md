<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Multi-hop QA Processing · fetched 2026-12-07 -->

# Multi-hop QA Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes the processing pipeline for multi-hop question answering datasets used in Tree-GRPO training. Multi-hop QA tasks require reasoning across multiple pieces of information retrieved from different sources, making them more complex than single-hop queries. The processing scripts transform raw multi-hop QA datasets into ReAct-formatted training data stored as parquet files.

For single-hop QA processing (Natural Questions, TriviaQA, PopQA), see [Single-hop QA Processing](#4.2.2). For the overall data preparation workflow, see [Data Preparation](#2.2).

---

## Supported Datasets

The multi-hop processing pipeline supports four datasets from the FlashRAG benchmark:

| Dataset | Source | Description |
|---------|--------|-------------|
| **HotpotQA** | FlashRAG_Dataset | Multi-hop questions requiring reasoning over Wikipedia paragraphs |
| **2WikiMultihopQA** | FlashRAG_Dataset | Questions requiring bridge reasoning across two Wikipedia entities |
| **MuSiQue** | FlashRAG_Dataset | Multi-hop questions with compositional reasoning |
| **Bamboogle** | FlashRAG_Dataset | Adversarial multi-hop questions designed to be challenging |

All datasets are accessed through the FlashRAG unified interface located at `/mnt/workspace/common/datas/FlashRAG_Dataset`.

**Sources:** [scripts/data_process/data_process_multihop.sh:1-11]()

---

## Processing Workflow

The multi-hop QA processing consists of two main stages executed via `data_process_multihop.sh`:

```mermaid
graph LR
    Raw["FlashRAG_Dataset<br/>Repository"] --> TrainScript["qa_search_train_merge.py"]
    Raw --> TestScript["qa_search_test_merge.py"]
    
    TrainScript --> TrainParquet["train.parquet<br/>(HotpotQA only)"]
    TestScript --> TestParquet["test.parquet<br/>(All 4 datasets)"]
    
    TrainParquet --> Training["Tree-GRPO<br/>Training"]
    TestParquet --> Eval["Model<br/>Evaluation"]
```

**Stage 1: Training Data Processing**
- Processes only **HotpotQA** training split
- Executed via `qa_search_train_merge.py`
- Outputs: `train.parquet`

**Stage 2: Test Data Processing**
- Processes all four datasets: HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle
- Executed via `qa_search_test_merge.py`
- Outputs: `test.parquet`

**Sources:** [scripts/data_process/data_process_multihop.sh:4-10]()

---

## Script Components

### Main Processing Scripts

```mermaid
graph TB
    subgraph "qa_search_train_merge.py"
        TrainMain["Main Entry Point"] --> TrainLoad["datasets.load_dataset()"]
        TrainLoad --> TrainMap["train_dataset.map()"]
        TrainMap --> TrainMakeFn["make_map_fn('train')"]
        TrainMakeFn --> TrainProcess["process_fn()"]
        TrainProcess --> TrainPrefix["make_prefix()"]
        TrainPrefix --> TrainOutput["Output Structure"]
        TrainMap --> TrainConcat["datasets.concatenate_datasets()"]
        TrainConcat --> TrainParquet["to_parquet('train.parquet')"]
    end
    
    subgraph "qa_search_test_merge.py"
        TestMain["Main Entry Point"] --> TestLoad["datasets.load_dataset()"]
        TestLoad --> TestSplit["Select test/dev/train split"]
        TestSplit --> TestMap["test_dataset.map()"]
        TestMap --> TestMakeFn["make_map_fn('test')"]
        TestMakeFn --> TestProcess["process_fn()"]
        TestProcess --> TestPrefix["make_prefix()"]
        TestPrefix --> TestOutput["Output Structure"]
        TestMap --> TestConcat["datasets.concatenate_datasets()"]
        TestConcat --> TestParquet["to_parquet('test.parquet')"]
    end
```

Both scripts follow identical processing logic with different dataset selections.

**Sources:** [scripts/data_process/qa_search_train_merge.py:42-105](), [scripts/data_process/qa_search_test_merge.py:42-116]()

---

## Data Transformation Pipeline

### Input Format

Raw FlashRAG datasets contain question-answer pairs with the following fields:

| Field | Description |
|-------|-------------|
| `question` | The multi-hop question text |
| `golden_answers` | List of acceptable answer strings |
| Additional metadata | Dataset-specific fields (ignored) |

### Prompt Template Generation

The `make_prefix()` function converts raw questions into ReAct-formatted prompts using the `'base'` template type:

```mermaid
flowchart LR
    Question["Raw Question"] --> Normalize["Normalize Text<br/>(strip, add '?')"]
    Normalize --> Template["Apply ReAct Template"]
    Template --> Prompt["Full Prompt with<br/>Instructions"]
    
    Template -.contains.-> ThinkTag["<br/>Reasoning"]
    Template -.contains.-> SearchTag["<search> </search><br/>Queries"]
    Template -.contains.-> InfoTag["<information> </information><br/>Results"]
    Template -.contains.-> AnswerTag["<answer> </answer><br/>Final Answer"]
```

The template instructs the model to:
1. **Reason** inside `<think>` tags after receiving new information
2. **Search** by generating queries inside `<search>` tags
3. **Receive** search results inside `<information>` tags (populated by retrieval server)
4. **Answer** by providing the final answer inside `<answer>` tags

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

---

## Output Data Structure

### Parquet Schema

Each processed example contains the following fields:

```mermaid
graph TB
    Example["Processed Example"] --> DataSource["data_source<br/>(str)"]
    Example --> Prompt["prompt<br/>(list)"]
    Example --> Ability["ability<br/>(str)"]
    Example --> Reward["reward_model<br/>(dict)"]
    Example --> Extra["extra_info<br/>(dict)"]
    
    Prompt --> Role["role: 'user'"]
    Prompt --> Content["content: full ReAct prompt"]
    
    Reward --> Style["style: 'rule'"]
    Reward --> GroundTruth["ground_truth<br/>(dict)"]
    
    GroundTruth --> Target["target: golden_answers"]
    
    Extra --> Split["split: 'train'/'test'"]
    Extra --> Index["index: int"]
```

**Complete Field Specification:**

| Field Path | Type | Description | Example |
|------------|------|-------------|---------|
| `data_source` | str | Dataset identifier | `"hotpotqa"` |
| `prompt` | list[dict] | User message with ReAct instructions | `[{"role": "user", "content": "..."}]` |
| `ability` | str | Task category | `"fact-reasoning"` |
| `reward_model.style` | str | Reward computation method | `"rule"` |
| `reward_model.ground_truth.target` | list[str] | Acceptable answer strings | `["Beijing", "beijing"]` |
| `extra_info.split` | str | Dataset split | `"train"` or `"test"` |
| `extra_info.index` | int | Example index within split | `0, 1, 2, ...` |

**Sources:** [scripts/data_process/qa_search_train_merge.py:64-89](), [scripts/data_process/qa_search_test_merge.py:74-99]()

---

## Processing Implementation Details

### Question Normalization

Both scripts normalize questions before template application:

1. **Strip whitespace:** `example['question'].strip()`
2. **Ensure question mark:** Add `'?'` if not present at end

This ensures consistent formatting for the language model.

**Sources:** [scripts/data_process/qa_search_train_merge.py:65-67](), [scripts/data_process/qa_search_test_merge.py:75-77]()

### Dataset Split Selection (Test Processing)

The test processing script (`qa_search_test_merge.py`) implements fallback logic for split selection:

```mermaid
graph TD
    LoadDataset["Load Dataset from FlashRAG"] --> CheckTest{"'test' split<br/>exists?"}
    CheckTest -->|Yes| UseTest["Use 'test' split"]
    CheckTest -->|No| CheckDev{"'dev' split<br/>exists?"}
    CheckDev -->|Yes| UseDev["Use 'dev' split"]
    CheckDev -->|No| UseTrain["Use 'train' split"]
    
    UseTest --> Process["Process Examples"]
    UseDev --> Process
    UseTrain --> Process
```

This accommodates varying split naming conventions across datasets.

**Sources:** [scripts/data_process/qa_search_test_merge.py:61-69]()

---

## Execution via Shell Script

### data_process_multihop.sh

The orchestration script defines environment variables and executes both processing stages:

```bash
WORK_DIR=directory-to-code/TreeGRPO
LOCAL_DIR=directory-to-data

# Stage 1: Training data (HotpotQA only)
DATA=hotpotqa
python $WORK_DIR/scripts/data_process/qa_search_train_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA

# Stage 2: Test data (All multi-hop datasets)
DATA=hotpotqa,2wikimultihopqa,musique,bamboogle
python $WORK_DIR/scripts/data_process/qa_search_test_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA
```

### Command-line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--local_dir` | `./data/nq_search` | Output directory for parquet files |
| `--hdfs_dir` | `None` | Optional HDFS destination for distributed storage |
| `--template_type` | `'base'` | ReAct prompt template variant |
| `--data_sources` | `'nq'` | Comma-separated dataset names |

**Sources:** [scripts/data_process/data_process_multihop.sh:1-11](), [scripts/data_process/qa_search_train_merge.py:43-48]()

---

## Code Entity Reference

### Function Mapping

```mermaid
graph LR
    makePrefix["make_prefix(dp, template_type)"] --> genPrompt["Returns ReAct-formatted prompt string"]
    
    makeMapFn["make_map_fn(split)"] --> processFn["Returns process_fn closure"]
    
    processFn --> normalizeQ["Normalize question text"]
    processFn --> callPrefix["Call make_prefix()"]
    processFn --> buildStruct["Build output dict structure"]
    
    buildStruct --> dataSource["data_source field"]
    buildStruct --> promptField["prompt field"]
    buildStruct --> abilityField["ability field"]
    buildStruct --> rewardField["reward_model field"]
    buildStruct --> extraField["extra_info field"]
```

### Key Code Locations

| Component | Train Script | Test Script |
|-----------|-------------|-------------|
| Prefix generation | [qa_search_train_merge.py:26-39]() | [qa_search_test_merge.py:26-39]() |
| Process function factory | [qa_search_train_merge.py:62-91]() | [qa_search_test_merge.py:72-101]() |
| Dataset loading | [qa_search_train_merge.py:57]() | [qa_search_test_merge.py:57-69]() |
| Mapping application | [qa_search_train_merge.py:93]() | [qa_search_test_merge.py:103]() |
| Concatenation | [qa_search_train_merge.py:99]() | [qa_search_test_merge.py:109]() |
| Parquet export | [qa_search_train_merge.py:100]() | [qa_search_test_merge.py:110]() |

**Sources:** [scripts/data_process/qa_search_train_merge.py:1-106](), [scripts/data_process/qa_search_test_merge.py:1-116]()

---

## Integration with Training Pipeline

The generated parquet files integrate with the Tree-GRPO training system as follows:

```mermaid
graph TB
    TrainParquet["train.parquet<br/>(HotpotQA)"] --> TrainLoader["Training DataLoader"]
    TestParquet["test.parquet<br/>(4 datasets)"] --> EvalLoader["Evaluation DataLoader"]
    
    TrainLoader --> TreeGRPO["Tree-GRPO Algorithm"]
    EvalLoader --> Metrics["Evaluation Metrics"]
    
    TreeGRPO --> TreeSearch["LLMGenerationTreeSearchManager"]
    TreeSearch --> SearchServer["Retrieval Server<br/>(Local E5 or Bing)"]
    
    SearchServer --> InfoTag["Populates <information> tags"]
    InfoTag --> Model["Language Model<br/>generates <think>, <search>, <answer>"]
    
    Model --> RewardCalc["Reward Calculation"]
    RewardCalc --> GroundTruth["Uses ground_truth.target<br/>from parquet"]
    
    Metrics --> GroundTruth
```

The `reward_model.ground_truth.target` field provides the reference answers for computing rewards during Tree-GRPO training (see [Reward Mechanisms](#3.1.3)) and evaluation metrics.

**Sources:** [scripts/data_process/qa_search_train_merge.py:69-82](), [scripts/data_process/qa_search_test_merge.py:79-92]()

---

