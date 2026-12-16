<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 6 Data Pipeline · fetched 2026-11-22 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/preparation/prepare_data.rst](AgentGym-RL/docs/preparation/prepare_data.rst)
- [AgentGym-RL/docs/preparation/reward_function.rst](AgentGym-RL/docs/preparation/reward_function.rst)

</details>



This page covers the complete data pipeline in verl, from raw dataset preparation through reward computation during RL training. The data pipeline handles the transformation of raw datasets into structured training data, manages data loading during training, and implements reward computation for reinforcement learning.

For information about specific training algorithms that consume this data, see [RL Algorithms](#5). For configuration of data pipeline components, see [Configuration](#7).

## Overview

The verl data pipeline consists of three main stages:

1. **Data Preparation**: Converting raw datasets into standardized parquet format with required fields
2. **Runtime Data Loading**: Loading and batching data during training via `RLHFDataset`
3. **Reward Computation**: Computing rewards for generated responses using `RewardManager` and task-specific reward functions

## Data Preparation Pipeline

### Preprocessing Architecture

The data preparation process transforms raw datasets from HuggingFace into standardized parquet files suitable for RL training. Each dataset requires a custom preprocessing script that implements the `make_map_fn` function.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        HF["HuggingFace Datasets<br/>GSM8K, MATH, etc."]
        CUSTOM["Custom Datasets"]
    end
    
    subgraph "Preprocessing Scripts"
        LOAD["datasets.load_dataset()"]
        MAP_FN["make_map_fn(split)<br/>Custom preprocessing logic"]
        EXTRACT["extract_solution()<br/>Task-specific extraction"]
    end
    
    subgraph "Standardized Output"
        PARQUET["Parquet Files<br/>train.parquet<br/>test.parquet"]
    end
    
    subgraph "Required Fields"
        FIELDS["data_source: dataset name<br/>prompt: chat template format<br/>ability: task category<br/>reward_model: ground truth info<br/>extra_info: metadata"]
    end
    
    HF --> LOAD
    CUSTOM --> LOAD
    LOAD --> MAP_FN
    MAP_FN --> EXTRACT
    EXTRACT --> PARQUET
    PARQUET --> FIELDS
```

**Data Format Requirements**

Each processed data record must contain these five standardized fields:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `data_source` | string | Dataset identifier for reward routing | `"openai/gsm8k"` |
| `prompt` | list[dict] | HuggingFace chat template format | `[{"role": "user", "content": "What is 2+2?"}]` |
| `ability` | string | Task category classification | `"math"`, `"reasoning"` |
| `reward_model` | dict | Ground truth and reward configuration | `{"style": "rule", "ground_truth": "4"}` |
| `extra_info` | dict | Additional metadata | `{"split": "train", "index": 123}` |

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:70-86]()

### GSM8K Preprocessing Example

The GSM8K dataset preprocessing demonstrates the typical implementation pattern:

```mermaid
graph LR
    subgraph "GSM8K Processing"
        RAW["Raw GSM8K<br/>question + answer"]
        EXTRACT["extract_solution()<br/>Regex: #### (number)"]
        TEMPLATE["Chat Template<br/>Add instruction"]
        STRUCT["Structured Data<br/>5 required fields"]
    end
    
    subgraph "Implementation Functions"
        MAKE_MAP["make_map_fn('train')<br/>make_map_fn('test')"]
        PROCESS["process_fn(example, idx)"]
    end
    
    RAW --> EXTRACT
    RAW --> TEMPLATE
    EXTRACT --> STRUCT
    TEMPLATE --> STRUCT
    MAKE_MAP --> PROCESS
    PROCESS --> STRUCT
```

The `extract_solution` function extracts numerical answers from GSM8K solution strings using regex pattern matching to find answers after the "####" marker.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:89-127]()

## Runtime Data Flow

### Training Data Pipeline

During training, the data flows through several components before reaching the RL algorithm:

```mermaid
graph TB
    subgraph "Data Loading"
        PARQUET_FILES["Parquet Files<br/>train.parquet"]
        RLHF_DATASET["RLHFDataset<br/>Data loading & batching"]
        TOKENIZER["Tokenizer<br/>Chat template application"]
    end
    
    subgraph "Model Inference"
        ACTOR["Actor Model<br/>Response generation"]
        RESPONSES["Generated Responses<br/>Token sequences"]
    end
    
    subgraph "Reward Computation"
        DATA_PROTO["DataProto<br/>input_ids, responses<br/>ground_truth, data_source"]
        REWARD_MGR["RewardManager<br/>__call__ method"]
        COMPUTE_SCORE["compute_score_fn<br/>Task-specific scoring"]
    end
    
    subgraph "Training Update"
        PPO_TRAINER["PPO Trainer<br/>Policy updates"]
    end
    
    PARQUET_FILES --> RLHF_DATASET
    RLHF_DATASET --> TOKENIZER
    TOKENIZER --> ACTOR
    ACTOR --> RESPONSES
    RESPONSES --> DATA_PROTO
    DATA_PROTO --> REWARD_MGR
    REWARD_MGR --> COMPUTE_SCORE
    COMPUTE_SCORE --> PPO_TRAINER
```

The `RLHFDataset` class handles loading parquet files and applying tokenization with chat templates. The `DataProto` object encapsulates all data needed for reward computation, including both tensor data (`input_ids`, `attention_mask`, `responses`) and non-tensor metadata (`ground_truth`, `data_source`).

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:14-34]()

## Reward Computation System

### RewardManager Architecture

The `RewardManager` serves as the central component for computing rewards during training. It routes different datasets to appropriate reward functions based on the `data_source` field.

```mermaid
graph TB
    subgraph "RewardManager Components"
        CALL["__call__(data_proto)<br/>Main entry point"]
        DETOKENIZE["Detokenize responses<br/>Convert tokens to text"]
        ROUTE["Dataset routing<br/>Based on data_source"]
    end
    
    subgraph "Reward Functions"
        GSM8K_FN["gsm8k.py<br/>Rule-based matching<br/>Format + correctness scoring"]
        MATH_FN["math.py<br/>Answer extraction<br/>Mathematical equivalence"]
        REWARD_MODEL["HuggingFace AutoModel<br/>Model-based scoring"]
    end
    
    subgraph "Input Data"
        INPUT_IDS["input_ids<br/>Prompt + response tokens"]
        RESPONSES["responses<br/>Response token sequences"]
        GROUND_TRUTH["ground_truth<br/>Expected answer string"]
        DATA_SOURCE["data_source<br/>Dataset identifier"]
    end
    
    INPUT_IDS --> CALL
    RESPONSES --> CALL
    GROUND_TRUTH --> CALL
    DATA_SOURCE --> CALL
    
    CALL --> DETOKENIZE
    DETOKENIZE --> ROUTE
    ROUTE --> GSM8K_FN
    ROUTE --> MATH_FN
    ROUTE --> REWARD_MODEL
```

### Task-Specific Reward Functions

Different datasets require specialized reward computation approaches:

| Dataset | Reward Function | Scoring Method | Implementation |
|---------|-----------------|----------------|----------------|
| GSM8K | Rule-based | Format checking + exact match | `verl/utils/reward_score/gsm8k.py` |
| MATH | Rule-based | Answer extraction + equivalence | `verl/utils/reward_score/math.py` |
| HH-RLHF | Model-based | Neural reward model scoring | HuggingFace AutoModel |
| Code Tasks | Sandbox-based | Execution testing (coming soon) | External sandbox |

**GSM8K Scoring Logic:**
- Correct answer + correct format: 1.0 points
- Incorrect answer + correct format: 0.1 points  
- Incorrect format: 0.0 points

The reward functions operate on detokenized response strings and ground truth strings, returning numerical scores that guide the RL training process.

Sources: [AgentGym-RL/docs/preparation/reward_function.rst:36-47]()

## Implementation Guide

### Creating Custom Dataset Processors

To add support for a new dataset, implement these key functions:

1. **Extract Solution Function**: Parse ground truth from raw data
```python
def extract_solution(solution_str):
    # Task-specific parsing logic
    # Return standardized ground truth string
```

2. **Map Function Factory**: Create dataset-specific preprocessing
```python
def make_map_fn(split):
    def process_fn(example, idx):
        return {
            "data_source": "your_dataset_name",
            "prompt": [{"role": "user", "content": processed_question}],
            "ability": "task_category",
            "reward_model": {"style": "rule", "ground_truth": solution},
            "extra_info": {"split": split, "index": idx}
        }
    return process_fn
```

### Adding Custom Reward Functions

New reward functions should be implemented in the `verl/utils/reward_score/` directory and follow the `compute_score_fn` interface that takes response strings and ground truth strings as input.

Sources: [AgentGym-RL/docs/preparation/prepare_data.rst:61-127](), [AgentGym-RL/docs/preparation/reward_function.rst:1-47]()

---

