<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides essential information for users to begin working with Llama 2, including installation, downloading models, and running basic inference. For information about the model architecture details, see [Model Architecture](#3), and for specific text generation techniques, see [Text Generation System](#4).

## System Components and Installation

The Llama repository contains several key components that work together to enable text generation with large language models.

```mermaid
graph TD
    User["User"] --> |"1. Installs"| Package["llama Package"]
    User --> |"2. Downloads"| Models["Model Weights"]
    User --> |"3. Runs"| Scripts["Example Scripts"]
    
    Package --> |"Provides"| Components["Core Components"]
    Models --> |"Loaded by"| Scripts
    Components --> |"Used by"| Scripts
    
    subgraph "Core Components"
        Model["model.py\nTransformer Implementation"]
        Generation["generation.py\nLlama class, text_completion, chat_completion"]
        Tokenizer["tokenizer.py\nTokenizer class"]
    end
    
    Model --> |"Used by"| Generation
    Tokenizer --> |"Used by"| Generation
    
    subgraph "Example Scripts"
        TextCompletion["example_text_completion.py"]
        ChatCompletion["example_chat_completion.py"]
    end
```

Sources: [README.md:42-72]()

To install Llama 2:

1. Clone the repository and navigate to its directory
2. Install the package and its dependencies:
   ```bash
   pip install -e .
   ```

This will install the required dependencies:
- torch
- fairscale
- fire
- sentencepiece

Sources: [requirements.txt:1-4](), [setup.py:1-16](), [README.md:45-50]()

## Workflow Overview

The typical workflow when using Llama 2 involves downloading model weights, selecting a model size, and running inference using one of the example scripts.

```mermaid
flowchart LR
    Install["Install Package"] --> Download["Download Models\n./download.sh"]
    Download --> ModelSelect["Select Model Size"]
    ModelSelect --> RunInference["Run Inference\ntorchrun example_*.py"]
    
    subgraph "Model Sizes and MP Values"
        MP7B["7B (MP=1)\nllama-2-7b/"]
        MP13B["13B (MP=2)\nllama-2-13b/"]
        MP70B["70B (MP=8)\nllama-2-70b/"]
    end
    
    ModelSelect --- MP7B
    ModelSelect --- MP13B
    ModelSelect --- MP70B
    
    subgraph "Inference Scripts"
        TextScript["example_text_completion.py\nFor pretrained models"]
        ChatScript["example_chat_completion.py\nFor chat models"]
    end
    
    RunInference --- TextScript
    RunInference --- ChatScript
```

Sources: [README.md:42-72](), [README.md:73-112]()

## Downloading Models

Before running inference, you need to download the model weights:

1. Visit the [Meta website](https://ai.meta.com/resources/models-and-libraries/llama-downloads/) and register to download the model(s)
2. Accept the license agreement to receive a signed URL via email
3. Run the download script:
   ```bash
   ./download.sh
   ```
4. When prompted, enter the URL from the email (manually copy the link)

**Note**: Ensure you have `wget` and `md5sum` installed before running the script. Links expire after 24 hours or a certain number of downloads.

Available models include:
- Pretrained: llama-2-7b, llama-2-13b, llama-2-70b
- Fine-tuned for chat: llama-2-7b-chat, llama-2-13b-chat, llama-2-70b-chat

Alternatively, you can access the models through Hugging Face by requesting access on the model card of a repository.

Sources: [README.md:27-39]()

## Running Inference

### Model Parallel Values

Different models require different model-parallel (MP) values which should be specified in the `--nproc_per_node` parameter:

| Model | MP |
|-------|-----|
| 7B    | 1   |
| 13B   | 2   |
| 70B   | 8   |

All models support sequence length up to 4096 tokens, but the cache is pre-allocated according to `max_seq_len` and `max_batch_size` values. Set these parameters based on your hardware capabilities.

Sources: [README.md:73-82]()

### Inference Process

The following diagram illustrates how components interact during text generation:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Example Script"
    participant Llama as "Llama Class\n(generation.py)"
    participant Model as "Transformer\n(model.py)"
    participant Tokenizer as "Tokenizer\n(tokenizer.py)"
    
    User->>Script: Run with parameters
    Script->>Llama: Initialize
    Llama->>Model: Load model weights
    Llama->>Tokenizer: Load tokenizer
    
    User->>Script: Provide input text/prompt
    Script->>Llama: Call text_completion/chat_completion
    Llama->>Tokenizer: Tokenize input
    Tokenizer->>Llama: Return tokens
    Llama->>Model: Forward pass with tokens
    Model->>Llama: Return output logits
    Llama->>Llama: Sample next token
    Note over Llama,Model: Repeat until EOS or max_seq_len
    Llama->>Tokenizer: Detokenize output
    Tokenizer->>Llama: Return generated text
    Llama->>Script: Return results
    Script->>User: Display output
```

Sources: [README.md:85-112]()

### Using Pretrained Models

Pretrained models are not fine-tuned for chat or Q&A. They should be prompted so that the expected answer is the natural continuation of the prompt.

To run a pretrained model (e.g., llama-2-7b):

```bash
torchrun --nproc_per_node 1 example_text_completion.py \
    --ckpt_dir llama-2-7b/ \
    --tokenizer_path tokenizer.model \
    --max_seq_len 128 --max_batch_size 4
```

Sources: [README.md:85-96]()

### Using Fine-tuned Chat Models

The fine-tuned models were trained for dialogue applications. To get the expected features and performance, a specific formatting needs to be followed, including the `INST` and `<<SYS>>` tags, `BOS` and `EOS` tokens, and proper whitespace.

To run a fine-tuned chat model (e.g., llama-2-7b-chat):

```bash
torchrun --nproc_per_node 1 example_chat_completion.py \
    --ckpt_dir llama-2-7b-chat/ \
    --tokenizer_path tokenizer.model \
    --max_seq_len 512 --max_batch_size 6
```

Sources: [README.md:98-112]()

## Parameter Reference

When running the example scripts, several parameters can be configured:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--ckpt_dir` | Path to the model checkpoint directory | `llama-2-7b/` |
| `--tokenizer_path` | Path to the tokenizer model | `tokenizer.model` |
| `--max_seq_len` | Maximum sequence length (up to 4096) | `512` |
| `--max_batch_size` | Maximum batch size for processing | `6` |
| `--nproc_per_node` | Number of processes (should match MP value) | `1` (for 7B) |

Adjust these parameters according to your hardware capabilities and model size.

Sources: [README.md:61-72](), [README.md:73-84]()

## Common Issues

- If you encounter `403: Forbidden` errors when downloading, your link may have expired. Request a new one.
- Ensure your `--nproc_per_node` value matches the MP value for the model you're using.
- For chat models, ensure proper formatting of inputs (with appropriate tags) to get expected results.
- If experiencing out-of-memory issues, try reducing `max_seq_len` and `max_batch_size`.

Sources: [README.md:35-36](), [README.md:67-71]()

---

