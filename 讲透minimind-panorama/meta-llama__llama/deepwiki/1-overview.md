<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_CARD.md](MODEL_CARD.md)
- [README.md](README.md)

</details>



This document provides an introduction to the Llama 2 repository, which contains implementation code and utilities for working with Meta's Llama 2 large language models (LLMs). The repository serves as a minimal example to load Llama 2 models and run inference. For more detailed examples leveraging Hugging Face, see the llama-cookbook repository mentioned in the References section.

> **Note**: As of the Llama 3.1 release, this repository has been deprecated in favor of a consolidated ecosystem of repositories with expanded functionality. However, this documentation covers the original Llama 2 repository structure and usage.

## What is Llama 2?

Llama 2 is a family of large language models developed by Meta, ranging in scale from 7 billion to 70 billion parameters. The repository provides access to:

- **Pretrained models**: Base models trained on text data, suitable for various natural language tasks
- **Fine-tuned chat models**: Models optimized specifically for dialogue use cases (known as Llama-2-Chat)

These models are available in three parameter sizes:

| Model Size | Parameters | Model Parallel Value | Context Length |
|------------|------------|----------------------|----------------|
| Small      | 7B         | 1                    | 4096 tokens    |
| Medium     | 13B        | 2                    | 4096 tokens    |
| Large      | 70B        | 8                    | 4096 tokens    |

The 70B model uses Grouped-Query Attention (GQA) for improved inference scalability.

Sources: [README.md:17-82](), [MODEL_CARD.md:1-22]()

## Repository Structure

The Llama 2 repository consists of several key components organized to support model loading and inference.

```mermaid
graph TD
    subgraph "Core Implementation"
        Model["model.py<br>Transformer Architecture"]
        Tokenizer["tokenizer.py<br>Text Tokenization"]
        Generation["generation.py<br>Text & Chat Generation"]
    end
    
    subgraph "Example Scripts"
        TextCompletion["example_text_completion.py<br>Pretrained Model Usage"]
        ChatCompletion["example_chat_completion.py<br>Chat Model Usage"]
    end
    
    subgraph "Utilities"
        Download["download.sh<br>Model Retrieval"]
    end
    
    Model --> Generation
    Tokenizer --> Generation
    Generation --> TextCompletion
    Generation --> ChatCompletion

    style Model fill:white,stroke:black
    style Tokenizer fill:white,stroke:black
    style Generation fill:white,stroke:black
    style TextCompletion fill:white,stroke:black
    style ChatCompletion fill:white,stroke:black
    style Download fill:white,stroke:black
```
**Diagram: Llama 2 Repository Structure**

Sources: [README.md:15-96]()

## System Architecture

The core of the Llama 2 implementation is a transformer-based language model with several optimizations for performance and scale.

```mermaid
flowchart TD
    subgraph "Core Architecture"
        Input["Input Text"] --> Tokenizer["Tokenizer<br>(tokenizer.py)"]
        Tokenizer --> |"Token IDs"| Transformer["Transformer Model<br>(model.py)"]
        
        subgraph "Transformer Layers"
            Embedding["Token Embedding"]
            TransformerBlocks["Transformer Blocks"]
            LayerNorm["Final Layer Norm"]
            Projection["Output Projection"]
        end
        
        Transformer --> |"Logits"| Generation["Generation Logic<br>(generation.py)"]
        Generation --> |"Generated Tokens"| Detokenizer["Tokenizer Decode"]
        Detokenizer --> Output["Output Text"]
    end
    
    subgraph "Transformer Block Detail"
        AttentionNorm["Attention Norm"] --> Attention["Self-Attention<br>with Rotary Embeddings"]
        Attention --> ResConn1["Residual Connection"]
        ResConn1 --> FFNorm["Feed Forward Norm"]
        FFNorm --> FeedForward["Feed Forward Network"]
        FeedForward --> ResConn2["Residual Connection"]
    end
    
    style Input fill:white,stroke:black
    style Tokenizer fill:white,stroke:black
    style Transformer fill:white,stroke:black
    style Embedding fill:white,stroke:black
    style TransformerBlocks fill:white,stroke:black
    style LayerNorm fill:white,stroke:black
    style Projection fill:white,stroke:black
    style Generation fill:white,stroke:black
    style Detokenizer fill:white,stroke:black
    style Output fill:white,stroke:black
    style AttentionNorm fill:white,stroke:black
    style Attention fill:white,stroke:black
    style ResConn1 fill:white,stroke:black
    style FFNorm fill:white,stroke:black
    style FeedForward fill:white,stroke:black
    style ResConn2 fill:white,stroke:black
```
**Diagram: Llama 2 Architecture and Data Flow**

