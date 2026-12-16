<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [config_tasks/model_blocklm_10B.sh](config_tasks/model_blocklm_10B.sh)
- [config_tasks/model_blocklm_10B_chinese.sh](config_tasks/model_blocklm_10B_chinese.sh)
- [config_tasks/model_blocklm_2B.sh](config_tasks/model_blocklm_2B.sh)
- [config_tasks/model_blocklm_large_chinese.sh](config_tasks/model_blocklm_large_chinese.sh)
- [configure_data.py](configure_data.py)
- [mpu/transformer.py](mpu/transformer.py)
- [scripts/convert_glm_checkpoint_to_transformers.py](scripts/convert_glm_checkpoint_to_transformers.py)

</details>



This page describes the architecture of the General Language Model (GLM), a transformer-based pre-trained language model with an autoregressive blank-filling objective. For information about training procedures, see [Training System](#4). For details on fine-tuning, see [Fine-tuning System](#5).

## Overview

GLM is built on a transformer-based architecture with several innovative components that set it apart from models like BERT, GPT, and T5. The key innovation of GLM is its autoregressive blank infilling approach, which combines the strengths of autoencoding models (like BERT) and autoregressive models (like GPT) into a unified framework.

```mermaid
flowchart TD
    subgraph "GLM Architecture"
        direction TB
        tokens["Input Tokens"] --> embed["Embedding Layer"]
        embed --> pos["Position Encodings"]
        pos --> transformer["Transformer Layers"]
        transformer --> output["Output Layer"]
    end

    subgraph "Core Components"
        direction TB
        transformer --> attention["Multi-head Self-attention"]
        transformer --> mlp["Feed-forward Network"]
        transformer --> layernorm["Layer Normalization"]
    end

    subgraph "Position Encoding System"
        direction TB
        pos --> position_ids["1D Position IDs"]
        pos --> block_position_ids["Block Position IDs"]
    end

    subgraph "Training Objectives"
        direction TB
        obj1["Token-level Prediction"]
        obj2["Sentence-level Prediction"]
        obj3["Document-level Generation"]
    end
```

Sources: [mpu/transformer.py:38-54](), [mpu/transformer.py:154-329](), [mpu/transformer.py:343-388](), [blocklm_utils.py:30-474]()

## Transformer Architecture

GLM follows a standard transformer-based architecture but with specific modifications for the blank infilling objectives. The architecture consists of multiple transformer layers, each containing self-attention mechanisms and feed-forward networks.

### Core Components

```mermaid
flowchart TD
    input["Input"] --> ln1["Layer Norm"]
    ln1 --> attn["Self Attention"]
    attn --> residual1["Residual Connection"]
    residual1 --> ln2["Layer Norm"]
    ln2 --> ffn["Feed-forward Network"]
    ffn --> residual2["Residual Connection"]
    residual2 --> output["Output"]

    subgraph "Self Attention Detail"
        direction TB
        q["Query"] & k["Key"] & v["Value"]
        q & k --> scores["Attention Scores"]
        scores --> probs["Attention Probabilities"]
        probs & v --> context["Context Vectors"]
    end
```

Sources: [mpu/transformer.py:492-662](), [mpu/transformer.py:154-329]()

The key components of each transformer layer include:

1. **Self-Attention**: The `ParallelSelfAttention` class implements multi-head self-attention, allowing the model to focus on different parts of the input when generating outputs.

2. **Feed-Forward Network**: The `ParallelMLP` class implements a feed-forward network with GELU activation function, which transforms the representations.

3. **Layer Normalization**: Applied before each self-attention and feed-forward network to stabilize training.

4. **Residual Connections**: Bypass the self-attention and feed-forward networks to help with gradient flow during training.

Here are the key parameters for different GLM model sizes:

| Model          | Layers | Hidden Size | Attention Heads | Parameters |
|----------------|--------|-------------|-----------------|------------|
| GLM-Base       | 12     | 768         | 12              | 110M       |
| GLM-Large      | 24     | 1024        | 16              | 335M       |
| GLM-2B         | 36     | 2048        | 32              | 2B         |
| GLM-10B        | 48     | 4096        | 64              | 10B        |

Sources: [config_tasks/model_blocklm_10B.sh:1-10](), [config_tasks/model_blocklm_2B.sh:1-10](), [config_tasks/model_blocklm_large_chinese.sh:1-11](), [README.md:21-33]()

### Position Encoding System

A unique feature of GLM is its 2D position encoding system:

1. **1D Position IDs**: Traditional position encoding that indicates the absolute position of tokens in the sequence.
2. **Block Position IDs**: Additional position encoding that indicates the position of tokens within a masked span (block).

This 2D position encoding system is crucial for the model's ability to handle autoregressive blank infilling tasks.

```mermaid
flowchart LR
    subgraph "Example Sentence with a Masked Span"
        direction LR
        t1["The"] --> t2["cat"] --> t3["sat"] --> t4["[MASK]"] --> t5["table"] --> t6["in"] --> t7["the"] --> t8["room"]
    end

    subgraph "Position Encodings"
        direction TB
        p1["Position IDs:   0   1   2   3    3    4   5   6"]
        p2["Block Pos IDs:  0   0   0   0    1    0   0   0"]
    end
```

Sources: [blocklm_utils.py:162-268]()

## Block Language Modeling

The core innovation of GLM is its Block Language Modeling (BlockLM) approach. Instead of predicting individual masked tokens like BERT or generating tokens left-to-right like GPT, GLM predicts entire spans (blocks) of masked text in an autoregressive manner.

```mermaid
flowchart TD
    input["Input Text"] --> masking["Apply Block Masking"]
    masking --> corrupt["Corrupted Text"]
    corrupt --> model["GLM Model"]
    model --> predict["Predict Masked Blocks"]
    predict --> output["Reconstructed Text"]

    subgraph "Block Masking Strategies"
        random["Random Block Masking"]
        sentence["Gap Sentence Prediction"]
        infill["Infilling Task"]
    end
```

Sources: [blocklm_utils.py:30-474]()

The Block Language Modeling approach involves:

1. **Block Construction**: The `ConstructBlockStrategy` class implements various strategies for selecting spans of text to mask, including random spans, sentence-based spans, and infilling spans.

2. **Masking Types**: GLM supports different types of masking:
   - **Token-level Masking**: Standard masked token prediction (similar to BERT)
   - **Sentence-level Masking**: Masking entire sentences (using gap sentence prediction)
   - **Document-level Masking**: Masking large portions for generation (similar to GPT)

3. **Autoregressive Decoding**: Masked spans are predicted autoregressively, one token at a time, allowing the model to generate coherent text for the masked regions.

Sources: [blocklm_utils.py:160-281]()

## Task-Specific Masking

GLM uses different special tokens for different tasks, allowing it to adapt to various downstream applications:

```mermaid
flowchart TD
    input["Input Text"] --> tokenizer["Tokenizer"]
    tokenizer --> masked["Masked Text"]
    masked --> model["GLM Model"]
    model --> tasks["Task-Specific Output"]

    subgraph "Mask Tokens"
        mask["[MASK] - Token Prediction"]
        smask["[sMASK] - Sentence Prediction"]
        gmask["[gMASK] - Generation"]
    end

    tasks --> c1["Classification"]
    tasks --> c2["Generation"]
    tasks --> c3["Question Answering"]
```

Sources: [blocklm_utils.py:63-66](), [README.md:185-244]()

The key mask tokens include:
- **[MASK]**: Used for short blank filling (similar to BERT's masked token prediction)
- **[sMASK]**: Used for sentence-level prediction (gap sentence prediction)
- **[gMASK]**: Used for left-to-right generation (similar to GPT)

This task-specific masking allows GLM to:
1. Handle both understanding (classification) and generation tasks
2. Adapt to different sequence lengths and prediction granularities
3. Perform well on a wide range of NLU and NLG benchmarks

Sources: [README.md:185-244](), [configure_data.py:186-201]()

## Model Implementation Details

### Main Model Classes

The GLM model is implemented through several key classes:

```mermaid
classDiagram
    class ParallelTransformerLayer {
        +input_layernorm
        +self_attention
        +post_attention_layernorm
        +mlp
        +forward()
    }
    
    class ParallelSelfAttention {
        +query_key_value
        +dense
        +attention_dropout
        +output_dropout
        +forward()
    }
    
    class ParallelMLP {
        +dense_h_to_4h
        +dense_4h_to_h
        +dropout
        +forward()
    }
    
    class PositionalEmbedding {
        +hidden_size
        +inv_freq
        +forward()
    }
    
    ParallelTransformerLayer --> ParallelSelfAttention
    ParallelTransformerLayer --> ParallelMLP
    ParallelTransformerLayer --> LayerNorm
```

Sources: [mpu/transformer.py:38-54](), [mpu/transformer.py:154-329](), [mpu/transformer.py:343-388](), [mpu/transformer.py:492-662]()

### Model Parallelism

GLM supports model parallelism to enable training of large models (up to 10B parameters) across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Model Parallelism"
        direction TB
        input["Input"] --> split["Split Input"]
        split --> g1["GPU 1\nLayers 1-12"]
        split --> g2["GPU 2\nLayers 13-24"]
        split --> g3["GPU 3\nLayers 25-36"]
        split --> g4["GPU 4\nLayers 37-48"]
        g1 & g2 & g3 & g4 --> merge["Merge Output"]
        merge --> output["Output"]
    end
```

Sources: [README.md:158-171](), [arguments.py:270-271]()

The model parallelism implementation includes:
1. **Parameter Distribution**: Model parameters are distributed across multiple GPUs
2. **Parallel Linear Layers**: `ColumnParallelLinear` and `RowParallelLinear` classes for parallel computation
3. **Checkpoint Division**: The `change_mp.py` script divides checkpoints for model parallelism

Sources: [mpu/transformer.py:74-90](), [mpu/transformer.py:200-216](), [mpu/transformer.py:369-378]()

## Training and Inference Flow

The overall training and inference flow of GLM is:

```mermaid
flowchart TD
    subgraph "Training Flow"
        direction TB
        input["Input Text"] --> tokenize["Tokenize"]
        tokenize --> mask["Apply Block Masking"]
        mask --> encode["Encode Input"]
        encode --> transformer["Transformer Layers"]
        transformer --> predict["Predict Masked Tokens"]
        predict --> loss["Calculate Loss"]
        loss --> backward["Backward Pass"]
    end

    subgraph "Inference Flow"
        direction TB
        prompt["Prompt Text"] --> tok["Tokenize"]
        tok --> enc["Encode Input"]
        enc --> trans["Transformer Layers"]
        trans --> dec["Autoregressive Decoding"]
        dec --> gen["Generated Text"]
    end
```

Sources: [blocklm_utils.py:280-443](), [README.md:184-244]()

## Model Conversion and Usage

GLM models can be converted to Hugging Face Transformers format for easier use:

```mermaid
flowchart LR
    ckpt["GLM Checkpoint"] --> convert["Convert Script"]
    convert --> hf["HuggingFace Model"]
    hf --> usage1["Generation"]
    hf --> usage2["Classification"]
```

Sources: [scripts/convert_glm_checkpoint_to_transformers.py:1-38](), [README.md:81-127]()

## Conclusion

GLM is a versatile pre-trained language model with a unified architecture for both natural language understanding and generation tasks. Its key innovations include:

1. **Autoregressive blank infilling**: Combines the strengths of BERT-style masked prediction and GPT-style autoregressive generation
2. **2D position encoding**: Enables the model to understand both absolute positions and relative positions within masked spans
3. **Task-specific masks**: Allows the model to handle different types of tasks with the same architecture
4. **Scalable architecture**: Supports model sizes from 110M to 10B parameters with model parallelism

These architectural innovations contribute to GLM's strong performance across a wide range of NLP tasks, from classification and question answering to summarization and generation.

---

