# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config_tasks/model_blocklm_10B.sh](config_tasks/model_blocklm_10B.sh)
- [config_tasks/model_blocklm_10B_chinese.sh](config_tasks/model_blocklm_10B_chinese.sh)
- [config_tasks/model_blocklm_2B.sh](config_tasks/model_blocklm_2B.sh)
- [config_tasks/model_blocklm_large_chinese.sh](config_tasks/model_blocklm_large_chinese.sh)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/convert_glm_checkpoint_to_transformers.py](scripts/convert_glm_checkpoint_to_transformers.py)

</details>



GLM (General Language Model) is a versatile pre-trained language model system that uses autoregressive blank infilling as its core training objective. It can be fine-tuned for a wide range of natural language understanding and generation tasks. This document provides an overview of the GLM codebase, its architecture, and key components.

Unlike traditional language models that are typically specialized for either natural language understanding (like BERT) or generation (like GPT), GLM is designed as a general-purpose model that can excel at both types of tasks through its unified blank infilling approach.

For specific implementation details about the model architecture, see [Model Architecture](#2).

## What is GLM?

GLM is a pre-trained language model with the following key characteristics:

- Uses autoregressive blank infilling as its core training objective
- Supports bidirectional context understanding (like BERT) and autoregressive generation (like GPT)
- Enables multiple pre-training objectives: token-level, sentence-level, and document-level
- Available in multiple sizes (from 110M to 10B parameters) and languages (English and Chinese)

```mermaid
graph TD
    subgraph "GLM Capabilities"
        NLU["Natural Language Understanding Tasks"]
        NLG["Natural Language Generation Tasks"]
        LM["Language Modeling"]
    end
    
    subgraph "Pre-training Objectives"
        BI["Bidirectional Context<br>Understanding"]
        AR["Autoregressive<br>Text Generation"]
        BF["Blank Filling"]
    end
    
    GLM["GLM"] --> BI
    GLM --> AR
    GLM --> BF
    
    BI --> NLU
    AR --> NLG
    BF --> NLU
    BF --> NLG
    BF --> LM
```

Sources: [README.md:3-4], [README.md:6-10]

## System Architecture

The GLM system consists of several key components that work together to enable pre-training, fine-tuning, and inference:

```mermaid
graph TD
    subgraph "Core Model Components"
        MODEL["Model Definition<br>(block_lm.py)"] 
        LMH["Language Modeling Head"]
        MECH["Blank Filling Mechanisms"]
    end
    
    subgraph "Training & Fine-tuning"
        PT["Pre-training<br>(pretrain_glm.py)"]
        FT["Fine-tuning<br>(finetune_*.py)"]
        TOK["Tokenization"]
        DL["Data Loaders"]
    end
    
    subgraph "Inference & Deployment"
        GEN["Generation<br>(generate_block.sh)"]
        HF["Hugging Face Integration"]
    end
    
    MODEL --> PT
    MODEL --> FT
    MODEL --> GEN
    
    TOK --> PT
    TOK --> FT
    TOK --> GEN
    
    DL --> PT
    DL --> FT
    
    PT --> CKPT["Checkpoints"]
    FT --> CKPT
    CKPT --> GEN
    CKPT --> HF
```

Sources: [README.md:80-126], [pretrain_glm.py:16-19], [pretrain_glm.py:391-438]

## Block Language Modeling

The core innovation in GLM is its "Block Language Modeling" approach. In this method, spans of text are replaced with special mask tokens, and the model is trained to reconstruct these spans autoregressively.

```mermaid
graph LR
    subgraph "Block Language Modeling Example"
        Input["Input: The quick brown fox [MASK] lazy dog."]
        Process["Context Understanding + Autoregressive Generation"]
        Output["Output: The quick brown fox <|startofpiece|> jumps over the lazy dog."]
    end
    
    Input --> Process
    Process --> Output
    
    subgraph "Masking Types"
        M1["[MASK]: Short blank filling"]
        M2["[sMASK]: Sentence filling"]
        M3["[gMASK]: Left-to-right generation"]
    end
```

Sources: [README.md:185-186], [README.md:245-246], [pretrain_glm.py:112-141]

## Model Variants

GLM offers multiple pre-trained model variants with different parameter sizes and specialized for different languages:

| Name | Parameters | Language | Training Corpus | Objectives | 
|------|------------|----------|----------------|------------|
| GLM-Base | 110M | English | Wiki+Book | Token |
| GLM-Large | 335M | English | Wiki+Book | Token |
| GLM-Large-Chinese | 335M | Chinese | WuDaoCorpora | Token+Sentence+Document |
| GLM-Doc | 335M | English | Wiki+Book | Token+Document |
| GLM-2B | 2B | English | Pile | Token+Sentence+Document |
| GLM-10B | 10B | English | Pile | Token+Sentence+Document |
| GLM-10B-Chinese | 10B | Chinese | WuDaoCorpora | Token+Sentence+Document |

Sources: [README.md:22-33], [config_tasks/model_blocklm_10B.sh:1-10], [config_tasks/model_blocklm_10B_chinese.sh:1-10], [config_tasks/model_blocklm_2B.sh:1-10]

## System Capabilities

GLM supports a variety of downstream tasks through different fine-tuning approaches:

```mermaid
flowchart TD
    subgraph "GLM Model"
        MODEL["Pre-trained GLM"]
    end
    
    subgraph "Fine-tuning Approaches"
        CZ["Cloze-style Fine-tuning"]
        S2S["Sequence-to-Sequence Fine-tuning"]
        PT["P-Tuning"]
    end
    
    subgraph "Downstream Tasks"
        NLU["NLU Tasks<br>(SuperGLUE)"]
        SUM["Summarization<br>(CNN/DM, XSum)"]
        QA["Question Answering"]
        LM["Language Modeling<br>(LAMBADA, WikiText)"]
        BF["Text Infilling<br>(Yahoo)"]
    end
    
    MODEL --> CZ
    MODEL --> S2S
    MODEL --> PT
    
    CZ --> NLU
    CZ --> QA
    S2S --> SUM
    S2S --> QA
    PT --> NLU
    MODEL --> LM
    MODEL --> BF
```

Sources: [README.md:38-77], [README.md:265-335]

## Implementation Details

The GLM system is implemented with support for distributed training and inference:

1. **Model Parallelism**: Divides model parameters across multiple GPUs for training larger models
2. **Data Parallelism**: Processes different batches on different GPUs
3. **DeepSpeed Integration**: Optimizes training for large models with ZeRO optimization
4. **Mixed Precision Training**: Supports FP16 for faster training

```mermaid
graph TD
    subgraph "Distributed Training"
        DP["Data Parallelism<br>(mpu.py)"]
        MP["Model Parallelism<br>(mpu.py)"]
        DS["DeepSpeed<br>(ds_*.sh)"]
    end
    
    subgraph "Training Process"
        TP["Train Process<br>(train_utils.py)"]
        FP["Forward Pass"]
        BP["Backward Pass"]
        OPT["Optimizer Step"]
        EVAL["Evaluation<br>(evaluate function)"]
    end
    
    DP --> TP
    MP --> TP
    DS --> TP
    
    TP --> FP
    FP --> BP
    BP --> OPT
    OPT --> TP
    TP --> EVAL
```

Sources: [pretrain_glm.py:318-384], [pretrain_glm.py:387-438], [README.md:158-170]

## Deployment and Integration

The GLM models can be deployed and used in several ways:

1. **Hugging Face Integration**: Access GLM models through the Hugging Face Hub
2. **Docker Images**: Pre-built Docker images for easy setup
3. **Manual Installation**: Steps for manual installation of dependencies

To use the model for inference, you can use the provided scripts for tasks like text generation, classification, or sequence-to-sequence tasks.

Sources: [README.md:81-126], [README.md:128-144], [README.md:146-150]

## Requirements and Dependencies

The GLM system has the following key dependencies:

- PyTorch (1.7.0 recommended)
- NVIDIA Apex (for mixed precision training)
- DeepSpeed (for distributed training)
- Various Python libraries (listed in requirements.txt)

For detailed instructions on installation and setup, see the repository README.

Sources: [README.md:146-150], [requirements.txt:1-23]

## License

GLM is released under the MIT License, allowing for both academic and commercial use with proper attribution.

Sources: [LICENSE:1-22]

---

# Page: Model Architecture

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

# Page: Block Language Modeling

# Block Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [configure_data.py](configure_data.py)

</details>



## Purpose and Scope

This page documents the Block Language Modeling (BLM) approach implemented in the GLM repository. Block Language Modeling is a key pre-training strategy that allows the model to learn bidirectional context by predicting spans of text (blocks) that have been masked out. This page covers the implementation details, configuration options, and underlying algorithms of BLM. For information about how BLM is used in fine-tuning tasks, see [Fine-tuning System](#5).

## Overview of Block Language Modeling

Block Language Modeling extends traditional masked language modeling by masking continuous spans of text (blocks) rather than individual tokens. This approach enables more effective pre-training by forcing the model to generate coherent text spans, bridging the gap between pre-training and downstream generation tasks.

```mermaid
graph TB
    subgraph "Block Language Modeling"
        RawText["Raw Text Input"] --> Blocking["Block Segmentation"]
        Blocking --> MaskBlocks["Mask Blocks"]
        MaskBlocks --> TrainModel["Train Model to Predict Masked Blocks"]
        
        subgraph "Masking Strategies"
            BERT["BERT-style\nMasking"]
            GPT["GPT-style\nInfilling"]
            GAP["Gap Sentence\nModeling"]
        end
        
        MaskBlocks --> BERT
        MaskBlocks --> GPT
        MaskBlocks --> GAP
    end
```

Sources: [blocklm_utils.py:30-75](), [arguments.py:198-217]()

## Block Construction Strategy

At the core of BLM is the `ConstructBlockStrategy` class, which handles the creation of training samples by masking spans of text according to different strategies. The system supports three primary masking strategies:

1. **BERT-style Masking**: Randomly masks text spans following BERT's approach but with continuous blocks
2. **Gap Sentence Modeling**: Specifically masks entire sentences
3. **GPT-style Infilling**: Masks a portion of text for autoregressive completion

```mermaid
flowchart TD
    Input["Input Text"] --> BlockStrat["ConstructBlockStrategy"]
    BlockStrat --> ModeSelect["Select Mode Based on Probabilities"]
    ModeSelect -->|"bert_prob"| BERT["BERT Mode"]
    ModeSelect -->|"gap_sentence_prob"| GAP["Gap Sentence Mode"]
    ModeSelect -->|"1-(bert_prob+gap_sentence_prob)"| GPT["GPT Mode"]
    
    BERT --> SpanSample["Sample Block Spans"]
    GAP --> SentenceSpan["Sample Sentence Spans"]
    GPT --> GenLength["Determine Generation Length"]
    
    SpanSample --> BlockData["make_block_data"]
    SentenceSpan --> BlockData
    GenLength --> BlockData
    
    BlockData --> Output["Training Sample:\n- tokens\n- targets\n- loss_masks\n- position_ids"]
```

Sources: [blocklm_utils.py:30-458]()

### Span Sampling Mechanism

The system samples spans of text to mask based on a Poisson distribution of lengths, which helps create a natural distribution of block sizes. For BERT-style masking, multiple non-overlapping spans are sampled to cover approximately `bert_ratio` (default 15%) of the input text.

```mermaid
flowchart LR
    Tokens["Input Tokens"] --> SampleSpan["Sample Spans\nAccording to\nPoisson Distribution"]
    SampleSpan --> MaskSpans["Mask Selected Spans"]
    MaskSpans --> SourceTarget["Split into\nSource & Target"]
    SourceTarget --> Positions["Calculate Position IDs"]
    Positions --> Output["Final Training Sample"]
```

Sources: [blocklm_utils.py:102-159]()

## Block Position Encoding

A key innovation in GLM's Block Language Modeling is the use of specialized position encodings:

1. **Standard position ID**: Tracks absolute position in the sequence
2. **Block position ID**: Tracks position within the current block

This two-dimensional position encoding allows the model to understand both the global context of tokens within the document and the local context within a masked block.

```mermaid
flowchart LR
    subgraph "2D Position Encoding"
        p1["position_ids[0]\n(absolute positions)"]
        p2["position_ids[1]\n(block positions)"]
    end
    
    Tokens["Token Sequence"] --> Process["Process Blocks"]
    Process --> p1
    Process --> p2
    
    p1 --> Stack["Stack Position IDs"]
    p2 --> Stack
    Stack --> Final["Final Position IDs Tensor\nShape: [2, seq_length]"]
```

Sources: [blocklm_utils.py:172-264]()

## Data Processing Workflow

The following diagram illustrates how Block Language Modeling is integrated into the data processing pipeline:

```mermaid
flowchart TD
    DataLoader["DataLoader"] --> Collate["collate_fn = ConstructBlockStrategy"]
    Samples["Batch Samples"] --> Collate
    Collate --> Random["Random Selection Based on\nbert_prob, gap_sentence_prob"]
    
    Random -->|"BERT mode"| Bert["generate_blank_data\n(BERT style)"]
    Random -->|"Gap Sentence mode"| Gap["generate_blank_data\n(Gap Sentence)"]
    Random -->|"GPT mode"| Gpt["generate_blank_data\n(GPT style)"]
    
    Bert --> MakeBlock["make_block_data"]
    Gap --> MakeBlock
    Gpt --> MakeBlock
    
    MakeBlock --> BatchOutput["Processed Batch:\n- text\n- target\n- loss_mask\n- position_id\n- attention_mask\n- mode"]
```

Sources: [configure_data.py:155-207](), [blocklm_utils.py:270-458]()

## Configuration Parameters

GLM provides extensive configuration options for Block Language Modeling through command-line arguments. The table below summarizes the key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--block-lm` | Enable Block LM pre-training | False |
| `--masked-lm` | Use MLM objective instead of Block LM | False |
| `--bert-prob` | Probability of using BERT-style masking | 0.5 |
| `--gap-sentence-prob` | Probability of gap sentence modeling | 0.0 |
| `--gpt-infill-prob` | Probability of using GPT-style infilling | 0.5 |
| `--gpt-min-ratio` | Min ratio of seq length for GPT generation | 0.5 |
| `--bert-ratio` | Ratio of tokens to mask in BERT mode | 0.15 |
| `--gap-sentence-ratio` | Ratio of tokens to mask in gap sentence mode | 0.15 |
| `--avg-block-length` | Average length of masked blocks | 3 |
| `--sentinel-token` | Use sentinel tokens instead of 2D position encoding | False |
| `--task-mask` | Use different masks for generation and blank filling | False |
| `--no-block-position` | Use absolute positions instead of block positions | False |
| `--no-shuffle-block` | Don't shuffle blocks when filling blanks | False |

Sources: [arguments.py:198-217](), [blocklm_utils.py:31-68]()

## Masking Modes in Detail

### BERT-style Masking

In BERT mode, the system samples spans of tokens according to a Poisson distribution, with an average block length specified by the `avg_block_length` parameter. These spans are then masked out, and the model is trained to predict the original tokens in these positions.

```mermaid
flowchart LR
    Input["The quick brown fox jumps over the lazy dog"] --> Masking["BERT Masking"]
    Masking --> Output["The quick [MASK] over the lazy dog"]
    Output --> Target["Target for [MASK]: brown fox jumps"]
```

Sources: [blocklm_utils.py:327-360]()

### Gap Sentence Modeling

Gap sentence modeling specifically targets sentence-level understanding by masking complete sentences. The system identifies sentence boundaries based on punctuation and masks entire sentences.

```mermaid
flowchart LR
    Input["I went to the store. I bought some milk. Then I went home."] --> Masking["Gap Sentence Masking"]
    Masking --> Output["I went to the store. [sMASK] Then I went home."]
    Output --> Target["Target for [sMASK]: I bought some milk."]
```

Sources: [blocklm_utils.py:361-394]()

### GPT-style Infilling

In GPT mode, the system typically masks a continuous span at the end of the text and trains the model to generate this span autoregressively. This helps the model learn generation capabilities.

```mermaid
flowchart LR
    Input["The quick brown fox jumps over the lazy dog"] --> Masking["GPT Masking"]
    Masking --> Output["The quick brown fox [gMASK]"]
    Output --> Target["Target for [gMASK]: jumps over the lazy dog"]
```

Sources: [blocklm_utils.py:395-442]()

## Implementation Details

### Block Construction Process

The key method that implements Block LM is `make_block_data`, which transforms masked blocks into a format suitable for training:

1. Processes position IDs for all tokens
2. Optionally shuffles block spans (for non-encoder-decoder models)
3. Creates source tokens (context with masks) and target tokens (masked content)
4. Combines them with appropriate loss masks and position IDs

The process creates a "cloze" task where the model must fill in the masked blocks based on surrounding context.

Sources: [blocklm_utils.py:172-268]()

### Integration with Data Pipeline

Block Language Modeling integrates with the data pipeline through the collate function mechanism in PyTorch's DataLoader. The `ConstructBlockStrategy.construct_blocks` method is used as the collate function when `block_collate=True`.

```mermaid
flowchart TD
    Args["args.block_lm || args.encoder_decoder"] -->|"True"| EnableBlock["use_block = True"]
    EnableBlock --> DataLoader["make_data_loader()"]
    DataLoader --> Collate["collate_fn = ConstructBlockStrategy(...).construct_blocks"]
    Collate --> BatchProcess["Process Batches with Block LM"]
```

Sources: [configure_data.py:154-207](), [configure_data.py:323-340]()

## Conclusion

Block Language Modeling provides a powerful pre-training approach that bridges the gap between bidirectional understanding and autoregressive generation. By masking continuous spans of text and using specialized position encodings, GLM is able to effectively learn both understanding and generation capabilities from the same pre-training objective. The implementation is highly configurable, allowing researchers to adjust the masking strategies, block sizes, and other parameters to suit their specific needs.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [configure_data.py](configure_data.py)
- [data_utils/__init__.py](data_utils/__init__.py)
- [data_utils/corpora.py](data_utils/corpora.py)
- [data_utils/datasets.py](data_utils/datasets.py)
- [data_utils/lazy_loader.py](data_utils/lazy_loader.py)
- [data_utils/tokenization.py](data_utils/tokenization.py)
- [data_utils/tokenization_gpt2.py](data_utils/tokenization_gpt2.py)
- [tasks/data_utils.py](tasks/data_utils.py)

</details>



This document provides a comprehensive overview of the data processing pipeline in the GLM (General Language Model) system. It explains how raw text data is loaded, preprocessed, tokenized, and transformed into a format suitable for training and fine-tuning GLM models.

## Overview

The GLM data processing pipeline is designed to handle diverse text sources, provide efficient tokenization, and support various training objectives, including Block Language Modeling, masked language modeling, and sequence-to-sequence tasks. The pipeline is highly configurable and supports distributed training across multiple GPUs.

```mermaid
flowchart TD
    subgraph "Data Sources"
        raw["Raw Text Sources"]
        wiki["Wikipedia"]
        web["OpenWebText"]
        json["JSON Files"]
        csv["CSV Files"]
    end
    
    subgraph "Data Processing Pipeline"
        reader["Data Readers"]
        tokenizer["Tokenizers"]
        datasets["Dataset Classes"]
        strategy["Block Construction Strategy"]
        loader["Data Loaders"]
    end
    
    subgraph "Training System"
        train["Training Loop"]
    end
    
    raw --> reader
    wiki --> reader
    web --> reader
    json --> reader
    csv --> reader
    
    reader --> tokenizer
    tokenizer --> datasets
    datasets --> strategy
    strategy --> loader
    loader --> train
```

Sources: [data_utils/corpora.py](), [data_utils/tokenization.py](), [data_utils/datasets.py](), [blocklm_utils.py](), [configure_data.py]()

## Data Sources and Loading

GLM supports multiple data sources, including Wikipedia, OpenWebText, and custom JSON/CSV files. The pipeline handles loading data from these sources through specialized data reader classes.

### Data Readers

The `DataReader` class in `corpora.py` serves as the base class for all data readers. It provides methods for reading and processing text from different sources. Specialized readers exist for different data formats:

```mermaid
classDiagram
    class DataReader {
        +PATH: string
        +tokenize_worker()
        +process()
        +write_result()
        +process_line()
    }
    
    class PromptReader {
        +process_line()
        +write_result()
    }
    
    class KeyReader {
        +process_line()
        +write_result()
    }
    
    DataReader <|-- PromptReader
    DataReader <|-- KeyReader
    
    PromptReader <|-- wikipedia
    PromptReader <|-- OpenWebText
    PromptReader <|-- zhihu
    PromptReader <|-- CCNews
    PromptReader <|-- BertData
    
    KeyReader <|-- WikipediaKey
```

Sources: [data_utils/corpora.py:92-529]()

### Lazy Loading Mechanism

To efficiently handle large datasets, GLM implements a lazy loading mechanism through the `LazyLoader` and `LazyWriter` classes. This approach processes raw text files once, saves the processed data to disk, and then loads data on-demand during training.

```mermaid
flowchart TD
    raw["Raw Text Files"] --> writer["LazyWriter"]
    writer --> disk["Processed Data Files"]
    disk --> loader["LazyLoader"]
    loader --> dataset["Dataset Classes"]
    
    subgraph "Memory Map or Streaming"
        loader --> chunk["Load Data Chunks"]
        chunk --> process["Process Chunks"]
    end
```

Sources: [data_utils/lazy_loader.py:23-263](), [data_utils/__init__.py:52-137]()

## Tokenization System

The tokenization system converts raw text into tokens and numerical IDs that can be processed by the model. GLM supports multiple tokenization methods to accommodate different languages and tasks.

### Tokenizer Classes

```mermaid
classDiagram
    class Tokenizer {
        +text_tokenizer
        +command_tokens
        +type_tokens
        +EncodeAsIds()
        +EncodeAsTokens()
        +DecodeIds()
        +DecodeTokens()
    }
    
    class TextTokenizer {
        +tokens
        +vocab
        +EncodeAsIds()
        +EncodeAsTokens()
    }
    
    class CharacterLevelTokenizer {
        +IdToToken()
        +TokenToId()
    }
    
    class GPT2BPETokenizer {
        +bpe()
        +encode()
        +decode()
    }
    
    class BertWordPieceTokenizer {
        +wordpiece_tokenize()
        +convert_tokens_to_ids()
    }
    
    Tokenizer --> TextTokenizer: wraps
    TextTokenizer <|-- CharacterLevelTokenizer
    TextTokenizer <|-- GPT2BPETokenizer
    TextTokenizer <|-- BertWordPieceTokenizer
```

Sources: [data_utils/tokenization.py:217-476](), [data_utils/tokenization.py:479-610](), [data_utils/tokenization_gpt2.py:88-310]()

### Command and Special Tokens

GLM uses special tokens for controlling model behavior, including:
- Command tokens (e.g., `<pad>`, `<eos>`, `<bos>`, `<unk>`, `<MASK>`)
- Type tokens for input type identification
- Custom tokens for different tasks (e.g., `<gMASK>` and `<sMASK>` for generation and sentence masking)

```mermaid
flowchart LR
    text["Raw Text"] --> preprocess["Preprocessing"]
    preprocess --> tokens["Text Tokens"]
    
    tokens --> combined["Combined Token Sequence"]
    cmd["Command Tokens"] --> combined
    type["Type Tokens"] --> combined
    
    combined --> ids["Token IDs"]
    ids --> model["GLM Model"]
```

Sources: [data_utils/tokenization.py:144-214]()

## Dataset Classes

GLM implements various dataset classes to handle different training objectives and data formats.

### Core Dataset Classes

```mermaid
classDiagram
    class torch.utils.data.Dataset {
        +__getitem__()
        +__len__()
    }
    
    class BlockDataset {
        +ds
        +tokenizer
        +max_seq_len
        +sample_across_doc
        +non_sentence_start
        +__getitem__()
    }
    
    class XLDataset {
        +ds
        +tokenizer
        +max_seq_len
        +mem_len
        +__getitem__()
    }
    
    class GPT2Dataset {
        +ds
        +tokenizer
        +max_seq_len
        +__getitem__()
    }
    
    class BertSentencepairDataset {
        +ds
        +max_seq_len
        +presplit_sentences
        +__getitem__()
    }
    
    torch.utils.data.Dataset <|-- BlockDataset
    torch.utils.data.Dataset <|-- XLDataset
    torch.utils.data.Dataset <|-- GPT2Dataset
    torch.utils.data.Dataset <|-- BertSentencepairDataset
```

Sources: [data_utils/datasets.py:570-892]()

### Utility Dataset Classes

```mermaid
flowchart TD
    subgraph "Utility Datasets"
        concat["ConcatDataset: Combine multiple datasets"]
        split["SplitDataset: Create subset of dataset"]
        shuffle["ShuffleDataset: Randomize dataset order"]
    end
    
    datasets["Original Datasets"] --> concat
    datasets --> split
    datasets --> shuffle
```

Sources: [data_utils/datasets.py:40-190](), [data_utils/datasets.py:193-237]()

## Block Construction Strategy

The `ConstructBlockStrategy` class is a key component for Block Language Modeling, which is one of GLM's core innovations. It constructs blocks of text with different masking strategies for training.

### Task Modes

The strategy supports three primary task modes:

1. **BERT Mode**: Masks random spans of text for the model to predict
2. **Gap Sentence Mode**: Masks entire sentences for sentence prediction
3. **Generation Mode**: Creates inputs for autoregressive text generation

```mermaid
flowchart TD
    input["Input Documents"] --> strategy["ConstructBlockStrategy"]
    
    strategy --> bert["BERT Mode (bert_prob)"]
    strategy --> gap["Gap Sentence Mode (gap_sentence_prob)"]
    strategy --> gpt["Generation Mode (1-bert_prob-gap_sentence_prob)"]
    
    bert --> blocks1["Masked Text Blocks"]
    gap --> blocks2["Masked Sentence Blocks"]
    gpt --> blocks3["Generation Prefix + Target"]
    
    blocks1 --> output["Model Training Data"]
    blocks2 --> output
    blocks3 --> output
```

Sources: [blocklm_utils.py:30-475]()

### Block Processing

Block construction involves several steps:
1. Selecting spans of text to mask based on the chosen mode
2. Creating target sequences for prediction
3. Generating position IDs for indicating block structure
4. Assembling source and target tokens into training examples

```mermaid
flowchart LR
    text["Input Text"] --> spans["Select Spans to Mask"]
    spans --> positions["Generate Position IDs"]
    positions --> blocks["Create Block Structure"]
    blocks --> source["Source Sequence"]
    blocks --> target["Target Sequence"]
    
    source --> batch["Batch for Training"]
    target --> batch
```

Sources: [blocklm_utils.py:160-459]()

## Data Pipeline Configuration

The data pipeline is highly configurable through command-line arguments and configuration objects.

### Arguments and Configuration

The pipeline is configured through the `arguments.py` file, which defines command-line arguments for:
- Data paths and formats
- Tokenization options
- Sequence lengths
- Block language modeling parameters
- Distributed training settings

The `DataConfig` class in `configure_data.py` manages default settings and applies them to the arguments.

```mermaid
flowchart TD
    args["Command-line Arguments"] --> config["DataConfig"]
    config --> prepare["prepare_tokenizer()"]
    prepare --> tokenizer["Tokenizer Instance"]
    
    config --> make["make_loaders()"]
    tokenizer --> make
    make --> loaders["Data Loaders"]
    
    subgraph "Data Arguments"
        data_args["add_data_args()
        - train_data
        - valid_data
        - test_data
        - seq_length
        - tokenizer_type
        - shuffle
        - split"]
    end
    
    subgraph "Block LM Arguments"
        block_args["BlockLM Arguments
        - block_lm
        - bert_prob
        - gap_sentence_prob
        - avg_block_length
        - short_seq_prob"]
    end
    
    data_args --> args
    block_args --> args
```

Sources: [arguments.py:266-354](), [configure_data.py:94-118]()

## End-to-End Data Flow

The complete data processing pipeline integrates all the components described above into a seamless flow from raw text to training batches.

```mermaid
flowchart TD
    raw["Raw Text Files"] --> reader["DataReader"]
    reader --> processed["Processed Text"]
    processed --> lazy["LazyLoader"]
    
    lazy --> dataset["Dataset Creation"]
    tokenizer["Tokenizer"] --> dataset
    
    dataset --> block["BlockDataset / GPT2Dataset / XLDataset"]
    block --> loader["DataLoader"]
    
    subgraph "Block Construction"
        loader --> strategy["ConstructBlockStrategy"]
        strategy --> masked["Masked Sequences"]
        masked --> targets["Target Sequences"]
        masked --> positions["Position IDs"]
    end
    
    targets --> batch["Training Batch"]
    positions --> batch
    
    batch --> model["GLM Model"]
```

Sources: [configure_data.py:154-214](), [configure_data.py:248-346](), [data_utils/__init__.py:164-214]()

## Dataset Implementation Details

### Multi-Task Datasets

GLM supports training on multiple tasks simultaneously through the `MultiTaskDataset` class, which combines different datasets with task-specific weights.

```mermaid
flowchart TD
    task1["Task 1 Dataset"] --> weight1["Apply Weight"]
    task2["Task 2 Dataset"] --> weight2["Apply Weight"]
    task3["Task 3 Dataset"] --> weight3["Apply Weight"]
    
    weight1 --> multi["MultiTaskDataset"]
    weight2 --> multi
    weight3 --> multi
    
    multi --> sample["Sample Based on Weights"]
    sample --> loader["Data Loader"]
```

Sources: [configure_data.py:35-92](), [configure_data.py:348-373]()

### Handling Special Tasks

For tasks like fine-tuning on SuperGLUE benchmarks, the pipeline includes specialized dataset classes and data processing utilities:

```mermaid
flowchart TD
    input["Input Examples"] --> process["Process Examples"]
    
    process --> build["build_input_from_ids()"]
    tokenizer["Tokenizer"] --> build
    
    build --> ids["Token IDs"]
    build --> types["Token Types"]
    build --> positions["Position IDs"]
    build --> masks["Attention Masks"]
    
    ids --> sample["build_sample()"]
    types --> sample
    positions --> sample
    masks --> sample
    
    sample --> loader["Data Loader"]
```

Sources: [tasks/data_utils.py:143-298](), [tasks/data_utils.py:362-384]()

## Summary

The GLM data processing pipeline provides a flexible and efficient framework for handling diverse text data sources and transforming them into the specialized formats required for training General Language Models. Key features include:

1. Support for multiple data sources and formats
2. Efficient lazy loading for handling large datasets
3. Flexible tokenization with support for multiple encodings
4. Specialized dataset classes for different learning objectives
5. Block construction strategies for masked language modeling, gap sentence prediction, and generation
6. Configuration options for controlling data processing behavior
7. Support for distributed training across multiple GPUs

This pipeline enables the GLM model to be trained on diverse datasets with different training objectives, contributing to its versatility and effectiveness across various natural language processing tasks.

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_utils/__init__.py](data_utils/__init__.py)
- [data_utils/corpora.py](data_utils/corpora.py)
- [data_utils/datasets.py](data_utils/datasets.py)
- [data_utils/lazy_loader.py](data_utils/lazy_loader.py)
- [data_utils/tokenization.py](data_utils/tokenization.py)
- [data_utils/tokenization_gpt2.py](data_utils/tokenization_gpt2.py)

</details>



## Purpose and Scope

This document describes the tokenization system in the GLM (General Language Model) codebase. Tokenization is the process of converting raw text into token IDs that can be processed by neural language models. GLM supports multiple tokenization methods including character-level, WordPiece, BPE, and SentencePiece tokenization.

For information about datasets that use these tokenization methods, see [Dataset Classes](#3.2).

## Tokenization Architecture

The tokenization system is structured around a main `Tokenizer` wrapper class that encapsulates different text tokenizer implementations. This architecture separates special token handling from core tokenization logic.

```mermaid
graph TD
    subgraph "TextTokenizer Implementations"
        TextTokenizer["TextTokenizer (Abstract Interface)"]
        CharTokenizer["CharacterLevelTokenizer"]
        SPTokenizer["SentencePieceTokenizer"] 
        BertTokenizer["BertWordPieceTokenizer"]
        GPT2Tokenizer["GPT2BPETokenizer"]
    end
    
    TextTokenizer --> CharTokenizer
    TextTokenizer --> SPTokenizer
    TextTokenizer --> BertTokenizer
    TextTokenizer --> GPT2Tokenizer
    
    subgraph "Main Tokenizer"
        Tokenizer["Tokenizer (Wrapper Class)"]
        CommandTokens["Command Tokens (pad, eos, etc.)"]
        TypeTokens["Type Tokens (function, str0, etc.)"]
    end
    
    Tokenizer --> TextTokenizer
    CommandTokens --> Tokenizer
    TypeTokens --> Tokenizer
    
    subgraph "Tokenization Result"
        TokenizationObj["Tokenization Object"]
    end
    
    Tokenizer --"EncodeAsIds()"--> TokenizationObj
    Tokenizer --"DecodeIds()"--> RawText["Raw Text"]
```

Sources:
- [data_utils/tokenization.py:216-476]()
- [data_utils/tokenization.py:479-544]()
- [data_utils/tokenization.py:56-141]()

### Core Classes and Interfaces

#### Tokenizer Class

The `Tokenizer` class is a wrapper that manages text tokenization, command tokens, and type tokens. It provides methods to encode text into token IDs and decode token IDs back to text.

```python
class Tokenizer(object):
    def __init__(self, text_tokenizer, command_tokens=None, type_tokens=None):
        # Set text tokenizer
        self.text_tokenizer = text_tokenizer
        
        # Set command tokens
        if command_tokens is None:
            command_tokens = DEFAULT_COMMAND_TOKENS
        self._command_tokens = command_tokens
        
        # Set type tokens
        if type_tokens is None:
            type_tokens = DEFAULT_TYPE_TOKENS
        self.type_tokens = type_tokens
```

Key methods:
- `EncodeAsIds(text, process_fn=None)`: Converts text to token IDs
- `EncodeAsTokens(text, process_fn=None)`: Converts text to tokens
- `DecodeIds(Ids, type_token=False)`: Converts token IDs back to text
- `DecodeTokens(Tokens, type_token=False)`: Converts tokens back to text

Sources:
- [data_utils/tokenization.py:216-476]()

#### TextTokenizer Interface

The `TextTokenizer` abstract class defines the interface that all text tokenizers must implement:

```python
class TextTokenizer(object):
    def __init__(self):
        if not hasattr(self, 'num_text_tokens'):
            self.num_text_tokens = 0
        if not hasattr(self, 'num_tokens'):
            self.num_tokens = self.num_text_tokens
```

Required methods that implementations must provide:
- `EncodeAsIds`: Converts text to token IDs
- `EncodeAsTokens`: Converts text to tokens
- `IdToToken`: Converts ID to token
- `TokenToId`: Converts token to ID
- `DecodeIds`: Converts IDs back to text
- `DecodeTokens`: Converts tokens back to text

Sources:
- [data_utils/tokenization.py:479-544]()

#### Tokenization Class

The `Tokenization` class holds the result of tokenization, including token IDs, processed text, and original text:

```python
class Tokenization(object):
    def __init__(self, tokenization, text=None, original_text=None, command_tokens=None, asIds=True):
        self.tokenization = tokenization  # Token IDs or tokens
        self.text = text if text is not None else tokenization  # Processed text
        self.original_text = original_text if original_text is not None else self.text  # Original text
        self.command_tokens = command_tokens  # Command tokens
        self.asIds = asIds  # Whether tokenization contains IDs or tokens
        self.parse_command_tokens()
```

Sources:
- [data_utils/tokenization.py:56-141]()

## Tokenizer Implementations

GLM supports several tokenizer implementations, each with unique characteristics.

### Character-Level Tokenizer

The `CharacterLevelTokenizer` treats each ASCII character as a separate token:

```mermaid
flowchart LR
    Text["Raw Text: 'Hello'"] --> Tokenizer["CharacterLevelTokenizer.EncodeAsIds()"]
    Tokenizer --> IDMapping["ASCII Mapping: ord()"]
    IDMapping --> TokenIDs["Token IDs: [72, 101, 108, 108, 111]"]
    
    subgraph "CharacterLevelTokenizer Implementation"
        direction TB
        IDMapping
        chr["chr() for decoding"]
        ord["ord() for encoding"]
    end
```

Key aspects:
- Simple ASCII character-level tokenization (256 tokens)
- Uses `ord()` to map characters to IDs
- Uses `chr()` to map IDs back to characters
- Fast but inefficient for large vocabularies

Sources:
- [data_utils/tokenization.py:546-611]()

### SentencePiece Tokenizer

The `SentencePieceTokenizer` uses the SentencePiece library for tokenization:

```mermaid
flowchart LR
    Text["Raw Text"] --> SPEncoder["SentencePieceTokenizer.EncodeAsIds()"]
    SPEncoder --> SPModel["SentencePiece Model (self.sp)"]
    SPModel --> BPE["BPE or Unigram Algorithm"]
    BPE --> SubwordUnits["Subword Units"]
    SubwordUnits --> VocabLookup["Vocabulary Lookup"]
    VocabLookup --> TokenIDs["Token IDs"]
    
    subgraph "SentencePiece Interface"
        SPModel
        BPE
        SubwordUnits
        VocabLookup
    end
```

Key aspects:
- Supports both BPE and Unigram models
- Can be trained on a corpus with `Train()` method
- Character coverage parameter controls vocabulary size
- Uses external SentencePiece library
- Good for multilingual text

Sources:
- [data_utils/tokenization.py:669-781]()

### BERT WordPiece Tokenizer

The `BertWordPieceTokenizer` uses BERT's WordPiece tokenization:

```mermaid
flowchart LR
    Text["Raw Text"] --> BertEncoder["BertWordPieceTokenizer.EncodeAsIds()"]
    BertEncoder --> BertTokenizer["BertTokenizer (from transformers)"]
    BertTokenizer --> WordPiece["WordPiece Algorithm"]
    WordPiece --> Subwords["Subword Units"]
    Subwords --> VocabLookup["Vocabulary Lookup"]
    VocabLookup --> TokenIDs["Token IDs"]
    
    subgraph "BERT WordPiece Implementation"
        BertTokenizer
        WordPiece
        Subwords
        VocabLookup
    end
```

Key aspects:
- Uses pretrained BERT WordPiece tokenizer
- Supports different model types (bert-large-uncased by default)
- Handles cased and uncased text
- Includes special tokens from BERT
- Additional block symbols can be added

Sources:
- [data_utils/tokenization.py:784-873]()

### GPT-2 BPE Tokenizer

The `GPT2BPETokenizer` uses byte-level BPE encoding from GPT-2:

```mermaid
flowchart LR
    Text["Raw Text"] --> GPT2Encoder["GPT2BPETokenizer.EncodeAsIds()"]
    GPT2Encoder --> ByteEncoding["Byte-level Encoding"]
    ByteEncoding --> ByteEncoder["bytes_to_unicode() mapping"]
    ByteEncoder --> BPE["BPE Merge Operations"]
    BPE --> BPETokens["BPE Tokens"]
    BPETokens --> VocabLookup["Vocabulary Lookup"]
    VocabLookup --> TokenIDs["Token IDs"]
    
    subgraph "GPT2BPE Implementation"
        direction TB
        ByteEncoding
        ByteEncoder
        BPE
        BPETokens
        VocabLookup
    end
```

Key aspects:
- Byte-level BPE tokenization
- Unicode bytes to token mapping
- Uses GPT-2's predefined merge rules
- Handles emoji and non-ASCII characters well
- Imported from `tokenization_gpt2.py`

Sources:
- [data_utils/tokenization_gpt2.py:88-310]()

## Special Tokens

GLM uses special tokens to control model behavior and differentiate input parts.

### Command Tokens

Command tokens are special tokens for model control:

```python
DEFAULT_COMMAND_TOKENS = [
    ('pad', 0),
    ('eos', 1),
    ('bos', 2),
    ('unk', 3),
    ('sep', 4),
    ('L2R', 5),
    ('ENC', 6),
    ('MASK', 7),
]
```

These are implemented as `CommandToken` objects:

```python
class CommandToken(object):
    def __init__(self, name, token, Id, lstrip=False, rstrip=False):
        self.name = name
        self.token = token
        self.Id = Id
        self.lstrip = lstrip
        self.rstrip = rstrip
```

Sources:
- [data_utils/tokenization.py:154-167]()
- [data_utils/tokenization.py:169-179]()

### Type Tokens

Type tokens differentiate different parts of input:

```python
DEFAULT_TYPE_TOKENS = [
    ('function', 0),
    ('command', 1),
    ('str0', 2),
    ('str1', 3),
    # ...
]
```

These are implemented as `TypeToken` objects:

```python
class TypeToken(object):
    def __init__(self, name, token, Id):
        self.name = name
        self.token = token
        self.Id = Id
```

Sources:
- [data_utils/tokenization.py:183-213]()

## Tokenization Process

The tokenization process in GLM follows these steps:

```mermaid
sequenceDiagram
    participant Text as "Raw Text"
    participant Tokenizer as "Tokenizer.EncodeAsIds()"
    participant SplitTokens as "split_on_tokens()"
    participant TextTokenizer as "text_tokenizer.encode()"
    participant TokenizationObj as "Tokenization Object"
    
    Text->>Tokenizer: Input text
    Tokenizer->>Tokenizer: Preprocess text if needed
    Tokenizer->>SplitTokens: Split on command tokens
    SplitTokens->>TextTokenizer: Tokenize each part
    TextTokenizer->>SplitTokens: Return token IDs
    SplitTokens->>Tokenizer: Combine token IDs
    Tokenizer->>TokenizationObj: Create tokenization object
    TokenizationObj->>Tokenizer: Return
```

Sources:
- [data_utils/tokenization.py:325-394]()

### Encoding Process

The key method for encoding text is `EncodeAsIds`:

```python
def EncodeAsIds(self, text, process_fn=None):
    """encode text using text tokenizer and shift Id values for command tokens"""
    processed_text = text
    if process_fn is not None:
        processed_text = process_fn(processed_text)
    
    # Split text on command tokens and tokenize each part
    no_split_tokens = self._command_tokens
    Ids = split_on_tokens(no_split_tokens, processed_text)
    tokenization = Tokenization(Ids, processed_text, text)
    tokenization.set_command_tokens(self._command_tokens)
    return tokenization
```

The tokenization flow:
1. Preprocess text if a `process_fn` is provided
2. Split text around command tokens using `split_on_tokens`
3. Tokenize each part using the underlying text tokenizer
4. Create a `Tokenization` object with the token IDs
5. Return the tokenization object

Sources:
- [data_utils/tokenization.py:325-394]()

### Decoding Process

The key method for decoding token IDs is `DecodeIds`:

```python
def DecodeIds(self, Ids, type_token=False):
    """convert Ids to tokens accounting for command and type tokens"""
    if type_token:
        return ' '.join(Id.token if isinstance(Id, TypeToken) else self.type_id_map[Id].token for Id in Ids)
    rtn_strs = []
    current_str = []
    if isinstance(Ids, Tokenization):
        Ids = Ids.tokenization
    for Id in Ids:
        if Id < self.num_command_tokens:
            rtn_strs.append(self.text_tokenizer.DecodeIds(current_str))
            current_str = []
            rtn_strs.append(self.command_id_map[Id].token)
        else:
            current_str.append(Id - self.num_command_tokens)
    if current_str != []:
        rtn_strs.append(self.text_tokenizer.DecodeIds(current_str))
    return ' '.join(rtn_strs)
```

The decoding flow:
1. Separate command tokens from regular tokens
2. Decode regular tokens using the text tokenizer
3. Insert command tokens back into the decoded text
4. Join everything into a single string

Sources:
- [data_utils/tokenization.py:427-451]()

## Creating and Using Tokenizers

GLM provides the `make_tokenizer` function to create tokenizers with common configurations:

```python
def make_tokenizer(tokenizer_type, corpus, model_path=None, vocab_size=None, model_type=None, pad_token=0,
                   character_coverage=1.0, command_tokens=None, type_tokens=None, fix_command_token=False, **kwargs):
    """Helper function to instantiate a tokenizer given common combinations of options."""
    tokenizer_class = tokenizer_type
    if isinstance(tokenizer_class, str):
        tokenizer_class = eval(tokenizer_class)
    if tokenizer_class is BertWordPieceTokenizer:
        return BertWordPieceTokenizer(model_type, **kwargs)
    elif tokenizer_class is GPT2BPETokenizer:
        if model_type is None:
            model_type = 'gpt2'
        return GPT2BPETokenizer(model_type, **kwargs)
    # For other tokenizer types
    text_tokenizer = tokenizer_class(corpus=corpus, vocab_size=vocab_size, model_path=model_path, model_type=model_type,
                                   pad_token=pad_token, character_coverage=character_coverage)
    return Tokenizer(text_tokenizer, command_tokens, type_tokens)
```

Sources:
- [data_utils/tokenization.py:35-53]()

Example usage:

```python
# Create a BERT WordPiece tokenizer
tokenizer = make_tokenizer(
    tokenizer_type='BertWordPieceTokenizer',
    model_type='bert-large-uncased',
    corpus=None
)

# Encode text
tokenization = tokenizer.EncodeAsIds("Hello, world!")
token_ids = tokenization.tokenization

# Decode token IDs
text = tokenizer.DecodeIds(token_ids)
```

## Integration with Data Pipeline

Tokenizers are integrated with the data pipeline through dataset classes and utility functions.

```mermaid
flowchart TD
    subgraph "Tokenizer Creation"
        make_tokenizer["make_tokenizer()"] --> Tokenizer["Tokenizer Object"]
    end
    
    subgraph "Dataset Creation"
        make_dataset["make_dataset()"] --> get_dataset["get_dataset()"]
        get_dataset --> DataReader["DataReader Classes"]
        DataReader --> PromptReader["PromptReader"]
        DataReader --> KeyReader["KeyReader"]
        DataReader --> wikipedia["wikipedia"]
        DataReader --> zhihu["zhihu"]
        PromptReader --> PromptDataset["PromptDataset"]
        KeyReader --> KeyDataset["KeyDataset"]
    end
    
    Tokenizer --> DataReader
    
    subgraph "Dataset Wrapping"
        direction TB
        DatasetClasses["Dataset Classes"]
        BertDataset["BertSentencepairDataset"]
        GPT2Dataset["GPT2Dataset"]
        XLDataset["XLDataset"]
        BlockDataset["BlockDataset"]
        
        DatasetClasses --> BertDataset
        DatasetClasses --> GPT2Dataset
        DatasetClasses --> XLDataset
        DatasetClasses --> BlockDataset
    end
    
    PromptDataset --> DatasetClasses
    KeyDataset --> DatasetClasses
    
    DatasetClasses --> TrainingData["Data for Model Training"]
```

Sources:
- [data_utils/__init__.py:52-180]()
- [data_utils/corpora.py:92-184]()
- [data_utils/datasets.py:840-1121]()
- [data_utils/datasets.py:715-838]()
- [data_utils/datasets.py:501-567]()
- [data_utils/datasets.py:570-712]()

### Dataset Classes Using Tokenizers

GLM includes several dataset classes that use tokenizers to process text data:

| Dataset Class | Purpose | Key Methods |
|---------------|---------|-------------|
| `BertSentencepairDataset` | Creates sentence pairs for BERT-style masked language modeling | `create_masked_lm_predictions` |
| `GPT2Dataset` | Creates datasets for GPT-2 style autoregressive language modeling | `get_weighted_samples` |
| `XLDataset` | Creates datasets for Transformer-XL style language modeling with memory | `getidx` |
| `BlockDataset` | Creates block datasets for efficient training | `get_weighted_samples` |

Each dataset class uses tokenizers in different ways depending on the model architecture:

```python
# Example from BertSentencepairDataset
def mask_token(self, idx, tokens, types, vocab_words, rng):
    """
    helper function to mask `idx` token from `tokens` according to
    section 3.3.1 of https://arxiv.org/pdf/1810.04805.pdf
    """
    label = tokens[idx]
    if rng.random() < 0.8:
        new_label = self.tokenizer.get_command('MASK').Id
    else:
        if rng.random() < 0.5:
            new_label = label
        else:
            new_label = rng.choice(vocab_words)
    
    tokens[idx] = new_label
    
    return label
```

Sources:
- [data_utils/datasets.py:1066-1081]()

## Punctuation Standardization

Before tokenization, text is often normalized using the `punctuation_standardization` function:

```python
def punctuation_standardization(string: str):
    punctuation_dict = {"\u201c": "\"", "\u201d": "\"", "\u2019": "'", "\u2018": "'", "\u2013": "-"}
    for key, value in punctuation_dict.items():
        string = string.replace(key, value)
    return string
```

This function standardizes Unicode punctuation marks to ASCII equivalents, ensuring consistent tokenization.

Sources:
- [data_utils/corpora.py:31-35]()

## Conclusion

The tokenization system in GLM is designed with flexibility to support multiple tokenization methods. The `Tokenizer` class provides a unified interface, while the `TextTokenizer` interface allows for different underlying implementations. Key features include:

1. Support for multiple tokenization methods:
   - Character-level tokenization
   - WordPiece tokenization (BERT)
   - Byte-pair encoding (GPT-2)
   - SentencePiece tokenization

2. Special token handling:
   - Command tokens (pad, eos, bos, etc.)
   - Type tokens for distinguishing different parts of input

3. Integration with the data pipeline:
   - Dataset classes that use tokenizers
   - Support for different model architectures

This modular design enables GLM to use the most appropriate tokenization method for different languages and tasks while maintaining a consistent interface.

Sources:
- [data_utils/tokenization.py:216-476]()
- [data_utils/tokenization.py:479-544]()
- [data_utils/__init__.py:164-214]()

---

# Page: Dataset Classes

# Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_tasks/seq_cmrc.sh](config_tasks/seq_cmrc.sh)
- [data_utils/__init__.py](data_utils/__init__.py)
- [data_utils/corpora.py](data_utils/corpora.py)
- [data_utils/datasets.py](data_utils/datasets.py)
- [data_utils/lazy_loader.py](data_utils/lazy_loader.py)
- [data_utils/tokenization.py](data_utils/tokenization.py)
- [data_utils/tokenization_gpt2.py](data_utils/tokenization_gpt2.py)
- [finetune_glm.py](finetune_glm.py)
- [scripts/finetune_seq2seq.sh](scripts/finetune_seq2seq.sh)
- [tasks/language_model/dataset.py](tasks/language_model/dataset.py)
- [tasks/language_model/finetune.py](tasks/language_model/finetune.py)
- [tasks/seq2seq/dataset.py](tasks/seq2seq/dataset.py)
- [tasks/seq2seq/evaluate.py](tasks/seq2seq/evaluate.py)
- [tasks/seq2seq/finetune.py](tasks/seq2seq/finetune.py)
- [tasks/superglue/dataset.py](tasks/superglue/dataset.py)
- [tasks/superglue/finetune.py](tasks/superglue/finetune.py)
- [tasks/superglue/pvp.py](tasks/superglue/pvp.py)

</details>



This page documents the dataset classes within the GLM repository, explaining their organization, purpose, and how they interact with other components like tokenizers and processors. Understanding these dataset classes is essential for working with the data loading and processing pipeline for training and fine-tuning GLM models. For information about tokenization, see [Tokenization](#3.1).

## Dataset Class Hierarchy

The GLM codebase implements a flexible system of dataset classes that extend PyTorch's `torch.utils.data.Dataset` class. These classes handle different types of data and tasks while providing a consistent interface for data loading and processing.

```mermaid
classDiagram
    class Dataset["torch.utils.data.Dataset"] {
        +__getitem__(index)
        +__len__()
    }
    
    class ConcatDataset {
        +datasets: list
        +cumulative_sizes: list
        +__getitem__(index)
        +__len__()
    }
    
    class SplitDataset {
        +wrapped_data: Dataset
        +split_inds: list
        +__getitem__(index)
        +__len__()
    }
    
    class ShuffleDataset {
        +ds: Dataset
        +shuffle_ids: list
        +__getitem__(index)
        +__len__()
    }
    
    class SuperGlueDataset {
        +processor: DataProcessor
        +example_list: list
        +cloze_eval: bool
        +pattern_ensemble: bool
        +__getitem__(index)
        +__len__()
    }
    
    class MultiChoiceDataset {
        +example_list: list
        +examples: dict
        +unidirectional: bool
        +__getitem__(index)
        +__len__()
    }
    
    class Seq2SeqDataset {
        +processor: Processor
        +example_list: list
        +examples: dict
        +__getitem__(index)
        +__len__()
    }
    
    class BlockDataset {
        +sample_across_doc: bool
        +filter_english: bool
        +__getitem__(index)
        +__len__()
    }
    
    Dataset <|-- ConcatDataset
    Dataset <|-- SplitDataset
    Dataset <|-- ShuffleDataset
    Dataset <|-- SuperGlueDataset
    Dataset <|-- MultiChoiceDataset
    Dataset <|-- Seq2SeqDataset
    Dataset <|-- BlockDataset
```

Sources: [data_utils/datasets.py:40-113](). [data_utils/datasets.py:143-190](). [tasks/superglue/dataset.py:130-218](). [tasks/seq2seq/dataset.py:420-550]().

## Data Processing Flow

The GLM data processing pipeline flows from raw data to model inputs through several components:

```mermaid
flowchart TD
    A["Raw Data (Text Files/JSON)"] --> B["Task-specific Processors"]
    B --> C["InputExamples"]
    C --> D["Dataset Classes"]
    D --> E["Tokenization"]
    E --> F["Batching & Collation"]
    F --> G["Model Inputs"]
    
    subgraph "Processors"
        H["SuperGLUEProcessor"]
        I["SummmaryProcessor"]
        J["SQuADProcessor"]
        K["CMRCProcessor"]
    end
    
    subgraph "Dataset Classes"
        L["SuperGlueDataset"]
        M["Seq2SeqDataset"]
        N["MultiChoiceDataset"]
        O["BlockDataset"]
    end
    
    B --- Processors
    D --- "Dataset Classes"
```

Sources: [tasks/superglue/dataset.py:130-218](). [tasks/seq2seq/dataset.py:60-188](). [tasks/seq2seq/dataset.py:420-550]().

## Core Dataset Classes

### Utility Dataset Wrappers

GLM implements several utility dataset classes that modify or combine existing datasets:

#### ConcatDataset

`ConcatDataset` concatenates multiple datasets into a single dataset:

```python
def __getitem__(self, idx):
    dataset_idx = bisect_right(self.cumulative_sizes, idx)
    if dataset_idx == 0:
        sample_idx = idx
    else:
        sample_idx = idx - self.cumulative_sizes[dataset_idx - 1]
    return self.datasets[dataset_idx][sample_idx]
```

This allows combining multiple dataset sources while preserving a unified interface.

#### SplitDataset

`SplitDataset` provides access to a subset of another dataset based on specified indices:

```python
def __getitem__(self, index):
    return self.wrapped_data[self.split_inds[index]]
```

This is primarily used for creating train/validation/test splits.

#### ShuffleDataset

`ShuffleDataset` applies a fixed shuffling to an existing dataset:

```python
def __getitem__(self, idx):
    return self.ds[self.shuffle_ids[idx]]
```

Sources: [data_utils/datasets.py:40-56](). [data_utils/datasets.py:57-142](). [data_utils/datasets.py:143-190]().

### Dataset Splitting Utility

The `split_ds` function provides a convenient way to split a dataset into training, validation, and test sets with specified proportions:

```python
def split_ds(ds, split=None, shuffle=True, save_splits=None, load_splits=None):
    """Split a dataset into subsets given proportions."""
    # Implementation details
    return rtn_ds
```

Sources: [data_utils/datasets.py:193-237]().

## Task-Specific Dataset Classes

### SuperGLUE Datasets

#### SuperGlueDataset

`SuperGlueDataset` handles datasets for the SuperGLUE benchmark tasks. It works with task-specific processors to load and format data for different SuperGLUE tasks.

Key features:
- Supports PVP (Pattern-Verbalizer Pairs) for cloze-style evaluation
- Handles multiple patterns for ensemble methods
- Works with various SuperGLUE tasks like RTE, BoolQ, COPA, etc.

```python
def __getitem__(self, idx):
    sample_idx = idx % len(self.example_list)
    example = self.example_list[sample_idx]
    if self.cloze_eval:
        # Handles cloze-style evaluation
        if self.pattern_ensemble:
            pvp_idx = idx // len(self.example_list)
            sample = self.pvps[pvp_idx].encode(example, **kwargs)
        else:
            sample = self.pvp.encode(example, **kwargs)
    else:
        sample = self.processor.encode(example, self.tokenizer, self.seq_length, self.args)
    return sample
```

#### MultiChoiceDataset

`MultiChoiceDataset` is specialized for multiple-choice tasks, which may have a variable number of choices per question:

```python
def __getitem__(self, idx):
    item = self.example_list[idx]
    inputs = self.tokenizer.EncodeAsIds(item["inputs_pretokenized"])
    choices = [self.tokenizer.EncodeAsIds(choice) for choice in item["choices_pretokenized"]]
    # Build sample with multiple choices
    # ...
    return sample
```

Sources: [tasks/superglue/dataset.py:130-218](). [tasks/superglue/dataset.py:64-127]().

### Sequence-to-Sequence Datasets

#### Seq2SeqDataset

`Seq2SeqDataset` handles sequence-to-sequence tasks such as summarization, translation, and question answering. It works with task-specific processors to create appropriate inputs and targets:

```python
def __getitem__(self, idx):
    example = self.example_list[idx]
    # Process source text and target text
    # Handle different task types (summarization, QA, etc.)
    # Create tensors for model input
    # ...
    return sample
```

The dataset supports various seq2seq tasks:
- Summarization (CNN/DM, Gigaword, XSum)
- Question answering (SQuAD, CMRC)
- Text customization

Sources: [tasks/seq2seq/dataset.py:420-550](). [tasks/seq2seq/finetune.py:52-72]().

### Processors

Processors are responsible for creating examples from raw data. Each task has specialized processors:

```mermaid
classDiagram
    class DataProcessor {
        +get_train_examples(data_dir): List[InputExample]
        +get_dev_examples(data_dir): List[InputExample]
        +get_test_examples(data_dir): List[InputExample]
        +get_labels(): List[str]
        +encode(example, tokenizer, seq_length)
    }
    
    class SuperGLUEProcessor {
        +_create_examples(path, set_type): List[InputExample]
    }
    
    class SummmaryProcessor {
        +create_examples(split): List[InputExample]
    }
    
    class SQuADProcessor {
        +create_examples(split): List[InputExample]
    }
    
    class CMRCProcessor {
        +create_examples(split): List[InputExample]
    }
    
    DataProcessor <|-- SuperGLUEProcessor
    SuperGLUEProcessor <|-- RteProcessor
    SuperGLUEProcessor <|-- BoolQProcessor
    SuperGLUEProcessor <|-- CopaProcessor
    SuperGLUEProcessor <|-- WscProcessor
    DataProcessor <|-- SummmaryProcessor
    DataProcessor <|-- SQuADProcessor
    DataProcessor <|-- CMRCProcessor
```

Sources: [tasks/superglue/dataset.py:221-291](). [tasks/superglue/dataset.py:292-316](). [tasks/seq2seq/dataset.py:60-106](). [tasks/seq2seq/dataset.py:108-146](). [tasks/seq2seq/dataset.py:190-230]().

## InputExample Class

The `InputExample` class is a core data structure used across different datasets and processors to represent a single training/evaluation example:

```python
class InputExample:
    """A single training/test example for simple sequence classification."""
    def __init__(self, guid, text_a, text_b=None, label=None, meta=None, idx=None):
        self.guid = guid          # Unique identifier for the example
        self.text_a = text_a      # First text sequence
        self.text_b = text_b      # Optional second text sequence
        self.label = label        # Optional label for the example
        self.meta = meta          # Optional metadata for the example
        self.idx = idx            # Optional numeric ID for the example
```

Sources: [tasks/data_utils.py]().

## Training and Evaluation Dataset Providers

GLM uses dataset provider functions to create datasets for training and evaluation. Common patterns include:

### For SuperGLUE Tasks

```python
def train_valid_datasets_provider(args, tokenizer, pattern_text=False):
    task_name = args.task.lower()
    data_dir = args.data_dir
    train_dataset = SuperGlueDataset(args, task_name, data_dir, args.seq_length, "train", tokenizer,
                                   pattern_text=pattern_text)
    valid_dataset = SuperGlueDataset(args, task_name, data_dir, args.seq_length, "dev", tokenizer, for_train=True,
                                   pattern_text=pattern_text)
    return train_dataset, valid_dataset
```

### For Sequence-to-Sequence Tasks

```python
def train_valid_datasets_provider(args, tokenizer):
    if args.task.lower() == 'blank':
        train_dataset = BlankLMDataset(args, split='train', tokenizer=tokenizer)
    elif args.task.lower() == 'customization':
        train_dataset = CustomizationDataset(args, split='train', tokenizer=tokenizer)
    else:
        train_dataset = Seq2SeqDataset(args, split='train', tokenizer=tokenizer)
    valid_dataset = None
    return train_dataset, valid_dataset
```

Sources: [tasks/superglue/finetune.py:52-61](). [tasks/seq2seq/finetune.py:56-72]().

## Lazy Data Loading

For large datasets, GLM implements lazy loading mechanisms through the `LazyLoader` class, which loads data from disk only when needed:

```mermaid
flowchart TD
    A["Raw Data Files"] --> B["LazyWriter"]
    B --> C["Processed Data on Disk"]
    C --> D["LazyLoader"]
    D --> E["Dataset Classes"]
    E --> F["Model Training"]
    
    subgraph "Lazy Processing"
        B
        C
        D
    end
```

Key classes:
- `LazyWriter`: Writes processed data to disk in an indexed format
- `LazyLoader`: Loads data from disk on demand, with optional memory mapping

This approach:
- Reduces memory usage for large datasets
- Improves loading time for repeated training runs
- Supports distributed training efficiently

Sources: [data_utils/lazy_loader.py:27-47](). [data_utils/lazy_loader.py:62-95](). [data_utils/lazy_loader.py:122-198]().

## Dataset Usage Examples

### Using SuperGlueDataset for Fine-tuning

```python
# Create dataset for a SuperGLUE task
dataset = SuperGlueDataset(
    args,                         # Command-line arguments
    task_name='rte',              # Task name (e.g., 'rte', 'copa', 'boolq')
    data_dir='/path/to/data',     # Data directory
    seq_length=512,               # Maximum sequence length
    split='train',                # Data split ('train', 'dev', 'test')
    tokenizer=tokenizer,          # Tokenizer instance
    pattern_text=False            # Whether to use pattern text
)

# Create data loader
dataloader = DataLoader(
    dataset,
    batch_size=args.batch_size,
    shuffle=True,
    num_workers=args.num_workers
)

# Use in training loop
for batch in dataloader:
    # Process batch
    outputs = model(**batch)
    loss = outputs.loss
    # Backward and optimization steps
```

### Using Seq2SeqDataset for Summarization

```python
# Create dataset for summarization
dataset = Seq2SeqDataset(
    args,                         # Command-line arguments
    split='train',                # Data split ('train', 'dev', 'test')
    tokenizer=tokenizer           # Tokenizer instance
)

# Create data loader
dataloader = DataLoader(
    dataset,
    batch_size=args.batch_size,
    shuffle=True,
    num_workers=args.num_workers
)

# Use in training loop
for batch in dataloader:
    # Process batch
    tokens, labels, loss_mask, attention_mask, position_ids = process_batch(batch)
    outputs = model(tokens, position_ids, attention_mask)
    # Calculate loss and optimization steps
```

Sources: [tasks/superglue/finetune.py:52-61](). [tasks/seq2seq/finetune.py:32-53](). [finetune_glm.py:31-59]().

## Dataset Creation Workflow

The general workflow for creating and using datasets in GLM is:

```mermaid
sequenceDiagram
    participant User
    participant Processor
    participant Dataset
    participant DataLoader
    participant Model

    User->>Processor: Initialize with task and data_dir
    Processor->>Processor: Load and process raw data
    Processor->>Dataset: Create examples
    User->>Dataset: Initialize with processor and tokenizer
    Dataset->>Dataset: Encode examples
    User->>DataLoader: Create with dataset and batch size
    User->>Model: Train/Evaluate
    loop For each batch
        DataLoader->>Dataset: __getitem__(idx)
        Dataset->>Model: Provide batch
        Model->>User: Return outputs
    end
```

Sources: [tasks/superglue/finetune.py:52-61](). [tasks/seq2seq/finetune.py:56-72](). [finetune_glm.py:162-223]().

## Conclusion

The dataset classes in GLM provide a flexible and extensible framework for handling different types of data and tasks. They abstract away the complexities of data loading, preprocessing, and tokenization, allowing the user to focus on model development and training. The core dataset classes are designed to work seamlessly with PyTorch's data loading utilities, while the task-specific classes handle the peculiarities of different NLP tasks.

Understanding these dataset classes is essential for effectively using GLM for a variety of tasks, from language modeling to fine-tuning on downstream tasks like SuperGLUE benchmarks or sequence-to-sequence applications.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [model/__init__.py](model/__init__.py)
- [model/downstream.py](model/downstream.py)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/ds_pretrain_nvidia.sh](scripts/ds_pretrain_nvidia.sh)
- [tasks/eval_utils.py](tasks/eval_utils.py)
- [train_utils.py](train_utils.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document describes the GLM training system which enables efficient pretraining and optimization of General Language Models. The system is designed for distributed training across multiple GPUs with support for model parallelism, data parallelism, and mixed precision training. 

For information about fine-tuning specific tasks, see [Fine-tuning System](#5).
For information about the data processing pipeline, see [Data Processing Pipeline](#3).

## Overview

The GLM training system provides a comprehensive framework for large-scale language model training with the following key features:

- Model parallel and data parallel distributed training
- Mixed precision (FP16) training
- Integration with DeepSpeed for optimization
- Gradient accumulation
- Learning rate scheduling
- Checkpointing and resumable training
- Evaluation during training

```mermaid
flowchart TD
    id1["Data Loading"] --> id2["Model Setup"]
    id2 --> id3["Optimizer Setup"]
    id3 --> id4["Training Loop"]
    id4 --> id5["Forward Pass"]
    id5 --> id6["Backward Pass"]
    id6 --> id7["Optimizer Step"]
    id7 --> id4
    id4 --> id8["Evaluation"]
    id4 --> id9["Checkpointing"]
    
    subgraph "Setup Phase"
        id1
        id2
        id3
    end
    
    subgraph "Training Phase"
        id4
        id5
        id6
        id7
        id8
        id9
    end
```

Sources: [train_utils.py:243-267](), [pretrain_glm.py:318-384]()

## Model Setup

The training system begins by setting up the model architecture based on the provided arguments. The `setup_model_and_optimizer` function serves as the main entry point for this process.

```mermaid
flowchart TD
    id1["setup_model_and_optimizer"] --> id2["get_model"]
    id2 --> id3["GLMModel constructor"]
    id2 --> id4["Task-specific wrappers"]
    id1 --> id5["get_optimizer_param_groups"]
    id5 --> id6["get_optimizer"]
    id6 --> id7["FP16_Optimizer wrapper"]
    id1 --> id8["get_learning_rate_scheduler"]
    
    id4 --> id4a["GLMForMultiTokenCloze"]
    id4 --> id4b["GLMForSingleTokenCloze"]
    id4 --> id4c["GLMForSequenceClassification"]
    
    id6 --> id6a["Adam"]
    id6 --> id6b["Adafactor"]
    id6 --> id6c["DeepSpeedCPUAdam"]
```

Sources: [train_utils.py:62-156](), [train_utils.py:243-267]()

The model setup process handles:

1. Constructing the base GLM model
2. Applying task-specific model wrappers for different objectives
3. Placing the model on GPU
4. Applying FP16 conversion if specified
5. Wrapping the model for distributed training

The model provides configuration options for:
- Number of layers
- Hidden size
- Number of attention heads
- Dropout probabilities
- Sequence length
- Checkpoint activations
- Parallel output
- Position encoding type

Sources: [train_utils.py:62-156]()

## Optimizer and Learning Rate Scheduler

The training system supports various optimizers and learning rate schedules to effectively train the model.

### Optimizer Setup

The optimizer is set up with the following steps:

1. Parameter groups are created with `get_optimizer_param_groups`
2. Based on arguments, one of several optimizers is selected:
   - Adam (default)
   - Adafactor
   - DeepSpeedCPUAdam (for CPU offloading)
3. For mixed precision training, the optimizer is wrapped with `FP16_Optimizer`

```python
# Optimizer options in the GLM training system
optimizers = {
    'adam': FusedAdam,  # NVIDIA Apex implementation
    'adafactor': Adafactor,  # From Transformers library
    'cpu_adam': DeepSpeedCPUAdam  # From DeepSpeed
}
```

Sources: [train_utils.py:159-216]()

### Learning Rate Scheduler

The learning rate scheduler supports:

1. Linear decay
2. Cosine decay
3. Warmup periods
4. Custom decay ratios

The `AnnealingLR` scheduler is used to control the learning rate throughout training.

Sources: [train_utils.py:219-240]()

## Training Loop

The core training loop is implemented in the `train` function in `pretrain_glm.py`. This function orchestrates the entire training process.

```mermaid
flowchart TD
    id1["train"] --> id2["model.train()"]
    id1 --> id3["Initialize tracking variables"]
    id1 --> id4["Start timer"]
    id1 --> id5["Main iteration loop"]
    
    id5 --> id6["train_step"]
    id6 --> id7["forward_step"]
    id7 --> id8["get_batch"]
    id7 --> id9["model(tokens, position_ids, attention_mask)"]
    id7 --> id10["Calculate loss"]
    
    id6 --> id11["backward_step"]
    id11 --> id12["model.backward(loss) or loss.backward()"]
    id11 --> id13["allreduce gradients (if needed)"]
    id11 --> id14["gradient clipping (if enabled)"]
    
    id6 --> id15["optimizer.step()"]
    id6 --> id16["lr_scheduler.step()"]
    
    id5 --> id17["Log metrics (every log_interval)"]
    id5 --> id18["save_checkpoint (every save_interval)"]
    id5 --> id19["evaluate (every eval_interval)"]
    
    id17 --> id20["report_iteration_metrics"]
    id19 --> id21["evaluate_and_print_results"]
```

Sources: [pretrain_glm.py:318-384](), [train_utils.py:324-387](), [pretrain_glm.py:270-286]()

### Training Step

The `train_step` function performs a single training step, which includes:

1. Calling the forward step function for loss calculation
2. Performing the backward pass to compute gradients
3. Applying optimizer updates
4. Handling gradient accumulation
5. Updating learning rate

Sources: [train_utils.py:324-387]()

### Forward and Backward Steps

The forward step:
1. Gets a batch of data
2. Passes it through the model
3. Calculates the loss

The backward step:
1. Computes gradients
2. All-reduces gradients across data parallel processes
3. Applies gradient clipping if configured
4. Updates optimizer parameters

Sources: [pretrain_glm.py:207-270](), [train_utils.py:270-307]()

## Distributed Training System

The GLM training system provides robust support for distributed training across multiple GPUs and nodes.

```mermaid
flowchart TD
    id1["initialize_distributed"] --> id2["torch.cuda.set_device"]
    id1 --> id3["deepspeed.init_distributed or torch.distributed.init_process_group"]
    id1 --> id4["mpu.initialize_model_parallel"]
    
    id4 --> id5["Model Parallel Group"]
    id4 --> id6["Data Parallel Group"]
    
    id7["setup_model_and_optimizer"] --> id8["get_model"] 
    id8 --> id9["Place model on GPU"]
    id8 --> id10["FP16_Module (if FP16)"]
    id8 --> id11["Distributed Wrapping"]
    
    id11 --> id11a["TorchDDP (PyTorch)"]
    id11 --> id11b["LocalDDP (Custom)"]
    id11 --> id11c["DeepSpeed (if enabled)"]
    
    id7 --> id12["get_optimizer"]
    id12 --> id13["FP16_Optimizer (if FP16)"]
    id12 --> id14["DeepSpeed Optimizer"]
```

Sources: [pretrain_glm.py:476-503](), [train_utils.py:147-155]()

### Parallelism Options

The system supports multiple parallelism strategies:

1. **Data Parallelism**: Each GPU has a complete copy of the model but processes different data batches
   - Implemented via PyTorch DistributedDataParallel or a custom implementation
   - Gradients are all-reduced across GPUs

2. **Model Parallelism**: The model is split across multiple GPUs
   - Implemented via a custom Model Parallel Utility (MPU)
   - Supports tensor parallelism for efficient distribution of model layers

3. **DeepSpeed Integration**: For advanced optimization
   - Zero Redundancy Optimizer (ZeRO) for memory efficiency
   - Gradient accumulation
   - Mixed precision training
   - Activation checkpointing

Sources: [train_utils.py:147-155](), [pretrain_glm.py:476-503]()

## Checkpointing and Resuming

The training system provides comprehensive checkpoint management to save and restore training progress.

```mermaid
flowchart TD
    id1["save_checkpoint"] --> id2["Create checkpoint directory"]
    id1 --> id3["Save model state"]
    id1 --> id4["Save optimizer state"]
    id1 --> id5["Save learning rate scheduler state"]
    id1 --> id6["Save RNG states"]
    id1 --> id7["Update checkpoint tracker"]
    
    id8["load_checkpoint"] --> id9["Read checkpoint tracker"]
    id9 --> id10["Load model state"]
    id10 --> id11["Load optimizer state"]
    id10 --> id12["Load learning rate scheduler state"]
    id10 --> id13["Restore RNG states"]
    
    id14["DeepSpeed checkpointing"] --> id15["save_ds_checkpoint"]
    id14 --> id16["model.save_checkpoint"]
    
    id17["DeepSpeed loading"] --> id18["model.load_checkpoint"]
```

Sources: [utils.py:194-411]()

### Checkpoint Contents

Each checkpoint contains:

1. Model weights
2. Optimizer state
3. Learning rate scheduler state
4. Iteration number
5. Random number generator states (for reproducibility)

The system maintains a checkpoint tracker file to identify the latest checkpoint.

Sources: [utils.py:224-267](), [utils.py:278-293]()

### Resuming Training

When resuming from a checkpoint:

1. The checkpoint iteration is loaded
2. Model weights are restored
3. Optimizer and learning rate states are restored (if not explicitly disabled)
4. RNG states are restored (if not explicitly disabled)
5. Data loaders are repositioned to the appropriate iteration (if requested)

Sources: [utils.py:327-411](), [pretrain_glm.py:608-622]()

## Evaluation During Training

The training system supports periodic evaluation to track model progress.

```mermaid
flowchart TD
    id1["evaluate_and_print_results"] --> id2["evaluate"]
    id2 --> id3["model.eval()"]
    id2 --> id4["Disable gradients"]
    id2 --> id5["Iterate for eval_iters"]
    id5 --> id6["forward_step_func"]
    id5 --> id7["Collect losses by mode"]
    id2 --> id8["model.train()"]
    id2 --> id9["All-reduce metrics"]
    id1 --> id10["Calculate perplexity"]
    id1 --> id11["report_evaluate_metrics"]
    id11 --> id12["Log to console"]
    id11 --> id13["Log to TensorBoard"]
```

Sources: [pretrain_glm.py:387-448]()

The evaluation process:

1. Switches the model to evaluation mode
2. Disables gradient computation
3. Processes a fixed number of evaluation batches
4. Collects and aggregates loss metrics
5. Reports results via console and TensorBoard
6. Switches the model back to training mode

Evaluation metrics include:
- Language modeling loss
- Perplexity
- Task-specific losses (GPT, BERT, sentence, multi-task)

Sources: [pretrain_glm.py:387-448](), [pretrain_glm.py:287-316]()

## Command Line Interface

The training system is typically invoked through shell scripts that set up the required environment and launch the training process.

Example script for distributed pretraining using DeepSpeed:

```bash
# Configure distributed training with N nodes and M GPUs each
NUM_WORKERS=32
NUM_GPUS_PER_WORKER=8
MP_SIZE=1  # Model parallel size
MASTER_PORT=$(shuf -n 1 -i 10000-65535)  # Random port

# Launch deepspeed with specified configuration
deepspeed --master_port ${MASTER_PORT} \
          --num_nodes ${NUM_WORKERS} \
          --num_gpus ${NUM_GPUS_PER_WORKER} \
          --hostfile ${HOST_FILE_PATH} \
          pretrain_glm.py ${gpt_options}
```

Sources: [scripts/ds_pretrain_nvidia.sh:1-21]()

## Dependencies and Requirements

The GLM training system has several key dependencies:

- PyTorch with CUDA support
- DeepSpeed for distributed training optimization
- NVIDIA Apex for mixed precision training
- TensorboardX for training metrics visualization
- Various data processing libraries

Sources: [requirements.txt:1-23]()

## Summary

The GLM training system provides a comprehensive framework for training large language models with support for:

1. Distributed training across multiple GPUs and nodes
2. Memory-efficient training with mixed precision and model/data parallelism
3. Flexible optimizer and learning rate scheduling
4. Checkpointing and resumable training
5. Periodic evaluation during training

Understanding this training system is essential for effectively training custom GLM models for various applications.

---

# Page: Pretraining Configuration

# Pretraining Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config_blockta_large.json](config/config_blockta_large.json)
- [config/ds_block_10B.sh](config/ds_block_10B.sh)
- [config/ds_block_10B_longer.sh](config/ds_block_10B_longer.sh)
- [config/ds_block_large.sh](config/ds_block_large.sh)
- [config/ds_blockta_large.sh](config/ds_blockta_large.sh)
- [learning_rates.py](learning_rates.py)
- [scripts/ds_pretrain_nvidia.sh](scripts/ds_pretrain_nvidia.sh)

</details>



This page documents how to configure and run pretraining for GLM (General Language Model) models. It focuses on the configuration options, files, and parameters needed to pretrain GLM models of various sizes and architectures. For information about fine-tuning already pretrained models, see [Fine-tuning System](#5).

## Overview of Pretraining Configuration

GLM's pretraining system uses a combination of shell scripts and JSON configuration files to define model architecture, training hyperparameters, distributed training settings, and optimization parameters. The configuration system is designed to support training large-scale models (from several hundred million to 10+ billion parameters) efficiently using DeepSpeed for distributed training.

```mermaid
graph TD
    subgraph "Configuration Components"
        MS["Model Structure<br>(layers, dimensions)"]
        TP["Training Parameters<br>(iterations, LR, decay)"]
        DP["Data Parameters<br>(datasets, tokenization)"]
        DS["DeepSpeed Config<br>(batch size, optimizer)"]
    end
    
    subgraph "Shell Scripts"
        PC["Pretraining Config Script<br>(ds_block_*.sh)"]
        PS["Pretraining Runner<br>(ds_pretrain_nvidia.sh)"]
    end
    
    subgraph "JSON Files"
        DSJ["DeepSpeed JSON<br>(config_*.json)"]
    end
    
    PC --> MS
    PC --> TP
    PC --> DP
    PC --references--> DSJ
    DSJ --> DS
    PS --sources--> PC
    PS --"executes with"--> PT["pretrain_glm.py"]
```

Sources: [scripts/ds_pretrain_nvidia.sh:1-21](), [config/ds_blockta_large.sh:1-40](), [config/ds_block_10B.sh:1-46](), [config/config_blockta_large.json:1-30]()

## Configuration File Structure

The pretraining configuration in GLM follows a two-level structure:

1. **Model and Training Configuration** (Shell Scripts): Define model architecture, training hyperparameters, and data sources.
2. **DeepSpeed Configuration** (JSON Files): Define distributed training parameters, optimizer settings, and precision options.

```mermaid
flowchart LR
    subgraph "Main Runner Script"
        RUN["ds_pretrain_nvidia.sh"]
    end
    
    subgraph "Model Configuration"
        M1["ds_block_large.sh"]
        M2["ds_blockta_large.sh"]
        M3["ds_block_10B.sh"]
        M4["ds_block_10B_longer.sh"]
    end
    
    subgraph "DeepSpeed Configuration"
        D1["config_block_large.json"]
        D2["config_blockta_large.json"]
        D3["config_block_10B.json"]
        D4["config_block_10B_longer.json"]
    end
    
    RUN --"sources"--- M1
    RUN --"sources"--- M2
    RUN --"sources"--- M3
    RUN --"sources"--- M4
    
    M1 --"references"--- D1
    M2 --"references"--- D2
    M3 --"references"--- D3
    M4 --"references"--- D4
```

Sources: [scripts/ds_pretrain_nvidia.sh:10-16](), [config/ds_blockta_large.sh:3-6](), [config/ds_block_10B.sh:3-6](), [config/ds_block_large.sh:3-6](), [config/ds_block_10B_longer.sh:3-6]()

## Model Architecture Configuration

The model architecture is defined in the shell script configuration files. GLM supports different model sizes, from BERT-sized models to models with 10B+ parameters.

### Key Architecture Parameters

| Parameter | Command-line Flag | Description | Example Values |
|-----------|-------------------|-------------|---------------|
| Model Size | `--model-parallel-size` | Number of GPUs for model parallelism | 1, 2, 4, 8 |
| Number of Layers | `--num-layers` | Number of transformer layers | 24, 48 |
| Hidden Size | `--hidden-size` | Dimension of hidden layers | 1024, 4096 |
| Attention Heads | `--num-attention-heads` | Number of attention heads | 16, 64 |
| Sequence Length | `--seq-length` | Maximum sequence length | 512, 1024 |
| Position Embeddings | `--max-position-embeddings` | Maximum position embeddings | 512, 1024 |

### Example Model Configurations

**Large Model (Similar to RoBERTa-Large)**
```
--model-parallel-size 1 \
--num-layers 24 \
--hidden-size 1024 \
--num-attention-heads 16 \
--seq-length 512 \
--max-position-embeddings 512
```

**10B Model**
```
--model-parallel-size ${MP_SIZE} \
--num-layers 48 \
--hidden-size 4096 \
--num-attention-heads 64 \
--seq-length 512 \
--max-position-embeddings 1024
```

Sources: [config/ds_blockta_large.sh:13-18](), [config/ds_block_10B.sh:17-22](), [config/ds_block_large.sh:12-17](), [config/ds_block_10B_longer.sh:18-23]()

## Training Configuration

GLM pretraining involves several training-specific parameters that control how the model is trained, including training objectives, data sources, and optimization settings.

### Pretraining Objectives

GLM uses a Block Language Modeling (Block-LM) approach, which can be configured with various masking strategies:

```mermaid
graph TD
    BLM["Block Language Modeling<br>(--block-lm)"]
    BLM --> BP["BERT-style Probability<br>(--bert-prob)"]
    BLM --> GSP["Gap Sentence Probability<br>(--gap-sentence-prob)"]
    BLM --> ABL["Average Block Length<br>(--avg-block-length)"]
    BLM --> BMP["Block Mask Probability<br>(--block-mask-prob)"]
    BLM --> GMR["GPT Min Ratio<br>(--gpt-min-ratio)"]
    BLM --> SSP["Single Span Probability<br>(--single-span-prob)"]
    BLM --> TM["Task Mask<br>(--task-mask)"]
```

Sources: [config/ds_blockta_large.sh:7-13](), [config/ds_block_10B.sh:7-16](), [config/ds_block_large.sh:7-11](), [config/ds_block_10B_longer.sh:7-17]()

### Key Training Parameters

| Parameter | Command-line Flag | Description | Example Values |
|-----------|-------------------|-------------|---------------|
| Training Iterations | `--train-iters` | Number of training iterations | 200000, 500000 |
| Save Interval | `--save-interval` | Checkpoint saving frequency | 2000, 2500 |
| Training Data | `--train-data` | Data sources for training | wikibook, cc-news, pile |
| Tokenizer Type | `--tokenizer-type` | Tokenizer to use | GPT2BPETokenizer, BertWordPieceTokenizer |
| Data Split | `--split` | Train/val/test split | 949,50,1 |
| Learning Rate Decay | `--lr-decay-style` | LR schedule type | linear, cosine |
| Warmup | `--warmup` | Warmup proportion | 0.04, 0.05, 0.06 |

Sources: [config/ds_blockta_large.sh:19-36](), [config/ds_block_10B.sh:23-42](), [config/ds_block_large.sh:18-33](), [config/ds_block_10B_longer.sh:24-43]()

## Learning Rate Scheduling

GLM implements various learning rate scheduling strategies through the `AnnealingLR` class in `learning_rates.py`. The scheduling can be configured with the following parameters:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduler"
        AnnealingLR["AnnealingLR Class"]
    end
    
    subgraph "Decay Styles"
        linear["Linear Decay<br>(--lr-decay-style linear)"]
        cosine["Cosine Decay<br>(--lr-decay-style cosine)"]
        exponential["Exponential Decay<br>(--lr-decay-style exponential)"]
        constant["Constant LR<br>(--lr-decay-style constant)"]
    end
    
    subgraph "Parameters"
        warmup["Warmup Iterations<br>(--warmup)"]
        decay_iters["Decay Iterations<br>(--lr-decay-iters)"]
        decay_ratio["Decay Ratio<br>(--lr-decay-ratio)"]
    end
    
    AnnealingLR --> linear
    AnnealingLR --> cosine
    AnnealingLR --> exponential
    AnnealingLR --> constant
    
    warmup --> AnnealingLR
    decay_iters --> AnnealingLR
    decay_ratio --> AnnealingLR
```

Sources: [learning_rates.py:22-93](), [config/ds_blockta_large.sh:28-33](), [config/ds_block_10B.sh:35-38](), [config/ds_block_large.sh:26-30](), [config/ds_block_10B_longer.sh:37-40]()

### Learning Rate Decay Options

1. **Linear Decay**: Linear decrease from start_lr to start_lr * (1 - 1/decay_ratio)
   ```
   --lr-decay-style linear --lr-decay-iters 500000 --lr-decay-ratio 0.025
   ```

2. **Cosine Decay**: Cosine curve decrease, smoother than linear
   ```
   --lr-decay-style cosine --lr-decay-iters 160000 --lr-decay-ratio 0.05
   ```

3. **Exponential Decay**: Currently implemented as a placeholder in the code
4. **Constant**: No decay, maintains the same learning rate

Sources: [learning_rates.py:40-56]()

## DeepSpeed Configuration

GLM uses DeepSpeed for efficient distributed training. The DeepSpeed configuration is specified in JSON files referenced by the shell scripts.

### Key DeepSpeed Parameters

```json
{
  "train_micro_batch_size_per_gpu": 16,
  "gradient_accumulation_steps": 8,
  "gradient_clipping": 1.0,
  "fp16": {
    "enabled": true,
    "loss_scale": 0
  },
  "optimizer": {
    "type": "Adam",
    "params": {
      "lr": 0.0004,
      "weight_decay": 0.01,
      "betas": [0.9, 0.98]
    }
  },
  "activation_checkpointing": {
    "partition_activations": false,
    "contiguous_memory_optimization": false
  }
}
```

Sources: [config/config_blockta_large.json:1-30]()

### Effective Batch Size Calculation

The effective batch size in distributed training is calculated as:
```
effective_batch_size = train_micro_batch_size_per_gpu × gradient_accumulation_steps × num_gpus
```

Where `num_gpus = NUM_WORKERS × NUM_GPUS_PER_WORKER` as defined in `ds_pretrain_nvidia.sh`.

Sources: [scripts/ds_pretrain_nvidia.sh:5-7](), [config/config_blockta_large.json:2-3]()

## Running Pretraining

To run pretraining with GLM, you need to:

1. Create or select an appropriate configuration script (e.g., `ds_block_large.sh`)
2. Ensure the corresponding DeepSpeed JSON config exists
3. Execute the pretraining runner script with your config as an argument

```bash
# Example command to start pretraining
bash scripts/ds_pretrain_nvidia.sh config/ds_block_large.sh
```

The pretraining runner script handles the distributed training setup, including:
- Setting the number of nodes and GPUs per node
- Configuring the distributed communication backend (NCCL)
- Launching DeepSpeed with the appropriate parameters

```mermaid
sequenceDiagram
    participant User
    participant Runner as "ds_pretrain_nvidia.sh"
    participant Config as "ds_block_*.sh"
    participant DeepSpeed as "DeepSpeed"
    participant Trainer as "pretrain_glm.py"
    
    User->>Runner: bash ds_pretrain_nvidia.sh config/ds_block_large.sh
    Runner->>Config: source $1
    Config-->>Runner: Return gpt_options
    Runner->>DeepSpeed: Launch with parameters
    DeepSpeed->>Trainer: Execute pretrain_glm.py
    Trainer->>Trainer: Train model with configuration
    Trainer-->>User: Checkpoints saved to specified location
```

Sources: [scripts/ds_pretrain_nvidia.sh:1-21]()

## Configuration Examples

Here are examples of configuration for different model sizes:

### 1. Large Model (~350M parameters)

```bash
--block-lm \
--task-mask \
--bert-prob 1.0 \
--avg-block-length 3 \
--experiment-name blocklm-roberta-large-blank \
--model-parallel-size 1 \
--num-layers 24 \
--hidden-size 1024 \
--num-attention-heads 16 \
--seq-length 512 \
--max-position-embeddings 512 \
--train-iters 500000 \
--train-data wikibook cc-news openwebtext \
--tokenizer-type GPT2BPETokenizer \
--tokenizer-model-type roberta \
--lr-decay-style linear \
--lr-decay-iters 500000 \
--lr-decay-ratio 0.025 \
--warmup .06 \
--fp16
```

Sources: [config/ds_blockta_large.sh:7-36]()

### 2. 10B Model (~10 billion parameters)

```bash
--block-lm \
--task-mask \
--bert-prob 0.5 \
--gap-sentence-prob 0.3 \
--avg-block-length 3 \
--gpt-min-ratio 0.25 \
--block-mask-prob 0.1 \
--short-seq-prob 0.02 \
--model-parallel-size ${MP_SIZE} \
--num-layers 48 \
--hidden-size 4096 \
--num-attention-heads 64 \
--seq-length 512 \
--max-position-embeddings 1024 \
--train-iters 250000 \
--train-data pile cc-news \
--filter-english \
--tokenizer-type GPT2BPETokenizer \
--lr-decay-style cosine \
--lr-decay-ratio 0.1 \
--lr-decay-iters 175000 \
--warmup 0.04 \
--fp16
```

Sources: [config/ds_block_10B.sh:7-42]()

## Memory Optimization Techniques

For training large models, GLM provides several memory optimization techniques that can be enabled in the configuration:

1. **Checkpoint Activations**: Saves memory by recomputing activations during the backward pass
   ```
   --checkpoint-activations
   --deepspeed-activation-checkpointing
   ```

2. **FP16 Training**: Reduces memory footprint by using half-precision
   ```
   --fp16
   ```

3. **Model Parallelism**: Splits model across multiple GPUs
   ```
   --model-parallel-size ${MP_SIZE}
   ```

Sources: [config/ds_blockta_large.sh:33-35](), [config/ds_block_10B.sh:39-41](), [config/ds_block_large.sh:30-32](), [config/ds_block_10B_longer.sh:41-43]()

---

# Page: Fine-tuning System

# Fine-tuning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_tasks/config_blocklm_10B.json](config_tasks/config_blocklm_10B.json)
- [scripts/ds_finetune_seq2seq.sh](scripts/ds_finetune_seq2seq.sh)
- [scripts/ds_finetune_superglue.sh](scripts/ds_finetune_superglue.sh)
- [scripts/ds_finetune_superglue_prompt.sh](scripts/ds_finetune_superglue_prompt.sh)
- [scripts/finetune_superglue.sh](scripts/finetune_superglue.sh)
- [scripts/finetune_superglue_grid.sh](scripts/finetune_superglue_grid.sh)
- [tasks/eval_utils.py](tasks/eval_utils.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document details the fine-tuning system for the GLM (General Language Model) framework. It covers the components, workflows, and configurations required to fine-tune pre-trained GLM models on downstream tasks. This system supports various fine-tuning approaches including task-specific fine-tuning for classification, sequence-to-sequence tasks, and prompt-based tuning methods.

For information about pre-training the models, see [Training System](#4). For details on text generation with fine-tuned models, see [Generation System](#6).

## System Overview

The fine-tuning system enables adaptation of pre-trained GLM models to specific downstream tasks by updating model parameters on task-specific datasets. It supports distributed training, checkpoint management, and various optimization techniques.

```mermaid
graph TD
    PreTrainedModel["Pre-trained GLM Model"] --> |"Load Checkpoint"| FinetuneSystem
    
    subgraph FinetuneSystem["Fine-tuning System"]
        direction TB
        TaskData["Task Dataset"] --> DataLoader["Data Loading & Processing"]
        DataLoader --> TrainingLoop["Training Loop"]
        ModelConfig["Model Configuration"] --> TrainingLoop
        TaskConfig["Task Configuration"] --> TrainingLoop
        TrainingLoop --> Evaluation["Evaluation"]
        TrainingLoop --> CheckpointSaving["Checkpoint Saving"]
    end
    
    FinetuneSystem --> |"Save Fine-tuned Model"| FineTunedModel["Fine-tuned Model Checkpoint"]
    FineTunedModel --> Generation["Text Generation"]
```

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [utils.py:214-276]()

## Supported Fine-tuning Tasks

The GLM fine-tuning system supports multiple task types through specialized workflows:

### SuperGLUE Tasks

Fine-tuning for natural language understanding benchmarks like BoolQ, CB, COPA, RTE, WIC, and others. These tasks primarily use cloze-style evaluation and pattern-verbalizer pairs to convert classification tasks into text generation tasks.

### Sequence-to-Sequence Tasks

Fine-tuning for generation tasks like summarization, translation, and question answering where both input and output are text sequences.

### Prompt-based Fine-tuning

Fine-tuning with continuous prompt tokens that can be optimized during training, useful for few-shot learning scenarios.

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        NLI["Natural Language Inference"]
        WiC["Word-in-Context"]
        WSC["Winograd Schema Challenge"]
        QA["Question Answering"]
        Summarization["Summarization"]
        PromptTuning["Prompt Tuning"]
    end
    
    subgraph "GLM Fine-tuning System"
        ClozeEval["cloze_eval Mode"]
        Seq2SeqFT["Sequence-to-Sequence Fine-tuning"]
        ContPrompt["continuous_prompt Mode"]
    end
    
    NLI --> ClozeEval
    WiC --> ClozeEval
    WSC --> ClozeEval
    QA --> Seq2SeqFT
    Summarization --> Seq2SeqFT
    PromptTuning --> ContPrompt
```

Sources: [scripts/finetune_superglue.sh:20-25](), [scripts/ds_finetune_seq2seq.sh:20-25](), [scripts/ds_finetune_superglue_prompt.sh:19-43]()

## Fine-tuning Workflow

The fine-tuning process follows a standard workflow with components specific to GLM:

### 1. Data Processing

Task-specific data is loaded and processed into appropriate formats. For cloze-style tasks, data is formatted with specific patterns that include masked tokens to be predicted.

### 2. Model Initialization

A pre-trained GLM model is loaded, usually from a checkpoint. The model architecture is determined by configuration arguments.

### 3. Training Loop

The model is fine-tuned with a training loop that processes batches, computes loss, and updates model parameters. The system supports various optimization techniques including mixed-precision training and gradient accumulation.

### 4. Evaluation

The model is periodically evaluated on validation data to track performance using task-specific metrics.

### 5. Checkpoint Management

Fine-tuned models are saved as checkpoints that can be later loaded for inference or further fine-tuning.

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        DataLoading["tasks/data_utils.py:build_data_loader()"]
        ModelLoading["utils.py:load_checkpoint()"]
        ProcessBatch["finetune_glm.py:process_batch()"]
        ForwardPass["model.py:forward()"]
        EvalFunc["tasks/eval_utils.py:multichoice_evaluate()"]
        SaveCheckpoint["utils.py:save_checkpoint()"]
    end
    
    Start["Start Fine-tuning"] --> DataLoading
    DataLoading --> ModelLoading
    ModelLoading --> TrainingLoop
    
    subgraph TrainingLoop["Training Loop"]
        ProcessBatch --> ForwardPass
        ForwardPass --> Loss["Loss Calculation"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptimizerStep["Optimizer Step"]
    end
    
    TrainingLoop --> |"Every eval_interval"| EvalFunc
    EvalFunc --> |"Better performance"| SaveCheckpoint
    TrainingLoop --> |"Every save_interval"| SaveCheckpoint
    SaveCheckpoint --> |"Continue training"| TrainingLoop
    SaveCheckpoint --> |"End of training"| Finish["Fine-tuned Model"]
```

Sources: [tasks/eval_utils.py:54-114](), [utils.py:224-276](), [utils.py:327-411]()

## Configuration Options

The fine-tuning system provides numerous configuration options through command-line arguments:

### Model Configuration
- Model size and architecture parameters
- Loading from pre-trained checkpoints
- Model parallelism options

### Training Configuration
- Batch size and learning rate
- Number of training epochs
- Optimization parameters (FP16, gradient accumulation)
- DeepSpeed configuration for distributed training

### Task-specific Configuration
- Task name and dataset paths
- Maximum sequence length
- Special task arguments like pattern IDs for SuperGLUE tasks
- Prompt-tuning configurations

| Configuration Category | Key Parameters | Description |
|------------------------|----------------|-------------|
| Model | `--load`, `--model-parallel-size` | Path to pre-trained model, degree of model parallelism |
| Training | `--batch-size`, `--lr`, `--epochs` | Training batch size, learning rate, number of epochs |
| Optimization | `--fp16`, `--checkpoint-activations` | Enable mixed precision, gradient checkpointing |
| Task | `--task`, `--data-dir`, `--cloze-eval` | Task name, data directory, enable cloze-style evaluation |
| DeepSpeed | `--deepspeed`, `--deepspeed_config` | Enable DeepSpeed, path to DeepSpeed config |
| Prompt-tuning | `--continuous-prompt`, `--num-prompt-tokens` | Enable continuous prompt tuning, number of prompt tokens |

Sources: [scripts/finetune_superglue.sh:20-39](), [scripts/ds_finetune_superglue.sh:19-43](), [config_tasks/config_blocklm_10B.json]()

## Fine-tuning Scripts

The repository provides several scripts for different fine-tuning scenarios:

### Basic SuperGLUE Fine-tuning

`finetune_superglue.sh` - Standard fine-tuning script for SuperGLUE tasks without DeepSpeed.

### DeepSpeed-enabled Fine-tuning

`ds_finetune_superglue.sh` - Fine-tuning SuperGLUE tasks with DeepSpeed for large models.
`ds_finetune_seq2seq.sh` - Fine-tuning sequence-to-sequence tasks with DeepSpeed.

### Hyperparameter Search

`finetune_superglue_grid.sh` - Performs grid search over hyperparameters like learning rate and random seeds.

### Prompt-based Fine-tuning

`ds_finetune_superglue_prompt.sh` - Fine-tuning with continuous prompt tokens.

```mermaid
graph TD
    source_bash["Source Task & Model Config Files"]
    setup_env["Setup Environment Variables"]
    launch_distributed["Launch Distributed Training"]
    finetune_process["Execute finetune_glm.py"]
    
    source_bash --> setup_env
    setup_env --> launch_distributed
    launch_distributed --> finetune_process
    
    subgraph "Script Structure"
        source_bash
        setup_env
        launch_distributed
        finetune_process
    end
    
    subgraph "Script Variants"
        standard["finetune_superglue.sh<br>Standard Fine-tuning"]
        deepspeed["ds_finetune_superglue.sh<br>DeepSpeed Fine-tuning"]
        seq2seq["ds_finetune_seq2seq.sh<br>Seq2Seq Fine-tuning"]
        grid["finetune_superglue_grid.sh<br>Hyperparameter Search"]
        prompt["ds_finetune_superglue_prompt.sh<br>Prompt Tuning"]
    end
```

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [scripts/finetune_superglue_grid.sh](), [scripts/ds_finetune_seq2seq.sh](), [scripts/ds_finetune_superglue_prompt.sh]()

## Evaluation Metrics and Monitoring

The fine-tuning system includes robust evaluation capabilities:

### Metrics

- Accuracy for classification tasks
- F1 score (regular and macro)
- Task-specific metrics based on the dataset

### Evaluation Process

1. The evaluation function runs the model on validation/test data
2. Predictions are collected and compared to ground truth
3. Metrics are calculated and reported
4. Results are optionally saved to files

### Monitoring

- TensorBoard integration for tracking metrics during training
- Logging of evaluation results to console and files
- Checkpoint saving based on performance metrics

```mermaid
flowchart TD
    model["GLM Model"] --> eval_func["accuracy_func_provider()"]
    
    subgraph "Evaluation Component"
        eval_func --> metrics_func["metrics_func()"]
        metrics_func --> task_eval["multichoice_evaluate()"]
        task_eval --> calculate_metrics["Calculate Metrics<br>(accuracy_metric, f1_metric)"]
    end
    
    calculate_metrics --> |"Log Results"| output_results["Console & File Output"]
    calculate_metrics --> |"Optional"| tensorboard["TensorBoard Writer"]
    
    subgraph "Decision Process"
        calculate_metrics --> |"Compare with Best"| checkpoint_decision{"Better than previous?"}
        checkpoint_decision --> |"Yes"| save_checkpoint["Save Checkpoint"]
        checkpoint_decision --> |"No"| continue_training["Continue Training"]
    end
```

Sources: [tasks/eval_utils.py:16-207](), [utils.py:33-49]()

## Advanced Features

### DeepSpeed Integration

The fine-tuning system integrates with DeepSpeed to enable efficient training of large models through:
- ZeRO optimizer for memory optimization
- Mixed precision training
- CPU offloading
- Gradient accumulation

### Checkpoint Management

The system provides comprehensive checkpoint handling:
- Loading pre-trained models for fine-tuning
- Saving fine-tuned models at regular intervals
- Tracking best-performing checkpoints
- Resuming training from saved checkpoints

### Distributed Training

Support for distributed training across multiple GPUs:
- Data parallelism
- Model parallelism for large models
- Mixed parallelism strategies

Sources: [utils.py:224-276](), [utils.py:327-411](), [config_tasks/config_blocklm_10B.json]()

## Using the Fine-tuning System

To fine-tune a GLM model:

1. Choose the appropriate script based on task type and model size:
   - `finetune_superglue.sh` for smaller models on classification tasks
   - `ds_finetune_seq2seq.sh` for sequence-to-sequence tasks
   - `ds_finetune_superglue_prompt.sh` for prompt-tuning

2. Prepare task-specific configuration files:
   - Model configuration (e.g., model size, architecture)
   - Task configuration (e.g., task name, dataset paths)

3. Launch the fine-tuning script:
   ```bash
   bash scripts/finetune_superglue.sh config_tasks/model_conf.sh config_tasks/task_conf.sh
   ```

4. Monitor training progress through logs and TensorBoard.

5. Evaluate the fine-tuned model on test data using evaluation scripts.

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [scripts/ds_finetune_seq2seq.sh]()

---

# Page: SuperGLUE Fine-tuning

# SuperGLUE Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_tasks/task_boolq.sh](config_tasks/task_boolq.sh)
- [config_tasks/task_cb.sh](config_tasks/task_cb.sh)
- [config_tasks/task_copa.sh](config_tasks/task_copa.sh)
- [config_tasks/task_multirc.sh](config_tasks/task_multirc.sh)
- [config_tasks/task_record.sh](config_tasks/task_record.sh)
- [config_tasks/task_rte.sh](config_tasks/task_rte.sh)
- [config_tasks/task_wic.sh](config_tasks/task_wic.sh)
- [config_tasks/task_wsc.sh](config_tasks/task_wsc.sh)
- [config_tasks/task_wsc_generative.sh](config_tasks/task_wsc_generative.sh)
- [scripts/finetune_superglue.sh](scripts/finetune_superglue.sh)
- [scripts/finetune_superglue_grid.sh](scripts/finetune_superglue_grid.sh)
- [tasks/superglue/dataset.py](tasks/superglue/dataset.py)
- [tasks/superglue/finetune.py](tasks/superglue/finetune.py)
- [tasks/superglue/pvp.py](tasks/superglue/pvp.py)

</details>



This page documents the SuperGLUE fine-tuning system within GLM, which enables fine-tuning the GLM model on the SuperGLUE benchmark tasks. For information about sequence-to-sequence fine-tuning, see [Sequence-to-Sequence Fine-tuning](#5.2).

## Overview

SuperGLUE is a benchmark consisting of challenging natural language understanding tasks that require sophisticated reasoning capabilities. The GLM's fine-tuning approach for SuperGLUE uses Pattern-Verbalizer Pairs (PVPs) to reformulate these tasks as cloze-style (fill-in-the-blank) tasks, making them suitable for GLM's masked language modeling capabilities.

The system supports all SuperGLUE tasks, including:
- BoolQ: Boolean Questions
- CB: CommitmentBank
- COPA: Choice of Plausible Alternatives
- MultiRC: Multi-Sentence Reading Comprehension
- ReCoRD: Reading Comprehension with Commonsense Reasoning
- RTE: Recognizing Textual Entailment
- WiC: Word-in-Context
- WSC: Winograd Schema Challenge

Sources: [tasks/superglue/finetune.py:28-48](), [tasks/superglue/dataset.py:318-346]()

## Architecture Overview

The SuperGLUE fine-tuning system consists of several key components that work together to transform NLP tasks into formats suitable for GLM and facilitate the fine-tuning process.

### SuperGLUE Fine-tuning System Architecture

```mermaid
graph TD
    subgraph "Data Processing"
        Raw["Raw SuperGLUE Data"] --> Processor["Task Processors"]
        Processor --> Examples["InputExample Objects"]
        Examples --> PVP["Pattern-Verbalizer Pairs"]
        PVP --> Dataset["SuperGlueDataset"]
    end

    subgraph "Training Pipeline"
        Dataset --> DataProvider["train_valid_datasets_provider"]
        DataProvider --> Finetune["finetune()"]
        Config["Task Configs"] --> Finetune
        Finetune --> Eval["Evaluation Metrics"]
    end

    subgraph "Configuration"
        Script["finetune_superglue.sh"] --> TaskConfig["Task-specific Config Files"]
        TaskConfig --> Config
    end

    PVP -. uses .-> Tokenizer["GLM Tokenizer"]
    Finetune -. uses .-> GLMModel["GLM Model"]
```

Sources: [tasks/superglue/finetune.py](), [tasks/superglue/dataset.py](), [scripts/finetune_superglue.sh]()

## Pattern-Verbalizer Pairs (PVPs)

Pattern-Verbalizer Pairs are a key concept in GLM's approach to SuperGLUE fine-tuning. They transform classification and multiple-choice problems into cloze-style tasks that can be naturally handled by GLM's masked language modeling capabilities.

### PVP Components

```mermaid
classDiagram
    class PVP {
        +tokenizer
        +label_list
        +pattern_id
        +get_parts(example): parts_a, parts_b
        +verbalize(label): List[str]
        +encode(example): sample
    }
    
    PVP <|-- RtePVP
    PVP <|-- CbPVP
    PVP <|-- WicPVP
    PVP <|-- WscPVP
    PVP <|-- BoolQPVP
    PVP <|-- CopaPVP
    PVP <|-- MultiRcPVP
    PVP <|-- RecordPVP
    
    class RtePVP {
        +VERBALIZER
        +get_parts()
        +verbalize()
    }
    
    class CopaPVP {
        +is_multi_token: True
        +get_answers()
        +get_parts()
    }
```

Each task has a specific PVP implementation that defines:

1. **Pattern**: How to format the input example with a [MASK] token
2. **Verbalizer**: How to map class labels to vocabulary tokens

For example, the RTE (Recognizing Textual Entailment) task uses patterns like:
- `"{premise}" ? [MASK], "{hypothesis}"`
- `"{premise}" ? [MASK]. "{hypothesis}"`

With verbalizers mapping:
- "entailment" → "Yes"
- "not_entailment" → "No"

The core PVP class provides methods for:
- `get_parts()`: Constructs input patterns
- `verbalize()`: Maps labels to tokens
- `encode()`: Converts examples to model inputs

Sources: [tasks/superglue/pvp.py:32-415](), [tasks/superglue/pvp.py:706-747]()

## Dataset Processing

SuperGLUE dataset processing transforms raw JSON data into model-ready inputs through several stages.

### Dataset Processing Flow

```mermaid
flowchart LR
    JSON["JSON Files"] --> Processors["Task Processors"]
    Processors --> InputExamples["InputExample Objects"]
    InputExamples --> PVP["Pattern-Verbalizer Pairs"]
    PVP --> TokenizedInputs["Tokenized Inputs"]
    TokenizedInputs --> Dataset["SuperGlueDataset"]
    Dataset --> DataLoader["Torch DataLoader"]
```

Key components in this process:

1. **SuperGLUEProcessor**: Base class for all SuperGLUE task processors
2. **Task-specific processors**: (RteProcessor, WicProcessor, etc.) handle unique data formats
3. **SuperGlueDataset**: Manages examples and applies PVPs
4. **InputExample**: Standardized format for examples across all tasks

The dataset processing pipeline:
1. Load JSON examples using task-specific processors
2. Convert to `InputExample` objects with text fields and metadata
3. Apply appropriate PVP based on task and pattern ID
4. Create model inputs with mask tokens in the appropriate positions

Sources: [tasks/superglue/dataset.py:130-218](), [tasks/superglue/dataset.py:221-289](), [tasks/superglue/dataset.py:292-316]()

## Fine-tuning Process

The fine-tuning process adapts a pre-trained GLM model to specific SuperGLUE tasks.

### Fine-tuning Workflow

```mermaid
sequenceDiagram
    participant Script as finetune_superglue.sh
    participant Main as main()
    participant Finetune as finetune()
    participant DataProvider as train_valid_datasets_provider
    participant Metrics as metrics_func_provider
    participant PVP as PVP class
    
    Script->>Main: task config + model args
    Main->>PVP: Initialize with task & pattern_id
    Main->>Finetune: Run with data_provider & metrics
    Finetune->>DataProvider: Request datasets
    DataProvider->>PVP: Format examples
    DataProvider-->>Finetune: Return train/valid datasets
    Finetune->>Metrics: Evaluate after epochs
    Metrics-->>Finetune: Return metrics
    Finetune-->>Main: Return trained model
```

The fine-tuning process is orchestrated by `finetune.py`, which:

1. Sets up the model with appropriate configuration:
   - Single-token classification mode for simple classification tasks
   - Multi-token mode for tasks requiring longer answers (e.g., WSC, COPA)

2. Configures task-specific parameters:
   - Number of labels
   - Whether to use continuous prompt tuning
   - Model type (classification or multiple-choice)

3. Uses the `train_valid_datasets_provider` to create datasets

4. Uses `metrics_func_provider` to evaluate model performance with task-specific metrics

Sources: [tasks/superglue/finetune.py:83-120](), [scripts/finetune_superglue.sh:20-39]()

## Task-Specific Configurations

Each SuperGLUE task requires specific configurations for optimal fine-tuning. These configurations are defined in task-specific shell scripts.

### Task Configuration Components

| Task | Pattern IDs | Seq Length | Learning Rate | Epochs | Batch Size |
|------|-------------|------------|---------------|--------|------------|
| RTE | 0-3 | 256 | 1e-5 | 50 | 16 |
| WiC | 0-2 | 256 | 1e-5 | 30 | 16 |
| WSC | 0-2 | 128 | 1e-5 | 50 | 16 |
| COPA | 0-1 | 256 | 1e-5 | 50 | 16 |
| CB | 0-3 | 256 | 1e-5 | 50 | 16 |
| BoolQ | 0-5 | 256 | 1e-5 | 20 | 16 |
| MultiRC | 0-2 | 512 | 1e-5 | 15 | 64 |
| ReCoRD | 0 | 512 | 1e-5 | 5 | 64 |

Each task configuration includes:
- Maximum sequence length
- Learning rate and decay style
- Number of training epochs
- Pattern ID to use
- Batch size
- Weight decay and warmup ratio
- Evaluation intervals

Sources: [config_tasks/task_rte.sh](), [config_tasks/task_wic.sh](), [config_tasks/task_wsc.sh](), [config_tasks/task_copa.sh](), [config_tasks/task_cb.sh](), [config_tasks/task_boolq.sh](), [config_tasks/task_multirc.sh](), [config_tasks/task_record.sh]()

## Running Fine-tuning

SuperGLUE fine-tuning can be run using the provided scripts.

### Basic Fine-tuning

To run fine-tuning on a single task with a specific configuration:

```bash
bash scripts/finetune_superglue.sh config_tasks/model_blocklm.sh config_tasks/task_rte.sh
```

This script:
1. Sources model configuration (e.g., model size, checkpoint path)
2. Sources task configuration (e.g., learning rate, batch size)
3. Launches distributed training with the specified number of GPUs
4. Logs results to a timestamped file

### Hyperparameter Grid Search

For systematic hyperparameter tuning:

```bash
bash scripts/finetune_superglue_grid.sh config_tasks/task_rte.sh
```

This runs a grid search over multiple learning rates and random seeds, saving results in a structured directory hierarchy for later analysis.

Sources: [scripts/finetune_superglue.sh](), [scripts/finetune_superglue_grid.sh]()

## Evaluation Metrics

The fine-tuning system includes task-specific evaluation metrics to measure model performance.

### Default Metrics by Task

```mermaid
graph TD
    subgraph "Classification Tasks"
        RTE["RTE: Accuracy"]
        WiC["WiC: Accuracy"]
        CB["CB: Accuracy, F1-macro"]
        BoolQ["BoolQ: Accuracy"]
    end
    
    subgraph "Multiple-Choice Tasks"
        COPA["COPA: Accuracy"]
        WSC["WSC: Accuracy"]
    end
    
    subgraph "Reading Comprehension Tasks"
        MultiRC["MultiRC: F1, EM, Accuracy"]
        ReCoRD["ReCoRD: EM, F1"]
    end
    
    Metrics["metrics_func_provider"] --> RTE
    Metrics --> WiC
    Metrics --> CB
    Metrics --> BoolQ
    Metrics --> COPA
    Metrics --> WSC
    Metrics --> MultiRC
    Metrics --> ReCoRD
```

The evaluation process:
1. `metrics_func_provider` creates a function that evaluates model performance
2. For each task, specific metrics are tracked:
   - Standard metrics: Accuracy, F1 score
   - Task-specific metrics: Exact Match (EM), F1-a for MultiRC
3. Results are written to JSON files for further analysis

Sources: [tasks/superglue/finetune.py:28-48](), [tasks/superglue/finetune.py:64-80]()

## Advanced Features

GLM's SuperGLUE fine-tuning system includes several advanced features to improve performance and flexibility.

### Continuous Prompt Tuning

For tasks that benefit from additional context, the system supports continuous prompt tuning, which inserts trainable prompt tokens into the input.

### Multiple Pattern Ensembling

The system allows for ensemble predictions across multiple patterns for each task:

```python
if self.pattern_ensemble:
    pattern_ids = PVPS[task_name].available_patterns()
    self.pvps = []
    for pattern_id in pattern_ids:
        self.pvps.append(PVPS[task_name](args, tokenizer, self.processor.get_labels(), seq_length,
                                         pattern_id=pattern_id, num_prompt_tokens=args.num_prompt_tokens,
                                         is_multi_token=args.multi_token,
                                         max_segment_length=args.segment_length,
                                         fast_decode=args.fast_decode, split=split))
```

### Fast Decode Mode

For multi-token tasks like WSC and COPA, a fast decode mode is available to improve efficiency during inference.

Sources: [tasks/superglue/dataset.py:176-190](), [tasks/superglue/pvp.py:129-164](), [tasks/superglue/pvp.py:206-296]()

## Example: Fine-tuning on RTE

To illustrate the complete workflow, here's an example of fine-tuning GLM on the RTE task:

1. **Prepare configuration files**:
   - Model config (e.g., `config_tasks/model_blocklm.sh`)
   - Task config (`config_tasks/task_rte.sh`)

2. **Run the fine-tuning script**:
   ```bash
   bash scripts/finetune_superglue.sh config_tasks/model_blocklm.sh config_tasks/task_rte.sh
   ```

3. **Monitor progress**:
   - Training logs will show loss, accuracy, and other metrics
   - Results will be saved in the specified output directory

4. **Evaluate the model**:
   - The script automatically evaluates on the validation set
   - For final evaluation on the test set, use the same script with `--eval-only`

Sources: [scripts/finetune_superglue.sh](), [config_tasks/task_rte.sh]()

---

# Page: Sequence-to-Sequence Fine-tuning

# Sequence-to-Sequence Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_tasks/seq_cmrc.sh](config_tasks/seq_cmrc.sh)
- [config_tasks/seq_cnndm.sh](config_tasks/seq_cnndm.sh)
- [config_tasks/seq_cnndm_org.sh](config_tasks/seq_cnndm_org.sh)
- [config_tasks/seq_customization.sh](config_tasks/seq_customization.sh)
- [config_tasks/seq_gigaword.sh](config_tasks/seq_gigaword.sh)
- [config_tasks/seq_squad_generation.sh](config_tasks/seq_squad_generation.sh)
- [config_tasks/seq_xsum.sh](config_tasks/seq_xsum.sh)
- [finetune_glm.py](finetune_glm.py)
- [scripts/finetune_seq2seq.sh](scripts/finetune_seq2seq.sh)
- [tasks/seq2seq/dataset.py](tasks/seq2seq/dataset.py)
- [tasks/seq2seq/evaluate.py](tasks/seq2seq/evaluate.py)
- [tasks/seq2seq/finetune.py](tasks/seq2seq/finetune.py)

</details>



This page documents the Sequence-to-Sequence (Seq2Seq) fine-tuning system in the GLM codebase. It covers how to fine-tune GLM models for generative tasks such as summarization, question answering, and other text generation tasks. For information about fine-tuning on classification tasks like SuperGLUE, see [SuperGLUE Fine-tuning](#5.1).

## Overview

The Sequence-to-Sequence fine-tuning system allows GLM models to be adapted for tasks that require generating text based on input context. The system supports various tasks including:

1. **Summarization** (CNN/DailyMail, XSum, Gigaword)
2. **Question answering/generation** (SQuAD, CMRC)
3. **Other text generation tasks** (Blank filling, Text extraction, Text customization)

The fine-tuning process utilizes a mask-predict approach where masked tokens in the input are predicted autoregressively during generation.

```mermaid
graph TD
    subgraph "Seq2Seq Fine-tuning Pipeline"
        DataProcess["Data Processing"]
        Training["Model Training"]
        Evaluation["Model Evaluation"]
        Inference["Text Generation"]
    end
    
    DataProcess --> Training
    Training --> Evaluation
    Evaluation --> Inference
    
    subgraph "Task Types"
        Summarization["Summarization Tasks"]
        QA["Question Answering"]
        Extraction["Text Extraction"]
        Custom["Text Customization"]
    end
    
    Summarization --> DataProcess
    QA --> DataProcess
    Extraction --> DataProcess
    Custom --> DataProcess
    
    subgraph "Configuration"
        TaskConfig["Task-specific Configurations"]
        ModelConfig["Model Parameters"]
        GenConfig["Generation Parameters"]
    end
    
    TaskConfig --> DataProcess
    ModelConfig --> Training
    GenConfig --> Inference
```

Sources: [tasks/seq2seq/finetune.py:32-150](), [scripts/finetune_seq2seq.sh](), [config_tasks/seq_cnndm.sh](), [config_tasks/seq_xsum.sh](), [config_tasks/seq_gigaword.sh]()

## System Architecture

The Seq2Seq fine-tuning system consists of several key components that work together:

```mermaid
graph LR
    subgraph "Data Components"
        Processors["Task Processors"]
        SeqDataset["Seq2SeqDataset"]
        DataLoader["DataLoader"]
    end
    
    subgraph "Training Components"
        ForwardStep["seq2seq_forward_step"]
        Loss["Cross Entropy Loss"]
        Optimizer["Optimizer"]
    end
    
    subgraph "Evaluation Components"
        Evaluator["DecoderEvaluater"]
        BeamSearch["Beam Search"]
        Metrics["Evaluation Metrics"]
    end
    
    Processors --> SeqDataset
    SeqDataset --> DataLoader
    DataLoader --> ForwardStep
    ForwardStep --> Loss
    Loss --> Optimizer
    Optimizer -.-> ForwardStep
    ForwardStep --> Evaluator
    Evaluator --> BeamSearch
    BeamSearch --> Metrics
```

Sources: [tasks/seq2seq/dataset.py:420-550](), [tasks/seq2seq/finetune.py:32-53](), [tasks/seq2seq/evaluate.py:250-390]()

### Data Processing

The data processing pipeline converts raw text data into the format required for training GLM models on Seq2Seq tasks.

1. **Task-specific Processors**: Different processors handle various tasks:
   - `SummmaryProcessor` for summarization tasks (CNN/DM, Gigaword)
   - `XSumProcessor` for XSum summarization
   - `SQuADProcessor` for question answering
   - `CMRCProcessor` for Chinese reading comprehension

2. **Dataset Creation**: The `Seq2SeqDataset` class prepares data with appropriate tokens:
   - Adds mask tokens to indicate where generation should begin
   - Prepares position IDs and attention masks
   - Formats source and target sequences

```mermaid
graph TD
    RawData["Raw Text Data"] --> TaskProcessor["Task Processor"]
    TaskProcessor --> Tokenization["Tokenization"]
    Tokenization --> FormatData["Format with Special Tokens"]
    FormatData --> Dataset["Seq2SeqDataset"]
    
    subgraph "Special Tokens"
        MaskToken["Mask Token (sMASK/MASK)"]
        StartToken["Start Token (sop)"]
        EndToken["End Token (eop)"]
        PadToken["Pad Token (pad)"]
    end
    
    MaskToken --> FormatData
    StartToken --> FormatData
    EndToken --> FormatData
    PadToken --> FormatData
```

Sources: [tasks/seq2seq/dataset.py:60-106](), [tasks/seq2seq/dataset.py:108-146](), [tasks/seq2seq/dataset.py:420-450]()

Here's how the dataset processing works for a typical Seq2Seq task:

```
Input example:
  - Source: Article text
  - Target: Summary text

Processed format:
  - [CLS] + [MASK] + "Content:" + Article + [SOP] + Summary + [EOP]
  
During training:
  - Source context is encoded with a mask token
  - Target tokens are autoregressive targets
  - Position IDs track token positions and block positions
```

Sources: [tasks/seq2seq/dataset.py:449-543]()

## Fine-tuning Process

The fine-tuning process consists of several key steps:

### 1. Setup

```mermaid
graph TD
    Args["Parse Arguments"] --> LoadConfig["Load Task Configuration"]
    LoadConfig --> PrepareTokenizer["Prepare Tokenizer"]
    PrepareTokenizer --> BuildDatasets["Build Datasets"]
    BuildDatasets --> SetupModel["Setup Model & Optimizer"]
    SetupModel --> LoadCheckpoint["Load Pretrained Model"]
```

Sources: [finetune_glm.py:282-347](), [scripts/finetune_seq2seq.sh:1-36]()

### 2. Training Loop

The training loop processes batches of data and updates model parameters:

```mermaid
flowchart TD
    Start["Start Training"] --> LoadBatch["Load Batch"]
    LoadBatch --> ForwardStep["seq2seq_forward_step"]
    ForwardStep --> CalcLoss["Calculate Loss"]
    CalcLoss --> Backward["Backward Pass"]
    Backward --> UpdateModel["Update Model Parameters"]
    UpdateModel --> CheckEval["Check for Evaluation"]
    CheckEval -- "Continue Training" --> LoadBatch
    CheckEval -- "Run Evaluation" --> Evaluate["Evaluate Model"]
    Evaluate --> SaveBest["Save Best Checkpoint"]
    SaveBest --> LoadBatch
    
    subgraph "seq2seq_forward_step"
        GetBatch["Get Batch"]
        ProcessTokens["Process Tokens"]
        ModelForward["Model Forward Pass"]
        CalcCrossEntropy["Calculate Cross Entropy"]
    end
    
    GetBatch --> ProcessTokens
    ProcessTokens --> ModelForward
    ModelForward --> CalcCrossEntropy
```

Sources: [tasks/seq2seq/finetune.py:32-53](), [finetune_glm.py:193-280]()

The forward step function for Seq2Seq tasks:

1. Gets a batch of data with tokens, labels, loss masks, and position IDs
2. Forwards the batch through the model
3. Calculates cross-entropy loss on the target tokens
4. Optionally applies label smoothing to prevent overconfidence

Sources: [tasks/seq2seq/finetune.py:32-53]()

### 3. Evaluation

Evaluation is performed periodically during training and after training completes:

```mermaid
graph TD
    LoadEvalData["Load Evaluation Data"] --> BeamSearch["Beam Search Generation"]
    BeamSearch --> CalculateMetrics["Calculate Metrics"]
    CalculateMetrics --> SaveResults["Save Results"]
    
    subgraph "Metrics"
        ROUGE["ROUGE (Summarization)"]
        ExactMatch["Exact Match (QA)"]
        F1["F1 Score (QA)"]
    end
    
    CalculateMetrics --> ROUGE
    CalculateMetrics --> ExactMatch
    CalculateMetrics --> F1
```

Sources: [tasks/seq2seq/evaluate.py:156-189](), [tasks/seq2seq/evaluate.py:250-390](), [tasks/seq2seq/finetune.py:75-139]()

The evaluation system uses beam search with a configurable beam size to generate text:

1. Input text is encoded and decoded token-by-token
2. At each step, the top-k/top-p logits are sampled
3. Beam search maintains multiple hypothesis paths
4. Generation stops when an end token is generated or max length is reached
5. Task-specific metrics evaluate the generated text against references

Sources: [tasks/seq2seq/evaluate.py:267-361]()

## Supported Tasks and Configurations

Each supported task has its own configuration file with task-specific parameters:

| Task | Configuration File | Description |
|------|-------------------|-------------|
| CNN/DailyMail | seq_cnndm.sh | News summarization with longer summaries |
| XSum | seq_xsum.sh | Extreme summarization with single-sentence summaries |
| Gigaword | seq_gigaword.sh | Headline generation from news articles |
| SQuAD | seq_squad_generation.sh | Question generation from context |
| CMRC | seq_cmrc.sh | Chinese reading comprehension |
| Customization | seq_customization.sh | Custom text generation tasks |

Sources: [config_tasks/seq_cnndm.sh](), [config_tasks/seq_xsum.sh](), [config_tasks/seq_gigaword.sh](), [config_tasks/seq_cmrc.sh](), [config_tasks/seq_squad_generation.sh](), [config_tasks/seq_customization.sh]()

### Task-Specific Parameters

Each task configuration specifies parameters like:

```
TASK_ARGS="--src-seq-length 608    # Maximum source sequence length
           --tgt-seq-length 160    # Maximum target sequence length
           --min-tgt-length 55     # Minimum generation length
           --length-penalty 0.7    # Beam search length penalty
           --no-repeat-ngram-size 3 # Prevent repetition of n-grams
           --num-beams 5           # Number of beams for beam search
           --select-topk           # Select from top-k tokens
           --eval-batch-size 1"    # Batch size during evaluation
```

Sources: [config_tasks/seq_cnndm.sh:18-25](), [config_tasks/seq_xsum.sh:18-25]()

## Sequence-to-Sequence Dataset Implementation

The `Seq2SeqDataset` class is the core dataset implementation for all Seq2Seq tasks. It handles:

1. Loading and preprocessing data for different tasks
2. Formatting input with special tokens
3. Preparing position IDs and attention masks
4. Constructing target sequences for training

The dataset's `__getitem__` method transforms the raw examples into the format expected by the model:

1. Adds task-specific tokens and structures
2. Truncates sequences to the maximum length
3. Prepares position IDs and block position IDs
4. Returns a formatted sample with inputs and targets for training

Sources: [tasks/seq2seq/dataset.py:420-550]()

## Running Sequence-to-Sequence Fine-tuning

To fine-tune a GLM model for a Seq2Seq task, use the `finetune_seq2seq.sh` script:

```bash
# Example command
bash scripts/finetune_seq2seq.sh config_models/model_10B.sh config_tasks/seq_cnndm.sh
```

This script:
1. Loads model configuration from the first argument
2. Loads task configuration from the second argument
3. Sets up distributed training environment
4. Launches the training process

Sources: [scripts/finetune_seq2seq.sh:1-36]()

## Best Practices for Seq2Seq Fine-tuning

1. **Task-specific hyperparameters**:
   - Summarization tasks typically need: 
     - Longer source sequences (512-608 tokens)
     - Mid-range beam size (5-6)
     - Moderate length penalty (0.7-1.0)
   - QA tasks typically need:
     - Shorter target sequences
     - Lower length penalty
     - More training epochs

2. **Generation parameters**:
   - Increase `num-beams` for higher quality but less diverse outputs
   - Adjust `length-penalty` to control generation length (higher = longer)
   - Use `no-repeat-ngram-size` to prevent repetitive text (usually 2-3)

3. **Training parameters**:
   - Use learning rates between 1e-5 and 3e-5
   - Linear learning rate decay works well
   - Apply label smoothing (0.1) for better generalization

Sources: [config_tasks/seq_cnndm.sh](), [config_tasks/seq_xsum.sh](), [config_tasks/seq_gigaword.sh]()

## Integration with the GLM Architecture

The Seq2Seq fine-tuning system integrates with GLM's core architecture in several ways:

```mermaid
graph TD
    GLMPreTraining["GLM Pre-training"] --> GLMModel["GLM Model"]
    GLMModel --> Seq2SeqFineTuning["Seq2Seq Fine-tuning"]
    
    subgraph "GLM Components"
        BlockLM["Block Language Modeling"]
        PositionEncoding["Position Encoding"]
        MaskPrediction["Mask Prediction"]
    end
    
    BlockLM --> GLMModel
    PositionEncoding --> GLMModel
    MaskPrediction --> GLMModel
    
    subgraph "Seq2Seq Components"
        SeqDataset["Seq2SeqDataset"]
        SeqForward["seq2seq_forward_step"]
        BeamGeneration["Beam Search Generation"]
    end
    
    Seq2SeqFineTuning --> SeqDataset
    Seq2SeqFineTuning --> SeqForward
    Seq2SeqFineTuning --> BeamGeneration
```

Sources: [tasks/seq2seq/dataset.py:420-550](), [tasks/seq2seq/finetune.py:32-53](), [tasks/seq2seq/evaluate.py:250-390]()

The key integration points are:

1. **Masked prediction**: GLM's masked prediction capability is utilized for generating text
2. **Position encoding**: Two-dimensional position IDs track both absolute positions and block positions
3. **Tokenization**: Shared tokenization across pre-training and fine-tuning

Sources: [tasks/seq2seq/dataset.py:458-519]()

## Conclusion

The Sequence-to-Sequence fine-tuning system in GLM provides a flexible framework for adapting GLM models to various text generation tasks. By leveraging GLM's pre-trained capabilities and adding task-specific components, the system enables high-quality text generation for summarization, question answering, and other tasks.

For more details on specific aspects of the system, refer to:
- [Training System](#4) for more information about the general training infrastructure
- [Model Architecture](#2) for details about the GLM model architecture
- [Generation System](#6) for more information about text generation capabilities

---

# Page: Language Model Fine-tuning

# Language Model Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/language_model/dataset.py](tasks/language_model/dataset.py)
- [tasks/language_model/finetune.py](tasks/language_model/finetune.py)

</details>



This document explains how to fine-tune GLM for language modeling tasks. Language model fine-tuning adapts a pre-trained GLM model for specific language modeling objectives like text completion or perplexity optimization. For other fine-tuning approaches, see [SuperGLUE Fine-tuning](#5.1) or [Sequence-to-Sequence Fine-tuning](#5.2).

## Overview

GLM supports fine-tuning on several language modeling benchmarks and tasks:

1. **LAMBADA**: Tests the model's ability to predict the last word of a passage, evaluating long-range dependencies.
2. **WikiText**: Evaluates language modeling capability on the WikiText-103 dataset.
3. **Custom Language Modeling**: Allows fine-tuning on user-provided text data.

The language model fine-tuning workflow integrates with the general GLM fine-tuning system but uses task-specific datasets and evaluation metrics.

```mermaid
flowchart TD
    InputData["Input Text Data"] --> DataLoader
    DataLoader --> DatasetClass["Dataset Class
    (LMDataset/LambadaDataset)"]
    DatasetClass --> BatchPrep["Batch Preparation
    get_batch()"]
    BatchPrep --> ForwardStep["Forward Step
    lm_forward_step()"]
    ForwardStep --> LossCalc["Loss Calculation
    mpu.vocab_parallel_cross_entropy()"]
    LossCalc --> Optimization["Optimizer Step"]
    
    Optimization -->|"Each Epoch"| Evaluation["Evaluation
    evaluate_and_print_results()"]
    Evaluation --> Metrics["Metrics Calculation
    (Perplexity/Accuracy)"]
    
    subgraph "Task Selection"
        Task1["LAMBADA Task"]
        Task2["WikiText Task"] 
        Task3["Custom LM Task"]
    end
    
    Task1 -->|"build_lambada_dataset()"| DatasetClass
    Task2 -->|"build_wikitext103_dataset()"| DatasetClass
    Task3 -->|"build_lm_dataset()"| DatasetClass
```

**Diagram: Language Model Fine-tuning Pipeline**

Sources: [tasks/language_model/finetune.py:33-116](), [tasks/language_model/finetune.py:138-199]()

## Dataset Preparation

GLM provides specialized dataset classes for language model fine-tuning. Each dataset type handles the specific requirements of different language modeling tasks.

```mermaid
classDiagram
    class LMDataset {
        +documents: list
        +max_seq_len: int
        +tokenizer: object
        +overlapping_eval: int
        +num_original_tokens: int
        +num_tokenized_tokens: int
        +__getitem__(idx)
    }
    
    class LambadaDataset {
        +tokens: list
        +labels: list
        +max_seq_length: int
        +tokenizer: object
        +get_tokens(text)
        +__getitem__(idx)
    }
    
    class DatasetBuilder {
        +build_lambada_dataset()
        +build_lm_dataset()
        +build_wikitext103_dataset()
    }
    
    DatasetBuilder --> LMDataset: creates
    DatasetBuilder --> LambadaDataset: creates
```

**Diagram: Language Model Dataset Classes**

Sources: [tasks/language_model/dataset.py:12-146](), [tasks/language_model/dataset.py:148-187]()

### LMDataset

The `LMDataset` class handles general language modeling tasks and WikiText-103. Key features:

- Splits documents into overlapping sequences for training
- Supports both standard language modeling and block language modeling modes
- Handles masking for bidirectional or unidirectional training

```
Document --> [Seq 1][Seq 2][Seq 3]...
                   |-----|
                   Overlap
```

Sources: [tasks/language_model/dataset.py:12-70]()

### LambadaDataset

The `LambadaDataset` class is specifically designed for the LAMBADA benchmark:

- Separates the last token (or tokens) as the prediction target
- Supports "strict" mode to precisely identify the last word
- Configures loss masks to focus only on predicting the final token(s)

Sources: [tasks/language_model/dataset.py:73-145]()

## Forward Pass Implementation

The core of language model fine-tuning is the `lm_forward_step` function, which:

1. Processes batch data from the dataloader
2. Formats inputs for the model
3. Performs the forward pass
4. Calculates appropriate loss or accuracy metrics

```mermaid
flowchart LR
    Data["Batch Data"] --> Prep["Data Preparation"]
    Prep --> ModelForward["Model Forward Pass"]
    ModelForward --> MetricCalc["Metric Calculation"]
    
    subgraph "Metric Types"
        Loss["Loss Calculation
        - Apply loss_mask
        - Calculate perplexity"]
        Accuracy["Accuracy Calculation
        - Compare outputs to labels
        - Handle masking"]
    end
    
    MetricCalc --> Loss
    MetricCalc --> Accuracy
```

**Diagram: Forward Step Processing**

Sources: [tasks/language_model/finetune.py:33-116]()

Key implementation details:

- Supports continuous prompt tuning with the `prompt_pos` parameter
- Handles different evaluation metrics (loss or accuracy)
- Applies loss masking to focus on specific tokens of interest
- Returns appropriate metrics for optimization or evaluation

## Evaluation System

GLM's language model fine-tuning includes a comprehensive evaluation system that calculates task-specific metrics:

### Evaluation Metrics

| Task | Primary Metric | Secondary Metrics |
|------|---------------|-------------------|
| LAMBADA | Accuracy | N/A |
| WikiText | Loss | Perplexity (PPL), Adjusted PPL |
| Custom LM | Loss | Perplexity (PPL), Adjusted PPL |

The evaluation process:

1. Runs the model in evaluation mode through the entire dataset
2. Accumulates metrics across all batches
3. Calculates final metrics like perplexity or accuracy
4. Distributes results across processes when using distributed training

```mermaid
flowchart TD
    Model["Model.eval()"] --> DataLoop["Loop Through Dataset"]
    DataLoop --> Accumulate["Accumulate Metrics"]
    Accumulate --> AllReduce["All-Reduce (Distributed)"]
    AllReduce --> Calculate["Calculate Final Metrics"]
    Calculate --> Report["Print Results"]
    
    subgraph "Loss Metrics"
        LossCalc["Calculate Loss"] --> ValLoss["Validation Loss"]
        ValLoss --> PPL["Perplexity = exp(min(20, val_loss))"]
        ValLoss --> APPL["Adjusted PPL = exp(min(20, val_loss * token_ratio))"]
    end
    
    subgraph "Accuracy Metrics"
        AccCalc["Calculate Correct"] --> TotalAcc["Accuracy = correct / total * 100"]
    end
    
    Calculate --> LossCalc
    Calculate --> AccCalc
```

**Diagram: Evaluation Process**

Sources: [tasks/language_model/finetune.py:138-199]()

## Task-Specific Configurations

### LAMBADA Task

The LAMBADA dataset tests a model's ability to understand long-range dependencies by predicting the last word of a passage.

Configuration:
- Evaluation metric: accuracy
- Dataset builder: `build_lambada_dataset`
- Supports "strict" mode to precisely identify the last word

Sources: [tasks/language_model/dataset.py:73-153]()

### WikiText Task

The WikiText-103 benchmark evaluates general language modeling performance.

Configuration:
- Evaluation metric: loss (converted to perplexity)
- Dataset builder: `build_wikitext103_dataset`
- Includes detokenization for accurate token counting

Sources: [tasks/language_model/dataset.py:172-187]()

### Custom Language Modeling

For fine-tuning on arbitrary text data:

Configuration:
- Evaluation metric: loss (converted to perplexity)
- Dataset builder: `build_lm_dataset`
- Tracks both original and tokenized token counts

Sources: [tasks/language_model/dataset.py:156-169]()

## Running Language Model Fine-tuning

To run language model fine-tuning, use the `finetune.py` script with the appropriate task parameter:

```bash
python tasks/language_model/finetune.py \
  --task [lambda|wikitext|language_model] \
  --valid-data /path/to/validation/data \
  --seq-length 1024 \
  --block-lm \
  --overlapping-eval 512 \
  [other training parameters]
```

The fine-tuning process is managed by the `main` function, which:
1. Sets up the appropriate metrics function based on the task
2. Calls the general `finetune` function with language model-specific parameters
3. Uses `lm_forward_step` as the forward step function

Sources: [tasks/language_model/finetune.py:202-230]()

## Integration with General Fine-tuning System

Language model fine-tuning integrates with the general GLM fine-tuning system through:

1. The `metrics_func_provider` that returns a callback function for evaluation
2. The `lm_forward_step` function that defines the forward pass
3. The main `finetune` function imported from `finetune_glm.py`

This integration allows language model fine-tuning to benefit from the same infrastructure as other fine-tuning approaches while maintaining task-specific processing.

Sources: [tasks/language_model/finetune.py:202-230]()

---

# Page: Generation System

# Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate_samples.py](generate_samples.py)
- [generation_utils.py](generation_utils.py)
- [scripts/generate_block.sh](scripts/generate_block.sh)

</details>



## Overview

The Generation System is a core component of the GLM framework that manages text generation based on trained language models. It provides mechanisms for generating coherent and contextually relevant text using various decoding strategies such as beam search and sampling techniques. This system handles prompt processing, token generation, and conversion of generated token IDs back into readable text.

This document covers the text generation capabilities of GLM. For information about fine-tuning models, see [Fine-tuning System](#5).

Sources: [generate_samples.py:16-17]()

## System Architecture

```mermaid
graph TD
    subgraph "User Interface"
        Input["User Input Context"]
        Output["Generated Text"]
    end

    subgraph "Generation Pipeline"
        ReadContext["read_context()"] --> TokenizeContext["Tokenization"]
        TokenizeContext --> GenerateSequence["sample_sequence()"]
        GenerateSequence --> DecodeTokens["Tokenizer.DecodeIds()"]
    end

    subgraph "Generation Methods"
        BeamSearch["BeamSearchScorer"]
        Sampling["top_k_logits()"]
    end

    Input --> ReadContext
    GenerateSequence --> BeamSearch
    GenerateSequence --> Sampling
    DecodeTokens --> Output

    subgraph "Configuration"
        TempConfig["Temperature"]
        TopKConfig["Top-K Value"]
        TopPConfig["Top-P Value"]
        LengthConfig["Output Length"]
        BeamConfig["Number of Beams"]
    end

    TempConfig --> GenerateSequence
    TopKConfig --> Sampling
    TopPConfig --> Sampling
    LengthConfig --> GenerateSequence
    BeamConfig --> BeamSearch
```

Sources: [generate_samples.py:62-85](), [generate_samples.py:87-182](), [generate_samples.py:239-287]()

## Core Components

The Generation System consists of several key components that work together to produce text:

### 1. Context Reader

The `read_context` function handles the input processing:
- Accepts user input text
- Prepares it for the model by adding special tokens (e.g., masks)
- Tokenizes the input using the appropriate tokenizer
- Distributes the context across multiple processes when using model parallelism

Sources: [generate_samples.py:185-236]()

### 2. Generation Engine

The `sample_sequence` function is the core generation engine:
- Takes tokenized context as input
- Performs token generation using either beam search or sampling
- Handles both standard language modeling and block language modeling approaches
- Manages model outputs and generation flow until completion or maximum length

Sources: [generate_samples.py:87-182]()

### 3. Beam Search Implementation

Beam search is implemented through several classes:
- `BeamSearchScorer`: Coordinates the beam search process
- `BeamHypotheses`: Tracks hypotheses and their scores
- Utilities for processing beams, finalizing results, and applying length penalties

```mermaid
classDiagram
    class BeamSearchScorer {
        +batch_size: int
        +max_length: int
        +num_beams: int
        +device: torch.device
        +length_penalty: float
        +do_early_stopping: bool
        +num_beam_hyps_to_keep: int
        +process()
        +finalize()
        +is_done: bool
    }
    
    class BeamHypotheses {
        +max_length: int
        +length_penalty: float
        +early_stopping: bool
        +num_beams: int
        +beams: list
        +worst_score: float
        +add()
        +is_done(): bool
    }
    
    BeamSearchScorer --> BeamHypotheses : "creates and manages"
    
    class LogitsProcessor {
        <<abstract>>
        +__call__()
    }
    
    class MinLengthLogitsProcessor {
        +min_length: int
        +eos_token_id: int
        +__call__()
    }
    
    class NoRepeatNGramLogitsProcessor {
        +ngram_size: int
        +__call__()
        -_calc_banned_ngram_tokens()
    }
    
    LogitsProcessor <|-- MinLengthLogitsProcessor
    LogitsProcessor <|-- NoRepeatNGramLogitsProcessor
```

Sources: [generation_utils.py:142-341](), [generation_utils.py:344-376]()

### 4. Sampling Utilities

The system provides utilities for controlling the randomness in generation:
- `top_k_logits`: Implements top-k and top-p (nucleus) sampling
- Temperature-based sampling for controlling output diversity

Sources: [generation_utils.py:84-109]()

## Generation Workflow

The generation process follows this sequence:

1. **Setup Phase**:
   - Load a pre-trained model checkpoint
   - Initialize tokenizer and configuration
   - Prepare for distributed operation if needed

2. **Input Processing**:
   - Read user input context
   - Tokenize and prepare inputs for the model
   - Set up attention masks and position IDs

3. **Generation Loop**:
   - For each generation step:
     - Run model forward pass
     - Apply sampling or beam search to select next tokens
     - Add new tokens to the sequence
     - Update masks and position IDs
     - Check for end conditions (end tokens or max length)

4. **Output Processing**:
   - Decode token IDs back to text
   - Display or save the generated output

```mermaid
flowchart TD
    Start["Start Generation"] --> LoadModel["Load Model"]
    LoadModel --> ReadPrompt["Read Prompt"]
    ReadPrompt --> TokenizePrompt["Tokenize Prompt"]
    TokenizePrompt --> InitGeneration["Initialize Generation"]
    
    InitGeneration --> GenerationLoop["Generation Loop"]
    
    subgraph "Generation Loop"
        ModelForward["Model Forward Pass"]
        SelectNextToken["Select Next Token"]
        AddToken["Add Token to Sequence"]
        CheckEnd["Check End Condition"]
        
        ModelForward --> SelectNextToken
        SelectNextToken --> AddToken
        AddToken --> CheckEnd
        CheckEnd -->|"Not Done"| ModelForward
    end
    
    GenerationLoop -->|"Generation Complete"| DecodeOutput["Decode Output"]
    DecodeOutput --> DisplayResult["Display Result"]
    DisplayResult --> End["End Generation"]
```

Sources: [generate_samples.py:87-182](), [generate_samples.py:239-287]()

## Text Generation Methods

The system supports two main approaches for generating text:

### Beam Search

Beam search maintains multiple hypotheses (beams) during generation and selects the most probable complete sequence:

1. At each step, the model generates scores for all possible next tokens for each beam
2. The top-k token/beam combinations are kept, where k is the beam width
3. The process continues until all beams reach an end token or max length
4. Final sequences are ranked by their scores adjusted by length penalty

Configuration parameters:
- `num_beams`: Number of beams to use (higher values explore more possibilities)
- `length_penalty`: Controls preference for shorter vs. longer outputs
- `do_early_stopping`: Whether to stop once num_beams hypotheses are finished

Sources: [generation_utils.py:142-341](), [generate_samples.py:98-107]()

### Sampling Methods

When not using beam search, the system employs sampling techniques:

1. **Temperature Sampling**:
   - Controls the randomness of predictions
   - Lower temperature makes outputs more deterministic
   - Higher temperature gives more varied but potentially less coherent results

2. **Top-k Sampling**:
   - Restricts sampling to the k most likely next tokens
   - Prevents selection of highly improbable tokens

3. **Top-p (Nucleus) Sampling**:
   - Restricts sampling to the smallest set of tokens whose cumulative probability exceeds p
   - More dynamic than top-k, adapting to the confidence of the distribution

The code for sampling is implemented in the `top_k_logits` function:

```python
# Applies top-k and/or top-p filtering to logits
def top_k_logits(logits, top_k=0, top_p=0.0, filter_value=-float('Inf')):
    # Apply top-k filtering if top_k > 0
    if top_k > 0:
        indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
        logits[indices_to_remove] = filter_value
    
    # Apply top-p filtering if top_p > 0.0
    if top_p > 0.0:
        # Implementation of nucleus sampling
        # ...
```

Sources: [generation_utils.py:84-109](), [generate_samples.py:162-170]()

## Configuration Options

The Generation System provides several configuration options to control generation behavior:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `temperature` | Controls randomness of outputs | 0.9 | Higher values increase diversity |
| `top_k` | Limits vocabulary for sampling | 40 | 0 means no filtering |
| `top_p` | Nucleus sampling threshold | 0.0 | 0 means no nucleus sampling |
| `num_beams` | Number of beams for beam search | 1 | 1 means greedy decoding |
| `out_seq_length` | Maximum generation length | 512 | Longer allows more content |
| `length_penalty` | Penalizes/rewards sequence length | 1.0 | >1 favors longer sequences |
| `block_lm` | Uses block language modeling | - | Affects masking approach |

These parameters can be configured via command line arguments when running the generation script:

Sources: [scripts/generate_block.sh:10-14](), [generate_samples.py:298-317]()

## Usage Example

To generate text with GLM, use the provided shell script:

```bash
# Example usage of generate_block.sh
./scripts/generate_block.sh MODEL_CONFIG_FILE
```

Where `MODEL_CONFIG_FILE` contains model-specific arguments:

```bash
# Example model configuration
MODEL_ARGS="--block-lm \
            --task-mask \
            --load-pretrained PATH_TO_CHECKPOINT \
            --num-beams 5 \
            --no-load-optim"
```

The generation interface is interactive, prompting the user for input text and then generating a continuation or completion based on the provided context.

Sources: [scripts/generate_block.sh:1-31](), [generate_samples.py:185-236]()

## Integration with Other Systems

The Generation System connects to other parts of the GLM framework:

```mermaid
graph TD
    subgraph "GLM Framework"
        ModelDef["Model Definition"] --> GenSystem["Generation System"]
        TrainSystem["Training System"] --> Checkpoint["Model Checkpoint"]
        Checkpoint --> GenSystem
        
        GenSystem --> TokenizerComponent["Tokenizer Component"]
        GenSystem --> ModelComponent["Model Component"]
        
        TokenizerComponent --> DecodeOutput["Output Text"]
    end
    
    subgraph "External Interfaces"
        User["User Input"] --> GenSystem
        DecodeOutput --> FinalOutput["Generated Content"]
    end
```

The Generation System primarily interacts with:

1. **Model Checkpoints**: Loads parameters from trained models
2. **Tokenizer Component**: Handles conversion between text and tokens
3. **Model Component**: Performs the actual neural network operations

Sources: [generate_samples.py:36-58](), [generate_samples.py:239-287]()

---

# Page: Beam Search and Sampling

# Beam Search and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate_samples.py](generate_samples.py)
- [generation_utils.py](generation_utils.py)
- [scripts/generate_block.sh](scripts/generate_block.sh)

</details>



This document describes the text generation techniques implemented in the GLM codebase, specifically focusing on beam search and sampling methods. These techniques are critical for controlling the generation quality and diversity in natural language generation tasks. For information about the general text generation system architecture, see [Generation System](#6).

## Overview

The GLM model supports two primary text generation strategies:

1. **Beam Search**: A systematic search algorithm that maintains multiple candidate sequences (beams) and expands them at each step, selecting the most promising ones based on sequence probability.

2. **Sampling-based Generation**: Includes various sampling methods like top-k, top-p (nucleus), and temperature sampling to introduce controlled randomness into the generation process.

```mermaid
graph TD
    subgraph "Generation Process"
        input["Input Context"] --> generate["Generate Logits"]
        generate --> strategy["Choose Strategy"]
        
        strategy --> bs["Beam Search"]
        strategy --> sp["Sampling"]
        
        bs --> rank["Rank Hypotheses"]
        bs --> expand["Expand Beams"]
        
        sp --> filter["Filter Logits"]
        sp --> sample["Sample Token"]
        
        rank --> nextStep["Next Generation Step"]
        expand --> nextStep
        sample --> nextStep
        
        nextStep --> isEnd{"End Token or\nMax Length?"}
        isEnd -- Yes --> output["Return Generated Text"]
        isEnd -- No --> generate
    end
```

Sources: [generate_samples.py:87-182](), [generation_utils.py:84-109](), [generation_utils.py:141-341]()

## Beam Search Implementation

Beam search in GLM maintains multiple hypotheses during generation, choosing the most probable sequences according to the model's scoring.

### Key Components

```mermaid
classDiagram
    class BeamScorer {
        <<abstract>>
        +process()
        +finalize()
    }
    
    class BeamSearchScorer {
        -max_length: int
        -num_beams: int
        -length_penalty: float
        -do_early_stopping: bool
        -_beam_hyps: List[BeamHypotheses]
        -_done: Tensor
        +is_done: bool
        +process()
        +finalize()
    }
    
    class BeamHypotheses {
        -max_length: int
        -length_penalty: float
        -early_stopping: bool
        -num_beams: int
        -beams: List
        -worst_score: float
        +add()
        +is_done()
    }
    
    BeamScorer <|-- BeamSearchScorer
    BeamSearchScorer --> BeamHypotheses
```

Sources: [generation_utils.py:112-142](), [generation_utils.py:141-341](), [generation_utils.py:344-389]()

### Beam Search Process

The beam search algorithm follows these steps:

1. Initialize beam hypotheses with the context tokens
2. For each generation step:
   - Generate logits for possible next tokens
   - Compute scores for each candidate token
   - Select top-scoring tokens to form new beam candidates
   - Track completed sequences (those containing end tokens)
3. Finalize by selecting the highest-scoring complete sequences

In code, the beam search process is primarily handled by the `BeamSearchScorer.process` method, which:
- Takes current input IDs, scores, tokens, and indices
- Processes each beam, adding complete sequences to hypotheses
- Returns updated beam scores, tokens, and indices for the next step

The length penalty is applied to favor either shorter or longer sequences:
- Values < 1.0 encourage shorter sequences
- Values > 1.0 encourage longer sequences

Sources: [generation_utils.py:207-285](), [generate_samples.py:98-160]()

## Sampling Techniques

When not using beam search, GLM employs various sampling techniques to introduce controlled randomness into text generation.

```mermaid
graph TD
    subgraph "Sampling Techniques"
        logits["Original Logits"] --> temp["Apply Temperature"]
        temp --> topk["Apply Top-K Filtering"]
        topk --> topp["Apply Top-P Filtering"]
        topp --> softmax["Softmax"]
        softmax --> sample["Sample Token"]
    end
```

Sources: [generation_utils.py:84-109](), [generate_samples.py:162-170]()

### Top-K Sampling

Top-K sampling restricts token selection to the k most probable next tokens:

1. Sort the logits (token probabilities) in descending order
2. Keep only the top-k logits, set others to negative infinity
3. Sample from this filtered distribution

This prevents the model from selecting low-probability tokens, reducing the likelihood of generating nonsensical text.

Implementation in GLM:
```
if top_k > 0:
    # Remove tokens with probability less than the k-th highest
    indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
    logits[indices_to_remove] = filter_value
```

Sources: [generation_utils.py:84-92]()

### Top-P (Nucleus) Sampling

Top-P sampling dynamically selects tokens based on cumulative probability:

1. Sort the logits in descending order
2. Keep adding tokens to the selection until their cumulative probability exceeds p
3. Sample from this filtered distribution

This technique adapts to the confidence of the model - selecting fewer tokens when the distribution is peaked, and more when it's flat.

Implementation in GLM:
```
if top_p > 0.0:
    # Convert logits to 1D
    # Sort and compute cumulative probabilities
    # Filter tokens whose cumulative probability exceeds top_p
    # Sample from the filtered distribution
```

Sources: [generation_utils.py:93-108]()

### Temperature Sampling

Temperature controls the randomness of predictions by scaling the logits before applying softmax:

- Higher temperature (>1.0): More random outputs
- Lower temperature (<1.0): More deterministic outputs
- Temperature = 1.0: Unchanged probabilities

The implementation divides logits by the temperature parameter before sampling:
```
next_token_logits /= args.temperature
```

Sources: [generate_samples.py:162]()

## Generation Process Flow

The main generation function in GLM is `sample_sequence`, which handles both beam search and sampling methods:

```mermaid
flowchart TD
    start["Start Generation"] --> initialize["Initialize Tokens/Mems"]
    initialize --> loop["Generation Loop"]
    
    loop --> getLogits["Get Next Token Logits"]
    getLogits --> checkBeam{"num_beams > 1?"}
    
    checkBeam -- "Yes" --> beamProcess["Process with BeamSearchScorer"]
    checkBeam -- "No" --> applySampling["Apply Temperature/Top-K/Top-P"]
    
    beamProcess --> updateBeams["Update Beams"]
    applySampling --> sampleToken["Sample Token"]
    
    updateBeams --> checkEnd{"End Condition?"}
    sampleToken --> checkEnd
    
    checkEnd -- "Yes" --> finalize["Finalize and Return"]
    checkEnd -- "No" --> loop
```

Sources: [generate_samples.py:87-182]()

### Beam Search Path

When `num_beams > 1`, the code:
1. Initializes a `BeamSearchScorer` with the specified parameters
2. For each step:
   - Computes scores for next tokens for all beams
   - Expands beams by selecting new tokens with highest scores
   - Processes results with `BeamSearchScorer.process`
   - Updates beams based on scores
3. Finalizes generation with `BeamSearchScorer.finalize`

Sources: [generate_samples.py:98-108](), [generate_samples.py:128-160]()

### Sampling Path

When `num_beams = 1`, the code:
1. Applies temperature scaling to the logits
2. Filters logits using top-k and top-p techniques via `top_k_logits`
3. Computes a probability distribution with softmax
4. Samples a token from this distribution
5. Adds the token to the sequence and continues

Sources: [generate_samples.py:162-170]()

## Configuration and Usage

Generation parameters can be configured through command-line arguments when running the generation scripts:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--temperature` | Controls randomness (lower = more deterministic) | 0.9 |
| `--top-k` | Limits sampling to top-k tokens (0 = disabled) | 40 |
| `--top-p` | Nucleus sampling threshold (0 = disabled) | 0 |
| `--num-beams` | Number of beams for beam search (1 = sampling) | 1 |
| `--length-penalty` | Beam search length penalty | 1.0 |
| `--out-seq-length` | Maximum generation length | 512 |

Sources: [scripts/generate_block.sh:10-14](), [scripts/generate_block.sh:21-31]()

### Example Command

To generate text with beam search (using 4 beams):

```bash
python generate_samples.py \
    --model-parallel-size 1 \
    --num-beams 4 \
    --length-penalty 1.0 \
    --out-seq-length 512
```

To generate text with sampling:

```bash
python generate_samples.py \
    --model-parallel-size 1 \
    --temperature 0.9 \
    --top-k 40 \
    --top-p 0.9 \
    --out-seq-length 512
```

Sources: [scripts/generate_block.sh:21-31]()

## Implementation Details

### Beam Search Scoring

The scoring mechanism in beam search uses log probabilities, with a length penalty applied to favor either shorter or longer sequences:

```
score = sum_logprobs / (sequence_length ^ length_penalty)
```

Where:
- `sum_logprobs` is the sum of log probabilities of tokens in the sequence
- `length_penalty` is the parameter controlling preference for sequence length

Sources: [generation_utils.py:366]()

### Memory Management

The GLM implementation efficiently handles memory (mems) for both beam search and sampling, passing and updating the memory states through generation steps. This is particularly important for long-form generation with transformer models.

Sources: [generate_samples.py:87-96](), [generate_samples.py:157](), [generation_utils.py:256-257](), [generation_utils.py:309]()

---

# Page: Configuration and Command-line Interface

# Configuration and Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [config_tasks/seq_cnndm.sh](config_tasks/seq_cnndm.sh)
- [config_tasks/seq_cnndm_org.sh](config_tasks/seq_cnndm_org.sh)
- [config_tasks/seq_customization.sh](config_tasks/seq_customization.sh)
- [config_tasks/seq_gigaword.sh](config_tasks/seq_gigaword.sh)
- [config_tasks/seq_squad_generation.sh](config_tasks/seq_squad_generation.sh)
- [config_tasks/seq_xsum.sh](config_tasks/seq_xsum.sh)
- [config_tasks/task_boolq.sh](config_tasks/task_boolq.sh)
- [config_tasks/task_cb.sh](config_tasks/task_cb.sh)
- [config_tasks/task_copa.sh](config_tasks/task_copa.sh)
- [config_tasks/task_multirc.sh](config_tasks/task_multirc.sh)
- [config_tasks/task_record.sh](config_tasks/task_record.sh)
- [config_tasks/task_rte.sh](config_tasks/task_rte.sh)
- [config_tasks/task_wic.sh](config_tasks/task_wic.sh)
- [config_tasks/task_wsc.sh](config_tasks/task_wsc.sh)
- [config_tasks/task_wsc_generative.sh](config_tasks/task_wsc_generative.sh)
- [configure_data.py](configure_data.py)

</details>



This document describes the configuration system and command-line interface of the GLM (General Language Model) system. It covers how to configure different aspects of the model, data processing, training, and generation through command-line arguments. For information about model architecture, see [Model Architecture](#2), and for details on specific training procedures, see [Training System](#4).

## Overview of the Configuration System

GLM uses a command-line argument-based configuration system implemented through Python's `argparse` library. The system is designed to be modular, where different components of the framework can register their own command-line arguments. This allows for flexible configuration of model architecture, training parameters, data processing, and more.

```mermaid
flowchart TD
    subgraph "Configuration System"
        CLI[Command Line Interface]
        ConfigGroups[Argument Groups]
        DefaultValues[Default Values]
        ArgParse[Argument Parsing]
        EnvVars[Environment Variables]
    end
    
    CLI --> ArgParse
    ConfigGroups --> ArgParse
    DefaultValues --> ArgParse
    EnvVars --> ArgParse
    
    ArgParse --> Configuration

    Configuration --> ModelConfig[Model Configuration]
    Configuration --> TrainingConfig[Training Configuration]
    Configuration --> DataConfig[Data Configuration]
    Configuration --> EvalConfig[Evaluation Configuration]
    Configuration --> FP16Config[Mixed Precision Configuration]
    Configuration --> DistributedConfig[Distributed Training Configuration]
    Configuration --> FinetuneConfig[Fine-tuning Configuration]
    Configuration --> GenerationConfig[Generation Configuration]
    
    ModelConfig --> Model[Model Instantiation]
    TrainingConfig --> Trainer[Training Process]
    DataConfig --> DataLoader[Data Loading]
    EvalConfig --> Evaluator[Evaluation Process]
    FP16Config --> Optimizer[Optimizer Setup]
    DistributedConfig --> DistTraining[Distributed Training]
    FinetuneConfig --> TaskSpecific[Task-Specific Adaptation]
    GenerationConfig --> Generator[Text Generation]
```

Sources: [arguments.py:16-24]()

## Command-line Argument Structure

The configuration system is organized into several argument groups, each responsible for a specific aspect of the model or training process:

| Argument Group | Purpose | Main Function |
|----------------|---------|--------------|
| Model Configuration | Configure model architecture and size | `add_model_config_args` |
| FP16 Configuration | Configure mixed precision training | `add_fp16_config_args` |
| Training Configuration | Configure training process | `add_training_args` |
| Evaluation Configuration | Configure evaluation process | `add_evaluation_args` |
| Text Generation | Configure text generation | `add_text_generate_args` |
| Data Configuration | Configure data loading and processing | `add_data_args` |
| Fine-tuning Configuration | Configure fine-tuning for specific tasks | `add_finetune_config_args` |

Sources: [arguments.py:26-395]()

### Accessing Command-line Arguments

To access the command-line interface, you typically use the `get_args()` function which:
1. Creates the argument parser
2. Adds all argument groups
3. Parses the command-line arguments
4. Performs additional processing and validation

```mermaid
flowchart LR
    subgraph "get_args() Function"
        CreateParser["Create Parser"]
        AddGroups["Add Argument Groups"]
        ParseArgs["Parse Arguments"]
        ProcessArgs["Process & Validate"]
    end
    
    CreateParser --> AddGroups
    AddGroups --> ParseArgs
    ParseArgs --> ProcessArgs
    
    subgraph "Argument Groups"
        ModelArgs["Model Arguments"]
        FP16Args["FP16 Arguments"]
        TrainArgs["Training Arguments"]
        EvalArgs["Evaluation Arguments"]
        GenArgs["Generation Arguments"]
        DataArgs["Data Arguments"]
        FinetuneArgs["Finetune Arguments"]
        DSArgs["DeepSpeed Arguments"]
    end
    
    AddGroups --> ModelArgs
    AddGroups --> FP16Args
    AddGroups --> TrainArgs
    AddGroups --> EvalArgs
    AddGroups --> GenArgs
    AddGroups --> DataArgs
    AddGroups --> FinetuneArgs
    AddGroups --> DSArgs
    
    ProcessArgs --> ReturnArgs["Return Args"]
```

Sources: [arguments.py:398-468]()

## Model Configuration Arguments

Model configuration arguments control the architecture and size of the GLM model.

| Argument | Description | Default |
|----------|-------------|---------|
| `--transformer-xl` | Use Transformer-XL architecture | False |
| `--pretrained-bert` | Use pretrained BERT model | False |
| `--encoder-decoder` | Use encoder-decoder architecture | False |
| `--hidden-size` | Size of hidden layers | 1024 |
| `--num-attention-heads` | Number of attention heads | 16 |
| `--num-layers` | Number of transformer layers | 24 |
| `--max-position-embeddings` | Maximum sequence length | 512 |
| `--vocab-size` | Vocabulary size | 30522 |
| `--attention-dropout` | Dropout rate for attention | 0.1 |
| `--hidden-dropout` | Dropout rate for hidden state | 0.1 |

Sources: [arguments.py:26-74]()

## Training Configuration Arguments

Training configuration arguments control the training process, including optimization parameters, checkpointing, and distributed training.

### Learning Rate and Optimization

| Argument | Description | Default |
|----------|-------------|---------|
| `--batch-size` | Batch size per GPU | 4 |
| `--gradient-accumulation-steps` | Number of accumulation steps | 1 |
| `--lr` | Learning rate | 1.0e-4 |
| `--weight-decay` | Weight decay coefficient | 0.01 |
| `--clip-grad` | Gradient clipping value | 1.0 |
| `--lr-decay-style` | LR decay style (linear, cosine, etc.) | linear |
| `--warmup` | Warmup ratio | 0.01 |
| `--epochs` | Number of training epochs | None |
| `--train-iters` | Number of training iterations | 0 |

### Checkpointing and Logging

| Argument | Description | Default |
|----------|-------------|---------|
| `--save` | Directory to save checkpoints | None |
| `--save-interval` | Number of iterations between saves | 5000 |
| `--save-epoch` | Number of epochs between saves | 1 |
| `--log-interval` | Number of iterations between logs | 100 |
| `--load` | Path to load checkpoint from | None |
| `--finetune` | Load model for fine-tuning | False |
| `--no-save-optim` | Don't save optimizer state | False |
| `--no-save-rng` | Don't save RNG state | False |

### BlockLM Training Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--block-lm` | Use BlockLM pre-training | False |
| `--masked-lm` | Use masked language modeling | False |
| `--bert-prob` | Probability of masked spans | 0.5 |
| `--gap-sentence-prob` | Probability of gap sentences | 0.0 |
| `--avg-block-length` | Average block length for masking | 3 |
| `--short-seq-prob` | Probability of shorter sequences | 0.0 |

Sources: [arguments.py:107-218](), [blocklm_utils.py:30-74]()

## Mixed Precision (FP16) Configuration Arguments

Mixed precision arguments control how FP16 (half-precision) training is performed.

| Argument | Description | Default |
|----------|-------------|---------|
| `--fp16` | Enable FP16 training | False |
| `--fp32-embedding` | Keep embeddings in FP32 | False |
| `--fp32-layernorm` | Keep layer norm in FP32 | False |
| `--loss-scale` | Static loss scaling factor | None |
| `--loss-scale-window` | Window for dynamic loss scaling | 1000 |
| `--min-scale` | Minimum loss scale | 1 |

Sources: [arguments.py:78-103]()

## Evaluation Configuration Arguments

Evaluation arguments control how model evaluation is performed during training.

| Argument | Description | Default |
|----------|-------------|---------|
| `--eval-batch-size` | Batch size for evaluation | Same as `--batch-size` |
| `--eval-iters` | Number of evaluation iterations | 100 |
| `--eval-interval` | Number of iterations between evaluations | 1000 |
| `--eval-epoch` | Number of epochs between evaluations | 1 |
| `--eval-seq-length` | Maximum sequence length for evaluation | Same as `--seq-length` |
| `--overlapping-eval` | Sliding window for evaluation | 32 |

Sources: [arguments.py:221-245]()

## Text Generation Configuration Arguments

Text generation arguments control how text is generated from the model.

| Argument | Description | Default |
|----------|-------------|---------|
| `--temperature` | Sampling temperature | 1.0 |
| `--top-p` | Nucleus sampling probability threshold | 0.0 |
| `--top-k` | Top-k sampling threshold | 0 |
| `--out-seq-length` | Maximum output sequence length | 256 |
| `--num-beams` | Number of beams for beam search | 1 |
| `--length-penalty` | Length penalty for beam search | 0.0 |
| `--no-repeat-ngram-size` | Size of n-grams to avoid repeating | 0 |
| `--min-tgt-length` | Minimum target length | 0 |

Sources: [arguments.py:248-262]()

## Data Configuration Arguments

Data configuration arguments control how data is loaded and processed for training and evaluation.

### Data Sources and Formats

| Argument | Description | Default |
|----------|-------------|---------|
| `--train-data` | List of training data files/paths | None |
| `--valid-data` | List of validation data files/paths | None |
| `--test-data` | List of test data files/paths | None |
| `--data-dir` | Base directory for data files | None |
| `--split` | Proportions for train/valid/test split | 1000,1,1 |
| `--loose-json` | Use loose JSON format | False |

### Sequence and Processing Options

| Argument | Description | Default |
|----------|-------------|---------|
| `--seq-length` | Maximum sequence length | 512 |
| `--mem-length` | Memory length to preserve | 0 |
| `--tokenizer-type` | Type of tokenizer to use | BertWordPieceTokenizer |
| `--tokenizer-model-type` | Model type for tokenizer | None |
| `--tokenizer-path` | Path to tokenizer model | tokenizer.model |
| `--shuffle` | Shuffle training data | False |
| `--num-workers` | Number of dataloader workers | 2 |

```mermaid
flowchart TD
    subgraph "Data Configuration Flow"
        CLIArgs["Command Line Arguments"]
        DataConfig["DataConfig"]
        TokenizerPrep["prepare_tokenizer()"]
        MakeLoaders["make_loaders()"]
    end
    
    CLIArgs --> DataConfig
    DataConfig --> TokenizerPrep
    TokenizerPrep --> MakeLoaders
    
    subgraph "Data Loaders Creation"
        MakeDS["make_dataset()"]
        MakeDL["make_data_loader()"]
        BlockStrategy["ConstructBlockStrategy"]
    end
    
    MakeLoaders --> MakeDS
    MakeDS --> MakeDL
    MakeDL --> BlockStrategy
    
    subgraph "Final Data Components"
        Train["Training Loader"]
        Valid["Validation Loader"]
        Test["Test Loader"]
    end
    
    BlockStrategy --> Train
    BlockStrategy --> Valid
    BlockStrategy --> Test
```

Sources: [arguments.py:265-354](), [configure_data.py:17-33](), [configure_data.py:95-118]()

## Fine-tuning Configuration Arguments

Fine-tuning arguments control how the model is adapted to specific downstream tasks.

| Argument | Description | Default |
|----------|-------------|---------|
| `--task` | Task name | None |
| `--load-pretrained` | Path to pretrained model | None |
| `--pool-token` | Token to pool sequence representation | cls |
| `--cloze-eval` | Use cloze-style evaluation | False |
| `--multi-token` | Use multi-token for cloze evaluation | False |
| `--loss-func` | Loss function | cross_entropy |
| `--pattern-id` | Pattern ID for prompt | 0 |
| `--continuous-prompt` | Use continuous prompt | False |
| `--num-prompt-tokens` | Number of prompt tokens | 0 |
| `--freeze-transformer` | Freeze transformer parameters | False |

Sources: [arguments.py:357-394]()

## Task Configuration Scripts

GLM provides task-specific configuration scripts in the `config_tasks` directory. These scripts set default parameters for different tasks:

### SuperGLUE Tasks

The following scripts configure GLM for different SuperGLUE benchmark tasks:

| Task | Script | Description |
|------|--------|-------------|
| RTE | task_rte.sh | Recognizing Textual Entailment |
| BoolQ | task_boolq.sh | Boolean Questions |
| CB | task_cb.sh | CommitmentBank |
| COPA | task_copa.sh | Choice of Plausible Alternatives |
| WSC | task_wsc.sh | Winograd Schema Challenge |
| ReCoRD | task_record.sh | Reading Comprehension with Commonsense Reasoning |
| MultiRC | task_multirc.sh | Multi-Sentence Reading Comprehension |
| WiC | task_wic.sh | Word-in-Context |

### Sequence-to-Sequence Tasks

The following scripts configure GLM for sequence-to-sequence tasks:

| Task | Script | Description |
|------|--------|-------------|
| CNN/DailyMail | seq_cnndm.sh | Summarization (CNN/DailyMail) |
| XSum | seq_xsum.sh | Extreme Summarization |
| Gigaword | seq_gigaword.sh | Headline Generation |
| SQuAD | seq_squad_generation.sh | Question Generation |
| Text Customization | seq_customization.sh | Text Customization |

Sources: [config_tasks/task_record.sh](), [config_tasks/task_multirc.sh](), [config_tasks/task_wic.sh](), [config_tasks/task_rte.sh](), [config_tasks/task_copa.sh](), [config_tasks/task_wsc.sh](), [config_tasks/task_boolq.sh](), [config_tasks/task_cb.sh](), [config_tasks/seq_cnndm_org.sh](), [config_tasks/seq_xsum.sh](), [config_tasks/seq_gigaword.sh](), [config_tasks/seq_squad_generation.sh](), [config_tasks/seq_customization.sh]()

## Command Usage Pattern

The typical pattern for using GLM's command-line interface involves:

1. Defining task-specific parameters in a shell script
2. Running a main Python script with these parameters
3. Optionally overriding parameters with additional command-line arguments

```mermaid
flowchart LR
    subgraph "Command Execution Flow"
        TaskScript["Task Script (.sh)"]
        PythonScript["Python Script (train.py, finetune.py, etc.)"]
        ArgumentParser["get_args() Function"]
        ConfiguredModel["Configured Model"]
    end
    
    TaskScript -->|"Environment Variables"| PythonScript
    PythonScript -->|"Call"| ArgumentParser
    ArgumentParser -->|"Return Args"| ConfiguredModel
    
    subgraph "Configuration Components"
        ModelParams["Model Parameters"]
        TrainingParams["Training Parameters"]
        TaskParams["Task Parameters"]
        DataParams["Data Parameters"]
    end
    
    TaskScript --> ModelParams
    TaskScript --> TrainingParams
    TaskScript --> TaskParams
    TaskScript --> DataParams
    
    ModelParams --> ArgumentParser
    TrainingParams --> ArgumentParser
    TaskParams --> ArgumentParser
    DataParams --> ArgumentParser
```

### Example Command Structure

Here's an example of the command structure for fine-tuning GLM on the RTE task:

```bash
# Set task-specific parameters
TASK_NAME=RTE
DATA_PATH="/path/to/RTE"
MAX_SEQ_LEN=256
LR=1e-5
EPOCHS=50

# Common arguments for training
TRAIN_ARGS="--lr-decay-style linear \
            --warmup 0.1 \
            --weight-decay 1.0e-1 \
            --pattern-id 0"

# Common arguments for logging and evaluation
COMMON_ARGS="--save-interval 10000 \
             --log-interval 50 \
             --eval-interval 1000 \
             --eval-iters 100"

# Execute the main script with all arguments
python finetune_superglue.py \
       --task $TASK_NAME \
       --data-dir $DATA_PATH \
       --seq-length $MAX_SEQ_LEN \
       --batch-size 16 \
       --epochs $EPOCHS \
       --lr $LR \
       $TRAIN_ARGS \
       $COMMON_ARGS
```

Sources: [config_tasks/task_rte.sh]()

## Distributed Training Configuration

GLM supports distributed training across multiple GPUs and nodes. The configuration system automatically detects and configures distributed training environment based on environment variables.

| Argument | Description | Default |
|----------|-------------|---------|
| `--model-parallel-size` | Size of the model parallel group | 1 |
| `--distributed-backend` | Backend for distributed training | nccl |
| `--DDP-impl` | DistributedDataParallel implementation | torch |
| `--local_rank` | Local rank passed from distributed launcher | None |

The system also supports DeepSpeed integration for optimized distributed training:

```mermaid
flowchart TD
    subgraph "Distributed Training Configuration"
        ENV["Environment Variables (RANK, WORLD_SIZE, etc.)"]
        LocalRank["--local_rank Argument"]
        MPIConfig["MPI Configuration"]
    end
    
    ENV --> DistributedSetup
    LocalRank --> DistributedSetup
    MPIConfig --> DistributedSetup
    
    subgraph "Configuration Components"
        DistributedSetup["Distributed Setup"]
        ModelParallel["Model Parallelism"]
        DataParallel["Data Parallelism"]
        DeepSpeed["DeepSpeed Integration"]
    end
    
    DistributedSetup --> ModelParallel
    DistributedSetup --> DataParallel
    DistributedSetup --> DeepSpeed
    
    subgraph "Training Process"
        DistributedTrainer["Distributed Trainer"]
        DistributedOptimizer["Distributed Optimizer"]
        Checkpointing["Distributed Checkpointing"]
    end
    
    ModelParallel --> DistributedTrainer
    DataParallel --> DistributedTrainer
    DeepSpeed --> DistributedTrainer
    DeepSpeed --> DistributedOptimizer
    DistributedTrainer --> Checkpointing
```

The system detects distributed training environment through:
1. Environment variables set by job launchers (e.g., `RANK`, `WORLD_SIZE`)
2. MPI environment (if using DeepSpeed MPI)
3. Local rank passed from distributed launcher

Sources: [arguments.py:417-446](), [arguments.py:471-501]()

## Integration with DeepSpeed

GLM integrates with DeepSpeed for optimized distributed training. DeepSpeed arguments are added to the command-line interface:

```python
# Include DeepSpeed configuration arguments
parser = deepspeed.add_config_arguments(parser)
```

DeepSpeed configuration can be provided through a JSON file with the `--deepspeed_config` argument. The configuration system also extracts key parameters from this file:

```python
if hasattr(args, "deepspeed") and args.deepspeed and args.deepspeed_config is not None:
    with open(args.deepspeed_config) as file:
        deepspeed_config = json.load(file)
    if "train_micro_batch_size_per_gpu" in deepspeed_config:
        args.batch_size = deepspeed_config["train_micro_batch_size_per_gpu"]
    if "gradient_accumulation_steps" in deepspeed_config:
        args.gradient_accumulation_steps = deepspeed_config["gradient_accumulation_steps"]
    # ... more parameter extraction
```

Sources: [arguments.py:410-412](), [arguments.py:455-467]()

## Summary

The GLM configuration system provides a flexible and powerful way to configure all aspects of model architecture, training, evaluation, and inference. By combining command-line arguments with task-specific scripts, it allows for both standardized task configuration and customization for specific research needs.

The system's modular design makes it easy to:
1. Configure model architecture and size
2. Set up training and optimization parameters
3. Configure data loading and processing
4. Set up distributed training across multiple GPUs and nodes
5. Fine-tune for specific downstream tasks

For task-specific configuration details, refer to the scripts in the `config_tasks` directory, which provide optimized configurations for various benchmarks and tasks.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config_tasks/model_blocklm_10B.sh](config_tasks/model_blocklm_10B.sh)
- [config_tasks/model_blocklm_10B_chinese.sh](config_tasks/model_blocklm_10B_chinese.sh)
- [config_tasks/model_blocklm_2B.sh](config_tasks/model_blocklm_2B.sh)
- [config_tasks/model_blocklm_large_chinese.sh](config_tasks/model_blocklm_large_chinese.sh)
- [docker/cuda102.dockerfile](docker/cuda102.dockerfile)
- [docker/cuda112.dockerfile](docker/cuda112.dockerfile)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/convert_glm_checkpoint_to_transformers.py](scripts/convert_glm_checkpoint_to_transformers.py)

</details>



This page explains how to deploy GLM (General Language Model) models in various environments. It covers Docker-based deployment, manual installation procedures, model parallelism configuration, and serving options. For information about training and fine-tuning GLM models, see [Training System](#4).

## System Requirements

Before deploying GLM, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| GPU | NVIDIA GPU with CUDA support | NVIDIA V100/A100 with 16GB+ VRAM |
| CPU | 8 cores | 16+ cores |
| RAM | 16GB | 32GB+ (increases with model size) |
| Storage | 20GB for code and small models | 100GB+ for larger models |
| CUDA | 10.2 or 11.2 | 11.2+ |
| Python | 3.8 | 3.8 |

For larger models like GLM-10B, multi-GPU setups may be necessary due to memory requirements.

Sources: [requirements.txt](), [README.md:147-149]()

## Docker-based Deployment

The GLM repository provides Docker images with all dependencies pre-installed, which is the recommended deployment method.

```mermaid
flowchart TD
    A["Choose Docker Image"] --> B1["CUDA 10.2 Image"]
    A --> B2["CUDA 11.2 Image"]
    
    B1 --> C1["Pull Pre-built Image"]
    B1 --> D1["Build Custom Image"]
    
    B2 --> C2["Pull Pre-built Image"]
    B2 --> D2["Build Custom Image"]
    
    C1 --> E["Run Docker Container"]
    C2 --> E
    D1 --> E
    D2 --> E
    
    E --> F["Mount Volumes for Models/Data"]
    F --> G["Run GLM Code"]
```

### Available Docker Images

Two pre-built Docker images are available on Docker Hub:

1. `zxdu20/glm-cuda102` - Based on CUDA 10.2
2. `zxdu20/glm-cuda112` - Based on CUDA 11.2

### Using Pre-built Images

To pull and run a pre-built image:

```bash
docker run --gpus all --rm -it --ipc=host zxdu20/glm-cuda102
```

Replace `glm-cuda102` with `glm-cuda112` if you prefer the CUDA 11.2 version. The `--gpus all` flag enables access to all available GPUs.

### Building Custom Images

If you need a customized environment, you can build the Docker image yourself:

```bash
docker build -f docker/cuda102.dockerfile . -t glm-cuda102
```

### Docker Image Contents

The Docker images include:

- CUDA drivers and libraries
- PyTorch 1.8.1
- Apex for mixed precision training
- DeepSpeed for distributed training
- NCCL and OpenMPI for communications
- Python 3.8 with required dependencies
- SSH server for distributed training

Sources: [README.md:128-145](), [docker/cuda102.dockerfile](), [docker/cuda112.dockerfile]()

## Manual Installation

If you prefer not to use Docker, you can install GLM manually.

### Step 1: Install PyTorch and Apex

```bash
# Install PyTorch 1.7.0 (or compatible version)
pip install torch==1.7.0

# Install Apex for mixed precision training
git clone https://github.com/NVIDIA/apex
cd apex
pip install -v --no-cache-dir --global-option="--cpp_ext" --global-option="--cuda_ext" ./
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Clone the Repository

```bash
git clone https://github.com/THUDM/GLM
cd GLM
```

Sources: [README.md:146-156](), [requirements.txt]()

## Model Parallelism

For large models (e.g., GLM-10B), you may need to split the model across multiple GPUs using model parallelism.

```mermaid
flowchart TD
    A["Large GLM Model"] --> B["Model Parallelism"]
    B --> C["Split Checkpoint"]
    C --> D["Update Configuration"]
    
    C -- "using change_mp.py" --> E["python change_mp.py path_to_checkpoint N"]
    D -- "Set MP_SIZE in script" --> F["MP_SIZE=N in bash script"]
    
    E --> G["Run with Multiple GPUs"]
    F --> G
```

### Setting Up Model Parallelism

1. Divide the checkpoint using the `change_mp.py` script:

```bash
python change_mp.py path_to_the_checkpoint 2
```

This splits the model into 2 parts for 2-way model parallelism.

2. Update the checkpoint path in the model configuration file (e.g., `config_tasks/model_blocklm_10B.sh`)

3. Change `MP_SIZE` in the training/inference script (e.g., `scripts/ds_finetune_superglue.sh`) to match the number of partitions.

Sources: [README.md:158-171](), [pretrain_glm.py:476-498]()

## Serving Models with Hugging Face

GLM models can be served through the Hugging Face Transformers library, which provides an easy-to-use API.

```mermaid
flowchart TD
    A["GLM Checkpoint"] --> B["Convert to HF Format"]
    B -- "convert_glm_checkpoint_to_transformers.py" --> C["HF-compatible Checkpoint"]
    
    C --> D1["Local Serving"]
    C --> D2["Push to HF Hub"]
    
    D1 --> E1["Generation"]
    D1 --> E2["Classification"]
    
    D2 --> F["Serve via HF Inference API"]
```

### Converting Checkpoints

To convert a GLM checkpoint to the Hugging Face format:

```bash
python scripts/convert_glm_checkpoint_to_transformers.py CHECKPOINT_PATH MODEL_NAME
```

Where:
- `CHECKPOINT_PATH` is the path to the `mp_rank_00_model_states.pt` file
- `MODEL_NAME` is one of the supported model types: "glm-large", "glm-roberta-large", "glm-large-chinese", "glm-515m", "glm-2b", "glm-10b", "glm-10b-chinese"

### Using Models for Generation

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = AutoModelForSeq2SeqLM.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = model.half().cuda()
model.eval()

# Inference
inputs = tokenizer("Tsinghua University is located in [MASK].", return_tensors="pt")
inputs = tokenizer.build_inputs_for_generation(inputs, max_gen_length=512)
inputs = inputs.to('cuda')
outputs = model.generate(**inputs, max_length=512, eos_token_id=tokenizer.eop_token_id)
result = tokenizer.decode(outputs[0].tolist())
```

### Using Models for Classification

```python
from transformers import AutoTokenizer, AutoModelForMultipleChoice

tokenizer = AutoTokenizer.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = AutoModelForMultipleChoice.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = model.half().cuda()
model.eval()

inputs = tokenizer(["Question with [MASK]."], return_tensors="pt", padding=True)
choices = [["Option A", "Option B"]]
inputs = tokenizer.build_inputs_for_multiple_choice(inputs, choices)
inputs = inputs.to('cuda')
outputs = model(**inputs)
logits = outputs.logits
```

Sources: [README.md:81-127](), [scripts/convert_glm_checkpoint_to_transformers.py]()

## Distributed Training Environment

For training large models or utilizing multiple compute nodes, GLM supports distributed training through DeepSpeed and PyTorch Distributed.

```mermaid
flowchart TD
    A["Distributed Training Setup"] --> B["Machine Configuration"]
    A --> C["Network Configuration"]
    
    B --> D["Multiple Nodes"]
    B --> E["Multiple GPUs per Node"]
    
    C --> F["SSH Configuration"]
    C --> G["NCCL/MPI Setup"]
    
    F --> H["SSH Key Exchange"]
    G --> I["initialize_distributed()"]
    
    H --> J["Launch Training"]
    I --> J
    
    J --> K["DeepSpeed Launcher"]
```

### Setup Instructions

1. Configure SSH for passwordless authentication between nodes:

```bash
# On master node
ssh-keygen -t rsa
# Copy public key to all worker nodes
ssh-copy-id user@worker1
ssh-copy-id user@worker2
```

2. Create a host file for MPI:

```
master slots=8
worker1 slots=8
worker2 slots=8
```

3. Configure environment variables:

```bash
export MASTER_ADDR=master_ip_address
export MASTER_PORT=6000
```

4. Launch training with DeepSpeed:

```bash
deepspeed --hostfile=hostfile --include=master,worker1,worker2 pretrain_glm.py [args]
```

The initialization of distributed training is handled in the `initialize_distributed` function in [pretrain_glm.py:476-503]().

Sources: [pretrain_glm.py:476-503](), [docker/cuda102.dockerfile:192-214](), [docker/cuda112.dockerfile:192-214]()

## Example Deployment Architectures

### Single-Server Deployment

```mermaid
flowchart TD
    A["User Request"] --> B["Application Server"]
    B --> C["GLM Model Server"]
    C --> D["GPU Server"]
    D --> E1["GPU 0"]
    D --> E2["GPU 1"]
    C --> F["Model Checkpoint Storage"]
```

### Multi-Server Distributed Deployment

```mermaid
flowchart TD
    A["Load Balancer"] --> B1["API Server 1"]
    A --> B2["API Server 2"]
    
    B1 --> C1["Model Server 1"]
    B2 --> C1
    B1 --> C2["Model Server 2"]
    B2 --> C2
    
    C1 --> D1["Node 1 (DeepSpeed)"]
    C2 --> D2["Node 2 (DeepSpeed)"]
    
    D1 --> E1["GPUs with Model Partition 1"]
    D2 --> E2["GPUs with Model Partition 2"]
    
    subgraph "NCCL/MPI Communication"
        E1 <--> E2
    end
```

Sources: [pretrain_glm.py:476-503](), [README.md:158-171]()

---

# Page: Distributed Training Environment

# Distributed Training Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config_blockta_large.json](config/config_blockta_large.json)
- [config/ds_block_large.sh](config/ds_block_large.sh)
- [config/ds_blockta_large.sh](config/ds_blockta_large.sh)
- [docker/cuda102.dockerfile](docker/cuda102.dockerfile)
- [docker/cuda112.dockerfile](docker/cuda112.dockerfile)
- [learning_rates.py](learning_rates.py)
- [scripts/ds_pretrain_nvidia.sh](scripts/ds_pretrain_nvidia.sh)

</details>



This document provides a comprehensive guide to setting up and using the distributed training environment for GLM (General Language Model). It covers the hardware and software requirements, configuration options, and best practices for training GLM models across multiple GPUs and compute nodes.

## Introduction

The GLM codebase supports distributed training through multiple methods, enabling efficient training of large language models across multiple GPUs and nodes. This is essential for training models with billions of parameters that wouldn't fit on a single GPU or even a single node.

The distributed training system in GLM leverages:
- Data parallelism: Dividing the training batch across multiple GPUs
- Model parallelism: Splitting the model itself across multiple GPUs
- DeepSpeed integration: Optimizing distributed training with advanced features

Sources: [scripts/ds_pretrain_nvidia.sh](), [config/ds_blockta_large.sh](), [config/ds_block_large.sh]()

## Distributed Training Architecture

The following diagram illustrates the high-level architecture of the distributed training environment in GLM:

```mermaid
graph TD
    User["User"] -->|"Launches"| DSScript["ds_pretrain_nvidia.sh"]
    DSScript -->|"Configures"| ModelConfig["Model Config"]
    DSScript -->|"Configures"| DSConfig["DeepSpeed Config"]
    ModelConfig -->|"Sets"| MPSize["Model Parallel Size<br>MP_SIZE"]
    DSScript -->|"Launches"| DeepSpeed["DeepSpeed Trainer"]
    DeepSpeed -->|"Initializes"| DP["Data Parallelism<br>NUM_WORKERS × NUM_GPUS_PER_WORKER"]
    DeepSpeed -->|"Initializes"| MP["Model Parallelism<br>MP_SIZE"]
    DeepSpeed -->|"Runs"| PretrainGLM["pretrain_glm.py"]
    DP --> NCCL["NCCL Communication"]
    MP --> NCCL
    NCCL -->|"Uses"| Network["Network Infrastructure<br>InfiniBand/Ethernet"]
```

Sources: [scripts/ds_pretrain_nvidia.sh:5-8](), [config/ds_blockta_large.sh:12-13]()

### Data Parallelism

Data parallelism divides the training data across multiple GPUs and nodes. Each GPU maintains a complete copy of the model but processes different batches of data. After forward and backward passes, gradients are synchronized across all GPUs to update the model parameters.

In GLM's distributed environment, data parallelism is configured through:
- `NUM_WORKERS`: Number of compute nodes
- `NUM_GPUS_PER_WORKER`: Number of GPUs per node

Sources: [scripts/ds_pretrain_nvidia.sh:5-6]()

### Model Parallelism

Model parallelism splits a single model across multiple GPUs, which is essential for very large models that don't fit in a single GPU's memory. In GLM, this is controlled by the `MP_SIZE` variable, which determines how many GPUs will share a single model replica.

```
# Example configuration with model parallelism of 2
MP_SIZE=2
```

Sources: [scripts/ds_pretrain_nvidia.sh:7](), [config/ds_blockta_large.sh:12-13]()

### DeepSpeed Integration

GLM integrates Microsoft's DeepSpeed library to optimize distributed training, providing features such as:
- ZeRO (Zero Redundancy Optimizer) for memory optimization
- Mixed precision training (FP16) for performance improvement
- Gradient accumulation for effectively larger batch sizes
- Activation checkpointing for memory savings

The DeepSpeed configuration is specified in JSON files, such as `config_blockta_large.json`.

Sources: [config/config_blockta_large.json](), [config/ds_blockta_large.sh:37-39]()

## Environment Setup

The following diagram shows the components needed to set up a distributed training environment for GLM:

```mermaid
graph TD
    User["User"] -->|"Builds"| DockerImage["Docker Image"]
    User -->|"Creates"| HostFile["Host File<br>/workspace/hostfile"]
    User -->|"Configures"| Network["Network<br>InfiniBand/Ethernet"]
    User -->|"Sets up"| Storage["Shared Storage<br>for checkpoints & data"]
    
    DockerImage -->|"Contains"| Dependencies["Training Dependencies<br>CUDA, NCCL, DeepSpeed"]
    DockerImage -->|"Runs on"| Nodes["Worker Nodes"]
    
    HostFile -->|"Lists"| Nodes
    Network -->|"Connects"| Nodes
    Storage -->|"Accessed by"| Nodes
    
    Nodes -->|"Execute"| Training["GLM Training Job"]
```

Sources: [docker/cuda102.dockerfile](), [docker/cuda112.dockerfile](), [scripts/ds_pretrain_nvidia.sh:14]()

### Docker Environment

The GLM codebase provides Docker files for setting up the distributed training environment:
- `cuda102.dockerfile`: For systems with CUDA 10.2
- `cuda112.dockerfile`: For systems with CUDA 11.2

These Docker images include all necessary dependencies:
- CUDA drivers and libraries
- NCCL for GPU communication
- Mellanox OFED for InfiniBand support (on compatible systems)
- OpenMPI for multi-node communication
- PyTorch and DeepSpeed

Sources: [docker/cuda102.dockerfile:142-147](), [docker/cuda102.dockerfile:180-185](), [docker/cuda112.dockerfile:176-183]()

### Network Configuration

Proper network configuration is crucial for efficient distributed training. The GLM distributed system uses:

- NCCL for GPU-to-GPU communication
- SSH for node-to-node communication
- InfiniBand (recommended) for high-performance networking

The network settings are configured in the launch script:

```bash
OPTIONS_NCCL="NCCL_DEBUG=info NCCL_IB_DISABLE=0 NCCL_NET_GDR_LEVEL=2"
```

Sources: [scripts/ds_pretrain_nvidia.sh:13](), [docker/cuda102.dockerfile:42-49]()

### Host File Configuration

For multi-node training, a host file is required to list all worker nodes:

```
# Example host file format
worker1 slots=8
worker2 slots=8
worker3 slots=8
```

The path to this file is specified in the launch script:
```bash
HOST_FILE_PATH="/workspace/hostfile"
```

Sources: [scripts/ds_pretrain_nvidia.sh:14]()

## Launching Distributed Training

The following diagram illustrates the workflow for launching a distributed training job:

```mermaid
graph TD
    User["User"] -->|"Executes"| LaunchScript["ds_pretrain_nvidia.sh"]
    User -->|"Selects"| ModelConfig["Model Config<br>ds_blockta_large.sh"]
    ModelConfig -->|"Defines"| GPTOptions["gpt_options<br>Model Parameters"]
    ModelConfig -->|"References"| DSConfig["DeepSpeed Config<br>config_blockta_large.json"]
    
    LaunchScript -->|"Sets"| EnvVars["Environment Variables<br>NUM_WORKERS, NUM_GPUS_PER_WORKER, MP_SIZE"]
    LaunchScript -->|"Uses"| NCCL["NCCL Options"]
    LaunchScript -->|"Executes"| DSCommand["deepspeed Command"]
    
    GPTOptions -->|"Passed to"| DSCommand
    EnvVars -->|"Configure"| DSCommand
    NCCL -->|"Configure"| DSCommand
    
    DSCommand -->|"Launches"| PretrainScript["pretrain_glm.py"]
```

Sources: [scripts/ds_pretrain_nvidia.sh](), [config/ds_blockta_large.sh](), [config/ds_block_large.sh]()

### Configuration Files

GLM uses several configuration files for distributed training:

1. **DeepSpeed Configuration (JSON)**:
   - Specifies parameters like batch size, gradient accumulation, and optimizer settings
   - Example: `config/config_blockta_large.json`

2. **Model Configuration (Shell Script)**:
   - Defines model architecture and training parameters
   - Examples: `config/ds_blockta_large.sh`, `config/ds_block_large.sh`

3. **Launch Script**:
   - Sets up the distributed environment and launches the training job
   - Example: `scripts/ds_pretrain_nvidia.sh`

Table of key configuration parameters:

| Parameter | Description | File Location |
|-----------|-------------|---------------|
| `train_micro_batch_size_per_gpu` | Batch size per GPU | DeepSpeed config JSON |
| `gradient_accumulation_steps` | Steps before optimizer update | DeepSpeed config JSON |
| `fp16.enabled` | Enable mixed precision training | DeepSpeed config JSON |
| `--model-parallel-size` | Model parallelism degree | Model config shell script |
| `--num-layers` | Number of transformer layers | Model config shell script |
| `--hidden-size` | Hidden dimension size | Model config shell script |
| `NUM_WORKERS` | Number of compute nodes | Launch script |
| `NUM_GPUS_PER_WORKER` | GPUs per node | Launch script |
| `MP_SIZE` | Model parallel size | Launch script |

Sources: [config/config_blockta_large.json:2-4](), [config/ds_blockta_large.sh:12-16](), [scripts/ds_pretrain_nvidia.sh:5-7]()

### DeepSpeed Configuration

The DeepSpeed configuration file contains settings for optimization and distributed training:

```json
{
  "train_micro_batch_size_per_gpu": 16,
  "gradient_accumulation_steps": 8,
  "fp16": {
    "enabled": true,
    "loss_scale": 0
  },
  "optimizer": {
    "type": "Adam",
    "params": {
      "lr": 0.0004,
      "weight_decay": 0.01,
      "betas": [0.9, 0.98]
    }
  },
  "activation_checkpointing": {
    "partition_activations": false,
    "contiguous_memory_optimization": false
  }
}
```

Sources: [config/config_blockta_large.json]()

### Model Configuration

The model configuration scripts define the architecture and training parameters:

```bash
gpt_options=" \
       --block-lm \
       --task-mask \
       --model-parallel-size ${MP_SIZE} \
       --num-layers 24 \
       --hidden-size 1024 \
       --num-attention-heads 16 \
       --seq-length 512 \
       --max-position-embeddings 512 \
       --train-iters 500000 \
       --lr-decay-style linear \
       --lr-decay-iters 500000 \
       --lr-decay-ratio 0.025 \
       --warmup .06 \
       --checkpoint-activations \
       --deepspeed-activation-checkpointing \
       --fp16 \
"
```

Sources: [config/ds_blockta_large.sh:7-36](), [config/ds_block_large.sh:7-33]()

### Launching the Training Job

The distributed training job is launched using the DeepSpeed command:

```bash
${OPTIONS_NCCL} deepspeed --master_port ${MASTER_PORT} --num_nodes ${NUM_WORKERS} --num_gpus ${NUM_GPUS_PER_WORKER} --hostfile ${HOST_FILE_PATH} pretrain_glm.py ${gpt_options}
```

To start training:

```bash
# Example: Launch pretraining with Block-TA-Large configuration
bash scripts/ds_pretrain_nvidia.sh config/ds_blockta_large.sh
```

Sources: [scripts/ds_pretrain_nvidia.sh:16-19]()

## Performance Optimization

### Learning Rate Scheduling

GLM implements adaptive learning rate scheduling through the `AnnealingLR` class, which supports several decay styles:
- Linear decay
- Cosine decay
- Exponential decay
- Constant learning rate

The learning rate schedule is configured in the model scripts:

```bash
--lr-decay-style linear \
--lr-decay-iters 500000 \
--lr-decay-ratio 0.025 \
--warmup .06 \
```

Sources: [learning_rates.py:22-86](), [config/ds_blockta_large.sh:29-32]()

### Mixed Precision Training

Mixed precision training (FP16) is enabled in both the DeepSpeed configuration and model options:

```json
"fp16": {
  "enabled": true,
  "loss_scale": 0,
  "loss_scale_window": 1000
}
```

```bash
--fp16 \
```

This reduces memory usage and increases training speed by performing some operations in half precision.

Sources: [config/config_blockta_large.json:6-11](), [config/ds_blockta_large.sh:36]()

### Gradient Accumulation and Checkpointing

To optimize memory usage and enable training larger models, GLM employs:

1. **Gradient Accumulation**:
   ```json
   "train_micro_batch_size_per_gpu": 16,
   "gradient_accumulation_steps": 8
   ```
   This allows effective batch size of 128 per GPU with memory usage of batch size 16.

2. **Activation Checkpointing**:
   ```bash
   --checkpoint-activations \
   --deepspeed-activation-checkpointing \
   ```
   Trades computation for memory by recomputing activations during backward pass.

Sources: [config/config_blockta_large.json:2-3](), [config/ds_blockta_large.json:25-26](), [config/ds_blockta_large.json:33-34]()

## Conclusion

The GLM distributed training environment provides a comprehensive system for training large language models at scale. By combining data parallelism, model parallelism, and DeepSpeed optimizations, it enables efficient training of models with billions of parameters across multiple GPUs and compute nodes.

To use this system effectively:
1. Set up the Docker environment with all required dependencies
2. Configure the network for optimal GPU-to-GPU communication
3. Create a proper host file for multi-node training
4. Adjust model and DeepSpeed configurations according to your hardware
5. Launch training using the provided scripts

For specific training tasks like fine-tuning or generation, refer to the corresponding documentation in [Fine-tuning System](#5) and [Generation System](#6).