Sources: [MODEL_CARD.md:12-14]()

## User Workflow

The typical workflow for using Llama 2 models involves downloading the model weights, initializing the model, and running inference.

```mermaid
sequenceDiagram
    participant User
    participant Download as "download.sh"
    participant Script as "example_*.py"
    participant Llama as "Llama Class<br>(generation.py)"
    participant Model as "Transformer Model<br>(model.py)"
    participant Tokenizer as "Tokenizer<br>(tokenizer.py)"
    
    User->>Download: Execute with presigned URL
    Download-->>User: Downloaded model weights
    
    User->>Script: Run with checkpoint path & parameters
    
    Script->>Llama: build(ckpt_dir, tokenizer_path, max_seq_len, ...)
    Llama->>Tokenizer: Load tokenizer
    Llama->>Model: Load model weights
    
    alt Text Completion
        Script->>Llama: text_completion(prompts, temperature, top_p, ...)
    else Chat Completion
        Script->>Llama: chat_completion(dialogs, temperature, top_p, ...)
    end
    
    Llama->>Tokenizer: Encode input text
    Llama->>Model: Run inference
    Model-->>Llama: Generated tokens
    Llama->>Tokenizer: Decode tokens
    Llama-->>Script: Return results
    Script-->>User: Display generated text
```
**Diagram: User Workflow for Llama 2 Inference**

Sources: [README.md:27-112]()

## Pretrained vs Chat Models

Llama 2 provides two types of models with different usage patterns:

1. **Pretrained Models**:
   - Base models not fine-tuned for dialogue
   - Should be prompted so that the expected answer is the natural continuation of the prompt
   - Used for general text completion tasks
   - Accessed via `text_completion()` function

2. **Fine-tuned Chat Models**:
   - Trained specifically for dialogue applications
   - Requires specific formatting with `INST` and `<<SYS>>` tags, and `BOS`/`EOS` tokens
   - Optimized for assistant-like interactions
   - Accessed via `chat_completion()` function
   - Includes additional safety features

Sources: [README.md:85-112](), [MODEL_CARD.md:33-39]()

## Model Download and Initialization

The repository provides a script (`download.sh`) to obtain model weights after accepting the license. This script handles the download and verification of model weights.

The model initialization follows this sequence:

1. Download model weights using `download.sh`
2. Initialize the environment with PyTorch/CUDA
3. Load the model with the appropriate model-parallel configuration
4. Run inference using example scripts

```mermaid
flowchart TD
    Start["Start download.sh"] --> GetURL["Get Presigned URL"]
    GetURL --> SelectModels["Select Model Sizes"]
    SelectModels --> DownloadFiles["Download Tokenizer & Model Weights"]
    DownloadFiles --> VerifyIntegrity["Verify File Integrity"]
    VerifyIntegrity --> End["End"]
    
    subgraph "Model Initialization"
        LoadCheckpoint["Load Checkpoint"] --> LoadTokenizer["Load Tokenizer"]
        LoadTokenizer --> InitModel["Initialize Model"]
        InitModel --> ModelParallel["Setup Model Parallelism"]
    end
    
    End --> LoadCheckpoint
    
    style Start fill:white,stroke:black
    style GetURL fill:white,stroke:black
    style SelectModels fill:white,stroke:black
    style DownloadFiles fill:white,stroke:black
    style VerifyIntegrity fill:white,stroke:black
    style End fill:white,stroke:black
    style LoadCheckpoint fill:white,stroke:black
    style LoadTokenizer fill:white,stroke:black
    style InitModel fill:white,stroke:black
    style ModelParallel fill:white,stroke:black
```
**Diagram: Model Download and Initialization Process**

Sources: [README.md:27-37](), [README.md:42-71]()

## References

- [Llama 2 Research Paper](https://ai.meta.com/research/publications/llama-2-open-foundation-and-fine-tuned-chat-models/)
- [Llama Cookbook](https://github.com/facebookresearch/llama-recipes/) - For more detailed examples
- For information about using chat completion specifically, see [Chat Completion](#4.2)
- For information about text completion, see [Text Completion](#4.1)
- For details on the transformer implementation, see [Transformer Implementation](#3.1)

Sources: [README.md:134-142]()

---

