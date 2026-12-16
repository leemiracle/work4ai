<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 8 Feedback Dataset Generation · fetched 2026-11-13 -->

# Feedback Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/binary_feedback.json](examples/binary_feedback.json)
- [examples/pairwise_feedback.json](examples/pairwise_feedback.json)
- [label.py](label.py)

</details>



## Purpose and Scope

The Feedback Dataset Generation system in HALOs provides a framework for creating structured feedback datasets that can be used to train alignment models. This system enables the conversion of model outputs into labeled training data, which is essential for alignment techniques such as DPO (Direct Preference Optimization) and other preference-based learning approaches.

This page covers the process of generating feedback datasets from sampled model outputs, the components involved, supported feedback formats, and how to use the system. For information about sampling model outputs, see [Sampling and Evaluation](#7).

Sources: [label.py:1-11]()

## Overview of the Process

Feedback dataset generation in HALOs follows a pipeline that transforms raw model outputs into structured feedback datasets. The process involves scoring model responses using a reward model and then converting the scored data into specific feedback formats.

```mermaid
flowchart TD
    subgraph "Feedback Dataset Generation Process"
        A["Sample Outputs"] --> B["Reward Model Scoring"]
        B --> C["Format Conversion"]
        C --> D1["Binary Feedback"]
        C --> D2["Pairwise Feedback"]
        D1 --> E["Training Data"]
        D2 --> E
    end
```

The generated feedback datasets serve as training data for various alignment trainers in the HALOs framework, enabling the fine-tuning of language models to better align with human preferences.

Sources: [label.py:135-202]()

## Components

### Input Data

The input for feedback dataset generation consists of sampled model outputs, typically produced by the `train.sample.py` script. These samples contain prompts and corresponding model-generated responses.

### Reward Model

A reward model is used to score the quality of model responses. This is typically a fine-tuned language model that assigns a score to each response, indicating its quality or alignment with desired criteria.

### Processing Pipeline

The processing pipeline consists of the following steps:

1. **Loading Samples**: The system loads sample data from JSON files
2. **Processing Batches**: Each batch is processed through the reward model
3. **Scoring**: The reward model assigns scores to each response
4. **Conversion**: Scored data is converted into a specific feedback format
5. **Split Generation**: Data is split into training and test sets
6. **Output**: The processed data is written to a JSON file

```mermaid
flowchart LR
    subgraph "Feedback Processing Pipeline"
        A["LoadSamples"] --> B["ProcessBatch"]
        B --> C["ScoreResponses"]
        C --> D["ConvertToFeedback"]
        D --> E["SplitTrainTest"]
        E --> F["WriteOutput"]
    end
```

The pipeline is implemented in the `main` function in `label.py`, which coordinates these steps and handles the processing of data through the reward model.

Sources: [label.py:135-202]()

## Feedback Formats

HALOs supports two primary feedback formats:

### Binary Feedback

Binary feedback assigns a binary label (0 or 1) to individual responses, indicating whether they are desirable or undesirable. This format is useful for training models to distinguish between good and bad responses.

```mermaid
classDiagram
    class BinaryFeedbackItem {
        prompt: List
        output: List
        label: int
        reward: float
        type: string
        split: string
    }
```

The binary feedback conversion is implemented in the `convert_batch_to_binary_feedback` function, which assigns labels based on a threshold applied to reward scores.

Sample structure of a binary feedback item:

```json
{
  "prompt": [{"role": "user", "content": "What is the capital of France?"}],
  "output": [{"role": "assistant", "content": "Paris is the capital of France."}],
  "label": 1,
  "reward": 0.85,
  "type": "binary_feedback",
  "split": "train"
}
```

Sources: [label.py:65-81](), [examples/binary_feedback.json:1-20]()

### Pairwise Feedback

Pairwise feedback presents pairs of responses to the same prompt and indicates which one is preferred. This format is particularly useful for training models with preference optimization techniques like DPO.

```mermaid
classDiagram
    class PairwiseFeedbackItem {
        prompt: List
        output_A: List
        output_B: List
        label: int
        reward_A: float
        reward_B: float
        reward_difference: float
        type: string
        split: string
    }
```

The pairwise feedback conversion is implemented in the `convert_to_pairwise_feedback` function, which groups responses by prompt and creates preference pairs based on their reward scores.

Sample structure of a pairwise feedback item:

```json
{
  "prompt": [{"role": "user", "content": "What is the capital of France?"}],
  "output_A": [{"role": "assistant", "content": "Paris is the capital of France."}],
  "output_B": [{"role": "assistant", "content": "The capital of France is Paris."}],
  "label": 1,
  "reward_A": 0.75,
  "reward_B": 0.85,
  "reward_difference": 0.10,
  "type": "pairwise_feedback",
  "split": "train"
}
```

Sources: [label.py:83-133](), [examples/pairwise_feedback.json:1-20]()

## Batch Processing

The feedback generation system processes data in batches to efficiently handle large datasets. The process_batch function handles the core processing logic:

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        A["Load Batch"] --> B["Tokenize"]
        B --> C["Forward Pass Through Reward Model"]
        C --> D["Extract Reward Scores"]
        D --> E["Create Processed Samples"]
        E --> F["Gather Across Processes"]
    end
```

The batch processing is distributed across multiple processes using the Accelerator library, allowing for efficient parallel processing.

Sources: [label.py:27-63]()

## Usage

### Command Line Interface

The feedback dataset generation system can be run using the Accelerate library for distributed processing:

```
accelerate launch --config_file accelerate_config/fsdp_4gpu.yaml --main_process_port 29500 \
    label.py models/llama3-8B-bt/FINAL outputs.json reward_data.json --feedback_type pairwise
```

### Command Line Arguments

The following arguments are available:

| Argument | Description |
|----------|-------------|
| `reward_model_path` | Path to the reward model |
| `samples_path` | Path to the JSON file containing samples |
| `output_path` | Path to save the feedback file |
| `--batch_size` | Batch size for processing (default: 16) |
| `--max_length` | Maximum sequence length (default: 1024) |
| `--max_prompt_length` | Maximum prompt length (default: 512) |
| `--feedback_type` | Type of feedback to generate (binary, pairwise, or none) |
| `--threshold` | Reward threshold for feedback |
| `--seed` | Random seed for reproducibility (default: 0) |
| `--fraction_test` | Fraction of prompts to use for test set (default: 0.1) |

Sources: [label.py:209-225]()

## Integration with HALOs Framework

The feedback dataset generation system integrates with the broader HALOs framework, providing training data for various alignment trainers:

```mermaid
flowchart LR
    subgraph "HALOs Alignment Pipeline"
        A["Sample Generation"] --> B["Feedback Dataset Generation"]
        B --> C1["DPO Trainer"]
        B --> C2["KTO Trainer"]
        B --> C3["Other Trainers"]
        C1 --> D["Aligned Model"]
        C2 --> D
        C3 --> D
    end
```

The feedback datasets can be directly used by trainers like DPOTrainer, KTOTrainer, and others to train models that better align with human preferences.

Sources: [label.py:1-11]()

## Example Workflow

A typical workflow for generating and using feedback datasets:

1. **Generate samples** using `train.sample.py`
2. **Create a reward model** or use an existing one
3. **Generate feedback dataset** using `label.py`
4. **Train an alignment model** using the generated feedback dataset

This workflow enables the continuous improvement of language models through iterative feedback and training cycles.

```mermaid
flowchart TD
    A["Train Initial Model"] --> B["Generate Samples"]
    B --> C["Create Feedback Dataset"]
    C --> D["Train Alignment Model"]
    D --> E["Evaluate Aligned Model"]
    E -->|Iterate| B
```

The ability to generate structured feedback datasets is a critical component of the HALOs framework, enabling the fine-tuning of language models to better align with human preferences and values.

Sources: [label.py:1-11]()

---

