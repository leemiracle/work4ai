<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 5 Data Pipeline and Environments · fetched 2026-11-13 -->

# Data Pipeline and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [examples/run_eval.py](examples/run_eval.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py](nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [nemo_rl/data/processors.py](nemo_rl/data/processors.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [tests/unit/data/datasets/test_arrow_text_dataset.py](tests/unit/data/datasets/test_arrow_text_dataset.py)
- [tests/unit/data/datasets/test_mmpr_tiny.py](tests/unit/data/datasets/test_mmpr_tiny.py)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/data/test_data_processor.py](tests/unit/data/test_data_processor.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)

</details>



## Purpose and Scope

This page explains how data flows through NeMo RL from raw datasets to training batches, and how environments evaluate model outputs. The data pipeline handles loading datasets, applying task-specific processing, formatting data into standardized structures (`DatumSpec`), and coordinating with environment actors for reward computation.

**Related pages:**
- For detailed dataset loading and processing mechanics, see [Dataset Loading and Processing](#5.1)
- For environment interface and implementation details, see [Task Environments](#5.2)
- For NeMo Gym integration specifics, see [NeMo Gym Integration](#5.3)
- For rollout execution mechanics, see [Rollout Execution](#5.4)

## High-Level Data Flow

The data pipeline transforms raw datasets into training batches through several stages, with environments providing feedback on generated outputs.

Title: System Data Flow from Raw Sources to Training
```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML["YAML Config<br/>grpo_math_1B.yaml"]
        DataConfig["DataConfig TypedDict<br/>nemo_rl/data/__init__.py"]
        EnvConfig["Environment Config<br/>env: {math, sliding_puzzle, ...}"]
    end
    
    subgraph "Dataset Loading"
        RawData["Raw Data Sources<br/>JSONL, HuggingFace, Local"]
        DatasetClass["Dataset Classes<br/>OpenMathInstruct2Dataset<br/>DeepScalerDataset<br/>NemoGymDataset"]
        TaskSpec["TaskDataSpec<br/>nemo_rl/data/interfaces.py"]
    end
    
    subgraph "Data Processing"
        Processor["Data Processor<br/>math_hf_data_processor<br/>sft_processor<br/>helpsteer3_data_processor"]
        DatumSpec["DatumSpec<br/>nemo_rl/data/interfaces.py"]
        ProcessedDataset["AllTaskProcessedDataset<br/>Standardized format"]
    end
    
    subgraph "DataLoader Layer"
        SingleLoader["StatefulDataLoader<br/>Checkpointable iterator"]
        MultiLoader["MultipleDataloaderWrapper<br/>Custom sampling logic"]
    end
    
    subgraph "Environment Layer"
        EnvActor["Environment Actors<br/>Ray Remote"]
        MathEnv["MathEnvironment"]
        PuzzleEnv["SlidingPuzzleEnv"]
        NemoGym["NemoGym Actor<br/>nemo_rl/environments/nemo_gym.py"]
    end
    
    subgraph "Training Loop"
        Prompt["Prompts<br/>num_prompts_per_step"]
        Generation["Generation Backend<br/>vLLM/SGLang"]
        Rollout["Rollout Execution<br/>nemo_rl/experience/rollouts.py"]
        Rewards["Rewards + Metadata"]
    end
    
    YAML --> DataConfig
    YAML --> EnvConfig
    DataConfig --> RawData
    RawData --> DatasetClass
    DataConfig --> TaskSpec
    
    DatasetClass --> Processor
    TaskSpec --> Processor
    Processor --> DatumSpec
    DatumSpec --> ProcessedDataset
    
    ProcessedDataset --> SingleLoader
    ProcessedDataset --> MultiLoader
    
    EnvConfig --> EnvActor
    EnvActor --> MathEnv
    EnvActor --> PuzzleEnv
    EnvActor --> NemoGym
    
    SingleLoader --> Prompt
    MultiLoader --> Prompt
    Prompt --> Generation
    Generation --> Rollout
    Rollout --> MathEnv
    Rollout --> PuzzleEnv
    Rollout --> NemoGym
    MathEnv --> Rewards
    PuzzleEnv --> Rewards
    NemoGym --> Rewards
```
Sources: [docs/guides/grpo.md:29-38](), [nemo_rl/data/processors.py:37-187](), [nemo_rl/experience/rollouts.py:15-54]()

## Data Configuration Structure

NeMo RL uses a structured configuration system to define the data pipeline. The `DataConfig` TypedDict governs how training and validation datasets are instantiated.

Title: Data Configuration Hierarchy
```mermaid
graph LR
    subgraph "DataConfig [nemo_rl/data/__init__.py]"
        MaxSeqLen["max_input_seq_length"]
        Shuffle["shuffle"]
        NumWorkers["num_workers"]
        
        subgraph "Dataset Configs"
            Train["train:<br/>ResponseDatasetConfig"]
            Val["validation:<br/>ResponseDatasetConfig"]
            Default["default:<br/>Default settings"]
        end
        
        subgraph "Multiple Dataloader"
            UseMulti["use_multiple_dataloader"]
            NumPerLoader["num_prompts_per_dataloader"]
            CustomFunc["custom_dataloader"]
        end
    end
    
    subgraph "ResponseDatasetConfig"
        DatasetName["dataset_name"]
        DataPath["data_path"]
        PromptFile["prompt_file"]
        EnvName["env_name"]
        SplitValSize["split_validation_size"]
    end
    
    Train --> ResponseDatasetConfig
    Val --> ResponseDatasetConfig
    Default --> ResponseDatasetConfig
```

| Field | Type | Description |
|-------|------|-------------|
| `max_input_seq_length` | `int` | Maximum sequence length for inputs [nemo_rl/data/__init__.py:49]() |
| `num_workers` | `int` | Number of DataLoader workers (8-10 recommended) [nemo_rl/data/__init__.py:59]() |
| `use_multiple_dataloader` | `bool` | Enable multiple dataloader support for GRPO [nemo_rl/data/__init__.py:62]() |
| `split_validation_size` | `float` | Fraction of training data to use for validation [nemo_rl/data/__init__.py:31]() |

Sources: [nemo_rl/data/__init__.py:18-75]()

## DatumSpec: Standardized Data Format

All raw data is transformed into a `DatumSpec`. This ensures that training algorithms like GRPO or SFT receive a uniform data structure regardless of the source.

**Key components of `DatumSpec`:** [nemo_rl/data/interfaces.py:18-33]()
- **`message_log`**: A list of messages (role/content) following the chat template format.
- **`extra_env_info`**: Metadata required by environments, such as the `ground_truth` for math verifiers [nemo_rl/data/processors.py:115]().
- **`loss_multiplier`**: A scalar (usually 1.0) used to mask out samples that exceed `max_seq_length` [nemo_rl/data/processors.py:171-178]().

Sources: [nemo_rl/data/interfaces.py:18-33](), [nemo_rl/data/processors.py:128-134]()

## Data Processor System

Data processors are functions that convert raw dictionary entries from a `Dataset` into the standardized `DatumSpec`.

Title: Processor Execution Flow
```mermaid
graph TB
    subgraph "Processor Input"
        RawEntry["Raw Dict<br/>{'problem': ..., 'answer': ...}"]
        TSpec["TaskDataSpec<br/>prompt_file, system_prompt"]
    end
    
    subgraph "Logic [nemo_rl/data/processors.py]"
        ChatTemp["get_formatted_message_log()"]
        Tokenize["tokenizer()"]
        Truncate["Length Truncation Logic"]
    end
    
    subgraph "Processor Output"
        DSpec["DatumSpec"]
    end
    
    RawEntry --> ChatTemp
    TSpec --> ChatTemp
    ChatTemp --> Tokenize
    Tokenize --> Truncate
    Truncate --> DSpec
```

Common processors include:
- `math_hf_data_processor`: Standard processor for math datasets [nemo_rl/data/processors.py:45]().
- `sft_processor`: Used for supervised fine-tuning, supports BOS/EOS addition [nemo_rl/data/processors.py:140]().
- `helpsteer3_data_processor`: Converts HelpSteer3 preference data into prompts for GRPO [nemo_rl/data/processors.py:37]().
- `preference_preprocessor`: Specifically for Reward Model (RM) and DPO training [nemo_rl/data/processors.py:190]().

Sources: [nemo_rl/data/processors.py:37-210]()

## Dataset Loading and DataLoader

The loading pipeline supports multiple datasets and automatic validation splitting.

1.  **Dataset Instantiation**: `load_response_dataset` is called based on the config [nemo_rl/data/datasets/response_datasets/__init__.py:98](). This function resolves dataset names to classes, including built-in datasets like `OpenMathInstruct2Dataset` [nemo_rl/data/datasets/response_datasets/__init__.py:49]() or external classes via dotted import paths [nemo_rl/data/datasets/utils.py:147-182]().
2.  **Task Processing**: The `AllTaskProcessedDataset` class wraps the raw data and applies the processors [tests/unit/data/test_data_processor.py:95-101]().
3.  **Validation Handling**: Validation sets can be split from training data via `split_validation_size` [docs/guides/grpo.md:71]() or loaded from separate configs [docs/guides/grpo.md:101-123]().
4.  **Collation**: `rl_collate_fn` handles batching of processed data [tests/unit/experience/test_rollouts.py:27]().

Sources: [nemo_rl/data/datasets/response_datasets/__init__.py:98-141](), [nemo_rl/data/datasets/utils.py:147-182](), [tests/unit/data/test_data_processor.py:95-101](), [docs/guides/grpo.md:71](), [docs/guides/grpo.md:101-123](), [tests/unit/experience/test_rollouts.py:27]()

## Task Environments

Environments provide the reward signals during RL training. They are typically implemented as Ray actors to allow for heavy computation (like running code or math verifiers) to happen in parallel with model generation.

Title: Task-to-Environment Mapping
```mermaid
graph TB
    subgraph "Data Samples"
        S1["Sample 1<br/>task_name: 'math'"]
        S2["Sample 2<br/>task_name: 'sliding_puzzle'"]
    end
    
    subgraph "Environment Registry"
        TaskMap["RayActorEnvironmentRegistry"]
    end
    
    subgraph "Ray Actors"
        MEnv["MathEnvironment"]
        PEnv["SlidingPuzzleEnv"]
    end
    
    S1 --> TaskMap
    S2 --> TaskMap
    TaskMap --> MEnv
    TaskMap --> PEnv
```

-   **`MathEnvironment`**: Verifies mathematical answers against ground truth [tests/unit/data/test_data_processor.py:44]().
-   **`SlidingPuzzleEnv`**: A logic-based game environment used for testing complex reasoning [tests/unit/experience/test_rollouts.py:41-46]().
-   **`NemoGym`**: A specialized integration for multi-turn, tool-using environments via HTTP-based communication [nemo_rl/environments/nemo_gym.py:170](). It supports features like detecting invalid tool calls and malformed thinking tags [nemo_rl/environments/nemo_gym.py:131-180]().

For details, see [Task Environments](#5.2) and [NeMo Gym Integration](#5.3).

Sources: [nemo_rl/environments/nemo_gym.py:131-180](), [nemo_rl/environments/nemo_gym.py:170](), [tests/unit/experience/test_rollouts.py:41-46](), [tests/unit/data/test_data_processor.py:44]()

## Rollout and Training Integration

During training, data flows from the dataloader to the generation backend, and then to the environments for feedback.

1.  **Sample Prompts**: The dataloader provides a batch of prompts based on `num_prompts_per_step`.
2.  **Generation**: The policy generates completions. For multi-turn, `AsyncRolloutImpl._run_single_rollout` coordinates multiple steps [nemo_rl/experience/rollout_manager.py:113](). Multimodal data, such as images, is attached to generation inputs via `_add_multimodal_generation_payload` [nemo_rl/experience/rollouts.py:120-169]() and reattached to results via `_reattach_original_multimodal_payloads` [nemo_rl/experience/rollouts.py:171-197]().
3.  **Evaluation**: Generated responses are sent to environments. NeMo Gym uses a `RolloutCollectionHelper` to manage multi-turn trajectories [nemo_rl/environments/nemo_gym.py:162](). Reward components can be extracted and validated for multi-reward scenarios [tests/unit/environments/test_nemo_gym.py:53-134]().
4.  **Reward Shaping**: Techniques like `EffortLevelsConfig` can be applied to penalize overly long responses [nemo_rl/experience/rollouts.py:129-154]().

For details, see [Rollout Execution](#5.4).

Sources: [nemo_rl/experience/rollout_manager.py:113](), [nemo_rl/experience/rollouts.py:120-169](), [nemo_rl/experience/rollouts.py:171-197](), [nemo_rl/environments/nemo_gym.py:162](), [tests/unit/environments/test_nemo_gym.py:53-134](), [nemo_rl/experience/rollouts.py:129-154]()

---

