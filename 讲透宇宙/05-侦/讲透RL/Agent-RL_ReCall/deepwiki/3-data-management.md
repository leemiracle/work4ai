<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 3 Data Management · fetched 2026-12-07 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download_dataset.sh](data/download_dataset.sh)
- [data/prepare_musique_recall.py](data/prepare_musique_recall.py)

</details>



## Purpose and Scope

This document provides an overview of data management in the ReCall system, covering how raw question-answering datasets are transformed into the structured format required for reinforcement learning training with tool augmentation. The data management system handles dataset acquisition, preprocessing, tool schema embedding, and format standardization.

For detailed information about specific dataset preparation scripts, see [Dataset Preparation](#3.1). For the technical specification of training data formats and schema structures, see [Training Data Format](#3.2).

## Overview

The ReCall data management system transforms traditional multi-hop question-answering datasets into a format suitable for training language models with tool reasoning capabilities. The system embeds tool schemas and execution environments directly into training data, enabling models to learn tool usage through reinforcement learning without requiring supervised tool-calling trajectories.

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Raw Datasets"
        RD1["hotpotqa/train.jsonl<br/>hotpotqa/dev.jsonl"]
        RD2["2wikimultihopqa/train.jsonl<br/>2wikimultihopqa/dev.jsonl"]  
        RD3["musique/train.jsonl<br/>musique/dev.jsonl"]
        RD4["bamboogle/test.jsonl"]
    end
    
    subgraph "Data Preparation Pipeline"
        DP1["download_dataset.sh<br/>Dataset Acquisition"]
        DP2["prepare_musique_recall.py<br/>Data Transformation"]
        DP3["Tool Schema Embedding"]
        DP4["Environment Code Injection"]
    end
    
    subgraph "Processed Training Data"
        PTD1["train.parquet<br/>Structured Training Data"]
        PTD2["test.parquet<br/>Structured Validation Data"]
    end
    
    subgraph "Training System Integration"
        TSI1["VERL Training Pipeline"]
        TSI2["PPO Reinforcement Learning"]
    end
    
    RD1 --> DP1
    RD2 --> DP1  
    RD3 --> DP1
    RD4 --> DP1
    
    DP1 --> DP2
    DP2 --> DP3
    DP3 --> DP4
    
    DP4 --> PTD1
    DP4 --> PTD2
    
    PTD1 --> TSI1
    PTD2 --> TSI1
    TSI1 --> TSI2
```

**Data Transformation Pipeline**

The data flow demonstrates how raw QA datasets from various sources are systematically transformed through embedding tool schemas and environment code to create training data suitable for reinforcement learning.

*Sources: data/download_dataset.sh, data/prepare_musique_recall.py*

## Dataset Sources

The ReCall system utilizes several multi-hop question-answering datasets, all sourced from the FlashRAG datasets repository:

| Dataset | Purpose | Files |
|---------|---------|-------|
| **HotpotQA** | Multi-hop reasoning evaluation | `train.jsonl`, `dev.jsonl` |
| **2WikiMultiHopQA** | Wikipedia-based multi-hop QA | `train.jsonl`, `dev.jsonl` |
| **MuSiQue** | Primary training dataset | `train.jsonl`, `dev.jsonl` |
| **Bamboogle** | Evaluation benchmark | `test.jsonl` |

These datasets are downloaded using the automated script at [data/download_dataset.sh:1-18]() which retrieves data from the Hugging Face FlashRAG datasets repository.

*Sources: data/download_dataset.sh*

## Tool Schema Integration

```mermaid
graph LR
    subgraph "Raw Question Data"
        RQD1["question: 'What is the population of...'"]
        RQD2["golden_answers: ['answer1', 'answer2']"]
        RQD3["id: 'unique_identifier'"]
    end
    
    subgraph "Tool Schema Embedding"
        TSE1["wikipedia_search_schemas<br/>Function Definition"]
        TSE2["wikipedia_search_env<br/>Environment Code"]
        TSE3["Tool Parameters<br/>query, top_n"]
    end
    
    subgraph "Structured Training Record"
        STR1["data_source: 'musique_re_call'"]
        STR2["question: original_question"]
        STR3["ability: 're_call'"]
        STR4["reward_model: rule-based"]
        STR5["extra_info: embedded schemas"]
    end
    
    RQD1 --> STR2
    RQD2 --> STR4
    RQD3 --> STR5
    
    TSE1 --> STR5
    TSE2 --> STR5
    TSE3 --> STR5
```

**Schema Embedding Process**

The transformation process embeds Wikipedia search tool capabilities directly into each training example, including function schemas and execution environment code.

*Sources: data/prepare_musique_recall.py*

## Training Data Structure

Each processed training example follows a standardized structure that integrates tool capabilities with the original question-answer pairs:

```json
{
    "data_source": "musique_re_call",
    "question": "original question text",
    "ability": "re_call", 
    "reward_model": {
        "style": "rule",
        "ground_truth": ["answer1", "answer2"]
    },
    "extra_info": {
        "id": "unique_identifier",
        "env": "wikipedia_search_env code",
        "func_schemas": "tool_function_schemas"
    }
}
```

The `wikipedia_search_env` contains executable Python code for the search tool [data/prepare_musique_recall.py:9-24](), while `func_schemas` contains the JSON schema definition for the tool's interface [data/prepare_musique_recall.py:26-49]().

## Data Processing Implementation

The main data preparation logic in `prepare_musique_recall.py` performs several key transformations:

1. **Data Loading**: Reads JSONL files using the `jsonlines` library [data/prepare_musique_recall.py:66-68]()
2. **Schema Embedding**: Injects Wikipedia search tool definitions into each example [data/prepare_musique_recall.py:79-83]()
3. **Format Standardization**: Converts to the unified training format [data/prepare_musique_recall.py:71-84]()
4. **Dataset Splitting**: Creates train/test splits with sampling [data/prepare_musique_recall.py:92-107]()
5. **Output Generation**: Saves processed data as Parquet files [data/prepare_musique_recall.py:112-113]()

The system ensures reproducibility by setting a fixed random seed [data/prepare_musique_recall.py:7]() and maintains data provenance through consistent naming conventions.

## Integration with Training Pipeline

The processed training data integrates seamlessly with the VERL training framework through the standardized format. The embedded tool schemas enable the model to understand available capabilities, while the environment code provides the execution context needed for tool interaction during reinforcement learning.

The reward model configuration supports rule-based evaluation using ground truth answers, enabling automated assessment of model performance without requiring human annotation of tool usage trajectories.

*Sources: data/prepare_musique_recall.py, data/download_dataset.sh*

---

