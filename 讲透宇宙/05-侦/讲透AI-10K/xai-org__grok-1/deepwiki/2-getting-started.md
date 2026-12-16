<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-1 · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run.py](run.py)

</details>



This page provides instructions for setting up and running the Grok-1 model using the provided JAX implementation. For detailed information about Grok-1's architecture and capabilities, see [Grok-1 Overview](#1). For specific implementation details, see [Implementation Details](#4).

## System Requirements

Grok-1 is a large language model with 314B parameters, requiring substantial computational resources for inference.

### Hardware Requirements

- **GPU Memory**: Sufficient GPU memory to hold a 314B parameter model
- **Recommended Setup**: Multi-GPU environment (the default configuration uses 8 GPUs)

### Software Dependencies

The following dependencies are required to run Grok-1:

```
dm_haiku==0.0.12
jax[cuda12-pip]==0.4.25
numpy==1.26.4
sentencepiece==0.2.0
```

Sources: [requirements.txt:1-4]()

## Installation Process

Follow these steps to set up Grok-1 on your system:

1. Clone the repository:
   ```bash
   git clone https://github.com/xai-org/grok-1.git
   cd grok-1
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Setup Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Model Weights"]
    C --> D["Place Weights in checkpoints/"]
    D --> E["Run Example Code"]
```

Sources: [README.md:9-14]()

## Downloading Model Weights

The Grok-1 model weights must be downloaded and placed in the appropriate directory. There are two methods:

### Method 1: Torrent Download

Use a torrent client with the following magnet link:

```
magnet:?xt=urn:btih:5f96d43576e3d386c9ba65b883210a393b68210e&tr=https%3A%2F%2Facademictorrents.com%2Fannounce.php&tr=udp%3A%2F%2Ftracker.coppersurfer.tk%3A6969&tr=udp%3A%2F%2Ftracker.opentrackr.org%3A1337%2Fannounce
```

### Method 2: Hugging Face Hub

```bash
pip install huggingface_hub[hf_transfer]
huggingface-cli download xai-org/grok-1 --repo-type model --include ckpt-0/* --local-dir checkpoints --local-dir-use-symlinks False
```

After downloading, ensure that the model checkpoint directory (`ckpt-0`) is placed in the `checkpoints` directory of the repository.

Sources: [README.md:37-50]()

## Running Inference

Once you've installed dependencies and downloaded the model weights, you can run inference using the provided script:

```bash
python run.py
```

This script:
1. Loads the Grok-1 model configuration
2. Initializes the inference runner
3. Runs a test inference on a sample prompt
4. Outputs the generated text

### Example Output

The example script in `run.py` uses the prompt "The answer to life the universe and everything is of course" and generates a response with a temperature of 0.01.

Sources: [run.py:15-72]()

## Model Initialization and Inference Flow

The following diagram illustrates the initialization and inference process for Grok-1:

```mermaid
sequenceDiagram
    participant User
    participant MainScript as "run.py"
    participant InferenceRunner as "InferenceRunner"
    participant ModelRunner as "ModelRunner"
    participant Model as "LanguageModel"
    participant Tokenizer as "Tokenizer"
    
    User->>MainScript: Execute script
    MainScript->>MainScript: Configure model parameters
    MainScript->>InferenceRunner: Create(ModelRunner, tokenizer_path, etc.)
    InferenceRunner->>ModelRunner: Initialize with model config
    ModelRunner->>ModelRunner: Load checkpoint from CKPT_PATH
    InferenceRunner->>InferenceRunner: initialize()
    InferenceRunner->>InferenceRunner: Load tokenizer
    MainScript->>InferenceRunner: run()
    InferenceRunner->>MainScript: Return generator
    MainScript->>MainScript: Call sample_from_model with prompt
    MainScript->>Tokenizer: Tokenize input
    Tokenizer->>Model: Forward tokens
    Model->>Model: Generate next token
    Model->>Tokenizer: Detokenize output
    MainScript->>User: Display generated text
```

Sources: [run.py:24-67]()

## Core Components and Their Relationships

The following diagram shows the relationships between key components in the inference process:

```mermaid
graph TD
    subgraph "Initialization"
        A["run.py"] --> |"Creates"| B["InferenceRunner"]
        B --> |"Uses"| C["ModelRunner"]
        C --> |"Configures"| D["LanguageModelConfig"]
        D --> |"Contains"| E["TransformerConfig"]
    end
    
    subgraph "Inference Pipeline"
        F["sample_from_model()"] --> |"Uses"| G["Tokenizer"]
        G --> |"Produces tokens for"| H["LanguageModel"]
        H --> |"Uses"| I["Transformer"]
        I --> |"Contains 64"| J["DecoderLayer"]
        J --> |"Uses"| K["MultiHeadAttention"]
        J --> |"Uses"| L["MoELayer"]
        L --> |"Routes between 8"| M["Experts"]
        H --> |"Generates"| N["Token Probabilities"]
        N --> |"Sampled with"| O["Temperature"]
        O --> |"Detokenized by"| G
    end
```

Sources: [run.py:24-67](), [README.md:21-36]()

## Model Configuration

The Grok-1 model is initialized with the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| vocab_size | 131,072 | Size of the vocabulary (128K) |
| sequence_len | 8,192 | Maximum sequence length (context window) |
| emb_size | 6,144 | Embedding dimension (48 * 128) |
| num_q_heads | 48 | Number of query attention heads |
| num_kv_heads | 8 | Number of key/value attention heads |
| num_layers | 64 | Number of transformer layers |
| num_experts | 8 | Number of experts in MoE layers |
| num_selected_experts | 2 | Number of experts used per token |

Sources: [run.py:25-49](), [README.md:21-36]()

## Running with Custom Prompts

To run the model with your own prompts, you can modify the example in `run.py`:

1. Change the input text in the `inp` variable
2. Adjust generation parameters like `max_len` and `temperature` as needed
3. Run the script with `python run.py`

```python
inp = "Your custom prompt here"
print(f"Output for prompt: {inp}", sample_from_model(gen, inp, max_len=100, temperature=0.8))
```

Sources: [run.py:66-67]()

## GPU Configuration

By default, the example code is configured to use 8 GPUs on a single host. This configuration can be adjusted by modifying the `local_mesh_config` parameter when initializing the `InferenceRunner`:

```
local_mesh_config=(1, 8)  # (number of hosts, number of devices per host)
```

You may need to adjust this configuration based on your available hardware.

Sources: [run.py:50-62]()

## Next Steps

After successfully setting up and running the basic example, you might want to explore:

- [Running Inference](#2.3) for more detailed instructions on inference options
- [Model Architecture](#3) for an in-depth understanding of Grok-1's architecture
- [Mixture of Experts (MoE)](#3.2) to learn how the MoE architecture works
- [Sharding and Distribution](#4.3) for optimizing model distribution across devices

---

