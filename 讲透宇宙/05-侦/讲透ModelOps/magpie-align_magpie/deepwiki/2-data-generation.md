<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 2 Data Generation · fetched 2026-11-28 -->

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/gen_ins.py](exp/gen_ins.py)
- [exp/gen_res.py](exp/gen_res.py)

</details>



This page documents the data generation process within the Magpie framework, which is responsible for creating high-quality instruction-response pairs used for language model fine-tuning. Magpie's data generation system creates diverse, coherent training examples by leveraging pre-trained language models to generate both instructions and responses.

For information about how generated data is processed, filtered, and enhanced, see [Data Processing](#3). For specific details about instruction generation or response generation, see the dedicated pages [Instruction Generation](#2.1) and [Response Generation](#2.2).

## Overview

The Magpie data generation system creates training data through a two-phase process:

1. **Instruction Generation**: Creating diverse user instructions using language models
2. **Response Generation**: Generating high-quality responses to those instructions using the same or different models

The system is designed to be flexible, supporting various model families (including Llama, Qwen, Phi, and Gemma) and generation parameters.

```mermaid
flowchart TD
    subgraph "Data Generation Process"
        A["Model Configuration"] --> B["Instruction Generation"]
        B -->|Generates instructions| C["JSON Dataset with Instructions"]
        C --> D["Response Generation"]
        D -->|Adds responses to instructions| E["Complete Instruction-Response Pairs"]
    end

    subgraph "Configuration"
        F["model_configs.json"] --> A
        G["Command Line Arguments"] --> A
    end

    subgraph "Engines"
        H["vLLM"]
        I["Hugging Face"]
        J["Together API"]
    end

    B --> H & I
    D --> H & I & J
```

Sources: [exp/gen_ins.py:16-58](). [exp/gen_res.py:13-43]()

## Key Components

The data generation system consists of two main Python modules:

1. **`gen_ins.py`**: Generates instructions using a target language model
2. **`gen_res.py`**: Generates responses to those instructions using the same or a different model

Both modules support multiple generation engines (vLLM, Hugging Face, and Together API for responses) and share configuration patterns.

```mermaid
classDiagram
    class "gen_ins.py" {
        +get_args()
        +main()
        -instruction generation
        -model configuration
        -output management
    }
    
    class "gen_res.py" {
        +get_args()
        +main()
        +process_batch()
        +process_batch_with_api()
        +generate_and_update()
        -response generation
        -batch processing
        -checkpoint management
    }
    
    class "model_configs.json" {
        +Model templates
        +Stop tokens
        +Model-specific settings
    }
    
    "gen_ins.py" --> "model_configs.json" : Reads configuration
    "gen_res.py" --> "model_configs.json" : Reads configuration
    "gen_ins.py" ..> "gen_res.py" : Outputs used as input
```

Sources: [exp/gen_ins.py:16-58](), [exp/gen_res.py:13-43]()

## Instruction Generation

The instruction generation process creates diverse user prompts that serve as the foundation for generating instruction-response pairs. The process uses a language model to generate instructions based on a template.

### Process Flow

1. Configure the generation parameters and model
2. Load the appropriate pre-query template from `model_configs.json`
3. Generate batches of instructions using the configured model
4. Post-process and sanitize instructions (if enabled)
5. Save the results as a JSON file

```mermaid
flowchart TB
    A["Configuration Setup"] --> B["Load Model & Tokenizer"]
    B --> C["Load Pre-query Template"]
    C --> D["Generate Instructions"]
    D --> E["Post-process & Sanitize"]
    E --> F["Save JSON Output"]

    subgraph "Generation Engines"
        G["vLLM Engine"]
        H["HuggingFace Engine"]
    end

    D --> G & H
```

Sources: [exp/gen_ins.py:61-255]()

### Configuration Options

The instruction generation process supports various configuration options:

| Parameter | Description | Default |
| --- | --- | --- |
| `model_path` | Path to the model used for generation | `meta-llama/Meta-Llama-3-8B-Instruct` |
| `temperature` | Temperature for sampling | 1.0 |
| `top_p` | Top-p for nucleus sampling | 1.0 |
| `n` | Number of samples per batch | 200 |
| `max_tokens` | Maximum tokens to generate | 2048 |
| `control_tasks` | Specific task domain (translation, code, math) | None |
| `sanitize` | Whether to sanitize the generated instructions | False |

Sources: [exp/gen_ins.py:16-58]()

### Output Format

The instruction generation produces a JSON file with the following structure for each instruction:

```
{
  "id": <unique_id>,
  "pre_query_template": "<template_used>",
  "instruction": "<generated_instruction>",
  "response": null,
  "created": <timestamp>,
  "gen_input_configs": {
    "temperature": <temperature_value>,
    "top_p": <top_p_value>,
    "input_generator": "<model_used>",
    "seed": <random_seed>
  },
  "gen_response_configs": null
}
```

If sanitization is enabled, additional fields are included:
- `raw_instruction`: The original instruction before sanitization
- `instruction_sanitize_class_num`: Classification number from sanitization

Sources: [exp/gen_ins.py:208-241]()

## Response Generation

The response generation process takes the instructions generated in the previous step and uses a language model to generate appropriate responses for each instruction.

### Process Flow

1. Load the instructions dataset from a JSON file
2. Configure the model and generation parameters
3. Process instructions in batches
4. Generate responses using the configured model
5. Update the dataset with responses
6. Save checkpoints during processing and the final dataset

```mermaid
flowchart TB
    A["Load Instructions Dataset"] --> B["Initialize Model & Tokenizer"]
    B --> C["Process Batches of Instructions"]
    
    subgraph "Batch Processing"
        D["Format Prompts"] --> E["Generate Responses"]
        E --> F["Update Dataset"]
        F --> G["Save Checkpoint"]
    end
    
    C --> D
    G --> |"Next Batch"| D
    G --> |"All Batches Completed"| H["Save Final Dataset"]
    
    subgraph "Generation Engines"
        I["vLLM"]
        J["HuggingFace"]
        K["Together API"]
    end
    
    E --> I & J & K
```

Sources: [exp/gen_res.py:124-174](), [exp/gen_res.py:177-215]()

### Configuration Options

The response generation process supports various configuration options:

| Parameter | Description | Default |
| --- | --- | --- |
| `model_path` | Path to the model used for response generation | `meta-llama/Meta-Llama-3-8B-Instruct` |
| `input_file` | Input file containing instructions | Required |
| `batch_size` | Number of samples per batch | 128 |
| `engine` | Generation engine (vllm, hf, together) | vllm |
| `temperature` | Temperature for sampling | 0 |
| `top_p` | Top-p for nucleus sampling | 1.0 |
| `repetition_penalty` | Penalty for repetition | 1.0 |
| `max_tokens` | Maximum tokens to generate | 4096 |

Sources: [exp/gen_res.py:13-43]()

### Batch Processing

Response generation processes instructions in batches to optimize performance. The process includes:

1. Format prompts based on the instruction and model template
2. Generate responses using the selected engine
3. Process and save the generated responses
4. Periodically save checkpoints to enable resumption if interrupted

For API-based generation (Together API), parallel processing is used to improve throughput.

Sources: [exp/gen_res.py:90-123](), [exp/gen_res.py:124-174]()

## Model Configuration

Both instruction and response generation rely on model-specific configurations stored in `model_configs.json`. This configuration file defines templates and parameters for different language models.

### Configuration Components

Key components in the model configuration include:

1. **Pre-query templates**: Templates used to prompt the model for generating instructions
2. **Stop tokens**: Tokens that signal the end of generation
3. **Stop token IDs**: Token IDs corresponding to stop tokens
4. **Task-specific templates**: Templates for specific tasks like coding or mathematics

```mermaid
flowchart LR
    A["model_configs.json"] --> B["Pre-query Templates"]
    A --> C["Stop Tokens/IDs"]
    A --> D["Task-specific Templates"]
    
    subgraph "Model Families"
        E["Llama Templates"]
        F["Qwen Templates"]
        G["Phi Templates"]
        H["Gemma Templates"]
    end
    
    B --> E & F & G & H
```

Sources: [exp/gen_ins.py:118-142](), [exp/gen_res.py:59-64]()

## Generation Workflow Example

A typical workflow for generating a dataset of instruction-response pairs involves the following steps:

1. Generate instructions using a target model:
   ```
   python gen_ins.py --model_path "meta-llama/Meta-Llama-3-8B-Instruct" \
                     --temperature 1.0 \
                     --n 200 \
                     --total_prompts 1000 \
                     --output_folder "../data"
   ```

2. Generate responses for those instructions:
   ```
   python gen_res.py --model_path "meta-llama/Meta-Llama-3-8B-Instruct" \
                     --input_file "../data/Magpie_Meta-Llama-3-8B-Instruct_1000_timestamp_ins.json" \
                     --batch_size 128 \
                     --temperature 0.0
   ```

The resulting dataset contains instruction-response pairs ready for subsequent processing stages like filtering, tagging, and enhancement. These stages are covered in [Data Processing](#3).

Sources: [exp/gen_ins.py:257-258](), [exp/gen_res.py:268-270]()

---

