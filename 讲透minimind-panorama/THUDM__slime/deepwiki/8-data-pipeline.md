<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 8 Data Pipeline · fetched 2026-11-26 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)

</details>



## Purpose and Scope

The Data Pipeline encompasses all data loading, processing, and batch construction mechanisms throughout slime's training workflow. This includes dataset loading from files, sample creation and lifecycle management, multimodal data processing, chat template application, and the conversion of samples into packed sequences for both rollout generation and training.

This is a high-level overview of the data flow. For deep technical details, refer to the following child pages:
- [Dataset Loading and Schema](#8.1) — Document JSONL/Parquet loading, input-key/label-key mapping, and dataset filtering.
- [Multimodal Data Processing](#8.2) — Explain `process_vision_info`, image/video tensor processing, and multimodal-keys configuration.
- [Chat Templates and Tokenization](#8.3) — Cover `apply-chat-template`, message formatting, and tokenizer integration.
- [Sample and RolloutBatch Data Structures](#8.4) — Define `Sample` and `RolloutBatch` types, field descriptions, and usage in training/rollout.
- [Data Source and Buffer Management](#8.5) — Explain `DataSource` interface, buffer operations, partial rollout support, and sample recycling; also covers the external rollout buffer server plugin (`slime_plugins/rollout_buffer`) for decoupled data generation.

---

## Dataset Loading and File Formats

The `read_file` function [slime/utils/data.py:24-75]() provides unified loading of prompt data from JSONL and Parquet files. It abstracts the underlying file formats and provides a consistent interface for the rest of the pipeline, supporting generalized row slicing [slime/utils/data.py:77-84]() and length filtering to exclude sequences exceeding maximum token thresholds [slime/utils/data.py:87-140]().

For details, see [Dataset Loading and Schema](#8.1).

Sources: [slime/utils/data.py:24-140]()

---

## Sample Data Structure

The `Sample` dataclass [slime/utils/types.py:94-182]() is the central unit of data in slime. It tracks a prompt through its entire lifecycle: from initial loading to generation, reward assignment, and finally gradient computation. It includes metadata for advanced RL features like speculative decoding (`SpecInfo` [slime/utils/types.py:154]()) and log probability collection.

Title: "SampleLifecycleSystemToCodeMapping"
```mermaid
graph LR
    subgraph Natural_Language_Space
        PromptText[""Prompt Text""] --> S_PROMPT[""Sample.prompt""]
        ModelResponse[""Model Response""] --> S_RESP[""Sample.response""]
        RewardValue[""Human/Model Reward""] --> S_REWARD[""Sample.reward""]
    end

    subgraph Code_Entity_Space
        S_OBJ[""Sample slime/utils/types.py:94""]
        S_PROMPT
        S_TOKENS[""Sample.tokens slime/utils/types.py:109""]
        S_RESP
        S_REWARD
        S_STATUS[""Sample.status slime/utils/types.py:140""]
        S_TOPP[""rollout_top_p_token_ids slime/utils/types.py:124""]
    end

    S_PROMPT --> S_TOKENS
    S_TOKENS --> S_RESP
    S_STATUS --> S_OBJ
    S_RESP --> S_TOPP
```

For details, see [Sample and RolloutBatch Data Structures](#8.4).

Sources: [slime/utils/types.py:94-182]()

---

## Multimodal Data Processing

Slime supports vision-language models (VLM) by processing images and videos into tensors. The `_build_messages` function [slime/utils/data.py:142-175]() handles the extraction of visual inputs and placeholder identification, integrating with specialized utilities like `process_vision_info` [slime/utils/processing_utils.py:133-152]() for extracting visual data across multimodal configurations.

For details, see [Multimodal Data Processing](#8.2).

Sources: [slime/utils/data.py:87-175](), [slime/utils/processing_utils.py:133-152]()

---

## Chat Templates and Tokenization

To ensure compatibility between training and inference, slime integrates with standard HuggingFace tokenizers and processors via `load_tokenizer` [slime/utils/processing_utils.py:18-19]() and `load_processor` [slime/utils/processing_utils.py:85-97](). Message formatting converts flat text into conversation lists, while incremental appending and top-p replay handle log probabilities and rollout metadata [slime/utils/types.py:13-196]().

For details, see [Chat Templates and Tokenization](#8.3).

Sources: [slime/utils/data.py:142-175](), [slime/utils/processing_utils.py:18-97](), [slime/utils/types.py:13-196]()

---

## Data Source and Buffer Management

The data pipeline manages the flow of prompts and generated samples through specialized actors and buffers, such as `DataSource` [slime/rollout/data_source.py:17-48](), `RolloutDataSource` [slime/rollout/data_source.py:50-166](), and `RolloutDataSourceWithBuffer` [slime/rollout/data_source.py:168-191](). Background workers maintain asynchronous prompt generation pipelines [slime/rollout/fully_async_rollout.py:82-100]().

For details, see [Data Source and Buffer Management](#8.5).

Sources: [slime/rollout/data_source.py:17-191](), [slime/rollout/fully_async_rollout.py:82-100]()

---

## Data Flow: From File to Training Batch

The following diagram bridges the high-level data flow with specific code entities responsible for each stage.

Title: "DataPipelineFlowMapping"
```mermaid
graph TB
    subgraph Natural_Language_Space
        NL_Prompt[""Raw Prompt Text""] --> NL_Filtered[""Filtered Prompt Dataset""]
    end

    subgraph Code_Entity_Space
        D_LOAD["read_file slime/utils/data.py:24"]
        D_PROC["_build_messages slime/utils/data.py:142"]
        D_FILT["filter_long_prompt slime/utils/data.py:87"]
        S_TYPE["Sample slime/utils/types.py:94"]
        S_APPEND["append_response_tokens slime/utils/types.py:196"]
        DS_CLASS["RolloutDataSource slime/rollout/data_source.py:50"]
    end

    NL_Prompt --> D_LOAD
    D_LOAD --> D_PROC
    D_PROC --> D_FILT
    D_FILT --> DS_CLASS
    DS_CLASS --> S_TYPE
    S_TYPE --> S_APPEND
```

Sources: [slime/utils/data.py:24-142](), [slime/utils/types.py:13-196](), [slime/rollout/data_source.py:50-166]()

---

