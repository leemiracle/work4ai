<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 7 Sampling and Evaluation · fetched 2026-11-13 -->

# Sampling and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [install.sh](install.sh)
- [train/sample.py](train/sample.py)
- [train/utils.py](train/utils.py)

</details>



## Purpose and Scope

This document details the sampling and evaluation functionality in HALOs (Human-centered Alignment Loss Optimization). It covers how to generate text from trained models and evaluate their performance using standardized benchmarks. The primary focus is on the sampling script `train.sample.py`, which enables efficient generation from models trained with the HALOs framework, and on the evaluation process using lm-evaluation-harness.

For information about generating feedback datasets for further training, see [Feedback Dataset Generation](#8).

## Sampling Process Overview

HALOs provides a dedicated script for sampling from trained models. This process allows you to generate text completions from models for various datasets, which can then be used for human evaluation, automatic evaluation, or to create new training data.

```mermaid
flowchart TD
    A["Trained Model"] --> B["train.sample.py"]
    B --> |"Uses vLLM"| C["Batched Generation"]
    B --> |"Configure via CLI"| D["Sampling Parameters"]
    D --> |"temperature, top_p, etc."| C
    C --> E["JSON Output File"]
    E --> F["Evaluation"]
    E --> G["Human Review"]
    E --> H["New Training Data"]
    
    subgraph "Sampling Parameters"
        D1["temperature"]
        D2["top_p"]
        D3["max_tokens"]
        D4["num_samples_per_prompt"]
    end
```

Sources: [train/sample.py:1-148]()

## Using the Sampling Script

The sampling script `train.sample.py` leverages vLLM for efficient batched generation. It supports multi-GPU inference and can generate multiple samples per prompt.

### Command Line Interface

The basic usage pattern is:

```
python -m train.sample /path/to/model --output_file samples.json --datasets dataset_name
```

Key command-line arguments include:

| Argument | Description | Default |
|----------|-------------|---------|
| `model_path` | Path to the local model folder or HuggingFace repo | (required) |
| `--output_file` | Path to save the output JSON file | outputs.json |
| `--datasets` | Space-separated list of datasets to sample from | alpacaeval |
| `--gpu_count` | Number of GPUs to use | 1 |
| `--temperature` | Sampling temperature | 0.7 |
| `--top_p` | Top-p sampling parameter | 0.95 |
| `--max_tokens` | Maximum number of tokens to generate | 2048 |
| `--num_samples_per_prompt` | Number of samples per input prompt | 1 |
| `--split` | Dataset split to use (train/test) | test |

Sources: [train/sample.py:131-147]()

### Example Command

To generate 4 samples per prompt from the AlpacaEval dataset using a locally saved model:

```
python -m train.sample /models/llama3-8B-sft/FINAL --output_file outputs.json --gpu_count 4 --datasets alpacaeval --num_samples_per_prompt 4
```

Sources: [train/sample.py:4-5]()

## Output Format

The sampling script produces a JSON file with structured entries containing the following fields:

```mermaid
classDiagram
    class "Output JSON Entry" {
        +prompt: Array~Dict~
        +instruction: String
        +output: String
        +generator: String
        +dataset: String
        +split: String
        +prompt_id: Integer
        +sample_id: Integer
        +type: String
    }
```

Each JSON entry contains:

| Field | Description |
|-------|-------------|
| `prompt` | List of key-value pairs with speaker and content |
| `instruction` | Only for one-turn eval datasets like alpacaeval |
| `output` | Clean output text, without chat template |
| `generator` | Path to the model used for generation |
| `dataset` | Name of the source dataset |
| `split` | Either 'train' or 'test' |
| `prompt_id` | Unique integer ID for the prompt |
| `sample_id` | Integer from 0 to k-1 for one of k samples per prompt |
| `type` | "sample" |

The combination of `prompt_id` and `sample_id` uniquely identifies each entry.

Sources: [train/sample.py:7-20](), [train/sample.py:105-121]()

## Implementation Details

### Sampling Architecture

The sampling process in HALOs uses vLLM to efficiently generate text from models:

```mermaid
flowchart TD
    A["main()"] --> B["validate_datasets()"]
    A --> C["set_offline_if_needed()"]
    A --> D["Load model & tokenizer"]
    D --> |"vLLM.LLM"| E["llm"]
    D --> |"AutoTokenizer"| F["tokenizer"]
    
    A --> G["Create SamplingParams"]
    G --> |"temperature, top_p, etc."| H["sampling_params"]
    
    A --> I["Process each dataset"]
    I --> J["Initialize SFTDataLoader"]
    J --> K["Process batches"]
    K --> L["llm.generate()"]
    L --> M["Process responses"]
    M --> N["StreamingJSONWriter"]
    N --> O["Write outputs to file"]
```

Sources: [train/sample.py:58-129]()

### Key Components

1. **Model Loading**: Models are loaded using vLLM, which enables efficient distributed inference
2. **Tokenizer Setup**: The tokenizer is loaded from the model path, with a chat template from 'config/template.jinja'
3. **Dataset Processing**: Each requested dataset is processed through an `SFTDataLoader`
4. **Batched Generation**: Prompts are processed in batches for efficiency
5. **Output Formatting**: Responses are cleaned and formatted into a structured JSON format

Sources: [train/sample.py:64-68](), [train/sample.py:88-96]()

## Evaluation

HALOs integrates with `lm-evaluation-harness` for standardized evaluation of models on popular benchmarks.

### Supported Benchmarks

The default installation includes several key benchmarks:

| Benchmark | Description |
|-----------|-------------|
| winogrande | Common sense reasoning |
| mmlu | Massive Multitask Language Understanding |
| gsm8k_cot | Grade School Math with chain-of-thought |
| bbh_cot_fewshot | Big Bench Hard with chain-of-thought few-shot |
| arc_easy | AI2 Reasoning Challenge (easy) |
| arc_challenge | AI2 Reasoning Challenge (challenge) |
| hellaswag | Commonsense NLI task |
| ifeval | Instruction-following evaluation |
| alpaca_eval | Human preference alignment evaluation |

Sources: [install.sh:23-31]()

### Evaluation Workflow

```mermaid
flowchart LR
    A["Trained Model"] --> B["train.sample.py"]
    B --> C["Generated Samples (JSON)"]
    C --> D["lm-evaluation-harness"]
    D --> E["Evaluation Metrics"]
    E --> F["Model Comparison"]
    
    subgraph "lm-evaluation-harness tasks"
        G["winogrande"]
        H["mmlu"]
        I["gsm8k_cot"]
        J["bbh_cot_fewshot"]
        K["arc_easy/challenge"]
        L["hellaswag"]
        M["ifeval"]
        N["alpaca_eval"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
```

Sources: [install.sh:19-31]()

## Practical Tips for Sampling and Evaluation

### Multi-GPU Sampling

For faster generation with large models, you can distribute inference across multiple GPUs using the `--gpu_count` parameter. vLLM will automatically handle tensor parallelism for efficient inference.

```
python -m train.sample /models/llama3-70B-sft/FINAL --gpu_count 8 --datasets alpacaeval
```

### Efficient JSON Writing

The sampling system uses `StreamingJSONWriter` to write outputs in a streaming fashion, which means:
- Output file is written incrementally as samples are generated
- Disk writes are flushed after each sample
- Progress is preserved even if the process is interrupted

This is particularly useful for large sampling runs that may take hours or days to complete.

Sources: [train/utils.py:20-39]()

### Offline Mode Support

The sampling script includes support for offline mode. If no valid HuggingFace token is found or if offline mode is explicitly enabled, the system will operate in offline mode, which is useful for environments without internet access.

Sources: [train/utils.py:70-81]()

## Integration with Training Pipeline

In a typical workflow, sampling and evaluation are part of an iterative training process:

```mermaid
flowchart TD
    A["Initial Model"] --> B["HALOs Training"]
    B --> C["Trained Model"]
    C --> D["train.sample.py"]
    D --> E["Generated Samples"]
    E --> F["lm-evaluation-harness"]
    F --> G["Evaluation Metrics"]
    G --> |"Inform next iteration"| H["Hyperparameter Tuning"]
    H --> B
    
    E --> I["Human Labeling"]
    I --> J["New Preference Dataset"]
    J --> |"Feed into next training"| B
```

This cycle allows for continuous improvement of models through:
1. Initial training with HALOs
2. Sampling from the trained model
3. Evaluation using standardized benchmarks
4. Creation of new preference data from model outputs
5. Training the next iteration with the new data

Sources: [train/sample.py:1-21]()

## Conclusion

The sampling and evaluation capabilities in HALOs provide essential tools for assessing model performance and generating data for further training iterations. The `train.sample.py` script offers a flexible interface for generating text from trained models, while integration with `lm-evaluation-harness` enables standardized evaluation on common benchmarks.

---

