# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)

</details>



This document provides a technical overview of the ALBERT (A Lite BERT) repository, which implements parameter-efficient variants of the BERT language model architecture. ALBERT reduces parameter count while maintaining or improving performance through techniques like parameter sharing and embedding factorization. This page explains the repository structure, key components, and how they interact.

For specific installation instructions, see [Installation and Requirements](#1.1).

## Repository Purpose

The ALBERT repository provides implementations for:

1. Pre-training ALBERT models on masked language modeling and sentence order prediction tasks
2. Fine-tuning pre-trained models on downstream tasks (GLUE, SQuAD, RACE)
3. Exporting models for deployment (TF-Hub, checkpoints)
4. Configuration and customization of model architecture

Sources: [README.md:47-51](), [README.md:52-56]()

## System Architecture

ALBERT is organized into four primary subsystems with supporting components:

```mermaid
flowchart TD
    subgraph "Core Architecture"
        ModelingSystem["Modeling System (modeling.py)"]
        ConfigSystem["Configuration System"]
    end
    
    subgraph "Training Systems"
        PreTrainingSystem["Pre-training System"]
        FineTuningSystem["Fine-tuning Systems"]
    end
    
    subgraph "Supporting Components"
        TokenizationSystem["Tokenization System (tokenization.py)"]
        OptimizationSystem["Optimization System"]
    end
    
    subgraph "Export System"
        ExportSystem["Model Export System"]
    end
    
    ModelingSystem --- PreTrainingSystem
    ModelingSystem --- FineTuningSystem
    ConfigSystem --- ModelingSystem
    TokenizationSystem --- PreTrainingSystem
    TokenizationSystem --- FineTuningSystem
    OptimizationSystem --- PreTrainingSystem
    OptimizationSystem --- FineTuningSystem
    PreTrainingSystem --> ExportSystem
    FineTuningSystem --> ExportSystem
```

Sources: [README.md:48-51](), [README.md:126-148](), [README.md:150-186](), [README.md:203-269](), [README.md:276-306]()

## Core Model Architecture

The ALBERT model implements three primary parameter-reduction techniques compared to BERT:

1. **Factorized embedding parameterization**: Separates the size of the embedding layer from the size of the hidden layers
2. **Cross-layer parameter sharing**: Shares parameters across transformer layers
3. **Sentence order prediction (SOP)**: Replaces BERT's next sentence prediction with a more challenging sentence order prediction task

```mermaid
flowchart TD
    subgraph "ALBERT Model Architecture"
        Config["AlbertConfig"]
        Model["AlbertModel"]
        
        subgraph "Embedding Layers"
            FactorizedEmbed["Factorized Embedding Layer"]
            PositionEmbed["Position Embedding"]
            SegmentEmbed["Segment Embedding"]
        end
        
        subgraph "Encoder Layers"
            SharedEncoder["Shared Transformer Encoder"]
            Attention["Self-Attention Mechanism"]
            FFN["Feed-Forward Network"]
        end
        
        subgraph "Task Heads"
            MLMHead["Masked LM Head"]
            SOPHead["Sentence Order Prediction Head"]
        end
    end
    
    Config --> Model
    Model --> FactorizedEmbed
    Model --> SharedEncoder
    FactorizedEmbed --> SharedEncoder
    PositionEmbed --> FactorizedEmbed
    SegmentEmbed --> FactorizedEmbed
    SharedEncoder --> Attention
    SharedEncoder --> FFN
    SharedEncoder --> MLMHead
    SharedEncoder --> SOPHead
```

The key architectural difference from BERT is that ALBERT significantly reduces parameter count while maintaining model expressiveness through parameter sharing and embedding factorization.

Sources: [README.md:47-51]()

## Training Pipeline

The training pipeline consists of two main phases: pre-training and fine-tuning.

### Pre-training

Pre-training uses the `run_pretraining.py` script with two self-supervised tasks:
- **Masked Language Modeling (MLM)**: Predicting masked tokens in a sequence
- **Sentence Order Prediction (SOP)**: Determining if two segments are in the correct order

```mermaid
flowchart LR
    RawText["Raw Text Corpus"] --> DataGen["create_pretraining_data.py"]
    DataGen --> TFRecords["TFRecord Files"]
    TFRecords --> RunPretraining["run_pretraining.py"]
    Config["AlbertConfig"] --> RunPretraining
    Tokenizer["FullTokenizer"] --> DataGen
    Optimizer["LAMB/AdamW Optimizer"] --> RunPretraining
    RunPretraining --> PretrainedModel["Pre-trained Model Checkpoint"]
```

Sources: [README.md:126-148]()

### Fine-tuning

Fine-tuning adapts pre-trained models to downstream tasks through task-specific scripts:

```mermaid
flowchart TD
    PretrainedModel["Pre-trained Model Checkpoint"] --> GLUEFinetuning["run_classifier.py"]
    PretrainedModel --> SQuADFinetuning["run_squad_v1.py/run_squad_v2.py"]
    PretrainedModel --> RACEFinetuning["run_race.py"]
    
    GLUEFinetuning --> GLUEClassifiers["GLUE Task Classifiers"]
    SQuADFinetuning --> QAModel["Question Answering Model"]
    RACEFinetuning --> MCModel["Multiple Choice Model"]
```

Sources: [README.md:150-186](), [README.md:203-269](), [README.md:276-299]()

## Tokenization System

The tokenization system handles text preprocessing for both pre-training and fine-tuning:

```mermaid
flowchart LR
    subgraph "Tokenization System"
        FullTokenizer["FullTokenizer"]
        BasicTokenizer["BasicTokenizer"]
        WordpieceTokenizer["WordpieceTokenizer"]
        SPMTokenizer["SentencePieceTokenizer"]
    end
    
    FullTokenizer --> BasicTokenizer
    FullTokenizer --> WordpieceTokenizer
    FullTokenizer --> SPMTokenizer
    
    BasicTokenizer --> TextCleaning["Text Cleaning"]
    WordpieceTokenizer --> Subwords["Subword Tokenization"]
    SPMTokenizer --> SPMModel["SentencePiece Model"]
    
    RawText["Raw Text"] --> FullTokenizer
    FullTokenizer --> ProcessedTokens["Processed Tokens"]
    ProcessedTokens --> InputIds["Input IDs"]
    ProcessedTokens --> InputMask["Input Mask"]  
    ProcessedTokens --> SegmentIds["Segment IDs"]
```

ALBERT supports both WordPiece tokenization and SentencePiece tokenization for handling subword units.

Sources: [README.md:307-319]()

## Model Configuration and Sizes

ALBERT comes in multiple configurations, each with different parameter counts:

| Model | Parameters | Parameter Reduction Techniques |
|-------|------------|--------------------------------|
| Base  | 12M | Factorized embedding, shared parameters |
| Large | 18M | Factorized embedding, shared parameters |
| XLarge | 60M | Factorized embedding, shared parameters |
| XXLarge | 235M | Factorized embedding, shared parameters |

All models are available as downloadable checkpoints or through TF-Hub modules.

Sources: [README.md:92-121](), [README.md:24-28]()

## Export System

The export system provides mechanisms to export trained models:

```mermaid
flowchart TD
    PretrainedModel["Pre-trained/Fine-tuned Model"] --> TFHubExport["export_to_tfhub.py"]
    PretrainedModel --> CheckpointExport["export_checkpoints.py"]
    
    TFHubExport --> TFHubModule["TF-Hub Module"]
    CheckpointExport --> SavedModel["SavedModel/Checkpoints"]
    
    TFHubModule --> TokensSignature["tokens Signature"]
    TFHubModule --> MLMSignature["mlm Signature"]
    TFHubModule --> SOPSignature["sop Signature"]
```

Exported models can be loaded via TF-Hub or directly from checkpoints for inference or further fine-tuning.

Sources: [README.md:92-121]()

## Usage Example

Using a pre-trained ALBERT model from TF-Hub:

```python
albert_module = hub.Module("https://tfhub.dev/google/albert_base/1", 
                         trainable=True)
albert_inputs = dict(
    input_ids=input_ids,
    input_mask=input_mask,
    segment_ids=segment_ids)
albert_outputs = albert_module(
    inputs=albert_inputs,
    signature="tokens",
    as_dict=True)

# Access the pooled output for classification tasks
output_layer = albert_outputs["pooled_output"]
```

Sources: [README.md:101-121]()

## Task Support

ALBERT supports multiple NLP tasks:

| Task Category | Specific Tasks | Script |
|---------------|---------------|--------|
| GLUE Classification | MNLI, QQP, QNLI, SST-2, CoLA, STS-B, MRPC, RTE | run_classifier.py |
| Question Answering | SQuAD v1.1, SQuAD v2.0 | run_squad_v1.py, run_squad_v2.py |
| Reading Comprehension | RACE | run_race.py |

Sources: [README.md:65-90](), [README.md:150-186](), [README.md:203-269](), [README.md:276-299]()

For detailed instructions on pre-training, fine-tuning, and working with specific tasks, see the task-specific pages in this wiki.

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [requirements.txt](requirements.txt)

</details>



This document explains how to set up the ALBERT codebase along with its dependencies. It provides instructions for installing the necessary software, configuring different hardware environments, and accessing pre-trained models. For information about the ALBERT model architecture, see [ALBERT Model Architecture](#2).

## System Requirements

ALBERT can be run on different hardware configurations depending on your needs.

```mermaid
flowchart LR
    subgraph "Hardware Options"
        CPU["CPU Environment"]
        GPU["GPU Environment"]
        TPU["TPU Environment"]
    end
    
    CPU --> Training["Training\n(Small-scale only)"]
    CPU --> Inference["Inference"]
    
    GPU --> GTraining["Training\n(Medium-scale)"]
    GPU --> GInference["Inference\n(Accelerated)"]
    
    TPU --> TTraining["Pre-training\n& Large-scale\nFine-tuning"]
    TPU --> TInference["Batch Inference\n(High performance)"]
```

| Hardware | Recommended For | Notes |
|----------|-----------------|-------|
| CPU | Development, small experiments, inference | Limited performance for training |
| GPU | Fine-tuning, medium-scale training | NVIDIA GPU with CUDA support required |
| TPU | Pre-training, large-scale fine-tuning | Available through Google Cloud or Colab |

Sources: [README.md:126-148](), [albert_glue_fine_tuning_tutorial.ipynb:111-117]()

## Software Dependencies

ALBERT requires the following dependencies:

```mermaid
graph TD
    subgraph "ALBERT Dependencies"
        TF["tensorflow==1.15.2"]
        TFHUB["tensorflow_hub==0.7"]
        SP["sentencepiece"]
        CUDA["CUDA & cuDNN (GPU only)"]
        TPULib["TPU libraries (TPU only)"]
    end
    
    TF --> RunPretraining["run_pretraining.py"]
    TF --> RunClassifier["run_classifier.py"]
    TF --> RunSquad["run_squad_v*.py"]
    TF --> RunRace["run_race.py"]
    
    TFHUB --> AlbertModule["ALBERT TF-Hub Module"]
    SP --> Tokenization["tokenization.py"]
```

The dependencies are listed in the requirements.txt file:

| Package | Version | Purpose |
|---------|---------|---------|
| tensorflow | 1.15.2 | Core framework (CPU version) |
| tensorflow-gpu | 1.15 | GPU acceleration (optional) |
| tensorflow_hub | 0.7 | Loading pre-trained models |
| sentencepiece | latest | Tokenization |

Sources: [requirements.txt:1-6]()

## Installation

### Basic Installation

1. Clone the repository:
```bash
git clone https://github.com/google-research/albert.git
cd albert
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

For GPU support, uncomment the tensorflow-gpu line in requirements.txt before installation or install it separately:
```bash
pip install tensorflow-gpu==1.15
```

Sources: [README.md:131-132](), [requirements.txt:1-6]()

### Environment Setup

#### CPU Setup

The default installation works for CPU usage without additional configuration.

#### GPU Setup

1. Install compatible NVIDIA GPU drivers
2. Install CUDA toolkit and cuDNN compatible with TensorFlow 1.15
3. Install the GPU version of TensorFlow as mentioned above

#### TPU Setup

##### Using Google Colab

The repository includes a tutorial notebook for TPU usage:

1. Open the [ALBERT tutorial notebook](https://github.com/google-research/albert/blob/master/albert_glue_fine_tuning_tutorial.ipynb)
2. Select TPU as the hardware accelerator (Runtime > Change runtime type)
3. Create a Google Cloud Storage bucket for model checkpoints
4. Run the authentication cells to set up access to your GCS bucket

```python
import os
import tensorflow as tf

# Verify TPU connection
assert "COLAB_TPU_ADDR" in os.environ, "ERROR: Not connected to a TPU runtime"
TPU_ADDRESS = "grpc://" + os.environ["COLAB_TPU_ADDR"]

# Authenticate for GCS access
from google.colab import auth
auth.authenticate_user()
```

##### Using Cloud TPU Directly

1. Follow the [Google Cloud TPU quickstart](https://cloud.google.com/tpu/docs/quickstart)
2. Create a Cloud Storage bucket for checkpoints and data
3. Set appropriate environment variables for your scripts:
```bash
export TPU_NAME=your-tpu-name
export BUCKET=your-bucket-name
```

Sources: [albert_glue_fine_tuning_tutorial.ipynb:126-168](), [README.md:126-148]()

## Pre-trained Models

ALBERT provides pre-trained models in two formats: downloadable checkpoints and TF-Hub modules.

### Model Checkpoints

Pre-trained model checkpoints are available as tar files:

| Model | Parameters | Download | Description |
|-------|------------|----------|-------------|
| Base v2 | 12M | [Tar file](https://storage.googleapis.com/albert_models/albert_base_v2.tar.gz) | 12 encoder layers |
| Large v2 | 18M | [Tar file](https://storage.googleapis.com/albert_models/albert_large_v2.tar.gz) | 24 encoder layers |
| XLarge v2 | 60M | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_v2.tar.gz) | 24 encoder layers, larger hidden size |
| XXLarge v2 | 235M | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_v2.tar.gz) | 12 encoder layers, much larger hidden size |

Chinese models are also available as listed in the README.

Sources: [README.md:16-27](), [README.md:92-99]()

### TF-Hub Modules

The same pre-trained models are available as TF-Hub modules:

| Model | TF-Hub URL |
|-------|------------|
| Base v2 | https://tfhub.dev/google/albert_base/3 |
| Large v2 | https://tfhub.dev/google/albert_large/3 |
| XLarge v2 | https://tfhub.dev/google/albert_xlarge/3 |
| XXLarge v2 | https://tfhub.dev/google/albert_xxlarge/3 |

Example usage of TF-Hub modules:

```python
import tensorflow_hub as hub

tags = set()
if is_training:
  tags.add("train")
albert_module = hub.Module("https://tfhub.dev/google/albert_base/3", tags=tags,
                         trainable=True)
albert_inputs = dict(
    input_ids=input_ids,
    input_mask=input_mask,
    segment_ids=segment_ids)
albert_outputs = albert_module(
    inputs=albert_inputs,
    signature="tokens",
    as_dict=True)

# Use the token-level or pooled output
output_layer = albert_outputs["pooled_output"]
```

Sources: [README.md:94-121]()

## Tokenization and SentencePiece Models

ALBERT uses SentencePiece for tokenization. The SentencePiece model file (`30k-clean.model`) is included in the pre-trained model tar files or can be found in the assets folder of the TF-Hub module.

```mermaid
flowchart TD
    subgraph "Tokenization System"
        direction LR
        RawText["Raw Text"] --> SPM["SentencePiece Model\n(30k-clean.model)"]
        SPM --> Tokens["Tokenized Input"]
        Tokens --> ALBERT["ALBERT Model"]
    end
    
    subgraph "SentencePiece Options"
        TarFile["From tar file\n(extract manually)"]
        TFHub["From TF-Hub\n('from_tf_hub' option)"]
    end
    
    TarFile --> SPM
    TFHub --> SPM
```

When fine-tuning from checkpoints, provide the path to the SentencePiece model file:

```bash
--spm_model_file=/path/to/30k-clean.model
```

When using TF-Hub modules, you can simply specify:

```bash
--spm_model_file=from_tf_hub
```

Sources: [README.md:188-190](), [README.md:307-319]()

## Troubleshooting

Common issues and their solutions:

1. **TensorFlow version conflicts**:
   - Error: "No module named 'tensorflow'" or version mismatch
   - Solution: Run `pip install --upgrade pip` before installing TensorFlow 1.15.2 as mentioned in [requirements.txt:1]()

2. **Missing SentencePiece model**:
   - Error: "Failed to open file: 30k-clean.model"
   - Solution: Extract the model from the tar file or use "from_tf_hub" when using TF-Hub modules

3. **TPU connection issues**:
   - Error: "TPU not found" or "Cannot connect to TPU"
   - Solution: Ensure proper authentication and environment setup as shown in the Colab tutorial

4. **Out of memory errors**:
   - Error: OOM (Out of Memory) when fine-tuning larger models
   - Solution: Reduce batch size, sequence length, or use a smaller model variant

Sources: [README.md:10-11](), [albert_glue_fine_tuning_tutorial.ipynb:151-165]()

For detailed instructions on running pre-training and fine-tuning tasks, refer to the [Pre-training Pipeline](#3) and [Fine-tuning Systems](#4) sections.

---

# Page: ALBERT Model Architecture

# ALBERT Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [modeling.py](modeling.py)
- [modeling_test.py](modeling_test.py)

</details>



## Purpose and Scope

This document describes the architecture of ALBERT (A Lite BERT), focusing on its core components and parameter-reduction techniques. ALBERT is a variant of BERT that achieves better parameter efficiency while maintaining or improving performance. This page covers the internal model architecture - for information about fine-tuning ALBERT on downstream tasks, see [Fine-tuning Systems](#4), and for pre-training, see [Pre-training Pipeline](#3).

## Introduction to ALBERT

ALBERT is a transformer-based neural network architecture that modifies BERT to address parameter inefficiency. It introduces two key parameter-reduction techniques:

1. **Factorized Embedding Parameterization**: Separates the size of the embedding layer from the hidden layer
2. **Cross-layer Parameter Sharing**: Shares parameters across layers to reduce model size

These techniques allow ALBERT to scale to larger configurations while using fewer parameters than the original BERT model.

Sources: [README.md:48-51](), [modeling.py:15-18]()

## High-Level Architecture Overview

```mermaid
flowchart TD
    Input["Input Tokens"] --> Embeddings["Embedding Layer"]
    Embeddings --> Encoder["Transformer Encoder"]
    Encoder --> Pooler["Pooler Layer"]
    
    subgraph "AlbertModel Class"
        Embeddings
        Encoder
        Pooler
    end
    
    Embeddings -.- E_desc["Factorized Embedding Layer
    (embedding_size < hidden_size)"]
    
    Encoder -.- T_desc["Transformer with
    Parameter Sharing"]

    Input --> id1["input_ids"]
    Input --> id2["input_mask (optional)"]
    Input --> id3["token_type_ids (optional)"]
    
    Pooler --> op1["sequence_output"]
    Pooler --> op2["pooled_output"]
```

The ALBERT model consists of three main components:
1. **Embedding Layer**: Converts input tokens into vector representations
2. **Transformer Encoder**: Processes the embeddings through multiple transformer layers
3. **Pooler Layer**: Produces final representations for downstream tasks

Sources: [modeling.py:128-296]()

## Configuration System

ALBERT's architecture is controlled by `AlbertConfig`, which defines all hyperparameters for the model:

```mermaid
classDiagram
    class AlbertConfig {
        +int vocab_size
        +int embedding_size
        +int hidden_size
        +int num_hidden_layers
        +int num_hidden_groups
        +int num_attention_heads
        +int intermediate_size
        +int inner_group_num
        +string hidden_act
        +float hidden_dropout_prob
        +float attention_probs_dropout_prob
        +int max_position_embeddings
        +int type_vocab_size
        +float initializer_range
        +from_dict()
        +from_json_file()
        +to_dict()
        +to_json_string()
    }
```

The default configuration matches the `albert_xxlarge` model. The config determines all aspects of model behavior, from embedding dimensionality to the number of attention heads.

ALBERT offers four standard model sizes with pre-trained weights:

| Model | Hidden Size | Embedding Size | Layers | Parameters |
|-------|------------|---------------|--------|------------|
| Base  | 768        | 128           | 12     | 12M        |
| Large | 1024       | 128           | 24     | 18M        |
| xLarge| 2048       | 128           | 24     | 60M        |
| xxLarge| 4096      | 128           | 12     | 235M       |

Sources: [modeling.py:36-125](), [README.md:92-99]()

## Parameter-Reduction Techniques

### Factorized Embedding Parameterization

```mermaid
flowchart LR
    subgraph "BERT Embedding"
        B_Input["Input IDs"] --> B_Embed["Word Embeddings
        (size = hidden_size)"]
    end
    
    subgraph "ALBERT Embedding"
        A_Input["Input IDs"] --> A_Embed["Word Embeddings
        (size = embedding_size)"]
        A_Embed --> A_Project["Project to hidden_size
        via transformer"]
    end
```

Unlike BERT, which uses the same size for both embedding and hidden dimensions, ALBERT factorizes the embedding parameters by:

1. Using a smaller embedding size (`embedding_size`, e.g., 128)
2. Projecting to a larger hidden dimension (`hidden_size`, e.g., 768-4096)

This significantly reduces parameters since vocabulary embeddings are typically large (30K+ words).

In the code, this is implemented in the `embedding_lookup` function and the transformer's initial input mapping.

Sources: [modeling.py:480-525](), [modeling.py:1083-1086]()

### Cross-Layer Parameter Sharing

```mermaid
flowchart TD
    subgraph "BERT Transformer"
        B_Input["Input"] --> B_L1["Layer 1
        (Unique Parameters)"]
        B_L1 --> B_L2["Layer 2
        (Unique Parameters)"]
        B_L2 --> B_L3["..."]
        B_L3 --> B_L12["Layer 12
        (Unique Parameters)"]
    end
    
    subgraph "ALBERT Transformer"
        A_Input["Input"] --> A_G1["Group 1
        (Shared Parameters)"]
        A_G1 --> A_G1_1["Layer 1.1"]
        A_G1 --> A_G1_2["Layer 1.2"]
        A_G1 --> A_G1_3["..."]
        
        A_G1_3 --> A_G2["Group 2
        (Shared Parameters)"]
        A_G2 --> A_G2_1["Layer 2.1"]
        A_G2 --> A_G2_2["Layer 2.2"]
        A_G2 --> A_G2_3["..."]
    end
```

ALBERT shares parameters across layers to further reduce model size. This sharing is controlled by:

1. `num_hidden_groups`: Number of groups for hidden layers; parameters within a group are shared
2. `inner_group_num`: Number of inner repetitions of attention and feed-forward networks in each group

When `num_hidden_groups = 1`, all layers share the same parameters. When `num_hidden_groups = num_hidden_layers`, no parameter sharing occurs (like BERT).

Sources: [modeling.py:1018-1114](), [modeling.py:1091-1110]()

## Core Components

### Embedding Layer

```mermaid
flowchart TD
    I_ids["input_ids"] --> WordEmbed["word_embeddings
    (vocab_size × embedding_size)"]
    
    I_type["token_type_ids"] --> TypeEmbed["token_type_embeddings
    (type_vocab_size × hidden_size)"]
    
    position --> PosEmbed["position_embeddings
    (max_position_embeddings × hidden_size)"]
    
    WordEmbed --> WordEmbedOut["word_embedding_output
    (batch_size × seq_length × embedding_size)"]
    
    WordEmbedOut --> Encoder["transformer_model()"]
    TypeEmbed --> Add("+")
    PosEmbed --> Add
    
    Add --> LayerNorm["layer_norm()"] --> Dropout["dropout()"] --> EmbedOut["embedding_output"]
    
    EmbedOut --> Encoder
```

The embedding layer consists of three components:

1. **Word Embeddings**: Maps token IDs to vectors of size `embedding_size` (smaller than `hidden_size`)
2. **Position Embeddings**: Adds position information (up to `max_position_embeddings`, default 512)
3. **Token Type Embeddings**: Distinguishes between different segments (e.g., question vs answer)

The word embeddings are factorized (smaller dimension), while position and token type embeddings match the hidden size.

Sources: [modeling.py:195-220](), [modeling.py:480-525](), [modeling.py:528-628]()

### Transformer Encoder

```mermaid
flowchart TD
    Input["embedding_output"] --> Map["Map to hidden_size
    (if embedding_size != hidden_size)"]
    
    Map --> L1["Layer Group 1"]
    L1 --> L2["Layer Group 2"]
    L2 --> Ldots["..."]
    Ldots --> LN["Layer Group N"]
    
    subgraph "attention_ffn_block()"
        A_Input["Layer Input"] --> SelfAttention["Self-Attention"]
        SelfAttention --> Add1(("+"))
        A_Input --> Add1
        Add1 --> LN1["Layer Norm"]
        
        LN1 --> FFN["Feed-Forward Network"]
        FFN --> Add2(("+"))
        LN1 --> Add2
        Add2 --> LN2["Layer Norm"]
        LN2 --> A_Output["Layer Output"]
    end
    
    LN --> Output["all_encoder_layers"]
```

The transformer encoder consists of multiple layer groups, each containing:

1. **Multi-head Self-Attention**: Processes each token in context of all other tokens
2. **Feed-Forward Network**: Applies non-linear transformations to the attention outputs
3. **Residual Connections and Layer Normalization**: Stabilizes training

Parameters are shared within each group according to the `num_hidden_groups` and `inner_group_num` configuration.

Sources: [modeling.py:934-1015](), [modeling.py:1018-1114]()

### Self-Attention Mechanism

```mermaid
flowchart TD
    Input["from_tensor / to_tensor"] --> Query["Query Projection
    dense_layer_3d()"]
    Input --> Key["Key Projection
    dense_layer_3d()"]
    Input --> Value["Value Projection
    dense_layer_3d()"]
    
    Query --> Reshape["Reshape to
    [batch, heads, seq_len, head_size]"]
    Key --> Reshape
    Value --> Reshape
    
    Reshape --> Attention["dot_product_attention()
    Q·K^T / sqrt(d_k)"]
    
    Mask["attention_mask"] --> Attention
    
    Attention --> AttOutput["Attention Output"]
    AttOutput --> Project["Project to hidden_size
    dense_layer_3d_proj()"]
    
    Project --> Output["attention_output"]
```

The self-attention mechanism follows the standard transformer approach:

1. Project inputs to query, key, and value vectors
2. Compute scaled dot-product attention scores
3. Apply attention mask if provided
4. Apply softmax and dropout
5. Multiply attention weights with value vectors
6. Project back to hidden dimension

ALBERT uses `num_attention_heads` separate attention heads, each with dimension `hidden_size / num_attention_heads`.

Sources: [modeling.py:790-833](), [modeling.py:837-931]()

### Pooler Layer

```mermaid
flowchart LR
    SeqOutput["sequence_output
    [batch_size, seq_length, hidden_size]"] --> FirstToken["Extract First Token
    (CLS token)"]
    
    FirstToken --> Dense["Dense Layer
    tf.layers.dense()"]
    
    Dense --> Tanh["tanh Activation"] --> PooledOutput["pooled_output
    [batch_size, hidden_size]"]
```

The pooler layer processes the final hidden state of the first token (the [CLS] token) to create a fixed-size representation of the entire input sequence:

1. Extract the first token's vector from the sequence output
2. Apply a dense layer with tanh activation
3. Output the result as the pooled representation

This pooled output is typically used for classification tasks.

Sources: [modeling.py:247-255]()

## Initialization and Interaction

```mermaid
sequenceDiagram
    participant Client
    participant AlbertConfig
    participant AlbertModel
    participant Embedding
    participant Transformer
    participant Pooler
    
    Client->>AlbertConfig: Create config
    Client->>AlbertModel: Create model with config
    AlbertModel->>Embedding: Initialize embedding layers
    Embedding->>AlbertModel: Return embedding_output
    AlbertModel->>Transformer: Process embeddings
    Transformer->>AlbertModel: Return sequence_output
    AlbertModel->>Pooler: Process first token
    Pooler->>AlbertModel: Return pooled_output
    AlbertModel->>Client: Return representations
```

A typical usage flow:

1. Create an `AlbertConfig` instance with desired hyperparameters
2. Instantiate `AlbertModel` with the config and input tensors
3. Retrieve the outputs using getter methods:
   - `get_embedding_output()`: Returns the embedding layer output
   - `get_sequence_output()`: Returns the final encoder layer output
   - `get_pooled_output()`: Returns the pooled representation
   - `get_all_encoder_layers()`: Returns outputs from all encoder layers

Sources: [modeling.py:152-296](), [modeling_test.py:75-117]()

## Available Model Sizes and Performance Characteristics

ALBERT comes in four standard sizes with different computational and memory requirements:

| Model | Parameter Count | Notes |
|-------|----------------|-------|
| base  | 12M | Good balance of size and performance |
| large | 18M | Stronger performance with minimal parameter increase |
| xlarge | 60M | Much stronger performance with moderate parameter increase |
| xxlarge | 235M | Best performance, significant computational requirements |

Despite having fewer parameters than comparable BERT models, ALBERT often achieves better results on benchmarks like GLUE, SQuAD, and RACE due to its more efficient architecture.

Sources: [README.md:67-89]()

## Implementation Notes

- ALBERT uses TensorFlow for implementation, with support for both TPU and GPU training
- The implementation supports optional use of einsum operations for more efficient matrix operations
- Dropout is applied only during training (controlled by the `is_training` flag)
- The model supports TF-Hub loading via module handles

Sources: [modeling.py:152-184](), [README.md:100-121]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tokenization.py](tokenization.py)
- [tokenization_test.py](tokenization_test.py)

</details>



This document details the tokenization systems used in ALBERT. Tokenization is the process of converting raw text into token sequences that can be processed by neural language models. ALBERT supports two main tokenization approaches: WordPiece and SentencePiece. This page explains how these systems are implemented, their usage, and how they integrate with the rest of the ALBERT architecture.

## 1. Tokenization System Overview

Tokenization serves as the critical first step in ALBERT's text processing pipeline. The raw text must be converted into tokens that the model can understand before being processed by the embedding layer and transformer encoder.

### Tokenization Architecture

```mermaid
graph TD
    subgraph TokenizationSystem ["Tokenization System (tokenization.py)"]
        FT["FullTokenizer"] --> SPMPath["SentencePiece Mode"]
        FT --> WPPath["WordPiece Mode"]
        
        WPPath --> BT["BasicTokenizer"]
        WPPath --> WT["WordpieceTokenizer"]
        
        BT --> Clean["Text Cleaning"]
        BT --> Split["Punctuation Splitting"]
        BT --> Lower["Lowercasing"]
        BT --> ChineseChar["Chinese Character Handling"]
        
        WT --> Subwords["Subword Tokenization"]
    end
    
    RawText["Raw Text"] --> FT
    FT --> Tokens["Tokens"]
    Tokens --> ConvertIDs["Token to ID Conversion"]
    ConvertIDs --> IDs["Token IDs"]
    IDs --> AlbertModel["ALBERT Model Input"]
```

Sources: [tokenization.py:179-247]()

The tokenization system in ALBERT is implemented in the `tokenization.py` file and consists of three main components:

1. **FullTokenizer**: Main class that orchestrates the entire tokenization process
2. **BasicTokenizer**: Handles initial text cleaning and splitting
3. **WordpieceTokenizer**: Implements subword tokenization for the WordPiece approach

ALBERT also supports SentencePiece tokenization as an alternative to WordPiece.

## 2. FullTokenizer

The `FullTokenizer` class is the primary entry point for tokenization in ALBERT.

```mermaid
graph TD
    FT["FullTokenizer"] --> Init["__init__\n(vocab_file, do_lower_case, spm_model_file)"]
    FT --> Tokenize["tokenize(text)"]
    FT --> ConvT2I["convert_tokens_to_ids(tokens)"]
    FT --> ConvI2T["convert_ids_to_tokens(ids)"]
    
    Init --> LoadVocab["Load vocabulary"]
    Init --> LoadSPM["Load SentencePiece model\n(if provided)"]
    
    ClassMethods["Class Methods"] --> FromScratch["from_scratch()"]
    ClassMethods --> FromHub["from_hub_module()"]
    
    FromHub --> HubModule["Load from TF-Hub module"]
    
    Tokenize --> SPCheck["Check for SentencePiece model"]
    SPCheck -->|"If SP model"| SPTokenize["SentencePiece tokenization"]
    SPCheck -->|"If WordPiece"| WPTokenize["WordPiece tokenization"]
    
    WPTokenize --> BasicTok["Call BasicTokenizer"]
    WPTokenize --> WordpieceTok["Call WordpieceTokenizer"]
```

Sources: [tokenization.py:179-247]()

### Key Features

- **Dual Tokenization Approaches**: Supports both WordPiece and SentencePiece
- **Creation Methods**: Can be created directly or from a TF-Hub module
- **Token/ID Conversion**: Handles conversion between tokens and token IDs

### Initialization

The `FullTokenizer` can be initialized in several ways:

1. **From vocabulary file** (WordPiece):
   ```python
   tokenizer = FullTokenizer(vocab_file="vocab.txt", do_lower_case=True)
   ```

2. **From SentencePiece model**:
   ```python
   tokenizer = FullTokenizer(spm_model_file="spm.model")
   ```

3. **From TF-Hub module**:
   ```python
   tokenizer = FullTokenizer.from_hub_module(hub_module="albert_module")
   ```

Sources: [tokenization.py:179-221]()

## 3. WordPiece Tokenization

When using WordPiece tokenization, ALBERT employs a two-step process:

### Tokenization Flow

```mermaid
sequenceDiagram
    participant Text as "Raw Text"
    participant FT as "FullTokenizer"
    participant BT as "BasicTokenizer"
    participant WT as "WordpieceTokenizer"
    
    Text->>FT: tokenize("UNwantéd,running")
    FT->>BT: tokenize(text)
    BT->>BT: Convert to Unicode
    BT->>BT: Clean text (remove invalid chars)
    BT->>BT: Tokenize Chinese chars (if any)
    BT->>BT: Split on whitespace
    
    loop For each token
        BT->>BT: Lowercase (if do_lower_case)
        BT->>BT: Strip accents (if do_lower_case)
        BT->>BT: Split on punctuation
    end
    
    BT->>FT: ["un", "want", "ed", ",", "running"]
    
    loop For each basic token
        FT->>WT: tokenize(token)
        WT->>WT: Greedy longest-match-first algorithm
        WT->>FT: WordPiece tokens
    end
    
    FT->>Text: ["un", "##want", "##ed", ",", "runn", "##ing"]
```

Sources: [tokenization.py:223-232](), [tokenization.py:250-364](), [tokenization.py:365-424]()

### BasicTokenizer

The `BasicTokenizer` class handles initial text processing:

1. **Text cleaning**: Removes invalid characters and normalizes whitespace
2. **Chinese character handling**: Adds spaces around Chinese characters
3. **Punctuation splitting**: Separates punctuation marks into distinct tokens
4. **Lowercasing and accent stripping**: Optionally converts text to lowercase and removes accents

Sources: [tokenization.py:250-364]()

### WordpieceTokenizer

The `WordpieceTokenizer` class implements the WordPiece algorithm:

1. Takes output from `BasicTokenizer` and further splits words into subwords
2. Uses a greedy longest-match-first algorithm
3. Prefixes continuation subwords with `##`
4. Replaces unknown tokens with `[UNK]`

Example:
- Input: "unaffable"
- Output: ["un", "##aff", "##able"]

Sources: [tokenization.py:365-424]()

## 4. SentencePiece Tokenization

When using SentencePiece tokenization, ALBERT directly utilizes the SentencePiece model:

### SentencePiece Process

```mermaid
graph TD
    RawText["Raw Text"] --> Preprocess["preprocess_text()"]
    Preprocess --> EncodePieces["encode_pieces(sp_model, text)"]
    EncodePieces --> SPTokens["SentencePiece Tokens"]
    SPTokens --> EncodeIds["encode_ids(sp_model, text)"]
    EncodeIds --> TokenIDs["Token IDs"]
```

Sources: [tokenization.py:33-94](), [tokenization.py:224-225]()

### Key Features

- **Language Agnostic**: Works well across multiple languages without special handling
- **Character-level processing**: Treats input as raw Unicode without assumptions about word boundaries
- **Whitespace handling**: The "▁" (U+2581) character is used to mark the beginning of words

The SentencePiece integration in ALBERT:
1. Loads a pre-trained SentencePiece model
2. Uses it for both tokenization and token-to-ID conversion
3. Applies special handling for specific cases (e.g., numbers with commas)

Sources: [tokenization.py:182-190]()

## 5. Token-to-ID Conversion

After tokenization, tokens need to be converted to numeric IDs for the model to process:

### Conversion Process

```mermaid
graph TD
    Tokens["Tokens"] --> ConvertFunc["convert_tokens_to_ids()"]
    
    ConvertFunc -->|"SentencePiece"| SPConvert["sp_model.PieceToId()"]
    ConvertFunc -->|"WordPiece"| WPConvert["convert_by_vocab(vocab, tokens)"]
    
    SPConvert --> IDs["Token IDs"]
    WPConvert --> IDs
```

Sources: [tokenization.py:162-167](), [tokenization.py:234-247]()

The conversion process is handled differently based on the tokenization approach:

1. **WordPiece**: Uses a vocabulary dictionary mapping tokens to IDs
2. **SentencePiece**: Uses the SentencePiece model's built-in conversion methods

## 6. Usage Examples

### WordPiece Example

```python
from albert import tokenization

# Initialize tokenizer with vocabulary file
tokenizer = tokenization.FullTokenizer(
    vocab_file="vocab.txt", 
    do_lower_case=True
)

# Tokenize text
text = "UNwantéd,running"
tokens = tokenizer.tokenize(text)
# Result: ["un", "##want", "##ed", ",", "runn", "##ing"]

# Convert to IDs
ids = tokenizer.convert_tokens_to_ids(tokens)
# Result: [7, 4, 5, 10, 8, 9] (example IDs)
```

Sources: [tokenization_test.py:27-48]()

### SentencePiece Example

```python
from albert import tokenization

# Initialize tokenizer with SentencePiece model
tokenizer = tokenization.FullTokenizer(
    vocab_file=None,
    do_lower_case=True,
    spm_model_file="spm.model"
)

# Tokenize text
text = "Hello world!"
tokens = tokenizer.tokenize(text)
# Result might be: ["▁Hello", "▁world", "!"]

# Convert to IDs
ids = tokenizer.convert_tokens_to_ids(tokens)
```

Sources: [tokenization.py:53-94](), [tokenization.py:182-190]()

## 7. Special Token Handling

ALBERT's tokenization handles several special cases:

### Character Classifications

The tokenization system includes helper functions to classify characters:

1. **Whitespace**: Identified by `_is_whitespace()` [tokenization.py:427-436]()
2. **Control characters**: Identified by `_is_control()` [tokenization.py:439-448]()
3. **Punctuation**: Identified by `_is_punctuation()` [tokenization.py:451-464]()
4. **Chinese characters**: Identified by `_is_chinese_char()` [tokenization.py:329-349]()

### Handling of Unicode and Python Versions

The tokenization system includes utilities to handle text encoding across Python versions:

1. `convert_to_unicode()`: Ensures text is in Unicode format [tokenization.py:97-114]()
2. `printable_text()`: Ensures text is in a format suitable for printing [tokenization.py:117-137]()

These functions help maintain compatibility across Python 2 and Python 3.

## 8. Integration with ALBERT Model

The tokenization system is a critical component in the ALBERT pipeline:

```mermaid
graph LR
    RawText["Raw Text"] --> Tokenizer["FullTokenizer"]
    Tokenizer --> TokenIDs["Token IDs"]
    
    TokenIDs --> InputFeatures["Input Features"]
    InputFeatures --> ModelInput["ALBERT Model Input"]
    
    ModelInput --> InputLayer["Input Layer"]
    InputLayer --> Embedding["Embedding Layer"]
    Embedding --> Transformer["Transformer Layers"]
```

Sources: [tokenization.py:179-247]()

The token IDs produced by the tokenization system are used to:

1. Create input features for the model
2. Look up embeddings in the embedding layer
3. Support special tokens like `[CLS]`, `[SEP]`, and `[UNK]`

The tokenization approach directly impacts model performance, as it determines how words are broken down and represented to the model.

## 9. Summary

ALBERT's tokenization system provides flexible options for text preprocessing with both WordPiece and SentencePiece approaches. The system handles multilingual text, special characters, and efficient token-to-ID conversion, serving as the critical first step in ALBERT's natural language processing pipeline.

Key classes to understand:
- `FullTokenizer`: The main entry point for tokenization [tokenization.py:179-247]()
- `BasicTokenizer`: Handles basic text processing [tokenization.py:250-364]()
- `WordpieceTokenizer`: Implements WordPiece algorithm [tokenization.py:365-424]()

The tokenization system's design allows it to be used seamlessly with both pre-training and fine-tuning workflows within the ALBERT architecture.

---

# Page: Pre-training Pipeline

# Pre-training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [run_pretraining.py](run_pretraining.py)
- [run_pretraining_test.py](run_pretraining_test.py)

</details>



This document describes the pre-training pipeline for ALBERT (A Lite BERT) models. The pipeline focuses on the process of training ALBERT models from scratch using masked language modeling (MLM) and sentence order prediction (SOP) objectives. For information about fine-tuning pre-trained models on downstream tasks, see [Fine-tuning Systems](#4).

## 1. Pre-training Pipeline Overview

The ALBERT pre-training pipeline takes raw text data that has been converted to TFRecord format and trains a model to learn contextual representations through self-supervised learning objectives. The pipeline handles data ingestion, model configuration, training loop execution, evaluation, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Pre-training Pipeline"
        direction TB
        InputData["TFRecord Files"] --> InputFn["input_fn_builder"]
        InputFn --> TPUEstimator["TPUEstimator"]
        
        AlbertConfig["AlbertConfig"] --> ModelFn["model_fn_builder"]
        ModelFn --> TPUEstimator
        
        TPUEstimator --> Training["Training Loop"]
        TPUEstimator --> Evaluation["Evaluation Loop"]
        
        Training --> Checkpoints["Model Checkpoints"]
        Evaluation --> EvalResults["Evaluation Results"]
    end
    
    subgraph "Pre-training Objectives"
        direction TB
        MaskedLM["get_masked_lm_output()"] 
        SentenceOrder["get_sentence_order_output()"]
    end
    
    TPUEstimator --> MaskedLM
    TPUEstimator --> SentenceOrder
```

Sources: [run_pretraining.py:131-291](), [run_pretraining.py:294-361](), [README.md:128-148]()

## 2. Input Data Format and Preparation

Before running the pre-training pipeline, you need to create TFRecord files containing pre-tokenized and properly formatted examples. These records contain the following features:

| Feature Name | Type | Shape | Description |
|--------------|------|-------|-------------|
| `input_ids` | int64 | [max_seq_length] | Token IDs from the vocabulary |
| `input_mask` | int64 | [max_seq_length] | Mask with 1 for real tokens and 0 for padding |
| `segment_ids` | int64 | [max_seq_length] | Segment IDs for sentence A (0) and B (1) |
| `masked_lm_positions` | int64 | [max_predictions_per_seq] | Positions of masked tokens |
| `masked_lm_ids` | int64 | [max_predictions_per_seq] | Original token IDs of masked positions |
| `masked_lm_weights` | float32 | [max_predictions_per_seq] | Weights for masked tokens (typically 1.0) |
| `next_sentence_labels` | int64 | [1] | Labels for sentence order prediction (0/1) |

Note that despite being named `next_sentence_labels` for compatibility reasons, this feature actually represents sentence order labels for ALBERT's sentence order prediction task.

```mermaid
flowchart LR
    subgraph "TFRecord Creation Flow"
        direction LR
        RawText["Raw Text Corpus"] --> TokenizeText["Tokenize Text"]
        TokenizeText --> CreateMasks["Create MLM Masks"]
        CreateMasks --> CreateSegments["Create Segments"]
        CreateSegments --> GenerateTFRecords["Generate TFRecords"]
        GenerateTFRecords --> TFRecordFiles["TFRecord Files"]
    end
    
    subgraph "Data Loading Flow"
        direction TB
        TFRecordFiles --> input_fn["input_fn_builder()"]
        input_fn --> decode_record["_decode_record()"]
        decode_record --> ModelFeatures["Features for Model"]
    end
```

Sources: [run_pretraining.py:380-451](), [run_pretraining.py:454-466](), [run_pretraining_test.py:54-73]()

## 3. ALBERT Model Configuration

The ALBERT model is configured through an `AlbertConfig` object, which defines the architecture parameters. The configuration is typically loaded from a JSON file specified by the `--albert_config_file` flag.

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `vocab_size` | Size of the vocabulary |
| `embedding_size` | Size of token embeddings |
| `hidden_size` | Size of encoder hidden layers |
| `num_hidden_layers` | Number of transformer layers |
| `num_hidden_groups` | Number of groups for parameter sharing |
| `num_attention_heads` | Number of attention heads |
| `intermediate_size` | Size of intermediate feed-forward layer |
| `hidden_act` | Activation function in hidden layers |
| `hidden_dropout_prob` | Dropout probability for hidden layers |
| `max_position_embeddings` | Maximum sequence length supported |

ALBERT's distinguishing features include factorized embedding parameterization (separating `embedding_size` from `hidden_size`) and cross-layer parameter sharing (controlled by `num_hidden_groups`).

Sources: [run_pretraining.py:34-39](), [run_pretraining_test.py:32-51]()

## 4. Pre-training Objectives

ALBERT uses two self-supervised pre-training objectives:

### 4.1. Masked Language Modeling (MLM)

The MLM task involves randomly masking some percentage of input tokens and predicting the original vocabulary ID of those masked tokens. This is implemented in the `get_masked_lm_output` function.

```mermaid
flowchart TB
    subgraph "Masked Language Modeling"
        direction TB
        Input["Input Tensor"] --> GatherIndexes["gather_indexes()"]
        GatherIndexes --> TransformLayer["Transform Layer"]
        TransformLayer --> LayerNorm["Layer Normalization"]
        LayerNorm --> OutputLayer["Output Layer"]
        OutputLayer --> Logits["Logits"]
        Logits --> Loss["MLM Loss"]
    end
    
    subgraph "MLM Example"
        direction TB
        OriginalText["'The dog is hairy'"] --> MaskedText["'The [MASK] is hairy'"]
        MaskedText --> Prediction["Predict: 'dog'"]
    end
```

Sources: [run_pretraining.py:294-337](), [run_pretraining.py:364-377]()

### 4.2. Sentence Order Prediction (SOP)

SOP is used instead of BERT's Next Sentence Prediction (NSP). It determines whether two segments are in the correct order, which forces the model to learn inter-sentence coherence. This task is implemented in the `get_sentence_order_output` function.

```mermaid
flowchart TB
    subgraph "Sentence Order Prediction"
        direction TB
        PooledOutput["Pooled Output"] --> OutputLayer["Output Layer"]
        OutputLayer --> Logits["Logits (2 classes)"]
        Logits --> Loss["SOP Loss"]
    end
    
    subgraph "SOP Example"
        direction TB
        CorrectOrder["'I went home. I slept.'"] --> Label0["Label: 0 (correct order)"]
        SwappedOrder["'I slept. I went home.'"] --> Label1["Label: 1 (swapped order)"]
    end
```

Sources: [run_pretraining.py:340-361]()

## 5. Training Process

The training process is orchestrated by the `model_fn_builder` and managed by a TPUEstimator. Here's how the training process works:

```mermaid
flowchart TD
    subgraph "Training Process"
        direction TB
        
        Input["Input TFRecords"] --> InputFn["input_fn_builder()"]
        AlbertConfig["AlbertConfig"] --> ModelFn["model_fn_builder()"]
        
        InputFn --> TPUEstimator["TPUEstimator"]
        ModelFn --> TPUEstimator
        
        TPUEstimator --> AlbertModel["AlbertModel"]
        AlbertModel --> SequenceOutput["get_sequence_output()"]
        AlbertModel --> PooledOutput["get_pooled_output()"]
        
        SequenceOutput --> MLM["get_masked_lm_output()"]
        PooledOutput --> SOP["get_sentence_order_output()"]
        
        MLM --> TotalLoss["total_loss = mlm_loss + sop_loss"]
        SOP --> TotalLoss
        
        TotalLoss --> Optimizer["create_optimizer()"]
        Optimizer --> TrainOp["train_op"]
    end
```

### 5.1 Training Configuration

The pre-training pipeline accepts numerous configuration flags that control the training behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `train_batch_size` | Batch size for training | 4096 |
| `learning_rate` | Initial learning rate | 0.00176 |
| `num_train_steps` | Total number of training steps | 125000 |
| `num_warmup_steps` | Number of warmup steps | 3125 |
| `optimizer` | Optimizer type (adamw or lamb) | lamb |
| `max_seq_length` | Maximum sequence length | 512 |
| `max_predictions_per_seq` | Maximum masked tokens per sequence | 20 |
| `save_checkpoints_steps` | Steps between checkpoint saves | 5000 |

Sources: [run_pretraining.py:68-93](), [run_pretraining.py:504-523](), [run_pretraining.py:525-533]()

### 5.2 Optimization

The pre-training pipeline supports two optimizers:
- LAMB (Layer-wise Adaptive Moments optimizer for Batch training)
- AdamW (Adam with weight decay)

The optimization is configured and created through the `create_optimizer` function from the optimization module. The learning rate follows a polynomial decay schedule with an initial warm-up period.

Sources: [run_pretraining.py:72-75](), [run_pretraining.py:219-222]()

## 6. Evaluation Process

The pre-training pipeline includes an evaluation process that computes metrics to monitor training progress. This process is controlled by the `do_eval` flag.

```mermaid
flowchart TB
    subgraph "Evaluation Process"
        direction TB
        EvalInput["Evaluation Input"] --> TPUEstimator["TPUEstimator.evaluate()"]
        TPUEstimator --> MetricFn["metric_fn()"]
        
        MetricFn --> MLMAccuracy["masked_lm_accuracy"]
        MetricFn --> MLMLoss["masked_lm_loss"]
        MetricFn --> SOPAccuracy["sentence_order_accuracy"]
        MetricFn --> SOPLoss["sentence_order_loss"]
        
        MLMAccuracy --> EvalResults["Evaluation Results"]
        MLMLoss --> EvalResults
        SOPAccuracy --> EvalResults
        SOPLoss --> EvalResults
        
        EvalResults --> CheckpointSelection["Best Checkpoint Selection"]
    end
```

During evaluation, the pipeline computes these key metrics:
- `masked_lm_accuracy`: Accuracy of the masked token predictions
- `masked_lm_loss`: Loss for the masked language modeling task
- `sentence_order_accuracy`: Accuracy of sentence order predictions
- `sentence_order_loss`: Loss for the sentence order prediction task

The pipeline automatically saves the best checkpoint based on the `masked_lm_accuracy` metric.

Sources: [run_pretraining.py:229-285](), [run_pretraining.py:535-568]()

## 7. Running the Pre-training Pipeline

To run the pre-training pipeline, use the `run_pretraining.py` script with appropriate flags:

```
python -m albert.run_pretraining \
    --input_file=... \
    --output_dir=... \
    --albert_config_file=... \
    --do_train \
    --do_eval \
    --train_batch_size=4096 \
    --eval_batch_size=64 \
    --max_seq_length=512 \
    --max_predictions_per_seq=20 \
    --optimizer='lamb' \
    --learning_rate=.00176 \
    --num_train_steps=125000 \
    --num_warmup_steps=3125 \
    --save_checkpoints_steps=5000
```

The pipeline supports training on both CPU/GPU and TPU environments through the `use_tpu` flag and associated TPU configuration options.

Sources: [README.md:128-148](), [run_pretraining.py:487-500]()

## 8. Outputs and Artifacts

The pre-training pipeline generates several outputs and artifacts:

1. **Model Checkpoints**: Saved at intervals specified by `save_checkpoints_steps`
2. **Best Model Checkpoint**: A copy of the checkpoint with the best evaluation performance
3. **Evaluation Results**: Saved to `eval_results.txt` in the output directory

These outputs can be used for:
- Initializing models for fine-tuning on downstream tasks
- Exporting to TF-Hub for sharing
- Analyzing pre-training performance and convergence

Sources: [run_pretraining.py:547-568](), [run_pretraining_test.py:91-128]()

## 9. Tips and Best Practices

When using the ALBERT pre-training pipeline, consider these best practices:

1. **Data Preparation**: Ensure your TFRecord files are properly formatted with all required features
2. **Memory Management**: Adjust batch size based on your hardware capabilities
3. **Training Duration**: Pre-training typically requires several days to weeks on TPUs
4. **Monitoring**: Regularly check evaluation metrics to detect issues early
5. **Checkpointing**: Save checkpoints frequently to resume from interruptions
6. **TPU Usage**: For large models, TPUs significantly accelerate training

The recommended configuration for pre-training different model sizes (base, large, xlarge, xxlarge) may vary. The v2 models mentioned in the README were trained for 10M steps (ALBERT-base) and 3M steps (other models) with no dropout and additional training data.

Sources: [README.md:29-46]()

---

# Page: Creating Pre-training Data

# Creating Pre-training Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_pretraining_data.py](create_pretraining_data.py)

</details>



This document explains how to generate the pre-training data necessary for training ALBERT models. The pre-training data consists of masked language modeling (MLM) and sentence order prediction (SOP) examples stored in TFRecord format. For information about running the actual pre-training process with this data, see [Running Pre-training](#3.2).

## Overview

The ALBERT pre-training pipeline requires specially formatted data that contains masked tokens and sentence pairs to enable the model to learn contextual representations. The `create_pretraining_data.py` script processes raw text files and generates TFRecord files containing the necessary examples for pre-training.

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["Tokenization"]
    B --> C["Document Splitting"]
    C --> D["Create Training Instances"]
    D --> E["TFRecord Files"]
    
    subgraph "Data Processing"
        B
        C
        D
    end
```

Sources: [create_pretraining_data.py:1-656]()

## Input Format Requirements

The input files for pre-training data creation should follow these guidelines:

1. One sentence per line
2. Blank lines between documents (important for document boundaries)
3. Preferably actual sentences, not arbitrary spans of text (for better sentence order prediction)

Example of a properly formatted input file:

```
This is the first sentence of document 1.
This is the second sentence of document 1.

This is the first sentence of document 2.
This is the second sentence of document 2.
This is the third sentence of document 2.
```

Sources: [create_pretraining_data.py:223-229]()

## Pre-training Tasks and Features

### Masked Language Modeling (MLM)

ALBERT uses masked language modeling where tokens are randomly masked and the model must predict the original tokens:

- By default, 15% of tokens are selected for potential masking
- Of these tokens:
  - 80% are replaced with `[MASK]`
  - 10% are kept unchanged
  - 10% are replaced with a random word

```mermaid
flowchart TD
    A["Select Tokens (15% of total)"] --> B{"For each token"}
    B -->|"80%"| C["Replace with [MASK]"]
    B -->|"10%"| D["Keep Original"]
    B -->|"10%"| E["Replace with Random Word"]
    C --> F["Masked Sequence"]
    D --> F
    E --> F
```

Sources: [create_pretraining_data.py:426-540]()

### Sentence Order Prediction (SOP)

Unlike BERT's Next Sentence Prediction (NSP), ALBERT uses Sentence Order Prediction:

- Positive examples (label=0): Two consecutive segments in correct order
- Negative examples (label=1): Two consecutive segments with order swapped
- Optional random negative examples: Use a segment from a different document

This task helps the model understand document coherence and discourse relationships.

Sources: [create_pretraining_data.py:305-348]()

### Advanced Masking Techniques

ALBERT supports several advanced masking techniques:

1. **Whole Word Masking**: Masks all wordpieces of a word together, controlled by `do_whole_word_mask` flag
2. **N-gram Masking**: Masks consecutive tokens as a unit, controlled by `ngram` flag
3. **Permutation Training**: Optional feature that permutes selected tokens, controlled by `do_permutation` flag

Sources: [create_pretraining_data.py:440-592]()

## Data Generation Process

The data generation process follows these key steps:

```mermaid
flowchart TD
    A["create_training_instances()"] --> B["Read and Tokenize Input Files"]
    B --> C["Split into Documents"]
    C --> D["create_instances_from_document()"]
    D --> E["Select Sentence Pairs"]
    E --> F["Truncate to max_seq_length"]
    F --> G["create_masked_lm_predictions()"]
    G --> H["Create TrainingInstance objects"]
    H --> I["Duplicate with Different Masks (dupe_factor)"]
    I --> J["write_instance_to_example_files()"]
    J --> K["Final TFRecord Files"]
```

Sources: [create_pretraining_data.py:217-264]()

### Key Components in Data Generation

#### 1. TrainingInstance Class

The `TrainingInstance` class represents a single training example containing:
- Tokens: The full token sequence
- Segment IDs: Identifies which segment each token belongs to
- Masked LM positions and labels: Which positions were masked and their original values
- Is random next: Whether the sequence order was swapped (for SOP)
- Token boundary: Marks the beginning of whole words for whole word masking

Sources: [create_pretraining_data.py:95-123]()

#### 2. Creating Training Instances

The `create_training_instances` function:
1. Reads input files
2. Tokenizes text
3. Splits into documents
4. Creates training instances
5. Duplicates instances with different masks based on `dupe_factor`

Sources: [create_pretraining_data.py:217-264]()

#### 3. Creating Instances from a Document

The `create_instances_from_document` function:
1. Takes chunks of a document to form sentence pairs (A and B segments)
2. Creates positive and negative examples for SOP
3. Applies truncation to fit maximum sequence length
4. Adds special tokens and segment IDs
5. Applies masking

Sources: [create_pretraining_data.py:266-386]()

#### 4. Writing to TFRecord Format

The `write_instance_to_example_files` function:
1. Converts tokens to IDs
2. Creates features for TensorFlow
3. Writes serialized TF examples to TFRecord files

Sources: [create_pretraining_data.py:126-204]()

## Configuration Options

ALBERT's pre-training data generation can be customized with various flags:

| Flag | Description | Default | Impact |
|------|-------------|---------|--------|
| `input_file` | Input raw text files | Required | Source data |
| `output_file` | Output TFRecord files | Required | Where examples are written |
| `vocab_file` | Vocabulary file | Required | For tokenization |
| `spm_model_file` | SentencePiece model | Optional | For SentencePiece tokenization |
| `do_lower_case` | Whether to lowercase text | True | Affects tokenization |
| `do_whole_word_mask` | Mask whole words | True | Improves MLM |
| `do_permutation` | Use permutation training | False | Additional training signal |
| `favor_shorter_ngram` | Favor shorter ngrams | True | Affects n-gram masking |
| `random_next_sentence` | Use random docs for negatives | False | Affects SOP quality |
| `max_seq_length` | Maximum sequence length | 512 | Size of examples |
| `ngram` | Maximum n-gram size | 3 | For n-gram masking |
| `max_predictions_per_seq` | Max masked tokens | 20 | MLM task difficulty |
| `dupe_factor` | Number of duplications | 40 | Data augmentation |
| `masked_lm_prob` | Masking probability | 0.15 | MLM task difficulty |
| `short_seq_prob` | Probability of shorter sequences | 0.1 | Length diversity |

Sources: [create_pretraining_data.py:30-92]()

## Usage Example

Here is a basic command to generate pre-training data:

```bash
python create_pretraining_data.py \
  --input_file=/path/to/raw/text.txt \
  --output_file=/path/to/examples.tfrecord \
  --vocab_file=/path/to/vocab.txt \
  --do_lower_case=True \
  --max_seq_length=512 \
  --max_predictions_per_seq=20 \
  --masked_lm_prob=0.15 \
  --random_seed=12345 \
  --dupe_factor=5
```

For SentencePiece tokenization, add:
```bash
--spm_model_file=/path/to/spm.model
```

Sources: [create_pretraining_data.py:619-655]()

## Output Structure

The TFRecord files contain serialized `tf.train.Example` protos with the following features:

| Feature | Type | Description |
|---------|------|-------------|
| `input_ids` | int64 | Token IDs |
| `input_mask` | int64 | Mask (1 for real tokens, 0 for padding) |
| `segment_ids` | int64 | Segment IDs (0 for A, 1 for B) |
| `token_boundary` | int64 | Marks start of words for whole word masking |
| `masked_lm_positions` | int64 | Positions of masked tokens |
| `masked_lm_ids` | int64 | Original token IDs for masked positions |
| `masked_lm_weights` | float | Weights for masked LM loss |
| `next_sentence_labels` | int64 | Label for sentence order prediction |

Sources: [create_pretraining_data.py:165-177]()

## Performance Considerations

- Generate multiple TFRecord files to enable parallel data reading during training
- The `dupe_factor` significantly affects data size and training time
- Higher `masked_lm_prob` and `max_predictions_per_seq` increase task difficulty
- Whole word masking generally improves performance but increases complexity

Sources: [create_pretraining_data.py:83-92]()

---

# Page: Running Pre-training

# Running Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optimization.py](optimization.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This page describes how to run pre-training for ALBERT models using the provided codebase. Pre-training is the process of training the ALBERT model on masked language modeling (MLM) and sentence order prediction (SOP) tasks before fine-tuning on downstream tasks. For information about generating pre-training data, see [Creating Pre-training Data](#3.1).

## Pre-training Overview

The ALBERT pre-training process trains a model on two unsupervised tasks:

1. **Masked Language Modeling (MLM)**: Predicting masked tokens in a sequence
2. **Sentence Order Prediction (SOP)**: Predicting whether two segments are in the correct order

The process is implemented using TensorFlow's Estimator API with optional TPU support for faster training.

Sources: [run_pretraining.py:15-15](), [run_pretraining.py:137-153]()

## Pre-training Pipeline

Below is a diagram showing the complete pre-training pipeline:

```mermaid
flowchart LR
    subgraph Inputs
        config["albert_config_file"]
        tfrecs["TFRecord files"]
        checkpoint["init_checkpoint (optional)"]
    end

    subgraph Execution
        model["AlbertModel"]
        tpu["TPU/GPU Training"]
        optimizer["Optimizer (LAMB/AdamW)"]
    end

    subgraph Outputs
        ckpts["Checkpoints"]
        eval["Evaluation Results"]
    end

    config --> estimator
    tfrecs --> input_fn
    input_fn --> estimator
    checkpoint --> model_fn
    
    model_fn --> estimator
    model_fn --> model
    optimizer --> model_fn
    
    estimator --> tpu
    estimator --> ckpts
    estimator --> eval

    subgraph TPUEstimator
        input_fn["input_fn"]
        model_fn["model_fn"]
        estimator["TPUEstimator"]
    end
```

Sources: [run_pretraining.py:469-576](), [run_pretraining.py:131-291](), [run_pretraining.py:380-451]()

## Input Configuration

The pre-training script expects TFRecord files containing pre-tokenized examples with the following features:

| Feature Name | Type | Shape | Description |
|--------------|------|-------|-------------|
| `input_ids` | int64 | [max_seq_length] | Token IDs with masked positions |
| `input_mask` | int64 | [max_seq_length] | Mask identifying real tokens vs padding |
| `segment_ids` | int64 | [max_seq_length] | Segment IDs for sentence pairs |
| `masked_lm_positions` | int64 | [max_predictions_per_seq] | Positions of masked tokens |
| `masked_lm_ids` | int64 | [max_predictions_per_seq] | Original token IDs for masked positions |
| `masked_lm_weights` | float32 | [max_predictions_per_seq] | Weights for masked positions |
| `next_sentence_labels` | int64 | [1] | SOP label (0=correct order, 1=swapped) |

Sources: [run_pretraining.py:391-412]()

## Running Pre-training

### Command-line Arguments

The pre-training script supports numerous command-line arguments:

#### Required Arguments:
- `--albert_config_file`: Path to the ALBERT configuration JSON file
- `--input_file`: Path(s) to input TFRecord files (can use glob patterns or comma-separated)
- `--output_dir`: Directory where model checkpoints will be written

#### Important Optional Arguments:
- `--init_checkpoint`: Path to an initial checkpoint (for resuming training)
- `--max_seq_length`: Maximum sequence length (default: 512)
- `--max_predictions_per_seq`: Maximum MLM predictions per sequence (default: 20)
- `--train_batch_size`: Batch size for training (default: 4096)
- `--learning_rate`: Initial learning rate (default: 0.00176)
- `--num_train_steps`: Number of training steps (default: 125000)
- `--num_warmup_steps`: Number of warmup steps (default: 3125)
- `--optimizer`: Optimizer type, "lamb" or "adamw" (default: "lamb")

#### TPU-related Arguments:
- `--use_tpu`: Whether to use TPU (default: False)
- `--tpu_name`: Name of the TPU to use
- `--num_tpu_cores`: Number of TPU cores (default: 8)

Sources: [run_pretraining.py:34-128]()

### Code and Execution Flow

```mermaid
sequenceDiagram
    participant M as Main Function
    participant E as TPUEstimator
    participant MF as Model Function
    participant IF as Input Function
    participant O as Optimizer
    
    M->>M: Parse flags and configure
    M->>M: Load ALBERT config
    M->>O: Create optimizer
    M->>MF: Build model function
    M->>IF: Build input function
    M->>E: Create TPUEstimator
    
    alt Do Training
        M->>E: train(input_fn, max_steps)
        E->>IF: Get batched data
        E->>MF: Build model and loss
        E->>O: Apply gradients
        E->>M: Save checkpoints
    end
    
    alt Do Evaluation
        M->>E: evaluate(input_fn, steps)
        E->>IF: Get batched data
        E->>MF: Calculate metrics
        E->>M: Write evaluation results
        M->>M: Save best checkpoint
    end
```

Sources: [run_pretraining.py:469-576]()

## Optimization

ALBERT pre-training supports two optimizers:

1. **LAMB (Layer-wise Adaptive Moments optimizer for Batch training)**: Default optimizer, generally more effective for large batch sizes.
2. **AdamW**: Adam optimizer with correct weight decay.

Both optimizers use a learning rate schedule with:
- Linear warmup: The learning rate increases linearly from 0 to the initial learning rate over `num_warmup_steps`
- Polynomial decay: After warmup, the learning rate decays polynomially to 0 over the remaining steps

The optimization flow is implemented as:

```mermaid
flowchart TD
    lr["Initial Learning Rate"] --> warmup["Warmup Phase"]
    warmup --> decay["Polynomial Decay"]
    decay --> clip["Gradient Clipping (1.0)"]
    clip --> apply["Apply Gradients"]
    
    subgraph Optimizer Options
        lamb["LAMB Optimizer"]
        adamw["AdamW Optimizer"]
    end
    
    lamb --> apply
    adamw --> apply
```

Sources: [optimization.py:28-117](), [run_pretraining.py:72-73]()

## Monitoring and Evaluation

The pre-training script supports evaluation during training with metrics:

| Metric | Description |
|--------|-------------|
| `masked_lm_accuracy` | Accuracy of predicted masked tokens |
| `masked_lm_loss` | Loss for the MLM task |
| `sentence_order_accuracy` | Accuracy of sentence order prediction |
| `sentence_order_loss` | Loss for the SOP task |

When evaluation is enabled (`--do_eval`), the script:
1. Periodically evaluates the model on the same input files
2. Writes evaluation metrics to `eval_results.txt` in the output directory
3. Saves the best checkpoint based on the `masked_lm_accuracy` metric

Sources: [run_pretraining.py:231-270](), [run_pretraining.py:535-569]()

## Example Usage

A typical command for pre-training on TPU might look like:

```
python run_pretraining.py \
  --albert_config_file=configs/albert_base.json \
  --input_file=gs://bucket/tfrecords/*.tfrecord \
  --output_dir=gs://bucket/albert_base \
  --max_seq_length=512 \
  --max_predictions_per_seq=20 \
  --do_train=True \
  --train_batch_size=2048 \
  --learning_rate=0.00176 \
  --num_train_steps=125000 \
  --num_warmup_steps=3125 \
  --save_checkpoints_steps=5000 \
  --use_tpu=True \
  --tpu_name=my-tpu \
  --num_tpu_cores=8 \
  --optimizer=lamb
```

Sources: [run_pretraining.py:34-128]()

---

# Page: Fine-tuning Systems

# Fine-tuning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [fine_tuning_utils.py](fine_tuning_utils.py)

</details>



This document describes the fine-tuning systems in the ALBERT codebase, which enable adapting pre-trained ALBERT models to specific downstream tasks. For information about pre-training ALBERT models, see [Pre-training Pipeline](#3), and for details about the core model architecture, see [ALBERT Model Architecture](#2).

## Overview of Fine-tuning in ALBERT

Fine-tuning is the process of taking a pre-trained ALBERT model and further training it on task-specific datasets to adapt the model for specific natural language understanding tasks. ALBERT supports fine-tuning on several benchmark tasks including GLUE classification tasks, SQuAD question answering, and RACE multiple-choice reading comprehension.

```mermaid
flowchart TD
    subgraph "Fine-tuning Architecture Overview"
        PretrainedModel["Pre-trained ALBERT Model"] --> |"Initialize"| FineTuning["Fine-tuning Process"]
        
        subgraph "Input Processing"
            RawData["Task Data"] --> Tokenizer["Tokenization"]
            Tokenizer --> Features["Task-specific Features"]
            Features --> TFRecords["TFRecord Files"]
        end
        
        subgraph "Training"
            TFRecords --> TPUEstimator["TPUEstimator"]
            OptimConfig["Optimization Config"] --> TPUEstimator
            TPUEstimator --> FineTunedModel["Fine-tuned Model"]
        end
        
        subgraph "Evaluation"
            FineTunedModel --> Metrics["Task-specific Metrics"]
        end
        
        Input[/"Task Input Processing"/] -.-> InputProcessing
        FineTuning --> FineTunedModel
    end
```

Sources: [README.md:149-181](), [fine_tuning_utils.py]()

## Supported Fine-tuning Tasks

ALBERT supports fine-tuning on three main categories of NLP tasks:

| Task Type | Description | Input Format | Output Format | Script |
|-----------|-------------|--------------|---------------|--------|
| GLUE Classification | Sentence-level classification tasks | Single sentence or sentence pairs | Class labels | `run_classifier.py` |
| SQuAD Question Answering | Extractive QA from passages | Question + context passage | Answer span | `run_squad_v1.py` / `run_squad_v2.py` |
| RACE Multiple Choice | Reading comprehension | Passage + question + options | Correct option | `run_race.py` |

Sources: [README.md:150-305]()

## Fine-tuning Utilities

The ALBERT codebase provides utility functions for creating and configuring models for fine-tuning:

```mermaid
flowchart LR
    subgraph "Fine-tuning Utilities (fine_tuning_utils.py)"
        direction TB
        
        subgraph "Model Creation"
            createALBERT["create_albert()"] --> |"If hub_module provided"| fromHub["_create_model_from_hub()"]
            createALBERT --> |"If config provided"| fromScratch["_create_model_from_scratch()"]
            
            fromHub --> HubModule["hub.Module(hub_module)"]
            fromScratch --> AlbertModel["modeling.AlbertModel"]
        end
        
        subgraph "Tokenization"
            createVocab["create_vocab()"] --> |"If hub_module provided"| fromHubToken["FullTokenizer.from_hub_module()"]
            createVocab --> |"If vocab file provided"| fromScratchToken["FullTokenizer.from_scratch()"]
        end
        
        ModelOutput["(pooled_output, sequence_output)"]
        
        fromHub --> ModelOutput
        fromScratch --> ModelOutput
    end
```

Sources: [fine_tuning_utils.py:15-84]()

### Model Creation

The `fine_tuning_utils.py` file provides two key functions for fine-tuning:

1. `create_albert()` - Creates an ALBERT model for fine-tuning, either from a TF-Hub module or from an ALBERT configuration.
2. `create_vocab()` - Creates a tokenizer for the model, either from a TF-Hub module or from vocabulary files.

These utilities abstract away the differences between using pre-trained models from TF-Hub and from checkpoints, providing a unified interface for fine-tuning.

Sources: [fine_tuning_utils.py:60-72](), [fine_tuning_utils.py:74-83]()

## Fine-tuning Workflow

The fine-tuning process follows a common pattern across all supported tasks:

```mermaid
flowchart TD
    subgraph "Fine-tuning Workflow"
        direction LR
        TaskData["Task Data"] --> Preprocess["Preprocess Data"]
        Preprocess --> Tokenize["Tokenize Text"]
        Tokenize --> FeatureConversion["Convert to Features"]
        FeatureConversion --> TFRecords["Create TFRecords"]
        
        PretrainedModel["Pre-trained Model"] --> ModelInit["Initialize Model"]
        
        TFRecords --> TrainLoop["Training Loop"]
        ModelInit --> TrainLoop
        
        TrainLoop --> FineTunedModel["Fine-tuned Model"]
        FineTunedModel --> Evaluate["Evaluate Model"]
        FineTunedModel --> Predict["Run Predictions"]
    end
```

Sources: [README.md:152-181](), [README.md:203-269](), [README.md:278-305]()

### Common Configuration Parameters

All fine-tuning tasks share several common configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `albert_config_file` | Path to ALBERT configuration file | Configuration JSON path |
| `init_checkpoint` | Path to pre-trained checkpoint | Checkpoint path |
| `albert_hub_module_handle` | Alternative to checkpoint: TF-Hub module URL | https://tfhub.dev/google/albert_base/1 |
| `spm_model_file` | SentencePiece model file | "30k-clean.model" |
| `max_seq_length` | Maximum sequence length | 128-512 |
| `do_train` | Whether to run training | True/False |
| `do_eval` | Whether to run evaluation | True/False |
| `do_predict` | Whether to run prediction | True/False |
| `train_batch_size` | Batch size for training | 32-128 |
| `learning_rate` | Learning rate | 1e-5 to 5e-5 |
| `num_train_epochs` / `train_step` | Training duration | 2-3 epochs or steps |
| `warmup_proportion` / `warmup_step` | Learning rate warmup | 0.1 or steps |

Sources: [README.md:159-178](), [README.md:209-233](), [README.md:244-268](), [README.md:283-299]()

## GLUE Tasks Fine-tuning

GLUE (General Language Understanding Evaluation) is a collection of diverse natural language understanding tasks. ALBERT provides fine-tuning capabilities for all GLUE benchmark tasks.

```mermaid
flowchart TD
    subgraph "GLUE Fine-tuning System"
        direction TB
        
        TaskData["GLUE Task Data"] --> ClassifierUtils["classifier_utils.py"]
        ClassifierUtils --> |"convert_examples_to_features()"| Features["Task Features"]
        
        Features --> RunClassifier["run_classifier.py"]
        
        subgraph "Task Types"
            SingleSentence["Single Sentence Tasks:
            - SST-2 (Sentiment)
            - CoLA (Grammaticality)"]
            
            SentencePair["Sentence Pair Tasks:
            - MNLI (Entailment)
            - QQP (Paraphrase)
            - QNLI (QA/NLI)
            - RTE (Entailment)
            - MRPC (Paraphrase)
            - STS-B (Similarity)"]
        end
        
        TaskData --- SingleSentence
        TaskData --- SentencePair
        
        PretrainedModel["Pre-trained ALBERT"] --> RunClassifier
        RunClassifier --> FineTunedModel["Fine-tuned Model"]
    end
```

Sources: [README.md:150-181](), [albert_glue_fine_tuning_tutorial.ipynb]()

### GLUE Fine-tuning Process

The GLUE fine-tuning process is implemented in `run_classifier.py` and follows these steps:

1. Load and preprocess the GLUE task data
2. Create task-specific features using `classifier_utils.py`
3. Initialize an ALBERT model with pre-trained weights
4. Fine-tune the model using a classification head
5. Evaluate on the task's dev or test set

A convenience script `run_glue.sh` is provided with optimal hyperparameters for each GLUE task.

Sources: [README.md:150-181](), [albert_glue_fine_tuning_tutorial.ipynb:278-297]()

## SQuAD Question Answering Fine-tuning

SQuAD (Stanford Question Answering Dataset) is a reading comprehension dataset consisting of questions posed on Wikipedia articles, where the answer is a span from the article text.

```mermaid
flowchart TD
    subgraph "SQuAD Fine-tuning System"
        direction TB
        
        TaskData["SQuAD Dataset"] --> SquadUtils["squad_utils.py"]
        SquadUtils --> |"convert_examples_to_features()"| Features["SQuAD Features"]
        
        Features --> RunSquad["run_squad_v1.py / run_squad_v2.py"]
        
        PretrainedModel["Pre-trained ALBERT"] --> RunSquad
        RunSquad --> FineTunedModel["Fine-tuned QA Model"]
        
        FineTunedModel --> |"predict_json()"| Predictions["Answer Predictions"]
        Predictions --> |"validate_flags_or_throw()"| Evaluation["Calculate F1/EM Scores"]
    end
```

Sources: [README.md:203-269]()

### SQuAD v1.1 vs v2.0

ALBERT supports fine-tuning on both SQuAD v1.1 and v2.0:

| SQuAD Version | Script | Key Difference | Additional Parameters |
|---------------|--------|----------------|------------------------|
| SQuAD v1.1 | `run_squad_v1.py` | All questions are answerable | N/A |
| SQuAD v2.0 | `run_squad_v2.py` | Contains unanswerable questions | `null_score_diff_threshold` |

The fine-tuning process for both versions follows a similar pattern but SQuAD v2.0 includes additional handling for unanswerable questions.

Sources: [README.md:205-240](), [README.md:241-269]()

## RACE Multiple Choice Fine-tuning

RACE (ReAding Comprehension from Examinations) is a large-scale reading comprehension dataset collected from English examinations in China for middle and high school students.

```mermaid
flowchart TD
    subgraph "RACE Fine-tuning System"
        direction TB
        
        TaskData["RACE Dataset"] --> RaceUtils["race_utils.py"]
        RaceUtils --> |"convert_single_example()"| Features["RACE Features"]
        
        Features --> RunRace["run_race.py"]
        
        PretrainedModel["Pre-trained ALBERT"] --> RunRace
        RunRace --> FineTunedModel["Fine-tuned Multiple Choice Model"]
        
        FineTunedModel --> Evaluation["Calculate Accuracy"]
    end
```

Sources: [README.md:276-305]()

### RACE Fine-tuning Process

The RACE fine-tuning process handles multiple-choice reading comprehension and involves:

1. Processing passage, question, and multiple answer choices
2. Creating features with `race_utils.py`
3. Fine-tuning the model using a multiple-choice classification head
4. Evaluating on Middle School and High School test sets separately

The recommended configuration uses a longer sequence length (512) to accommodate the longer passages in RACE.

Sources: [README.md:276-305]()

## Using TF-Hub Modules for Fine-tuning

ALBERT provides the option to use pre-trained models from TensorFlow Hub instead of checkpoints, which simplifies the fine-tuning process:

```mermaid
flowchart LR
    subgraph "TF-Hub Integration"
        direction TB
        
        HubModule["TF-Hub ALBERT Module"] --> |"hub.Module()"| AlbertModule["ALBERT Module"]
        
        AlbertInputs["ALBERT Inputs:
        - input_ids
        - input_mask
        - segment_ids"] --> AlbertModule
        
        AlbertModule --> |"signature='tokens'"| AlbertOutputs["ALBERT Outputs:
        - pooled_output
        - sequence_output"]
        
        AlbertOutputs --> TaskSpecificHead["Task-specific Head"]
    end
```

Sources: [README.md:93-121](), [fine_tuning_utils.py:27-42]()

Using TF-Hub modules requires specifying the module handle (URL) instead of an initialization checkpoint:

```
--albert_hub_module_handle=https://tfhub.dev/google/albert_base/1
```

This approach is demonstrated in the `albert_glue_fine_tuning_tutorial.ipynb` notebook.

Sources: [README.md:185-186](), [albert_glue_fine_tuning_tutorial.ipynb:254-256](), [albert_glue_fine_tuning_tutorial.ipynb:279-285]()

## Fine-tuning Best Practices

Based on the ALBERT documentation and code, here are some best practices for fine-tuning:

1. **Task-specific hyperparameters**: Use the recommended hyperparameters for each task from the shell scripts (`run_glue.sh`)
2. **Sequence length**: Choose appropriate sequence length based on the task (128 for most GLUE tasks, 384 for SQuAD, 512 for RACE)
3. **Batch size**: Use larger batch sizes when possible (32-128 depending on the model size and available memory)
4. **Learning rate**: Typical values range from 1e-5 to 5e-5 depending on the task
5. **Warm-up**: Use learning rate warm-up for more stable training (typically 10% of training steps)
6. **Model size selection**: Balance between model size and performance based on your resource constraints:
   - ALBERT-base for resource-constrained environments
   - ALBERT-large or ALBERT-xlarge for balanced performance
   - ALBERT-xxlarge for highest accuracy

Sources: [README.md:35-46](), [README.md:150-181](), [README.md:203-269](), [README.md:276-305]()

---

# Page: GLUE Classification Tasks

# GLUE Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [classifier_utils.py](classifier_utils.py)
- [run_classifier.py](run_classifier.py)

</details>



This document provides technical details on fine-tuning ALBERT models for the General Language Understanding Evaluation (GLUE) benchmark tasks. It describes the implementation of classification tasks, the data processing pipeline, model architecture, and how to run fine-tuning and evaluation.

For information on other fine-tuning systems like SQuAD question answering, see [SQuAD Question Answering](#4.2). For RACE multiple choice tasks, see [RACE Multiple Choice](#4.3).

## Overview of GLUE Classification in ALBERT

The ALBERT codebase supports fine-tuning on GLUE benchmark tasks, which consist of a collection of NLP datasets designed to evaluate language understanding capabilities. The system architecture provides:

1. Task-specific data processors for each GLUE task
2. Feature conversion utilities
3. Classification model builders
4. Training, evaluation, and prediction components

```mermaid
flowchart TD
    subgraph "GLUE Classification System"
        DataProcessor["DataProcessor Classes"] --> FeatureConversion["Feature Conversion"]
        FeatureConversion --> InputPipeline["TFRecord Input Pipeline"]
        InputPipeline --> ModelCreation["Classification Model Creation"]
        ModelCreation --> Training["Training Loop"]
        Training --> Evaluation["Evaluation"]
        Evaluation --> Prediction["Prediction on Test Data"]
    end
    
    PretrainedModel["Pre-trained ALBERT Model"] --> ModelCreation
```

Sources: [classifier_utils.py:87-521](classifier_utils.py:87-521), [run_classifier.py:15-197](run_classifier.py:15-197)

## Supported GLUE Tasks

ALBERT supports all nine tasks from the GLUE benchmark, each implemented as a separate processor class:

| Task | Description | Processor Class | Labels | Evaluation Metric |
| ---- | ----------- | --------------- | ------ | ----------------- |
| MNLI | Multi-Genre Natural Language Inference | MnliProcessor | contradiction, entailment, neutral | Accuracy |
| MRPC | Microsoft Research Paraphrase Corpus | MrpcProcessor | 0, 1 | Accuracy/F1 |
| CoLA | Corpus of Linguistic Acceptability | ColaProcessor | 0, 1 | Matthew's Correlation |
| SST-2 | Stanford Sentiment Treebank | Sst2Processor | 0, 1 | Accuracy |
| STS-B | Semantic Textual Similarity Benchmark | StsbProcessor | Float score (0-5) | Pearson Correlation |
| QQP | Quora Question Pairs | QqpProcessor | 0, 1 | Accuracy/F1 |
| QNLI | Question-answering NLI | QnliProcessor | entailment, not_entailment | Accuracy |
| RTE | Recognizing Textual Entailment | RteProcessor | entailment, not_entailment | Accuracy |
| WNLI | Winograd NLI | WnliProcessor | 0, 1 | Accuracy |

Each processor implements methods to load training, development, and test data, as well as to define labels for the task.

Sources: [classifier_utils.py:128-521](classifier_utils.py:128-521), [run_classifier.py:202-213](run_classifier.py:202-213)

## Data Processing Pipeline

The data processing pipeline converts raw text into optimized input features for the ALBERT model.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        RawText["Raw Text Examples"]
    end
    
    subgraph "Data Processing Pipeline"
        direction TB
        DataProcessor["Task-specific DataProcessor"]
        InputExample["InputExample Objects"]
        FeatureConversion["convert_single_example()"]
        InputFeatures["InputFeatures Objects"]
        TFRecord["TFRecord Files"]
    end
    
    subgraph "Code Entity Space"
        InputFnBuilder["file_based_input_fn_builder()"]
        TPUEstimator["TPUEstimator"]
    end
    
    RawText --> DataProcessor
    DataProcessor --> InputExample
    InputExample --> FeatureConversion
    FeatureConversion --> InputFeatures
    InputFeatures --> TFRecord
    TFRecord --> InputFnBuilder
    InputFnBuilder --> TPUEstimator
```

### Key Components:

1. **DataProcessor Classes**: Each GLUE task has a specific processor that reads TSV files and creates `InputExample` objects.

2. **InputExample**: Contains the raw text and label for a single classification example:
   - `guid`: Unique identifier for the example
   - `text_a`: First text sequence
   - `text_b`: Optional second text sequence (for sentence pair tasks)
   - `label`: Classification label

3. **Feature Conversion**: The `convert_single_example` function transforms text to ALBERT-compatible features:
   - Tokenizes text using WordPiece or SentencePiece
   - Truncates sequences to maximum allowed length
   - Adds special tokens ([CLS], [SEP])
   - Creates input IDs, input masks, and segment IDs

4. **InputFeatures**: Contains the processed features:
   - `input_ids`: Token IDs from vocabulary
   - `input_mask`: Mask distinguishing real tokens from padding
   - `segment_ids`: Segment identifiers (0 for first sequence, 1 for second)
   - `label_id`: Numeric label ID

5. **TFRecord Generation**: Features are written to TFRecord files for efficient training.

6. **Input Function Builder**: Creates dataset input functions for TPUEstimator.

Sources: [classifier_utils.py:33-85](classifier_utils.py:33-85), [classifier_utils.py:556-695](classifier_utils.py:556-695), [run_classifier.py:277-327](run_classifier.py:277-327)

## Classification Model Architecture

ALBERT adapts the pre-trained model for classification by adding a task-specific classification layer on top of the base model.

```mermaid
flowchart TD
    subgraph "Classification Model Architecture"
        direction TB
        InputLayer["Input Layer<br>input_ids, input_mask, segment_ids"]
        AlbertModel["ALBERT Model<br>create_albert()"]
        OutputLayer["Pooled Output Layer"]
        ClassificationLayer["Classification Layer<br>output_weights, output_bias"]
        LossLayer["Loss Calculation<br>one_hot_labels, log_probs"]
        PredictionLayer["Prediction Layer<br>argmax(probabilities)"]
    end
    
    InputLayer --> AlbertModel
    AlbertModel --> OutputLayer
    OutputLayer --> ClassificationLayer
    ClassificationLayer --> LossLayer
    ClassificationLayer --> PredictionLayer
```

### Model Creation Process:

1. The `create_model` function constructs a classification model using:
   - A pre-trained ALBERT model (from checkpoint or TF-Hub)
   - Task-specific classification layer

2. **Input Processing**:
   - `input_ids`: Integer IDs of tokens in the vocabulary
   - `input_mask`: Indicates which tokens should be attended to
   - `segment_ids`: Distinguishes between first and second sequences

3. **ALBERT Model**:
   - The base ALBERT model processes inputs to generate contextualized representations
   - The `[CLS]` token representation (pooled output) is used for classification

4. **Classification Layer**:
   - A dense layer with weights and biases for task-specific prediction
   - For classification tasks: `logits = tf.matmul(output_layer, output_weights, transpose_b=True) + output_bias`
   - For regression tasks (STS-B): directly use logits as predictions

5. **Loss Calculation**:
   - Classification tasks: Cross-entropy loss using `tf.nn.log_softmax`
   - Regression task (STS-B): Mean squared error between logits and labels

6. **Prediction**:
   - Classification tasks: `predictions = tf.argmax(probabilities, axis=-1)`
   - Regression task (STS-B): `predictions = logits`

Sources: [classifier_utils.py:768-812](classifier_utils.py:768-812), [classifier_utils.py:815-968](classifier_utils.py:815-968)

## Fine-tuning Process

Fine-tuning ALBERT on GLUE tasks involves configuring the model, loading pre-trained weights, training, and evaluating.

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        direction TB
        Config["Configuration Setup<br>AlbertConfig/TPUEstimator Config"]
        CheckpointInit["Initialize from Checkpoint<br>or TF-Hub Module"]
        TrainingLoop["Training Loop<br>run_classifier.py"]
        EvaluationLoop["Evaluation Loop<br>eval_metrics()"]
        BestCheckpoint["Choose Best Checkpoint<br>based on dev metrics"]
        PredictPhase["Prediction on Test Set"]
    end
    
    Config --> CheckpointInit
    CheckpointInit --> TrainingLoop
    TrainingLoop --> EvaluationLoop
    EvaluationLoop --> BestCheckpoint
    BestCheckpoint --> PredictPhase
```

### Fine-tuning Steps:

1. **Configuration**:
   - Load ALBERT configuration from file or TF-Hub
   - Set up TPUEstimator configuration
   - Configure task-specific parameters (batch size, learning rate, etc.)

2. **Data Preparation**:
   - Convert examples to TFRecord format
   - Create input function for TPUEstimator

3. **Model Function**:
   - `model_fn_builder` creates a function for TPUEstimator
   - Handles training, evaluation, and prediction modes
   - Initializes weights from pre-trained checkpoints

4. **Training**:
   - Train for a specified number of steps
   - Apply learning rate warmup and decay
   - Use optimization algorithms like AdamW

5. **Evaluation**:
   - Implement task-specific metrics:
     - Accuracy for most tasks
     - Matthew's correlation for CoLA
     - Pearson correlation for STS-B
   - Select best checkpoint based on evaluation metrics

6. **Prediction**:
   - Run inference on test set using best checkpoint
   - Format and save predictions

### Example Command:

```bash
python -m albert.run_classifier \
  --data_dir=... \
  --output_dir=... \
  --init_checkpoint=... \
  --albert_config_file=... \
  --spm_model_file=... \
  --do_train \
  --do_eval \
  --do_predict \
  --task_name=MNLI \
  --max_seq_length=128 \
  --optimizer=adamw \
  --learning_rate=3e-5 \
  --train_step=10000 \
  --warmup_step=1000 \
  --train_batch_size=32
```

Sources: [run_classifier.py:199-559](run_classifier.py:199-559), [README.md:150-178](README.md:150-178)

## Task-Specific Metrics and Evaluation

ALBERT implements different evaluation metrics for each GLUE task:

```mermaid
flowchart LR
    subgraph "Task-Specific Evaluation"
        direction TB
        Model["ALBERT Fine-tuned Model"]
        Predictions["Model Predictions"]
        
        subgraph "Metric Calculations"
            Accuracy["Accuracy<br>Most tasks"]
            MatthewCorr["Matthew's Correlation<br>CoLA"]
            PearsonCorr["Pearson Correlation<br>STS-B"]
        end
        
        BestModel["Best Model Checkpoint"]
    end
    
    Model --> Predictions
    Predictions --> Accuracy
    Predictions --> MatthewCorr
    Predictions --> PearsonCorr
    
    Accuracy --> BestModel
    MatthewCorr --> BestModel
    PearsonCorr --> BestModel
```

### Metrics Implementation:

1. **Standard Classification (MNLI, MRPC, SST-2, QQP, QNLI, RTE, WNLI)**:
   - Accuracy: Proportion of correctly labeled instances
   - Implementation: `tf.metrics.accuracy(labels=label_ids, predictions=predictions)`

2. **CoLA**:
   - Matthew's Correlation: A measure of binary classification quality
   - Implementation: Uses true/false positives/negatives in a correlation calculation
   - Reported as `matthew_corr` metric

3. **STS-B**:
   - Pearson Correlation: Measures linear correlation between predictions and ground truth
   - Implementation: `contrib_metrics.streaming_pearson_correlation(logits, label_ids)`
   - Also reports Mean Squared Error (MSE)

The evaluation loop runs periodically during training (controlled by `save_checkpoints_steps`) and keeps track of the best checkpoint based on the task-specific metric.

Sources: [classifier_utils.py:883-950](classifier_utils.py:883-950), [run_classifier.py:375-479](run_classifier.py:375-479)

## Model Export and Serving

After fine-tuning, models can be exported for deployment:

```mermaid
flowchart LR
    subgraph "Model Export Pipeline"
        BestCheckpoint["Best Model Checkpoint<br>model.ckpt-best"]
        ExportSavedModel["Export SavedModel"]
        ServingInputFn["Serving Input Function"]
        
        subgraph "SavedModel Outputs"
            Probabilities["probabilities"]
            Predictions["predictions"]
            Threshold["threshold (optional)"]
        end
    end
    
    BestCheckpoint --> ExportSavedModel
    ServingInputFn --> ExportSavedModel
    ExportSavedModel --> Probabilities
    ExportSavedModel --> Predictions
    ExportSavedModel --> Threshold
```

### Export Process:

1. **Serving Input Function**:
   - `_serving_input_receiver_fn` creates input placeholders for serving
   - Handles parsing of serialized examples

2. **Threshold Configuration**:
   - Optional classification threshold can be attached to the model
   - Implemented through `_add_threshold_to_model_fn`

3. **Export Command**:
   ```bash
   # Export through run_classifier.py
   python -m albert.run_classifier \
     --export_dir=... \
     --output_dir=... \
     --threshold_to_export=0.5 \
     --task_name=MRPC
   ```

4. **SavedModel Outputs**:
   - `probabilities`: Class probabilities for classification tasks
   - `predictions`: Predicted class indices or regression values
   - `threshold`: Optional threshold value for binary classification

Sources: [run_classifier.py:159-196](run_classifier.py:159-196), [run_classifier.py:543-551](run_classifier.py:543-551)

## Example GLUE Fine-tuning Tutorial

For hands-on experience, the repository includes a Colab notebook that demonstrates fine-tuning ALBERT on GLUE tasks using Cloud TPU. The tutorial shows:

1. Setting up a TPU environment
2. Preparing ALBERT modules
3. Downloading GLUE task data
4. Fine-tuning on a specific task (e.g., MRPC)
5. Evaluating model performance

The notebook provides a practical example of the fine-tuning process with default hyperparameters that work well for most GLUE tasks.

Sources: [albert_glue_fine_tuning_tutorial.ipynb:63-301](albert_glue_fine_tuning_tutorial.ipynb:63-301), [README.md:5-6](README.md:5-6)

## Performance Results

ALBERT has demonstrated strong performance on GLUE benchmark tasks. The table below shows results for ALBERT models of different sizes as reported in the documentation:

| Models           | MNLI     | QNLI     | QQP      | RTE      | SST      | MRPC     | CoLA     | STS      |
|------------------|----------|----------|----------|----------|----------|----------|----------|----------|
| BERT-large       | 86.6     | 92.3     | 91.3     | 70.4     | 93.2     | 88.0     | 60.6     | 90.0     |
| ALBERT (1M)      | 90.4     | 95.2     | 92.0     | 88.1     | 96.8     | 90.2     | 68.7     | 92.7     |
| ALBERT (1.5M)    | 90.8     | 95.3     | 92.2     | 89.2     | 96.9     | 90.9     | 71.4     | 93.0     |

These results demonstrate that ALBERT can achieve state-of-the-art performance across all GLUE tasks.

Sources: [README.md:67-76](README.md:67-76)

---

# Page: SQuAD Question Answering

# SQuAD Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [squad_utils.py](squad_utils.py)

</details>



## Purpose and Scope

This document describes the Stanford Question Answering Dataset (SQuAD) fine-tuning system in ALBERT. It covers the data processing pipeline, model architecture, training procedures, and evaluation methods for both SQuAD v1.1 and SQuAD v2.0 implementations. For information about other fine-tuning tasks such as GLUE classification or RACE multiple choice tasks, see [GLUE Classification Tasks](#4.1) and [RACE Multiple Choice](#4.3).

## System Overview

ALBERT's SQuAD question answering system fine-tunes pre-trained ALBERT models to perform extractive question answering. The system processes questions paired with context paragraphs and predicts answer spans (continuous text segments) within the context that answer the questions.

```mermaid
flowchart TD
    subgraph "SQuAD Question Answering System"
        direction TB
        
        input[["Input: Questions & Contexts"]] --> squadReader["read_squad_examples()"]
        squadReader --> squadExamples["SquadExample objects"]
        squadExamples --> featureConverter["convert_examples_to_features()"]
        featureConverter --> inputFeatures["InputFeatures objects"]
        inputFeatures --> featureWriter["FeatureWriter.process_feature()"]
        featureWriter --> tfrecords["TFRecord Files"]
        
        tfrecords --> inputFn["input_fn_builder()"]
        inputFn --> tpuEstimator["TPUEstimator"]
        
        albertModel["ALBERT Pre-trained Model"] --> tpuEstimator
        
        tpuEstimator --> rawResults["RawResult/RawResultV2 objects"]
        rawResults --> predictionWriter["write_predictions_v1/v2()"]
        
        predictionWriter --> predictions["Answer Predictions"]
        predictions --> evaluator["evaluate_v1/v2()"]
        evaluator --> metrics["Evaluation Metrics\n(F1, Exact Match)"]
    end
```

Sources: [squad_utils.py:134-173](), [squad_utils.py:214-535](), [squad_utils.py:650-705](), [squad_utils.py:1028-1097](), [squad_utils.py:1424-1733](), [README.md:203-269]()

### Key Components

The SQuAD question answering system consists of the following components:

1. **Data Processing**: Converts SQuAD JSON data into model-compatible features
2. **Model Architecture**: Extends ALBERT with task-specific layers for span prediction
3. **Training Pipeline**: Fine-tunes the model using TPUEstimator
4. **Prediction Generation**: Extracts answer spans from context paragraphs
5. **Evaluation**: Calculates metrics like Exact Match and F1 score

## Data Processing Pipeline

The data processing pipeline converts raw SQuAD JSON data into tensor features suitable for model training and evaluation.

```mermaid
flowchart LR
    subgraph "SQuAD Data Processing"
        direction TB
        jsonFile["SQuAD JSON File"] --> readExamples["read_squad_examples()"]
        readExamples --> examples["SquadExample Objects"]
        examples --> convertFeatures["convert_examples_to_features()"]
        spmModel["SentencePiece Model"] --> convertFeatures
        convertFeatures --> features["InputFeatures Objects"]
        features --> featureWriter["FeatureWriter"]
        featureWriter --> tfRecords["TFRecord Files"]
        tfRecords --> inputFn["input_fn_builder()"]
        inputFn --> batchedData["Batched Training Data"]
    end
```

Sources: [squad_utils.py:58-95](), [squad_utils.py:98-131](), [squad_utils.py:134-173](), [squad_utils.py:214-535](), [squad_utils.py:610-647](), [squad_utils.py:650-705]()

### Data Classes

The pipeline uses several key data structures:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `SquadExample` | Represents a single question-context pair | `qas_id`, `question_text`, `paragraph_text`, `start_position`, `is_impossible` |
| `InputFeatures` | Tokenized and encoded features for model input | `input_ids`, `input_mask`, `segment_ids`, `start_position`, `end_position`, `is_impossible` |
| `RawResult`/`RawResultV2` | Model prediction outputs | `start_log_prob`, `end_log_prob`, `cls_logits` (v2 only) |
| `_PrelimPrediction` | Intermediate prediction result | `feature_index`, `start_index`, `end_index`, `start_log_prob`, `end_log_prob` |
| `_NbestPrediction` | N-best prediction with scores | `text`, `start_log_prob`, `end_log_prob` |

Sources: [squad_utils.py:58-95](), [squad_utils.py:98-131](), [squad_utils.py:39-55]()

### Data Processing Steps

1. **Read Examples**: Parse SQuAD JSON using `read_squad_examples()`
2. **Tokenization and Feature Conversion**: Convert examples to features using `convert_examples_to_features()`
   - Tokenize using SentencePiece
   - Handle context-to-token alignment
   - Generate training features with answer positions
3. **TFRecord Creation**: Write features to TFRecord files using `FeatureWriter`
4. **Input Pipeline**: Create input function with `input_fn_builder()` for TPUEstimator

Sources: [squad_utils.py:134-173](), [squad_utils.py:214-535](), [squad_utils.py:610-647](), [squad_utils.py:650-705]()

## Model Architecture

The model architecture builds upon the pre-trained ALBERT model with task-specific layers for span prediction.

```mermaid
flowchart TD
    subgraph "SQuAD Model Architecture"
        direction TB
        
        inputs["Inputs\n(input_ids, input_mask, segment_ids)"] --> albertModel["ALBERT Model\n(Pre-trained)"]
        albertModel --> embeddings["Contextualized Token Embeddings"]
        
        subgraph "SQuAD v1.1 Layers"
            embeddings --> startLogitsV1["Dense Layer\n(Start Position)"]
            embeddings --> endLogitsV1["Dense Layer\n(End Position)"]
            
            startLogitsV1 --> startScoresV1["start_logits"]
            endLogitsV1 --> endScoresV1["end_logits"]
        end
        
        subgraph "SQuAD v2.0 Additional Layers"
            embeddings --> startLogitsV2["Dense Layer\n(Start Position)"]
            embeddings --> beam["Beam Search\n(start_n_top x end_n_top)"]
            startLogitsV2 --> beam
            beam --> endLogitsV2["Dense Layer\n(End Position)"]
            
            embeddings --> clsFeature["CLS Feature"]
            startLogitsV2 --> startFeature["Start Position Feature"]
            clsFeature --> ansClassifier["Answerability Classifier"]
            startFeature --> ansClassifier
            
            startLogitsV2 --> startScoresV2["start_top_log_probs"]
            endLogitsV2 --> endScoresV2["end_top_log_probs"]
            ansClassifier --> clsLogits["cls_logits"]
        end
    end
```

Sources: [squad_utils.py:708-746](), [squad_utils.py:1428-1574]()

### SQuAD v1.1 Model

For SQuAD v1.1, the model uses a simpler architecture:

1. ALBERT encoder processes input tokens to produce contextualized embeddings
2. Two dense layers project the embeddings to start and end position logits
3. Start and end logits are used during training to compute loss against labeled positions
4. During inference, the model selects positions with highest probability scores

Implementation: [squad_utils.py:708-746]()

### SQuAD v2.0 Model

For SQuAD v2.0, the model is extended to handle unanswerable questions:

1. Same ALBERT encoder as v1.1
2. Uses beam search to find optimal start and end positions
   - Top `start_n_top` start positions are considered
   - For each start position, finds top `end_n_top` end positions
3. Additional classifier layer to predict answer existence:
   - Uses [CLS] token representation and start position features
   - Outputs a classifier score used for determining question answerability

Implementation: [squad_utils.py:1428-1574]()

## Training and Prediction Pipeline

The training and prediction process combines the data pipeline and model architecture.

```mermaid
flowchart TD
    subgraph "SQuAD Training and Prediction Pipeline"
        direction TB
        
        trainFile["Training File"] --> readExamples["read_squad_examples()"]
        readExamples --> trainExamples["Train Examples"]
        trainExamples --> convertFeatures["convert_examples_to_features()"]
        convertFeatures --> trainFeatures["Train Features"]
        trainFeatures --> tfRecords["TFRecord Files"]
        
        tfRecords --> inputFn["input_fn_builder()"]
        inputFn --> estimator["TPUEstimator"]
        
        modelFn["v1/v2_model_fn_builder()"] --> estimator
        checkpoints["Pre-trained ALBERT Checkpoint"] --> estimator
        
        estimator --> trainedModel["Trained Model"]
        
        predictFile["Prediction File"] --> readPredictExamples["read_squad_examples()"]
        readPredictExamples --> predictExamples["Predict Examples"]
        predictExamples --> convertPredictFeatures["convert_examples_to_features()"]
        convertPredictFeatures --> predictFeatures["Predict Features"]
        
        predictFeatures --> predictInputFn["input_fn_builder()"]
        predictInputFn --> trainedModel
        
        trainedModel --> rawResults["RawResult/RawResultV2"]
        rawResults --> accumulate["accumulate_predictions_v1/v2()"]
        accumulate --> write["write_predictions_v1/v2()"]
        write --> predictions["Prediction JSON"]
        
        predictions --> evaluate["evaluate_v1/v2()"]
        evaluate --> metrics["Evaluation Metrics"]
    end
```

Sources: [README.md:203-269](), [squad_utils.py:749-852](), [squad_utils.py:1578-1689](), [squad_utils.py:855-1026](), [squad_utils.py:1232-1425]()

### Training Process

1. Data is read, processed, and converted to TFRecord format
2. `v1/v2_model_fn_builder()` creates a function for TPUEstimator
3. Training uses:
   - Cross-entropy loss for start/end positions
   - Additional answerability loss for SQuAD v2.0
4. Optimization uses AdamW with warmup and linear decay
5. Checkpoints are saved periodically during training

### Prediction Process

1. Model makes predictions on test examples
2. Predictions are accumulated and post-processed:
   - `accumulate_predictions_v1/v2()` collects raw logits
   - `write_predictions_v1/v2()` converts logits to answer text
   - SQuAD v2.0 applies a threshold to determine unanswerable questions
3. Evaluation computes metrics:
   - Exact Match: Percentage of predictions matching references exactly
   - F1 Score: Word-level overlap between predictions and references
   - SQuAD v2.0 adds metrics for handling unanswerable questions

Sources: [squad_utils.py:855-1026](), [squad_utils.py:1028-1097](), [squad_utils.py:1232-1425](), [squad_utils.py:1693-1733]()

## Usage and Command-Line Interface

To fine-tune ALBERT on SQuAD v1.1, use the following command:

```
python -m albert.run_squad_v1 \
  --albert_config_file=... \
  --output_dir=... \
  --train_file=... \
  --predict_file=... \
  --train_feature_file=... \
  --predict_feature_file=... \
  --predict_feature_left_file=... \
  --init_checkpoint=... \
  --spm_model_file=... \
  --do_lower_case \
  --max_seq_length=384 \
  --doc_stride=128 \
  --max_query_length=64 \
  --do_train=true \
  --do_predict=true \
  --train_batch_size=48 \
  --predict_batch_size=8 \
  --learning_rate=5e-5 \
  --num_train_epochs=2.0 \
  --warmup_proportion=.1 \
  --save_checkpoints_steps=5000 \
  --n_best_size=20 \
  --max_answer_length=30
```

For SQuAD v2.0, use the `run_squad_v2.py` script with similar parameters.

Sources: [README.md:203-269]()

### Using TF-Hub Modules

The system also supports loading pre-trained ALBERT models from TF-Hub:

```
python -m albert.run_squad_v1 \
  --albert_hub_module_handle=https://tfhub.dev/google/albert_base/1 \
  --output_dir=... \
  [other parameters...]
```

Sources: [README.md:236-240]()

## Performance

ALBERT achieves state-of-the-art performance on both SQuAD v1.1 and v2.0 benchmarks:

| Model | SQuAD1.1 (dev) | SQuAD2.0 (dev) | SQuAD2.0 (test) |
|-------|----------------|----------------|-----------------|
| ALBERT-base v2 | 90.2/83.2 | 82.1/79.3 | - |
| ALBERT-large v2 | 91.8/85.2 | 84.9/81.8 | - |
| ALBERT-xlarge v2 | 92.9/86.4 | 87.9/84.1 | - |
| ALBERT-xxlarge v2 | 94.6/89.1 | 89.8/86.9 | 90.9/88.1 |

*Note: Metrics shown as Exact Match/F1 score*

Sources: [README.md:33-44](), [README.md:78-89]()

## Conclusion

The SQuAD Question Answering system in ALBERT provides a comprehensive implementation for extractive question answering. It supports both SQuAD v1.1 and v2.0 versions with appropriate architectural differences and evaluation metrics. The system demonstrates how to fine-tune pre-trained ALBERT models for a specific downstream task with state-of-the-art results.

---

# Page: SQuAD v1.1

# SQuAD v1.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_squad_v1.py](run_squad_v1.py)
- [squad_utils.py](squad_utils.py)

</details>



This document describes how to fine-tune the ALBERT model on the Stanford Question Answering Dataset (SQuAD) v1.1 using the ALBERT codebase. For information about fine-tuning on SQuAD v2.0, which includes unanswerable questions, see [SQuAD v2.0](#4.2.2).

## Overview

SQuAD v1.1 is a reading comprehension dataset consisting of questions posed on a set of Wikipedia articles, where the answer to each question is a segment of text (span) from the corresponding passage. The task is to predict the answer span given a question and context paragraph.

The ALBERT implementation for SQuAD v1.1 fine-tuning provides:

1. Data processing utilities for SQuAD format
2. Model architecture adaptations for span prediction
3. Training and evaluation pipeline
4. Performance measurement using Exact Match (EM) and F1 score

Sources: [squad_utils.py:15-15](), [run_squad_v1.py:15-15]()

## SQuAD v1.1 Fine-tuning Pipeline

### Diagram: SQuAD v1.1 Fine-tuning Workflow

```mermaid
flowchart TD
    subgraph "Data Processing"
        Squad["SQuAD v1.1 JSON"] --> ReadExamples["read_squad_examples()"]
        ReadExamples --> Examples["SquadExample objects"]
        Examples --> ConvertFeatures["convert_examples_to_features()"]
        ConvertFeatures --> Features["InputFeatures"]
        Features --> TFWriter["FeatureWriter"]
        TFWriter --> TFRecords["TFRecord Files"]
    end

    subgraph "Model Training"
        TFRecords --> InputFn["input_fn_builder()"]
        InputFn --> TPUEstimator["TPUEstimator"]
        PreTrainedALBERT["Pre-trained ALBERT Checkpoint"] --> TPUEstimator
        TPUEstimator --> TrainedModel["Fine-tuned Model"]
    end

    subgraph "Prediction & Evaluation"
        TrainedModel --> Predict["estimator.predict()"]
        EvalExamples["Evaluation Examples"] --> Predict
        Predict --> RawResults["RawResult objects"]
        RawResults --> Accumulate["accumulate_predictions_v1()"]
        Accumulate --> Write["write_predictions_v1()"]
        Write --> Predictions["predictions.json"]
        Predictions --> Evaluate["evaluate_v1()"]
        Evaluate --> Metrics["EM & F1 Scores"]
    end
```

Sources: [run_squad_v1.py:245-522](), [squad_utils.py:134-173](), [squad_utils.py:214-535](), [squad_utils.py:707-852]()

## Data Preparation

### Example and Feature Creation

The SQuAD v1.1 processing pipeline starts with reading JSON data and creating structured representations:

1. **SquadExample**: Represents a single question-answer pair with its context paragraph
2. **InputFeatures**: Tokenized and encoded representations ready for model input

### Diagram: SQuAD Example to Model Input Conversion

```mermaid
flowchart LR
    subgraph "JSON Data"
        SQuADJSON["SQuAD JSON"] --> |"read_squad_examples()"| Examples["SquadExample"]
    end

    subgraph "Example Structure"
        Examples --> QasId["qas_id"]
        Examples --> Question["question_text"]
        Examples --> Paragraph["paragraph_text"]
        Examples --> Answer["orig_answer_text"]
        Examples --> StartPos["start_position"]
    end

    subgraph "Feature Generation"
        Examples --> |"convert_examples_to_features()"| Features["InputFeatures"]
        Tokenizer["ALBERT Tokenizer"] --> Features
    end

    subgraph "Feature Structure"
        Features --> UniqueId["unique_id"]
        Features --> InputIds["input_ids"]
        Features --> InputMask["input_mask"]
        Features --> SegmentIds["segment_ids"]
        Features --> TokenMap["token_to_orig_map"]
        Features --> StartTarget["start_position"]
        Features --> EndTarget["end_position"]
    end

    Features --> |"FeatureWriter"| TFRecords["TFRecord Files"]
```

The data preparation process handles several challenges:

1. **Long contexts**: Uses sliding window approach with `doc_stride` to handle paragraphs longer than the maximum sequence length
2. **Token alignment**: Maps tokenized pieces back to original text for answer extraction
3. **Maximum context**: Tracks which span has the most context for overlapping tokens

Sources: [squad_utils.py:58-95](), [squad_utils.py:98-131](), [squad_utils.py:134-173](), [squad_utils.py:214-535](), [run_squad_v1.py:285-333]()

## Model Architecture

ALBERT is adapted for SQuAD v1.1 by adding a span prediction head on top of the base model.

### Diagram: ALBERT SQuAD v1.1 Model Architecture

```mermaid
flowchart TD
    subgraph "Input Layer"
        InputIds["input_ids"] --> Embedding["ALBERT Embedding Layer"]
        InputMask["input_mask"] --> Embedding
        SegmentIds["segment_ids"] --> Embedding
    end

    Embedding --> Encoder["ALBERT Transformer Encoder"]
    Encoder --> SequenceOutput["Sequence Output [batch_size, seq_length, hidden_size]"]

    subgraph "SQuAD Head"
        SequenceOutput --> OutputWeights["Output Weights (2, hidden_size)"]
        OutputWeights --> Logits["Logits [batch_size, seq_length, 2]"]
        Logits --> |"Transpose"| TransposedLogits["Logits [2, batch_size, seq_length]"]
        TransposedLogits --> |"Unstack"| StartLogits["start_logits"]
        TransposedLogits --> |"Unstack"| EndLogits["end_logits"]
    end

    subgraph "Loss Computation (Training)"
        StartLogits --> StartLoss["Start Position Loss"]
        EndLogits --> EndLoss["End Position Loss"]
        StartLoss --> TotalLoss["Total Loss"]
        EndLoss --> TotalLoss
    end

    subgraph "Prediction (Inference)"
        StartLogits --> |"argmax + post-processing"| AnswerStart["Answer Start Index"]
        EndLogits --> |"argmax + post-processing"| AnswerEnd["Answer End Index"]
        AnswerStart --> AnswerText["Answer Text"]
        AnswerEnd --> AnswerText
    end
```

The model applies a simple linear layer on top of the ALBERT outputs to predict two sets of logits:
1. Start position logits: Likelihood of each token being the start of the answer
2. End position logits: Likelihood of each token being the end of the answer

Sources: [squad_utils.py:708-746](), [squad_utils.py:749-852]()

## Training Process

### Configuration Parameters

Key parameters for SQuAD v1.1 fine-tuning:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_seq_length` | Maximum input sequence length | 384 |
| `doc_stride` | Stride for sliding window through long documents | 128 |
| `max_query_length` | Maximum question length | 64 |
| `n_best_size` | Number of predictions to generate per question | 20 |
| `max_answer_length` | Maximum length of predicted answer spans | 30 |
| `learning_rate` | Initial learning rate | 5e-5 |
| `num_train_epochs` | Number of training epochs | 3.0 |
| `train_batch_size` | Batch size for training | 32 |
| `predict_batch_size` | Batch size for prediction | 8 |

Sources: [run_squad_v1.py:48-179]()

### Loss Function

The loss function combines the start and end position losses:

1. Each position is converted to one-hot vectors
2. Log softmax is applied to the logits
3. Cross-entropy loss is computed for start and end positions
4. The total loss is the average of start and end losses

```
def compute_loss(logits, positions):
    one_hot_positions = tf.one_hot(
        positions, depth=seq_length, dtype=tf.float32)
    log_probs = tf.nn.log_softmax(logits, axis=-1)
    loss = -tf.reduce_mean(
        tf.reduce_sum(one_hot_positions * log_probs, axis=-1))
    return loss

total_loss = (start_loss + end_loss) / 2.0
```

Sources: [squad_utils.py:814-828]()

## Prediction and Evaluation

### Prediction Process

The prediction process involves:

1. **Generate logits**: Run the model to get start and end logits for each position
2. **Find best spans**: Find the top n_best_size start and end indices
3. **Filter valid spans**: Apply constraints (start ≤ end, max length, etc.)
4. **Score and rank**: Rank spans by the sum of start and end logit scores
5. **Extract text**: Map token indices back to original text to get answer strings

### Diagram: Prediction and Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Prediction Generation"
        Model["Fine-tuned Model"] --> Predict["estimator.predict()"]
        Predict --> RawResults["RawResult objects"]
        RawResults --> BestSpans["_get_best_indexes()"]
        BestSpans --> PrelimPredictions["_PrelimPrediction objects"]
        PrelimPredictions --> |"Filter & Rank"| NBestPredictions["_NbestPrediction objects"]
        NBestPredictions --> FinalPredictions["predictions.json"]
    end

    subgraph "Evaluation"
        FinalPredictions --> ExactMatch["exact_match_score()"]
        FinalPredictions --> F1Score["f1_score()"]
        ExactMatch --> FinalMetrics["Evaluation Results"]
        F1Score --> FinalMetrics
    end
```

### Evaluation Metrics

SQuAD v1.1 uses two evaluation metrics:

1. **Exact Match (EM)**: Percentage of predictions that exactly match any of the ground truth answers
2. **F1 Score**: Average word-level F1 score between prediction and ground truth

Preprocessing for evaluation:
- Lowercase all text
- Remove articles, punctuation, and extra whitespace

Sources: [squad_utils.py:855-987](), [squad_utils.py:1029-1096](), [run_squad_v1.py:402-440]()

## Using the SQuAD v1.1 Fine-tuning

### Required Files

- Pre-trained ALBERT model checkpoint
- ALBERT configuration file
- SentencePiece model file
- SQuAD v1.1 dataset (train and dev files)

### Running Fine-tuning

The main script for fine-tuning is `run_squad_v1.py`. An example command:

```bash
python run_squad_v1.py \
  --albert_config_file=albert_config.json \
  --vocab_file=vocab.txt \
  --spm_model_file=spm.model \
  --output_dir=squad_output \
  --train_file=train-v1.1.json \
  --predict_file=dev-v1.1.json \
  --predict_feature_file=dev.tf_record \
  --predict_feature_left_file=dev_examples.pkl \
  --init_checkpoint=albert_checkpoint \
  --do_train=true \
  --do_predict=true \
  --train_batch_size=32 \
  --predict_batch_size=8 \
  --learning_rate=3e-5 \
  --num_train_epochs=2.0 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --save_checkpoints_steps=5000
```

### Model Export

The fine-tuned model can be exported for serving in two formats:
1. SavedModel format for TensorFlow Serving
2. TFLite model for mobile/edge deployment

Sources: [run_squad_v1.py:523-540]()

## Implementation Notes

### Sliding Window for Long Documents

For documents longer than the maximum sequence length:
- The document is split into chunks with a sliding window
- Each chunk has overlap controlled by the `doc_stride` parameter
- This ensures all parts of the document are processed
- A "max context" mechanism ensures that each token gets its most informative representation

### Performance Optimization

The implementation includes several optimizations for TPU training:
- Input data is pre-processed and stored as TFRecord files
- The TPUEstimator API is used for efficient TPU usage
- Features are cached to avoid repeated processing

Sources: [squad_utils.py:538-571](), [run_squad_v1.py:260-280]()

## Debugging and Monitoring

During training and evaluation:
- Checkpoints are saved according to `save_checkpoints_steps`
- Evaluation runs continuously on newly saved checkpoints
- The best model is tracked and saved as a special checkpoint (`model.ckpt-best`)
- Detailed metrics are logged to `eval_results.txt`

Sources: [run_squad_v1.py:440-516]()

---

# Page: SQuAD v2.0

# SQuAD v2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_squad_v2.py](run_squad_v2.py)
- [squad_utils.py](squad_utils.py)

</details>



## Overview

This document details the implementation of the SQuAD v2.0 question answering fine-tuning system in the ALBERT codebase. It covers the data processing pipeline, model architecture, training process, and evaluation procedure specifically adapted for SQuAD v2.0. For information about SQuAD v1.1 implementation, see [SQuAD v1.1](#4.2.1).

SQuAD v2.0 extends SQuAD v1.1 by including unanswerable questions, requiring models to not only find answer spans but also determine when no answer is possible given the context.

## Data Format and Processing

SQuAD v2.0 data is provided in JSON format, with each example containing passages, questions, and, for training data, answer annotations including an `is_impossible` flag to indicate unanswerable questions.

### Reading SQuAD Examples

The system first reads examples from the SQuAD v2.0 JSON file using the `read_squad_examples` function:

```mermaid
flowchart LR
    SQuADJSON["SQuAD v2.0 JSON File"] --> ReadFunction["read_squad_examples()"]
    ReadFunction --> Examples["SquadExample Objects"]
    Examples --> |"Training"| ConvertFunction["convert_examples_to_features()"]
    Examples --> |"Prediction"| ConvertFunction
    ConvertFunction --> Features["InputFeatures"]
    Features --> |"Training"| TFRecords["TFRecord Files"]
    Features --> |"Prediction"| FeatureDict["Feature Dictionary"]
```

Sources: [squad_utils.py:134-173](), [run_squad_v2.py:258-259](), [run_squad_v2.py:331-332]()

For each SQuAD example, the following information is extracted:
- Question text
- Paragraph (context) text
- Unique question ID
- For training data:
  - Whether the question is answerable (`is_impossible` flag)
  - Original answer text and start position (if answerable)

### Feature Conversion

Examples are then converted to model-compatible features:

```mermaid
flowchart TD
    subgraph FeatureConversion["Feature Conversion Process"]
        direction LR
        Example["SquadExample"] --> Tokenize["Tokenize Question and Context"]
        Tokenize --> SlidingWindow["Apply Sliding Window for Long Contexts"]
        SlidingWindow --> CreateFeatures["Create InputFeatures"]
        CreateFeatures --> HandleUnanswerable["Special Handling for Unanswerable Questions"]
    end
    
    subgraph InputFeature["InputFeature Contents"]
        direction TB
        UniqueID["unique_id"]
        InputIDs["input_ids (tokens)"]
        InputMask["input_mask"]
        SegmentIDs["segment_ids"]
        PMask["p_mask (for v2.0)"]
        StartPos["start_position"]
        EndPos["end_position"]
        IsImpossible["is_impossible"]
    end
    
    FeatureConversion --> InputFeature
```

Sources: [squad_utils.py:214-535](), [run_squad_v2.py:297-310](), [run_squad_v2.py:342-362]()

Key details in feature conversion for SQuAD v2.0:

1. Questions and contexts are tokenized using SentencePiece tokenization
2. For unanswerable questions, `start_position` and `end_position` are set to `0` (the `[CLS]` token position)
3. `is_impossible` flag is included in the features
4. A new `p_mask` tensor is added specifically for v2.0 to mask invalid positions for answer prediction

## Model Architecture

ALBERT is extended for SQuAD v2.0 with specific components to handle the unanswerable questions:

```mermaid
flowchart TD
    subgraph ALBERTModel["ALBERT Base"]
        ALBERTInput["Input Embeddings"] --> ALBERTEncoder["ALBERT Encoder"]
        ALBERTEncoder --> EncoderOutput["Encoder Output Sequence"]
    end
    
    subgraph SQuADv2Components["SQuAD v2.0 Extensions"]
        EncoderOutput --> StartLogits["Start Position Logits"]
        EncoderOutput --> EndLogits["End Position Logits"]
        EncoderOutput --> CLSFeature["[CLS] Representation"]
        StartLogits --> StartProbs["Start Position Probabilities"]
        StartProbs --> AnsFeature["Answer Span Representation"]
        CLSFeature --> AnswerClassifier["Answerability Classifier"]
        AnsFeature --> AnswerClassifier
        AnswerClassifier --> CLSLogits["CLS Logits (answerable probability)"]
    end
    
    ALBERTModel --> SQuADv2Components
```

Sources: [squad_utils.py:1428-1574](), [run_squad_v2.py:270-282]()

Key components of the SQuAD v2.0 model:

1. **Start and End Position Prediction**:
   - Dense layers predict start and end logits for answer spans
   - During inference, beam search is used with beam sizes `start_n_top` and `end_n_top`

2. **Answerability Classification**:
   - A classifier using the `[CLS]` token representation and the predicted answer span representation
   - Outputs a single logit indicating whether the question is answerable
   - During training, this classifier is trained on the `is_impossible` label

## Training Process

The training process incorporates both answer span prediction and answerability classification:

```mermaid
flowchart LR
    subgraph TrainingData["Training Data"]
        TFRecord["TF Records"] --> InputFn["input_fn_builder()"]
        InputFn --> BatchedFeatures["Batched Features"]
    end
    
    subgraph ModelTraining["Model Training"]
        BatchedFeatures --> ModelFn["v2_model_fn_builder()"]
        ModelFn --> ForwardPass["Forward Pass"]
        ForwardPass --> SpanLoss["Span Prediction Loss"]
        ForwardPass --> ClassLoss["Answerability Classification Loss"]
        SpanLoss --> CombinedLoss["Combined Loss"]
        ClassLoss --> CombinedLoss
        CombinedLoss --> OptimizeStep["Optimization Step"]
    end
    
    TrainingData --> ModelTraining
```

Sources: [squad_utils.py:1580-1690](), [run_squad_v2.py:318-326]()

The loss function combines:
1. The span prediction loss (start and end position cross-entropy loss)
2. The answerability classification loss (binary cross-entropy)

```
total_loss = (start_loss + end_loss) * 0.5 + regression_loss * 0.5
```

The model is optimized using the ADAM optimizer with weight decay and linear warmup.

## Inference and Evaluation

During inference, the model first predicts answer spans and answerability scores, then determines the final predictions:

```mermaid
flowchart TD
    subgraph InferenceProcess["Inference Process"]
        direction TB
        ModelPredictions["Model Predictions"] --> AccumulateV2["accumulate_predictions_v2()"]
        AccumulateV2 --> WritePredictions["write_predictions_v2()"]
        WritePredictions --> FindThreshold["find_best_thresh()"]
        FindThreshold --> FinalPredictions["Final Predictions"]
    end
    
    subgraph Outputs["Output Files"]
        direction LR
        PredictionFile["predictions.json"]
        NBestFile["nbest_predictions.json"]
        NullLogOddsFile["null_odds.json"]
    end
    
    InferenceProcess --> Outputs
    FinalPredictions --> EvaluateV2["evaluate_v2()"]
    EvaluateV2 --> Metrics["Evaluation Metrics"]
```

Sources: [squad_utils.py:1230-1425](), [squad_utils.py:1693-1733](), [run_squad_v2.py:377-425]()

The key components in inference are:

1. **Prediction Accumulation**: Collects and processes model outputs across all feature splits
2. **Answer Selection**:
   - For each question, selects the highest scoring answer span
   - Applies a threshold to the answerability score to determine if the question should be answered
3. **Threshold Finding**: Determines the optimal threshold for predicting "no answer"
4. **Evaluation**:
   - Computes exact match and F1 scores for answerable questions
   - Calculates accuracy for identifying unanswerable questions
   - Combines metrics for an overall score

### Handling Unanswerable Questions

A critical part of SQuAD v2.0 is determining when to predict "no answer". This is done using the model's `cls_logits`:

```mermaid
flowchart TD
    subgraph ThresholdProcess["No-Answer Threshold Process"]
        Predictions["Predictions"] --> ScoreNull["Score for No Answer (cls_logits)"]
        ScoreNull --> ApplyThreshold{"score > threshold?"}
        ApplyThreshold -->|"Yes"| PredictNoAnswer["Predict No Answer"]
        ApplyThreshold -->|"No"| PredictBestSpan["Predict Best Answer Span"]
    end
    
    subgraph ThresholdOptimization["Optimal Threshold Finding"]
        EvalData["Evaluation Data"]
        PredictionScores["Prediction Scores"]
        NoAnswerScores["No-Answer Scores"]
        
        EvalData --> FindBestThresh["find_all_best_thresh()"]
        PredictionScores --> FindBestThresh
        NoAnswerScores --> FindBestThresh
        FindBestThresh --> OptimalThreshold["Optimal Threshold"]
    end
    
    ThresholdProcess --> Metrics["Final Metrics"]
    ThresholdOptimization --> ThresholdProcess
```

Sources: [squad_utils.py:1193-1222](), [squad_utils.py:1301-1424]()

The threshold optimization process:
1. Tries different thresholds for predicting "no answer"
2. Evaluates performance on development set for each threshold
3. Selects the threshold that maximizes F1 score
4. Re-applies the optimal threshold to generate final predictions

## Usage and Configuration

To run SQuAD v2.0 fine-tuning, use the `run_squad_v2.py` script with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `albert_config_file` | Path to ALBERT config file | Required |
| `spm_model_file` | Path to SentencePiece model file | Required |
| `vocab_file` | Path to vocabulary file | Required |
| `output_dir` | Directory for outputs | Required |
| `train_file` | Path to SQuAD v2.0 training data | Required for training |
| `predict_file` | Path to SQuAD v2.0 evaluation data | Required for prediction |
| `max_seq_length` | Maximum sequence length | 384 |
| `doc_stride` | Stride for sliding window | 128 |
| `max_query_length` | Maximum query length | 64 |
| `start_n_top` | Beam size for start positions | 5 |
| `end_n_top` | Beam size for end positions | 5 |
| `n_best_size` | Number of predictions to generate | 20 |
| `max_answer_length` | Maximum answer length | 30 |
| `dropout_prob` | Dropout probability | 0.1 |

Sources: [run_squad_v2.py:46-180]()

### Example Command

```
python run_squad_v2.py \
  --albert_config_file=albert_config.json \
  --vocab_file=30k-clean.vocab \
  --spm_model_file=30k-clean.model \
  --output_dir=squad_output \
  --train_file=train-v2.0.json \
  --predict_file=dev-v2.0.json \
  --train_feature_file=train_features.tf_record \
  --predict_feature_file=predict_features.tf_record \
  --predict_feature_left_file=predict_features.pkl \
  --init_checkpoint=pretrained_model/model.ckpt \
  --do_train=true \
  --do_predict=true \
  --train_batch_size=4 \
  --predict_batch_size=4 \
  --learning_rate=3e-5 \
  --num_train_epochs=2 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --start_n_top=5 \
  --end_n_top=5
```

Sources: [run_squad_v2.py:218-509]()

## Evaluation Process

SQuAD v2.0 evaluation is more complex than v1.1 due to the presence of unanswerable questions:

```mermaid
flowchart LR
    subgraph EvaluationSteps["SQuAD v2.0 Evaluation Steps"]
        direction TB
        Predictions["Predictions"] --> RawScores["get_raw_scores()"]
        RawScores --> ApplyThreshold["apply_no_ans_threshold()"]
        ApplyThreshold --> MakeEvalDict["make_eval_dict()"]
        NoAnsProbs["No-Answer Probabilities"] --> FindBestThresh["find_all_best_thresh()"]
        FindBestThresh --> BestThresh["Best Threshold"]
        BestThresh --> ReApply["Re-apply Best Threshold"]
        ReApply --> FinalMetrics["Final Metrics"]
    end
    
    subgraph Metrics["Key Metrics"]
        direction LR
        F1["F1 Score"]
        EM["Exact Match"]
        HasAnsF1["Has-Answer F1"]
        HasAnsEM["Has-Answer EM"]
        NoAnsF1["No-Answer F1"]
        NoAnsEM["No-Answer EM"]
        BestF1["Best F1"]
        BestThreshold["Best F1 Threshold"]
    end
    
    EvaluationSteps --> Metrics
```

Sources: [squad_utils.py:1100-1227](), [squad_utils.py:1693-1733]()

The system reports detailed metrics including:
1. **Overall metrics**: F1 and Exact Match across all questions
2. **Has-answer metrics**: Scores only on answerable questions
3. **No-answer metrics**: Accuracy at identifying unanswerable questions
4. **Best threshold**: The threshold with the highest F1 score
5. **Best F1**: The F1 score at the best threshold

## Conclusion

The SQuAD v2.0 implementation in ALBERT extends the base question-answering system with specialized components to handle unanswerable questions. The key additions include answerability classification, threshold-based no-answer prediction, and specialized evaluation metrics. This implementation demonstrates state-of-the-art performance on the SQuAD v2.0 benchmark by leveraging ALBERT's efficient architecture combined with a robust approach to unanswerable question detection.

---

# Page: RACE Multiple Choice

# RACE Multiple Choice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [race_utils.py](race_utils.py)
- [run_race.py](run_race.py)

</details>



## Purpose and Overview

This document covers the fine-tuning system for ALBERT on the RACE (Reading Comprehension from Examinations) dataset. RACE is a multiple-choice reading comprehension task where the model must select the correct answer from four options based on a given passage. This system provides data processing utilities, model definition, and training/evaluation procedures specifically optimized for multiple-choice tasks.

For information about other fine-tuning tasks, see [GLUE Classification Tasks](#4.1) or [SQuAD Question Answering](#4.2).

## RACE Dataset Structure

The RACE dataset consists of:
- English passages from middle and high school exams
- Multiple-choice questions (4 options: A, B, C, D) for each passage
- Two difficulty levels: RACE-Middle and RACE-High

The dataset is organized in the following directory structure:
```
RACE/
├── train/
│   ├── high/
│   │   └── all.txt
│   └── middle/
│       └── all.txt
├── dev/
│   ├── high/
│   │   └── all.txt
│   └── middle/
│       └── all.txt
└── test/
    ├── high/
    │   └── all.txt
    └── middle/
        └── all.txt
```

Each `all.txt` file contains JSON lines, where each line represents a reading passage with multiple questions.

Sources: [race_utils.py:104-147]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        RaceProcessor["RaceProcessor"] --> ReadExamples["read_examples"]
        ReadExamples --> InputExample["InputExample"]
        InputExample --> ConvertSingle["convert_single_example"]
        ConvertSingle --> FileBased["file_based_convert_examples_to_features"]
        FileBased --> TFRecord["TFRecord Files"]
    end

    subgraph "Model Architecture"
        TFRecord --> TPUEstimator["TPUEstimator"]
        TPUEstimator --> ModelFn["model_fn"]
        ModelFn --> CreateModel["create_model"]
        CreateModel --> AlbertModel["ALBERT Model"]
        AlbertModel --> OutputLayer["Output Layer"]
        OutputLayer --> Softmax["Softmax over 4 options"]
    end

    subgraph "Training & Evaluation"
        RunRace["run_race.py"] --> TrainLoop["Training Loop"]
        TrainLoop --> EvalProcess["Evaluation Process"]
        EvalProcess --> SaveBest["Save Best Checkpoint"]
    end

    RaceProcessor -.-> RunRace
    TFRecord -.-> RunRace
    TPUEstimator -.-> RunRace
```

Sources: [race_utils.py:34-432](), [run_race.py:168-451]()

## Data Processing Components

### RaceProcessor Class

The `RaceProcessor` handles loading and preprocessing RACE dataset examples:

```mermaid
flowchart TD
    subgraph "RaceProcessor Functionality"
        Init["__init__(use_spm, do_lower_case, high_only, middle_only)"]
        GetTrain["get_train_examples(data_dir)"]
        GetDev["get_dev_examples(data_dir)"]
        GetTest["get_test_examples(data_dir)"]
        ReadExamples["read_examples(data_dir)"]
        ProcessText["process_text(text)"]
        GetLabels["get_labels() -> ['A','B','C','D']"]
    end
    
    GetTrain --> ReadExamples
    GetDev --> ReadExamples
    GetTest --> ReadExamples
    ReadExamples --> ProcessText
    
    subgraph "Example Processing"
        ReadJSON["Read JSON data"]
        ParseQuestions["Parse questions, options, passages"]
        CreateExamples["Create InputExample objects"]
    end
    
    ReadExamples --> ReadJSON
    ReadJSON --> ParseQuestions
    ParseQuestions --> CreateExamples
```

Key parameters:
- `use_spm`: Whether to use SentencePiece tokenization
- `do_lower_case`: Whether to lowercase text
- `high_only`/`middle_only`: Whether to only use high/middle school examples

Sources: [race_utils.py:69-147]()

### InputExample Class

`InputExample` represents a single RACE instance:

| Field | Type | Description |
|-------|------|-------------|
| `example_id` | string | Unique identifier |
| `context_sentence` | string | The reading passage |
| `start_ending` | string | Not used for RACE (set to None) |
| `endings` | list | Four question-answer combinations |
| `label` | int | Index of correct answer (0-3 corresponding to A-D) |

Sources: [race_utils.py:34-66]()

### Feature Conversion Process

```mermaid
flowchart LR
    subgraph "Feature Conversion"
        Example["InputExample"] --> TokenizeContext["Tokenize context"]
        Example --> TokenizeEndings["Tokenize 4 Q&A options"]
        
        TokenizeContext --> FormatInput["Format input sequences"]
        TokenizeEndings --> FormatInput
        
        FormatInput --> CreateFeatures["Create input features"]
        CreateFeatures --> WriteTFRecord["Write to TFRecord"]
    end
    
    subgraph "Input Format"
        Format["[CLS] context [SEP] question-answer [SEP]"]
    end
    
    FormatInput --> Format
```

The feature conversion process:
1. Tokenizes the context passage
2. For each of the 4 options:
   - Tokenizes the question-answer text
   - Creates input sequence: `[CLS] context [SEP] question-answer [SEP]`
   - Truncates if needed to stay within `max_seq_length`
   - Creates input IDs, input mask, and segment IDs
3. Writes all 4 sequences as a single TFRecord example

Sources: [race_utils.py:150-280]()

## Model Architecture

The RACE fine-tuning model has a unique architecture to handle multiple-choice tasks:

```mermaid
flowchart TD
    subgraph "Multiple-Choice Model Structure"
        Inputs["Inputs (4 options per example)"] 
        Reshape["Reshape to process each option"]
        ALBERT["ALBERT Encoder"]
        PooledOutput["Pooled Output"]
        OutputLayer["Dense Output Layer (size 1)"]
        Reshape2["Reshape to (batch_size, 4)"]
        Softmax["Softmax over 4 options"]
    end
    
    Inputs --> |"input_ids, input_mask, segment_ids"| Reshape
    Reshape --> |"batch_size*4 sequences"| ALBERT
    ALBERT --> PooledOutput
    PooledOutput --> OutputLayer
    OutputLayer --> Reshape2
    Reshape2 --> Softmax
    Softmax --> |"Option Probabilities"| Loss["Cross-entropy Loss"]
```

Key aspects of the model:
- Each example produces 4 input sequences (one per answer option)
- These are reshaped to process all options through ALBERT
- A single output weight matrix produces a scalar score for each sequence
- Scores are reshaped back to (batch_size, 4) and softmax is applied
- The model selects the option with the highest probability

Sources: [race_utils.py:283-334]()

## Training and Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        LoadData["Load train examples"]
        ConvertToTFRecord["Convert to TFRecord"]
        BuildModel["Build model_fn"]
        CreateEstimator["Create TPUEstimator"]
        TrainModel["Train model"]
    end
    
    subgraph "Evaluation Pipeline"
        LoadEvalData["Load dev examples"]
        ConvertEvalToTFRecord["Convert to TFRecord"]
        LoadCheckpoints["Load checkpoints"]
        EvaluateModel["Evaluate model"]
        SaveBest["Save best checkpoint"]
    end
    
    LoadData --> ConvertToTFRecord
    ConvertToTFRecord --> BuildModel
    BuildModel --> CreateEstimator
    CreateEstimator --> TrainModel
    
    TrainModel -.-> LoadEvalData
    LoadEvalData --> ConvertEvalToTFRecord
    ConvertEvalToTFRecord --> LoadCheckpoints
    LoadCheckpoints --> EvaluateModel
    EvaluateModel --> |"if improved"| SaveBest
```

The training and evaluation process:
1. Processes training examples and converts to TFRecord format
2. Builds model function with ALBERT configuration
3. Creates TPUEstimator with appropriate configuration
4. Trains model with specified batch size and learning rate
5. Periodically evaluates on dev set
6. Saves checkpoint with best accuracy as "model.ckpt-best"

Sources: [run_race.py:168-399]()

## Command-Line Usage

The system is run using `run_race.py` with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `--data_dir` | Directory containing RACE data |
| `--albert_config_file` | ALBERT configuration file |
| `--spm_model_file` | SentencePiece model file |
| `--vocab_file` | Vocabulary file |
| `--output_dir` | Output directory for model checkpoints |
| `--init_checkpoint` | Initial checkpoint from pre-trained model |
| `--max_seq_length` | Maximum sequence length (default: 512) |
| `--max_qa_length` | Maximum question-answer length (default: 128) |
| `--do_train` | Whether to run training |
| `--do_eval` | Whether to run evaluation |
| `--do_predict` | Whether to run prediction |
| `--train_batch_size` | Training batch size (default: 32) |
| `--learning_rate` | Learning rate (default: 1e-5) |
| `--train_step` | Number of training steps (default: 12000) |
| `--high_only` | Whether to only use high school data |
| `--middle_only` | Whether to only use middle school data |

Sources: [run_race.py:35-166]()

## Example Workflow

The standard workflow for fine-tuning ALBERT on RACE:

1. **Prepare data directory** with RACE dataset in the expected format
2. **Run fine-tuning**:
   ```
   python run_race.py \
     --data_dir=/path/to/race_data \
     --albert_config_file=/path/to/albert_config.json \
     --spm_model_file=/path/to/spm.model \
     --vocab_file=/path/to/vocab.txt \
     --output_dir=/path/to/output \
     --init_checkpoint=/path/to/pretrained_model.ckpt \
     --do_train=true \
     --do_eval=true \
     --train_batch_size=32 \
     --max_seq_length=512 \
     --max_qa_length=128 \
     --learning_rate=1e-5 \
     --train_step=12000
   ```
3. **Run prediction** on test set:
   ```
   python run_race.py \
     --data_dir=/path/to/race_data \
     --albert_config_file=/path/to/albert_config.json \
     --spm_model_file=/path/to/spm.model \
     --vocab_file=/path/to/vocab.txt \
     --output_dir=/path/to/output \
     --do_train=false \
     --do_eval=false \
     --do_predict=true
   ```

Sources: [run_race.py:168-458]()

## Implementation Details

### Multiple-Choice Formatting

For multiple-choice tasks, each RACE example produces 4 input sequences in this format:
```
[CLS] context [SEP] question-answer_option_i [SEP]
```

When a question contains a blank ("_"), the option is inserted in place of the blank.

Sources: [race_utils.py:127-135](), [race_utils.py:150-206]()

### Evaluation Process

The evaluation continuously monitors for new checkpoints and keeps the one with the best performance:

1. Looks for new checkpoint files in the output directory
2. Evaluates each new checkpoint on the dev set
3. If performance improves, saves a copy as "model.ckpt-best"
4. Removes older checkpoints to save space
5. Reports evaluation metrics including accuracy

Sources: [run_race.py:319-399]()

---

# Page: Optimization and Training

# Optimization and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamb_optimizer.py](lamb_optimizer.py)
- [optimization.py](optimization.py)
- [optimization_test.py](optimization_test.py)

</details>



This document details the optimization techniques and training methodologies used in the ALBERT model. It covers the learning rate scheduling, optimization algorithms, gradient handling, and training workflow implemented in the repository. For information on pre-training and fine-tuning processes specifically, see [Pre-training Pipeline](#3) and [Fine-tuning Systems](#4).

## Overview of Optimization System

The ALBERT repository provides a comprehensive optimization framework designed to efficiently train large language models. The optimization system focuses on two key aspects:

1. Learning rate scheduling with warmup and decay
2. Advanced optimizers (AdamW and LAMB) specialized for large batch training

The optimization components in ALBERT are designed to be compatible with both pre-training and fine-tuning phases, and are particularly optimized for TPU training.

```mermaid
flowchart TD
    subgraph "Optimization System"
        direction TB
        CreateOpt["create_optimizer()"] --> LRSchedule["Learning Rate Scheduling"]
        CreateOpt --> OptAlgo["Optimization Algorithms"]
        CreateOpt --> GradClip["Gradient Clipping"]
        
        LRSchedule --> Warmup["Linear Warmup"]
        LRSchedule --> Decay["Polynomial Decay"]
        
        OptAlgo --> AdamW["AdamWeightDecayOptimizer"]
        OptAlgo --> LAMB["LAMBOptimizer"]
        
        AdamW --> WeightDecay["Weight Decay"]
        LAMB --> WeightDecay
        LAMB --> LayerAdapt["Layer-wise Adaptation"]
    end
    
    Loss["Loss Function"] --> CreateOpt
    CreateOpt --> TrainOp["Training Op"]
    
    subgraph "Compatible With"
        PreTraining["Pre-training"]
        FineTuning["Fine-tuning"]
        TPU["TPU Training"]
    end
    
    TrainOp --> PreTraining
    TrainOp --> FineTuning
    TrainOp --> TPU
```

Sources: [optimization.py:28-117](), [lamb_optimizer.py:32-48]()

## Learning Rate Scheduling

Learning rate scheduling is a critical component for effectively training transformer models. ALBERT implements a combination of polynomial decay and linear warmup to optimize the training process.

### Polynomial Decay

After the warmup phase, the learning rate follows a polynomial decay schedule that gradually decreases the learning rate from the initial value to zero by the end of training:

```mermaid
graph LR
    subgraph "Polynomial Decay"
        direction LR
        InitLR["Initial LR"] --> PolyDecay["polynomial_decay()"]
        Steps["Training Steps"] --> PolyDecay
        Power["Polynomial Power"] --> PolyDecay
        PolyDecay --> DecayedLR["Decayed Learning Rate"]
    end
```

The decay is implemented using TensorFlow's `polynomial_decay` function with configurable power parameter (default is 1.0 for linear decay).

Sources: [optimization.py:36-43]()

### Linear Warmup

To stabilize the early stages of training, ALBERT implements a linear warmup schedule where the learning rate linearly increases from 0 to the initial learning rate over a specified number of steps:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        direction TB
        Init["Initial LR"] 
        Warmup["Warmup Steps"]
        WarmupCalc["warmup_percent = global_step / warmup_steps"] 
        WarmupLR["warmup_lr = init_lr * warmup_percent"]
        Condition["is_warmup = global_step < warmup_steps"]
        FinalLR["lr = (1 - is_warmup) * decayed_lr + is_warmup * warmup_lr"]
        
        Init --> WarmupCalc
        Warmup --> WarmupCalc
        WarmupCalc --> WarmupLR
        Init --> WarmupLR
        WarmupLR --> Condition
        Condition --> FinalLR
    end
```

The warmup phase can be configured with a custom start step and duration to give flexibility in training scenarios.

Sources: [optimization.py:45-64]()

## Optimization Algorithms

ALBERT supports two advanced optimizers designed for training large language models: AdamW and LAMB.

### AdamW Optimizer

AdamW extends the standard Adam optimizer with a corrected implementation of weight decay. Unlike traditional L2 regularization, AdamW separates the weight decay from the gradient update to avoid interactions with the momentum parameters.

```mermaid
flowchart TD
    subgraph "AdamWeightDecayOptimizer"
        direction TB
        GradParam["Gradients and Parameters"] --> ParamName["Extract Parameter Name"]
        ParamName --> MV["Create/Get m, v Momentum Vars"]
        MV --> UpdateMV["Update m, v With Gradients"]
        UpdateMV --> CalcUpdate["Calculate Update = m / sqrt(v)"]
        CalcUpdate --> CheckWD["Check Weight Decay"]
        CheckWD -->|Yes| ApplyWD["Add weight_decay * param to update"]
        CheckWD -->|No| SkipWD["Skip Weight Decay"]
        ApplyWD --> ApplyLR["Apply Learning Rate to Update"]
        SkipWD --> ApplyLR
        ApplyLR --> UpdateParam["param = param - lr * update"]
    end
```

Key features of AdamW:
- Separate weight decay from the gradient update
- Configurable beta_1, beta_2, and epsilon parameters
- Exclusion of specific parameter types from weight decay (LayerNorm, bias terms)

Sources: [optimization.py:120-207]()

### LAMB Optimizer

LAMB (Layer-wise Adaptive Moments optimizer for Batch training) extends AdamW with layer-wise adaptation, making it particularly suitable for large batch training.

```mermaid
flowchart TD
    subgraph "LAMBOptimizer"
        direction TB
        GradParam["Gradients and Parameters"] --> ParamName["Extract Parameter Name"]
        ParamName --> MV["Create/Get m, v Momentum Vars"]
        MV --> UpdateMV["Update m, v With Gradients"]
        UpdateMV --> CalcUpdate["Calculate Update = m / sqrt(v)"]
        CalcUpdate --> CheckWD["Check Weight Decay"]
        CheckWD -->|Yes| ApplyWD["Add weight_decay * param to update"]
        CheckWD -->|No| SkipWD["Skip Weight Decay"]
        ApplyWD --> CheckLA["Check Layer Adaptation"]
        SkipWD --> CheckLA
        CheckLA -->|Yes| CalcRatio["ratio = weight_norm / gradient_norm"]
        CheckLA -->|No| SkipLA["ratio = 1.0"]
        CalcRatio --> ApplyLR["Apply lr * ratio to update"]
        SkipLA --> ApplyLR
        ApplyLR --> UpdateParam["param = param - lr * ratio * update"]
    end
```

Key features of LAMB:
- Layer-wise adjustment of updates based on weight and gradient norms
- Enables stable training with larger batch sizes
- All AdamW features plus layer adaptation
- Configurable exclusion lists for both weight decay and layer adaptation

Sources: [lamb_optimizer.py:32-147]()

## Optimizer Creation and Configuration

The `create_optimizer` function serves as a factory for creating properly configured optimizers. It orchestrates the entire optimization process by creating and configuring either AdamW or LAMB optimizers with appropriate learning rate scheduling.

```mermaid
flowchart TD
    subgraph "create_optimizer Function Flow"
        direction TB
        Inputs["Inputs: loss, init_lr, steps, warmup_steps, optimizer_type"] --> CreateLR["Create Learning Rate Variable"]
        CreateLR --> PolyDecay["Apply Polynomial Decay"]
        PolyDecay --> CheckWarmup["Check for Warmup Steps"]
        CheckWarmup -->|Yes| ApplyWarmup["Apply Linear Warmup"]
        CheckWarmup -->|No| SkipWarmup["Skip Warmup"]
        ApplyWarmup --> SelectOpt["Select Optimizer Type"]
        SkipWarmup --> SelectOpt
        SelectOpt -->|"adamw"| CreateAdamW["Create AdamWeightDecayOptimizer"]
        SelectOpt -->|"lamb"| CreateLAMB["Create LAMBOptimizer"]
        CreateAdamW --> CheckTPU["Check TPU Usage"]
        CreateLAMB --> CheckTPU
        CheckTPU -->|Yes| WrapTPU["Wrap with CrossShardOptimizer"]
        CheckTPU -->|No| SkipTPU["Skip TPU Wrapping"]
        WrapTPU --> GradCalc["Calculate Gradients"]
        SkipTPU --> GradCalc
        GradCalc --> ClipGrad["Clip Gradients (norm=1.0)"]
        ClipGrad --> ApplyGrad["Apply Gradients"]
        ApplyGrad --> IncrementStep["Increment Global Step"]
    end
```

Important configuration options:
- `optimizer`: Choose between "adamw" or "lamb"
- `num_warmup_steps`: Number of steps for learning rate warmup
- `poly_power`: Power for polynomial decay (1.0 is linear)
- `use_tpu`: Whether to use TPU optimization
- `colocate_gradients_with_ops`: Colocate gradient ops with their inputs

Sources: [optimization.py:28-117]()

## Gradient Handling

ALBERT implements gradient clipping to prevent exploding gradients and stabilize training:

```mermaid
flowchart LR
    subgraph "Gradient Handling Process"
        direction LR
        Loss["Loss"] --> CalcGrads["tf.gradients()"]
        CalcGrads --> GradClip["tf.clip_by_global_norm(grads, 1.0)"]
        GradClip --> ApplyGrads["optimizer.apply_gradients()"]
    end
```

The implementation clips the global gradient norm to 1.0, which is a common practice in transformer models to prevent gradient explosion.

Sources: [optimization.py:102-109]()

## Comparative Analysis of Optimizers

The table below compares the key characteristics of the two optimization algorithms supported in ALBERT:

| Feature | AdamWeightDecayOptimizer | LAMBOptimizer |
|---------|--------------------------|---------------|
| Base algorithm | Adam with weight decay | Adam with weight decay |
| Layer adaptation | No | Yes (w_norm/g_norm ratio) |
| Weight decay | Yes (configurable) | Yes (configurable) |
| Excludable parameters | Yes (regex patterns) | Yes (regex patterns) |
| Default excluded from weight decay | LayerNorm, layer_norm, bias | LayerNorm, layer_norm, bias |
| Best use case | Fine-tuning, smaller batch sizes | Pre-training, large batch sizes |
| Learning rate range for SQuAD | 3e-5 to 5e-5 | 3e-4 to 5e-4 |

Sources: [optimization.py:66-92](), [lamb_optimizer.py:32-64]()

## Training Workflow Integration

The optimization system integrates with the training workflow as follows:

```mermaid
flowchart TD
    subgraph "Training Workflow Integration"
        direction TB
        ModelInputs["Model Inputs"] --> ForwardPass["Forward Pass"]
        ForwardPass --> LossFn["Loss Function"]
        LossFn --> CreateOpt["create_optimizer()"]
        CreateOpt --> TrainOp["Training Op"]
        TrainOp --> Session["tf.Session.run()"]
        Session --> ModelUpdate["Updated Model Weights"]
    end
```

The optimization system is primarily called from the pre-training and fine-tuning scripts, where task-specific losses are computed and passed to the `create_optimizer` function to create a training operation.

Sources: [optimization.py:28-117]()

## Best Practices

Based on comments and implementation details in the code, here are some recommended best practices for using the optimization system:

1. For fine-tuning on SQuAD:
   - With AdamW: Use learning rates in the range of 3e-5 to 5e-5
   - With LAMB: Use learning rates in the range of 3e-4 to 5e-4 for batch size 64

2. For excluding parameters from weight decay:
   - Always exclude normalization layers (LayerNorm)
   - Always exclude bias terms
   - Custom exclusion patterns can be specified using regex

3. For optimizer selection:
   - Use LAMB for pre-training with large batch sizes
   - AdamW is generally suitable for fine-tuning tasks

4. For learning rate scheduling:
   - Use warmup steps to stabilize early training
   - Polynomial decay with power=1.0 (linear decay) is the default
   - Adjust the number of warm-up steps based on task complexity

Sources: [optimization.py:66-92](), [optimization.py:179-181](), [lamb_optimizer.py:96-115]()

---

# Page: Model Export and Serving

# Model Export and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [export_checkpoints.py](export_checkpoints.py)
- [export_to_tfhub.py](export_to_tfhub.py)

</details>



This document explains how to export trained ALBERT models for deployment and inference. The ALBERT repository provides two primary methods for exporting models: as TensorFlow Hub modules and as standard TensorFlow checkpoints. This guide covers how to use both methods and how to integrate exported models into applications.

## Overview of Export Options

ALBERT models can be exported using two approaches, each with different use cases:

```mermaid
flowchart TD
    TrainedModel["Trained ALBERT Model"] --> ExportTFHub["export_to_tfhub.py"]
    TrainedModel --> ExportCheckpoints["export_checkpoints.py"]
    
    ExportTFHub --> TFHubModule["TF-Hub Module"]
    ExportCheckpoints --> TFCheckpoint["TensorFlow Checkpoint"]
    
    TFHubModule --> TFHubFineTuning["Fine-tuning via TF-Hub API"]
    TFHubModule --> TFHubInference["Direct inference via module signatures"]
    
    TFCheckpoint --> CheckpointFineTuning["Custom fine-tuning"]
    TFCheckpoint --> CheckpointInference["Custom model loading and inference"]
```

Sources: [export_to_tfhub.py](), [export_checkpoints.py]()

## Exporting to TensorFlow Hub

TensorFlow Hub provides a platform for sharing pre-trained models. The `export_to_tfhub.py` script converts ALBERT checkpoints into TF-Hub modules that can be easily integrated into TensorFlow projects.

### How to Export to TF-Hub

To export an ALBERT model to TF-Hub, use the following command:

```bash
python -m albert.export_to_tfhub \
  --albert_directory=/path/to/albert/model \
  --checkpoint_name=model.ckpt-best \
  --export_path=/path/to/export \
  --do_lower_case=true \
  --use_einsum=true
```

Parameters:
- `albert_directory`: Directory containing the ALBERT model files (includes configuration and checkpoint)
- `checkpoint_name`: Name of the checkpoint to export (default: "model.ckpt-best")
- `export_path`: Path where the TF-Hub module will be saved
- `do_lower_case`: Whether to lower case the input text
- `use_einsum`: Whether to use tf.einsum or tf.reshape+tf.matmul for dense layers (must be False for TFLite compatibility)

Sources: [export_to_tfhub.py:191-201]()

### Structure of the TF-Hub Module

The exported TF-Hub module contains several components:

```mermaid
flowchart TD
    subgraph "TF-Hub Module"
        ModuleVars["Module Variables"] --> Signatures["Signatures"]
        ModuleVars --> Assets["Assets"]
        
        Signatures --> TokensSig["tokens Signature"]
        Signatures --> SopSig["sop Signature"] 
        Signatures --> MlmSig["mlm Signature"]
        Signatures --> TokenizationSig["tokenization_info Signature"]
        
        Assets --> ConfigFile["config_file (albert_config.json)"]
        Assets --> VocabModel["vocab_model (30k-clean.model)"]
        Assets --> VocabFile["vocab_file (30k-clean.vocab)"]
    end
```

The module includes four signatures for different use cases:

1. **tokens signature**: Used for general embedding purposes
   - Inputs: `input_ids`, `input_mask`, `segment_ids`
   - Outputs: `sequence_output`, `pooled_output`

2. **sop signature**: For sentence order prediction
   - Inputs: `input_ids`, `input_mask`, `segment_ids`
   - Outputs: `sequence_output`, `pooled_output`, `sop_log_probs`

3. **mlm signature**: For masked language modeling
   - Inputs: `input_ids`, `input_mask`, `segment_ids`, `mlm_positions`
   - Outputs: `sequence_output`, `pooled_output`, `mlm_logits`

4. **tokenization_info signature**: Provides tokenization information
   - Outputs: `vocab_file`, `do_lower_case`

Sources: [export_to_tfhub.py:114-189]()

### Using the TF-Hub Module

Here's how to use the exported TF-Hub module in your code:

```python
import tensorflow as tf
import tensorflow_hub as hub

# Load the module with appropriate tags
tags = set()
if is_training:
    tags.add("train")
albert_module = hub.Module("https://tfhub.dev/google/albert_base/1", tags=tags, trainable=True)

# Prepare inputs
albert_inputs = dict(
    input_ids=input_ids,
    input_mask=input_mask,
    segment_ids=segment_ids
)

# Get embeddings using the "tokens" signature
albert_outputs = albert_module(
    inputs=albert_inputs,
    signature="tokens",
    as_dict=True
)

# Access outputs
sequence_output = albert_outputs["sequence_output"]  # Token-level embeddings
pooled_output = albert_outputs["pooled_output"]      # Sentence-level embedding
```

Sources: [README.md:101-121]()

## Exporting as TensorFlow Checkpoints

The repository also provides the `export_checkpoints.py` script for exporting ALBERT models as standard TensorFlow checkpoints. This approach is useful for more direct control over the model variables.

### How to Export Checkpoints

To export an ALBERT model as a checkpoint, use:

```bash
python -m albert.export_checkpoints \
  --albert_directory=/path/to/albert/model \
  --checkpoint_name=model.ckpt-best \
  --export_path=/path/to/export \
  --do_lower_case=true
```

Parameters:
- `albert_directory`: Directory containing ALBERT model files
- `checkpoint_name`: Name of the checkpoint to export (default: "model.ckpt-best")
- `export_path`: Path where the checkpoint will be saved
- `do_lower_case`: Whether the model uses lowercase inputs

Sources: [export_checkpoints.py:147-157]()

### Structure of the Exported Checkpoint

The exported checkpoint includes:
- ALBERT model variables
- MLM prediction head
- Sentence order prediction head

The export process removes optimizer-specific variables (like LAMB optimizer states) for a cleaner checkpoint.

Sources: [export_checkpoints.py:151-156]()

### Using the Exported Checkpoint

To use the exported checkpoint:

```mermaid
flowchart TD
    LoadConfig["Load AlbertConfig"] --> CreateModel["Create AlbertModel"]
    CreateModel --> InitFromCheckpoint["Initialize from checkpoint"]
    InitFromCheckpoint --> CreateSession["Create TensorFlow session"]
    CreateSession --> RunModel["Run inference"]
    
    subgraph "Inference Process"
        direction LR
        RawText["Raw text"] --> Tokenize["Tokenize input"]
        Tokenize --> CreateFeatures["Create features"]
        CreateFeatures --> ModelInference["Model inference"]
        ModelInference --> ProcessOutputs["Process outputs"]
    end
```

Example code for loading and using a checkpoint:

```python
import tensorflow as tf
from albert import modeling

# Load configuration
albert_config = modeling.AlbertConfig.from_json_file('/path/to/albert_config.json')

# Create model
input_ids = tf.placeholder(tf.int32, [None, None])
input_mask = tf.placeholder(tf.int32, [None, None])
segment_ids = tf.placeholder(tf.int32, [None, None])

model = modeling.AlbertModel(
    config=albert_config,
    is_training=False,
    input_ids=input_ids,
    input_mask=input_mask,
    token_type_ids=segment_ids,
    use_one_hot_embeddings=False
)

# Initialize from checkpoint
tvars = tf.trainable_variables()
init_checkpoint = '/path/to/exported/checkpoint'
(assignment_map, _) = modeling.get_assignment_map_from_checkpoint(tvars, init_checkpoint)
tf.train.init_from_checkpoint(init_checkpoint, assignment_map)

# Create session and run inference
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    # Run inference
    outputs = sess.run(
        [model.get_sequence_output(), model.get_pooled_output()],
        feed_dict={
            input_ids: [...],
            input_mask: [...],
            segment_ids: [...]
        }
    )
```

Sources: [export_checkpoints.py:107-143]()

## Available Pre-trained Models

The ALBERT repository provides several pre-trained models that can be downloaded and used directly:

### Version 2 Models (Recommended)

| Model | Tar File | TF-Hub |
|-------|----------|--------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_base/3) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_large/3) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xlarge/3) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xxlarge/3) |

### Version 1 Models

| Model | Tar File | TF-Hub |
|-------|----------|--------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_base/1) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_large/1) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xlarge/1) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xxlarge/1) |

### Chinese Models

| Model | Download Link |
|-------|--------------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_zh.tar.gz) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_zh.tar.gz) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_zh.tar.gz) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_zh.tar.gz) |

Sources: [README.md:24-28](), [README.md:92-99]()

## Using Pre-trained Models in Fine-tuning Scripts

Most fine-tuning scripts in the repository support using TF-Hub modules via the `--albert_hub_module_handle` flag. This allows you to fine-tune a pre-trained model directly from TF-Hub without manually downloading it.

Example for GLUE tasks:

```bash
python -m albert.run_classifier \
  --data_dir=... \
  --output_dir=... \
  --albert_hub_module_handle=https://tfhub.dev/google/albert_base/3 \
  --spm_model_file=from_tf_hub \
  --do_train \
  --do_eval \
  --do_predict \
  --do_lower_case \
  --max_seq_length=128 \
  --optimizer=adamw \
  --task_name=MNLI \
  --warmup_step=1000 \
  --learning_rate=3e-5 \
  --train_step=10000 \
  --save_checkpoints_steps=100 \
  --train_batch_size=128
```

When using a TF-Hub module, you can specify `--spm_model_file=from_tf_hub` to use the SentencePiece model included in the TF-Hub module.

Sources: [README.md:184-186](), [albert_glue_fine_tuning_tutorial.ipynb:279-297]()

## End-to-End Fine-tuning Example

The repository includes a Colab notebook (`albert_glue_fine_tuning_tutorial.ipynb`) that demonstrates end-to-end fine-tuning of ALBERT models on GLUE tasks using TF-Hub. This notebook covers:

1. Setting up a TPU environment
2. Importing ALBERT modules
3. Preparing data and selecting a model
4. Running fine-tuning using a TF-Hub module

This notebook serves as a practical example of using exported ALBERT models for downstream tasks.

Sources: [albert_glue_fine_tuning_tutorial.ipynb]()

## Common Issues and Troubleshooting

### TFLite Compatibility

If you plan to use your model with TensorFlow Lite, make sure to set the `--use_einsum=False` flag when exporting to TF-Hub. This replaces einsum operations with reshape and matmul operations that are compatible with TFLite.

Sources: [export_to_tfhub.py:41-45]()

### Finding the SentencePiece Model

The SentencePiece model file is included in the TF-Hub module as an asset. When using a TF-Hub module for fine-tuning, you can specify `--spm_model_file=from_tf_hub` to use the included model. If using the model tar files, the SentencePiece model can be found as `30k-clean.model` in the extracted directory.

Sources: [README.md:188-189]()