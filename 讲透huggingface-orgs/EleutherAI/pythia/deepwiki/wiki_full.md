# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

The Pythia repository is EleutherAI's project for interpreting transformers across time and scale. It provides a suite of language models designed specifically for research in interpretability, learning dynamics, and ethics/transparency. This overview introduces the key components of the Pythia ecosystem, including the model suite, data processing pipeline, training methodology, and research applications.

For detailed information about model architecture, see [Model Architecture](#1.1). For training methodology details, see [Training Methodology](#1.2). For guidance on using Pythia models, see [Model Access and Usage](#1.3).

Sources: [README.md:1-10]()

## Key Features

Pythia was developed to enable research for which existing model suites were inadequate. The project's distinguishing features include:

1. **Full Reproducibility**: All models, data, and code are publicly released, with results independently verified.
2. **Comprehensive Checkpointing**: 154 checkpoints throughout training for each model enable the study of learning dynamics.
3. **Controlled Training**: All models trained on the same data in the same order, enabling causal intervention studies.
4. **Multiple Scales**: Models range from 14M to 12B parameters, allowing scaling law studies.
5. **Data Variations**: Models trained on both standard and deduplicated datasets.
6. **Training Stability Analysis**: Multiple random seeds for certain model sizes to study training variance.

Sources: [README.md:5-10](), [README.md:47-68](), [README.md:86-98]()

## System Architecture

The Pythia repository consists of several interconnected systems working together to enable language model research. The following diagram illustrates the high-level architecture:

**Pythia System Architecture**
```mermaid
graph TD
    subgraph "Core Components"
        A["Pythia Model Suite"]
        B["Model Configurations"]
        C["Data Processing"]
        D["Evaluation Framework"]
    end
    
    subgraph "Infrastructure"
        E["GPT-NeoX Library"]
        F["Hugging Face Integration"]
    end
    
    subgraph "Research Applications"
        G["Memorization Analysis"]
        H["Bias Evaluation"]
        I["Stability Analysis\n(PolyPythias)"]
    end
    
    A --"configured by"--> B
    A --"trained on"--> C
    A --"evaluated with"--> D
    A --"powers"--> G
    A --"enables"--> H
    A --"studied by"--> I
    E --"trains"--> A
    A --"published to"--> F
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I plain;
```

Sources: [README.md:1-16](), [README.md:28-46]()

## Model Suite

The Pythia model suite consists of several model sizes and variants, all trained using the GPT-NeoX library. The repository contains configurations for each model size, with parameters ranging from 14M to 12B.

**Pythia Model Sizes and Variants**

| Params | n_layers | d_model | n_heads | d_head | Variants |
|--------|----------|---------|---------|--------|----------|
| 14M    | 6        | 128     | 4       | 32     | Standard |
| 31M    | 6        | 256     | 8       | 32     | Standard |
| 70M    | 6        | 512     | 8       | 64     | Standard, Deduped |
| 160M   | 12       | 768     | 12      | 64     | Standard, Deduped |
| 410M   | 24       | 1024    | 16      | 64     | Standard, Deduped |
| 1B     | 16       | 2048    | 8       | 256    | Standard, Deduped |
| 1.4B   | 24       | 2048    | 16      | 128    | Standard, Deduped |
| 2.8B   | 32       | 2560    | 32      | 80     | Standard, Deduped |
| 6.9B   | 32       | 4096    | 32      | 128    | Standard, Deduped |
| 12B    | 36       | 5120    | 40      | 128    | Standard, Deduped |

For smaller models (14M to 410M), multiple versions trained with different random seeds (1-9) are available to study training stability.

**Model Suite Organization**
```mermaid
graph TD
    subgraph "Model Variants"
        A["Standard Models\n(The Pile)"]
        B["Deduped Models\n(Deduplicated Pile)"]
        C["Multiple Random Seeds\n(For 14M-410M models)"]
    end
    
    subgraph "Size Categories"
        D["Small: 14M, 31M, 70M, 160M"]
        E["Medium: 410M, 1B, 1.4B"]
        F["Large: 2.8B, 6.9B, 12B"]
    end
    
    subgraph "Checkpointing"
        G["154 Checkpoints Per Model\n(Step 0, 1, 2, 4, 8... and every 1000)"]
    end
    
    A --> D & E & F
    B --> D & E & F
    C --> D & E
    D & E & F --> G
```

Sources: [README.md:47-68](), [README.md:86-98]()

## Data Processing Pipeline

The Pythia models are trained on The Pile dataset and a deduplicated version of The Pile. The data processing pipeline involves several steps and utilities for efficient handling of large-scale data.

**Data Processing Workflow**
```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization"]
    B --> C["Sharded Files\n(.bin/.idx format)"]
    
    C --> D["checksum_shards.py\nVerify data integrity"]
    C --> E["unshard_memmap.py\nMerge shards"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["batch_viewer.py\nInspect data"]
    F --> H["Training Pipeline"]
    
    I["shard_memmap.py\nCreate shards"] --> C
```

The repository provides utilities to:
- Verify data integrity with checksums ([utils/checksum_shards.py]())
- Merge sharded data files ([utils/unshard_memmap.py]())
- View specific portions of the training data ([utils/batch_viewer.py]())

These tools enable researchers to reproduce the exact training conditions or explore specific aspects of the training data.

Sources: [README.md:216-255](), [utils/checksum_shards.py:1-35](), [utils/shard_hashes.txt:1-84]()

## Training Methodology

All Pythia models were trained with consistent methodology to enable fair comparisons across scales:

- Each model trained for exactly 300B tokens
- Standard models trained on ~1 epoch of The Pile
- Deduped models trained on ~1.5 epochs of the deduplicated Pile (207B tokens per epoch)
- Mixed precision training (fp16 for most models, bf16 for the 1B model)
- Consistent batch size of 2M tokens
- Scale-appropriate learning rates

The training uses the GPT-NeoX library with DeepSpeed integration, and the full training process can be reproduced following the instructions in the repository.

**Training and Evaluation Flow**
```mermaid
graph TD
    A["YAML Configs\n(/models directory)"] --> B["GPT-NeoX Library"]
    C["The Pile Dataset\n(Standard or Deduped)"] --> B
    B --> D["Model Training"]
    D --> E["154 Checkpoints\n(Throughout Training)"]
    E --> F["Model Evaluation\n(LM Evaluation Harness)"]
    E --> G["Hugging Face Model Hub\nPublishing"]
    F --> H["Benchmark Results\n(/evals directory)"]
```

Sources: [README.md:47-64](), [README.md:132-214](), [evals/README.md:1-11]()

## Research Applications

The Pythia suite enables several research directions related to language model behavior, learning dynamics, and ethics:

1. **Memorization Analysis**: Study how models memorize training data across training stages
2. **Bias Evaluation**: Examine how gender bias develops and evolves during training
3. **Training Stability**: Analyze variation across models trained with different random seeds
4. **Learning Dynamics**: Investigate how knowledge develops through the training process

**Research Applications Integration**
```mermaid
flowchart LR
    subgraph "Core Assets" 
        A["Pythia Models & Checkpoints"]
    end
    
    subgraph "Analysis Dimensions"
        B1["Memorization Analysis"]
        B2["Gender Bias Evaluation"]
        B3["Training Stability\n(PolyPythias)"]
        B4["Learning Dynamics"]
    end
    
    subgraph "Implementation"
        C1["predictable-memorization/"]
        C2["analysis/bias/"]
        C3["polypythias/"]
        C4["case-studies/"]
    end
    
    A --> B1 & B2 & B3 & B4
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C4
```

Case studies and research papers using the Pythia suite are documented in the repository, with code and instructions for reproducing the results.

Sources: [README.md:12-15](), [README.md:302-342](), [case-studies/README.md:1-25]()

## Integration with External Libraries

Pythia is designed to work with several external libraries and frameworks:

1. **GPT-NeoX**: Provides the underlying infrastructure for model training and architecture
2. **Hugging Face Hub**: Hosts all model checkpoints for easy access
3. **LM Evaluation Harness**: Used for evaluating models on various benchmarks
4. **DeepSpeed**: Enables efficient distributed training

```mermaid
graph TD
    subgraph "Pythia Repository"
        A["Model Configurations"]
        B["Data Processing Tools"]
        C["Analysis Scripts"]
    end
    
    subgraph "External Systems"
        D["GPT-NeoX Library"]
        E["Hugging Face Hub"]
        F["LM Evaluation Harness"]
        G["DeepSpeed"]
    end
    
    A --> D
    D --> G
    D --> E
    D --> F
    F --> C
    B --> D
    E --> C
```

The repository provides comprehensive instructions for setting up these dependencies and reproducing the training and evaluation process.

Sources: [README.md:101-131](), [README.md:205-214]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [models/1.4B/pythia-1.4b-deduped.yml](models/1.4B/pythia-1.4b-deduped.yml)
- [models/1.4B/pythia-1.4b.yml](models/1.4B/pythia-1.4b.yml)
- [models/12B/pythia-12b-deduped.yml](models/12B/pythia-12b-deduped.yml)
- [models/12B/pythia-12b.yml](models/12B/pythia-12b.yml)
- [models/14M/pythia-14m.yml](models/14M/pythia-14m.yml)
- [models/160M/pythia-160m-deduped.yml](models/160M/pythia-160m-deduped.yml)
- [models/160M/pythia-160m.yml](models/160M/pythia-160m.yml)
- [models/1B/pythia-1b-deduped.yml](models/1B/pythia-1b-deduped.yml)
- [models/1B/pythia-1b.yml](models/1B/pythia-1b.yml)
- [models/2.8B/pythia-2.8b-deduped.yml](models/2.8B/pythia-2.8b-deduped.yml)
- [models/2.8B/pythia-2.8b.yml](models/2.8B/pythia-2.8b.yml)
- [models/31M/pythia-31m.yml](models/31M/pythia-31m.yml)
- [models/410M/pythia-410m-deduped.yml](models/410M/pythia-410m-deduped.yml)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This document describes the architecture of the Pythia language models. It focuses on the technical aspects of the model design, including the transformer architecture, model sizes, and key configuration parameters. For information about training methodology and datasets, see [Training Methodology](#1.2).

## Overview

Pythia is a suite of autoregressive transformer language models based on the GPT-NeoX architecture. The suite consists of models ranging from 14 million to 12 billion parameters, with each model available in both standard and deduplicated data versions. All models share the same architectural foundation but differ in size (number of layers, hidden dimensions, and attention heads).

The primary architectural characteristics of Pythia models include:

- Decoder-only transformer architecture based on GPT-NeoX
- Sequence length of 2048 tokens
- Rotary positional embeddings (RoPE)
- GPT-J style residual connections
- No embedding weight tying
- Flash attention mechanism
- Zero dropout in the final models

Sources: [README.md:46-64](), [models/160M/pythia-160m-deduped.yml:6-16]()

## Model Sizes and Scaling

Pythia models span multiple scales to enable research on scaling laws and model behavior. The following table shows the key parameters for each model size:

| Parameters | Layers | Hidden Size | Attention Heads | Head Dimension | Batch Size | Learning Rate |
|------------|--------|-------------|----------------|----------------|------------|---------------|
| 14M        | 6      | 128         | 4              | 32             | 2M         | 1.0e-3        |
| 31M        | 6      | 256         | 8              | 32             | 2M         | 1.0e-3        |
| 70M        | 6      | 512         | 8              | 64             | 2M         | 1.0e-3        |
| 160M       | 12     | 768         | 12             | 64             | 2M         | 6.0e-4        |
| 410M       | 24     | 1024        | 16             | 64             | 2M         | 3.0e-4        |
| 1B         | 16     | 2048        | 8              | 256            | 2M         | 3.0e-4        |
| 1.4B       | 24     | 2048        | 16             | 128            | 2M         | 2.0e-4        |
| 2.8B       | 32     | 2560        | 32             | 80             | 2M         | 1.6e-4        |
| 6.9B       | 32     | 4096        | 32             | 128            | 2M         | 1.2e-4        |
| 12B        | 36     | 5120        | 40             | 128            | 2M         | 1.2e-4        |

Sources: [README.md:54-64](), [models/12B/pythia-12b.yml:6-17](), [models/160M/pythia-160m-deduped.yml:6-16]()

## High-Level Architecture Diagram

```mermaid
flowchart TB
    subgraph "Pythia Model Architecture"
        direction TB
        Input["Input Token IDs"]
        Embed["Token Embeddings"]
        Pos["Rotary Positional Encoding\n(rotary-pct: 0.25)"]
        
        subgraph "Transformer Blocks"
            direction TB
            L1["Transformer Block 1"]
            L2["Transformer Block 2"]
            LN["Transformer Block N\n(N varies by model size)"]
            L1 --> L2
            L2 --> LDots["..."]
            LDots --> LN
        end
        
        Unembedding["Output Layer\n(not tied to input embeddings)"]
        Output["Logits"]
        
        Input --> Embed
        Embed --> Pos
        Pos --> L1
        LN --> Unembedding
        Unembedding --> Output
    end
```

Sources: [models/160M/pythia-160m-deduped.yml:6-16](), [models/12B/pythia-12b.yml:6-17]()

## Transformer Block Architecture

Each transformer block in the Pythia models follows the GPT-J architecture with some modifications. The key components include:

```mermaid
flowchart TB
    subgraph "Transformer Block"
        direction TB
        In["Block Input"]
        
        subgraph "Attention Path"
            LN1["LayerNorm"]
            Attn["Flash Attention\n(Multi-head self-attention)"]
            LN1 --> Attn
        end
        
        subgraph "Feed-Forward Path"
            LN2["LayerNorm"]
            FF1["Linear Layer"]
            GELU["GELU Activation\n(with bias fusion)"]
            FF2["Linear Layer"]
            LN2 --> FF1 --> GELU --> FF2
        end
        
        Add1["Add (Residual)"]
        Add2["Add (Residual)"]
        Out["Block Output"]
        
        In --> LN1
        In --> Add1
        Attn --> Add1
        Add1 --> LN2
        Add1 --> Add2
        FF2 --> Add2
        Add2 --> Out
    end
```

Sources: [models/160M/pythia-160m-deduped.yml:14-21](), [models/12B/pythia-12b.yml:12-22]()

## Key Architecture Features

### Positional Embeddings

Pythia models use Rotary Position Embeddings (RoPE) applied to 25% of the hidden dimensions. This is specified in the configuration using:

```
"pos-emb": "rotary",
"rotary-pct": 0.25,
```

RoPE encodes position information by applying a rotation to the query and key vectors in the attention mechanism, which helps the model better understand token positions and relative distances.

Sources: [models/160M/pythia-160m-deduped.yml:12-13](), [models/12B/pythia-12b.yml:13-14]()

### Attention Mechanism

Pythia uses Flash Attention, which is an optimized implementation of the attention mechanism that reduces memory usage and increases computational efficiency. The attention configuration is specified in the YAML files as:

```
"attention-config": [[["flash"], N]],
```

where N is the number of layers in the model.

Sources: [models/160M/pythia-160m-deduped.yml:18](), [models/12B/pythia-12b.yml:19]()

### Residual Connections

Pythia models use GPT-J style residual connections, which differ from the standard transformer residual connections by placing the layer normalization inside the residual path rather than outside. This is specified with:

```
"gpt-j-residual": true,
```

This architectural choice helps with training stability and gradient flow through deep networks.

Sources: [models/160M/pythia-160m-deduped.yml:15](), [models/12B/pythia-12b.yml:16]()

### Weight Initialization

Pythia models use specialized initialization methods:

- `small_init` for the main model parameters
- `wang_init` for the output layer

```
"init_method": "small_init",
"output_layer_init_method": "wang_init",
```

These initialization methods are designed to improve training stability and convergence for large language models.

Sources: [models/160M/pythia-160m-deduped.yml:24-25](), [models/12B/pythia-12b.yml:24-25]()

### No Weight Tying

Unlike many transformer models, Pythia does not tie the weights of the input embedding and output layer. This is specified with:

```
"no-weight-tying": true,
```

This decision gives the model more flexibility but increases the parameter count.

Sources: [models/160M/pythia-160m-deduped.yml:14](), [models/12B/pythia-12b.yml:15]()

## Differences Between Model Sizes

As model size increases, the following patterns can be observed:

1. **Depth vs. Width Scaling**: Larger models generally increase both depth (more layers) and width (larger hidden dimensions).

2. **Attention Head Scaling**: The number of attention heads generally increases with model size, while maintaining reasonable head dimensions.

3. **Learning Rate Adjustment**: Learning rates decrease as model size increases, following a roughly inverse square root scaling law.

```mermaid
graph TD
    subgraph "Pythia Model Scaling"
        direction LR
        M14["14M Parameters\n6 Layers\n128 Hidden"]
        M31["31M Parameters\n6 Layers\n256 Hidden"]
        M70["70M Parameters\n6 Layers\n512 Hidden"] 
        M160["160M Parameters\n12 Layers\n768 Hidden"]
        M410["410M Parameters\n24 Layers\n1024 Hidden"]
        M1B["1B Parameters\n16 Layers\n2048 Hidden"]
        M14B["1.4B Parameters\n24 Layers\n2048 Hidden"]
        M28B["2.8B Parameters\n32 Layers\n2560 Hidden"]
        M69B["6.9B Parameters\n32 Layers\n4096 Hidden"]
        M12B["12B Parameters\n36 Layers\n5120 Hidden"]
        
        M14 --> M31 --> M70 --> M160 --> M410 --> M1B --> M14B --> M28B --> M69B --> M12B
    end
```

Sources: [README.md:54-64]()

## Model Variants

Pythia includes several model variants to support research on training dynamics, data quality, and initialization effects:

1. **Standard Models**: Trained on the full Pile dataset
2. **Deduped Models**: Trained on a deduplicated version of the Pile dataset
3. **Multiple Seeds**: For smaller models (14M through 410M), variants trained with 9 different random seeds

These variants share the same architecture but differ in their training data or initialization, allowing for research on how these factors affect model behavior.

```mermaid
flowchart LR
    subgraph "Pythia Model Variants"
        Standard["Standard Models\n(trained on The Pile)"]
        Deduped["Deduped Models\n(trained on deduplicated Pile)"]
        Seeds["Multiple Random Seeds\n(1-9, for models ≤410M)"]
    end
    
    Standard --- Deduped
    Standard --- Seeds
```

Sources: [README.md:86-98]()

## Implementation in GPT-NeoX

Pythia models are implemented using the GPT-NeoX library, which provides the underlying transformer architecture implementation. The model architecture is defined through YAML configuration files, which specify all the architectural parameters discussed above.

Configuration files for all model sizes are available in the `models/` directory, organized by model size (e.g., `models/160M/`, `models/12B/`).

Sources: [README.md:69](), [models/160M/pythia-160m-deduped.yml](), [models/12B/pythia-12b.yml]()

## Model Serialization and Access

The models are saved in two formats:

1. **GPT-NeoX Format**: The native format used during training
2. **Hugging Face Transformers Format**: For easier use with the Transformers library

The Hugging Face models can be loaded using:

```python
from transformers import GPTNeoXForCausalLM, AutoTokenizer

model = GPTNeoXForCausalLM.from_pretrained("EleutherAI/pythia-{size}")
tokenizer = AutoTokenizer.from_pretrained("EleutherAI/pythia-{size}")
```

Where `{size}` is the model size (e.g., `70m`, `1.4b`, `12b`).

Sources: [README.md:106-124]()

---

# Page: Training Methodology

# Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [models/1.4B/pythia-1.4b-deduped.yml](models/1.4B/pythia-1.4b-deduped.yml)
- [models/1.4B/pythia-1.4b.yml](models/1.4B/pythia-1.4b.yml)
- [models/12B/pythia-12b-deduped.yml](models/12B/pythia-12b-deduped.yml)
- [models/12B/pythia-12b.yml](models/12B/pythia-12b.yml)
- [models/160M/pythia-160m-deduped.yml](models/160M/pythia-160m-deduped.yml)
- [models/160M/pythia-160m.yml](models/160M/pythia-160m.yml)
- [models/1B/pythia-1b-deduped.yml](models/1B/pythia-1b-deduped.yml)
- [models/1B/pythia-1b.yml](models/1B/pythia-1b.yml)
- [models/2.8B/pythia-2.8b-deduped.yml](models/2.8B/pythia-2.8b-deduped.yml)
- [models/2.8B/pythia-2.8b.yml](models/2.8B/pythia-2.8b.yml)
- [models/410M/pythia-410m-deduped.yml](models/410M/pythia-410m-deduped.yml)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/dummy_config.yml](utils/dummy_config.yml)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This document details the training methodology used for the Pythia suite of language models. It covers the training datasets, hyperparameters, optimization strategies, and unique checkpointing approach that makes Pythia especially valuable for interpretability research. For information about model architecture details, see [Model Architecture](#1.1). For guidance on accessing and using the trained models, see [Model Access and Usage](#1.3).

## Overview of the Training Process

The Pythia models follow a standardized training process designed to facilitate research on model learning dynamics, interpretability, and scaling laws. 

### Training Process Workflow

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization with 20B_tokenizer.json"]
    B --> C["Pre-tokenized Memory-mapped Files
    .bin/.idx format"]
    
    C --> D["Training Process
    GPT-NeoX + DeepSpeed"]
    
    D --> E["154 Model Checkpoints
    Saved throughout training"]
    
    subgraph "Configuration"
        F["YAML Configuration Files
        in models/ directory"]
    end
    
    F --> D
    
    E --> G["Hugging Face Model Checkpoints
    Available as revision:stepNNN"]
```

Sources: [README.md:47-72](), [README.md:135-196]()

## Training Data

All Pythia models were trained on The Pile dataset, with two variants available:

1. **Standard models**: Trained on the original Pile dataset
2. **Deduped models**: Trained on a deduplicated version of The Pile (~87% of the original size)

Each model saw exactly **299,892,736,000 tokens** (approximately 300B) during training. This corresponds to slightly less than 1 epoch for standard models and approximately 1.5 epochs for the deduped models (as the deduped Pile contains 207B tokens per epoch).

A critical aspect of Pythia's design is that **all models were trained on the exact same data in the exact same order**, enabling precise analysis of how different model sizes process identical information.

### Data Processing Pipeline

```mermaid
flowchart TD
    A["Raw Pile Dataset"] --> B["Tokenization with HFTokenizer"]
    B --> C["Memory-mapped Format (.bin/.idx)"]
    
    C --> C1["shard_memmap.py
    For storage efficiency"]
    C1 --> C2["checksum_shards.py
    Verify data integrity"]
    C2 --> C3["unshard_memmap.py
    Merge for training"]
    
    C3 --> D["GPT-NeoX Dataloader
    data-impl: mmap"]
    
    D --> E["Pythia Training Pipeline"]
```

Sources: [README.md:135-148](), [utils/checksum_shards.py:1-35]()

## Model Training Configuration

All models were trained using the [GPT-NeoX library](https://github.com/EleutherAI/gpt-neox) with the same general approach but with hyperparameters appropriately scaled for each model size.

### Common Training Parameters

The following parameters were consistent across all model sizes:

- **Training steps**: 143,000 steps
- **Global batch size**: 2,097,152 tokens
- **Optimizer**: Adam (β₁=0.9, β₂=0.95, ε=1e-8)
- **Learning rate schedule**: Cosine decay with 1% warmup
- **Weight decay**: 0.1
- **Dropout**: None (both attention and hidden dropout set to 0)
- **Gradient clipping**: 1.0
- **Precision**: Mixed precision (FP16 for most models, BF16 for the 1B model)
- **Sequence length**: 2048 tokens

### Model-Specific Parameters

The following table summarizes the key hyperparameters that varied across model sizes:

| Parameters | 14M | 31M | 70M | 160M | 410M | 1B | 1.4B | 2.8B | 6.9B | 12B |
|------------|-----|-----|-----|------|------|----|----- |------|------|-----|
| Layers | 6 | 6 | 6 | 12 | 24 | 16 | 24 | 32 | 32 | 36 |
| Hidden size | 128 | 256 | 512 | 768 | 1024 | 2048 | 2048 | 2560 | 4096 | 5120 |
| Attention heads | 4 | 8 | 8 | 12 | 16 | 8 | 16 | 32 | 32 | 40 |
| Learning rate | 1.0e-3 | 1.0e-3 | 1.0e-3 | 6.0e-4 | 3.0e-4 | 3.0e-4 | 2.0e-4 | 1.6e-4 | 1.2e-4 | 1.2e-4 |
| Min learning rate | 1.0e-4 | 1.0e-4 | 1.0e-4 | 6.0e-5 | 3.0e-5 | 3.0e-5 | 2.0e-5 | 1.6e-5 | 1.2e-5 | 1.2e-5 |
| GPUs used | 32 | 32 | 32 | 32 | 32 | 64 | 64 | 64 | 128* | 256* |

\* For larger models, model parallelism was used (model-parallel-size: 4 for 12B)

Sources: [README.md:47-67](), [models/160M/pythia-160m-deduped.yml:1-100](), [models/1.4B/pythia-1.4b.yml:1-100](), [models/2.8B/pythia-2.8b.yml:1-100](), [models/12B/pythia-12b.yml:1-98]()

### Optimization Strategies

Training leveraged DeepSpeed with ZeRO optimization stage 1 for efficient training:

```mermaid
flowchart LR
    subgraph "GPT-NeoX Components"
        A["Model Definition
        num-layers, hidden-size, etc."]
        B["DeepSpeed Integration
        ZeRO Stage 1"]
        C["Activation Checkpointing
        checkpoint-num-layers: 1"]
    end
    
    subgraph "Training Optimizations"
        D["Mixed Precision
        FP16/BF16"]
        E["Parallelism Strategies
        pipe/model parallel"]
        F["Gradient Accumulation
        For larger models"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [models/160M/pythia-160m-deduped.yml:37-46](), [models/12B/pythia-12b.yml:35-44]()

## Checkpointing Strategy

A distinctive feature of the Pythia suite is its comprehensive checkpointing strategy. For each model, 154 checkpoints were saved throughout training, enabling detailed analysis of learning dynamics.

### Checkpoint Schedule

```mermaid
flowchart LR
    subgraph "Early Training Checkpoints (Fine-grained)"
        A["Step 0
        Initialization"] --> B["Steps
        1, 2, 4, 8..."]
        B --> C["Steps
        16, 32, 64..."]
        C --> D["Steps
        128, 256, 512"]
    end
    
    subgraph "Later Training Checkpoints (Every 1K steps)"
        E["Step 1000"] --> F["Step 2000"] 
        F --> G["..."]
        G --> H["Step 143000
        Final Model"]
    end
    
    D --> E
```

Checkpoints were saved at the following steps:
- Step 0 (initialization)
- Steps 1, 2, 4, 8, 16, 32, 64, 128, 256, 512
- Step 1000
- Every 1000 steps thereafter until step 143000 (final model)

This exponential early-phase and linear later-phase checkpointing strategy allows researchers to examine the critical early stages of learning in detail while also tracking longer-term trends.

All checkpoints are available on Hugging Face Hub under the model revision `stepNNN` (e.g., `step1000`).

Sources: [README.md:66-67](), [README.md:82-84](), [models/160M/pythia-160m-deduped.yml:82-83]()

## Model Variants

The Pythia suite includes several model variants to support different research scenarios:

```mermaid
flowchart TD
    subgraph "Model Family"
        A["Pythia Base Models"]
    end
    
    A --> B["Standard Models
    Trained on The Pile"]
    A --> C["Deduped Models
    Trained on deduplicated Pile"]
    
    subgraph "Size Variants (Parameters)"
        D["Small: 14M, 31M, 70M, 160M"]
        E["Medium: 410M, 1B, 1.4B"]
        F["Large: 2.8B, 6.9B, 12B"]
    end
    
    B --> D & E & F
    C --> D & E & F
    
    subgraph "Stability Analysis Models"
        G["Models with Multiple Random Seeds
        Seeds 1-9 for sizes 14M-410M"]
    end
    
    A --> G
```

### Multiple Random Seeds

For stability analysis research, smaller Pythia models (14M through 410M) were trained with 10 different random seeds (the default 1234 plus seeds 1-9), enabling analysis of variation across training runs.

Sources: [README.md:86-98]()

## Reproducing Training

The training process can be reproduced using the following components:

1. **Data Preparation**: Pre-tokenized versions of the Pile are available via Hugging Face Hub
2. **Training Environment**: GPT-NeoX (v1.0) with appropriate configuration
3. **Configuration Files**: YAML files for each model size in the models/ directory

### Training Reproduction Workflow

```mermaid
flowchart TD
    A["Download Pre-tokenized Data
    HF Dataset: EleutherAI/pythia_deduped_pile_idxmaps"] --> B["Verify Data Integrity
    utils/checksum_shards.py"]
    
    B --> C["Merge Data Shards
    utils/unshard_memmap.py"]
    
    D["Download GPT-NeoX
    git checkout v1.0"] --> E["Set Up YAML Config
    From models/ directory"]
    
    E --> F["Specify Data & Tokenizer Paths
    Point to downloaded data"]
    
    C --> G["GPT-NeoX Training
    deepy.py train.py config.yml"]
    F --> G
    
    G --> H["Convert to HF Format
    tools/convert_to_hf.py"]
```

Sources: [README.md:135-215]()

## Tokenization

All Pythia models used the same tokenizer, ensuring consistent tokenization across model sizes and variants. The tokenizer was a HuggingFace tokenizer named "20B_tokenizer.json" derived from the one used for GPT-NeoX-20B.

The tokenizer is available in the repository and is also hosted on Hugging Face Hub with each model.

Sources: [models/160M/pythia-160m-deduped.yml:95-96](), [README.md:155-156]()

## Evaluation During Training

Models were evaluated periodically during training (every 40,000 steps for most models, every 1,000 steps for the 12B model) to track progress. Each evaluation used 10 iterations.

Final model evaluations were performed using the [LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) on a variety of NLP benchmarks.

Sources: [models/160M/pythia-160m-deduped.yml:84-85](), [models/12B/pythia-12b.yml:81-82](), [README.md:283-299]()

---

# Page: Model Access and Usage

# Model Access and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This document provides technical instructions for accessing and using the Pythia model suite. It covers how to download and work with models through the Hugging Face Hub, use different model checkpoints, and run inference with these models. For information about the model architecture, see [Model Architecture](#1.1), and for details on how the models were trained, see [Training Methodology](#1.2).

## Model Availability and Organization

The Pythia model suite is hosted on the Hugging Face Hub and is organized hierarchically by model size, type, and checkpoint. Understanding this organization is essential for accessing the specific model variant you need.

```mermaid
flowchart TD
    subgraph "Pythia Model Organization"
        A["Pythia Model Family"] --> B["Model Size\n(14M to 12B)"]
        A --> C["Model Type\n(Standard/Deduped)"]
        A --> D["Random Seeds\n(1-9 for smaller models)"]
        
        B & C & D --> E["Model Repository\nEleutherAI/pythia-{size}[-deduped][-seed{num}]"]
        
        E --> F["Checkpoint Revisions\n(step0 to step143000)"]
    end
```

Sources: [README.md:47-98]()

### Model Variants and Sizes

Pythia models are available in multiple sizes and variants:

| Size | Parameters | Standard Version | Deduped Version | Multiple Seeds |
|------|------------|------------------|-----------------|----------------|
| 14M  | 14 million | ✓ | | ✓ (seeds 1-9) |
| 31M  | 31 million | ✓ | | ✓ (seeds 1-9) |
| 70M  | 70 million | ✓ | ✓ | ✓ (seeds 1-9) |
| 160M | 160 million | ✓ | ✓ | ✓ (seeds 1-9) |
| 410M | 410 million | ✓ | ✓ | ✓ (seeds 1-9) |
| 1B   | 1 billion | ✓ | ✓ | |
| 1.4B | 1.4 billion | ✓ | ✓ | |
| 2.8B | 2.8 billion | ✓ | ✓ | |
| 6.9B | 6.9 billion | ✓ | ✓ | |
| 12B  | 12 billion | ✓ | ✓ | |

- **Standard models**: Trained on the standard Pile dataset
- **Deduped models**: Trained on a deduplicated version of the Pile
- **Multiple seed models**: Smaller models trained with different random seeds (1-9) for stability analysis

Sources: [README.md:47-98]()

### Model Checkpoints

A key feature of the Pythia suite is the availability of 154 checkpoints for each model, capturing the entire training process. These checkpoints are available as separate revisions in each Hugging Face model repository:

```mermaid
graph LR
    subgraph "Checkpoint Naming Convention"
        A["step0\n(initialization)"] --> B["step1\nstep2\nstep4..."]
        B --> C["step1000\nstep2000\n..."]
        C --> D["step143000\n(final)"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

The checkpoint revisions follow this pattern:
- `step0`: Initial model weights before training
- `step1`, `step2`, `step4`, `step8`, `step16`, `step32`, `step64`, `step128`, `step256`, `step512`: Early checkpoints with exponential intervals
- `step1000`, `step2000`, ..., `step143000`: Regular checkpoints every 1,000 steps
- The `main` branch corresponds to the final checkpoint (`step143000`)

Sources: [README.md:66-67]()

## Basic Model Access and Usage

### Loading Models with Hugging Face Transformers

The simplest way to access and use Pythia models is through the Hugging Face `transformers` library. The following example demonstrates how to load a model and tokenizer, then generate text:

```python
from transformers import GPTNeoXForCausalLM, AutoTokenizer

# Load model and tokenizer (example using the 70M deduped model at step 3000)
model = GPTNeoXForCausalLM.from_pretrained(
  "EleutherAI/pythia-70m-deduped",
  revision="step3000",
  cache_dir="./pythia-70m-deduped/step3000",
)

tokenizer = AutoTokenizer.from_pretrained(
  "EleutherAI/pythia-70m-deduped",
  revision="step3000",
  cache_dir="./pythia-70m-deduped/step3000",
)

# Generate text
inputs = tokenizer("Hello, I am", return_tensors="pt")
tokens = model.generate(**inputs)
output_text = tokenizer.decode(tokens[0])
print(output_text)
```

The code snippet above:
1. Loads a specific Pythia model revision (`step3000` of `pythia-70m-deduped`)
2. Initializes the tokenizer matching the model
3. Performs text generation with a simple prompt

Sources: [README.md:102-124]()

### Model and Data Flow

The following diagram illustrates how the Pythia model components interact during text generation:

```mermaid
flowchart TD
    subgraph "Pythia Inference Pipeline"
        A["Input Text"] --> B["AutoTokenizer\n(tokenization)"]
        B --> C["Token IDs"]
        C --> D["GPTNeoXForCausalLM\n(text generation)"]
        D --> E["Generated Token IDs"]
        E --> F["AutoTokenizer\n(detokenization)"]
        F --> G["Output Text"]
    end
```

Sources: [README.md:102-124]()

## Working with Different Model Checkpoints

Pythia's unique feature is the availability of 154 checkpoints for each model. This enables research into model learning dynamics by examining how model behavior changes throughout training.

### Accessing Specific Checkpoints

To access a specific checkpoint, use the `revision` parameter when loading the model:

```python
# Access early training stage (step 1000)
model_early = GPTNeoXForCausalLM.from_pretrained(
    "EleutherAI/pythia-1b",
    revision="step1000",
    cache_dir="./pythia-1b/step1000",
)

# Access mid training stage (step 50000)
model_mid = GPTNeoXForCausalLM.from_pretrained(
    "EleutherAI/pythia-1b",
    revision="step50000",
    cache_dir="./pythia-1b/step50000",
)

# Access final model (either approach works)
model_final_1 = GPTNeoXForCausalLM.from_pretrained(
    "EleutherAI/pythia-1b",
    revision="step143000",
    cache_dir="./pythia-1b/step143000",
)

# Main branch is equivalent to final checkpoint
model_final_2 = GPTNeoXForCausalLM.from_pretrained(
    "EleutherAI/pythia-1b",
    cache_dir="./pythia-1b/main",
)
```

Sources: [README.md:66-67](), [README.md:102-124]()

### Comparing Model Checkpoints

When working with multiple checkpoints, it's good practice to organize the cache directories in a way that makes it clear which checkpoint each model represents:

```python
# Define checkpoint steps of interest
steps = [0, 1000, 10000, 50000, 100000, 143000]
model_size = "410m"

# Load all models
models = {}
tokenizer = AutoTokenizer.from_pretrained(f"EleutherAI/pythia-{model_size}")

for step in steps:
    models[step] = GPTNeoXForCausalLM.from_pretrained(
        f"EleutherAI/pythia-{model_size}",
        revision=f"step{step}",
        cache_dir=f"./pythia-{model_size}/step{step}",
    )
```

This makes it easy to run comparative analyses across different stages of training.

Sources: [README.md:102-124]()

## Advanced Model Usage

### Using GPT-NeoX Format Models

For users who prefer working directly with the GPT-NeoX library, Pythia models are also available in their native GPT-NeoX format. These models include optimizer states and can be used with the original training framework.

```mermaid
flowchart LR
    subgraph "Model Format Availability"
        A["Pythia Models"] --> B["Hugging Face Transformers Format\n(all checkpoints)"]
        A --> C["GPT-NeoX Format\n(final checkpoints)"]
        
        C --> D["EleutherAI/neox-ckpt-pythia-xxx-deduped-v1"]
    end
```

To use the GPT-NeoX format models, first install the GPT-NeoX library:

```bash
git clone https://github.com/EleutherAI/gpt-neox.git
cd gpt-neox
git checkout v1.0  # The version used for Pythia
pip install -r requirements/requirements-flashattention.txt
```

The GPT-NeoX checkpoints are available at `EleutherAI/neox-ckpt-pythia-xxx-deduped-v1` on Hugging Face. For intermediate checkpoints in GPT-NeoX format, contact the repository maintainers.

Sources: [README.md:127-129]()

### Converting Between Formats

To convert a GPT-NeoX format checkpoint to the Hugging Face format, use the conversion script provided in the GPT-NeoX repository:

```bash
python tools/convert_to_hf.py --input_dir checkpoints/global_step143000/ \
  --config_file checkpoints/global_step143000/configs/pythia-70m.yml \
  --output_dir ./output/
```

This produces a directory structure compatible with the Hugging Face `transformers` library.

Sources: [README.md:197-202]()

## Running Evaluations

To evaluate Pythia models on standard benchmarks, you can use the LM Evaluation Harness:

```bash
# Clone the evaluation harness
git clone https://github.com/EleutherAI/lm-evaluation-harness
cd lm-evaluation-harness
pip install -e .

# Run evaluations
python3 main.py --model hf-causal-experimental \
  --model_args pretrained=path/to/model \
  --tasks lambada_openai,piqa,winogrande,arc_easy,sciq,wikitext \
  --device cuda:0
```

The Pythia repository includes evaluation results for various benchmarks in the `evals/` directory.

Sources: [README.md:205-215](), [evals/README.md:1-11]()

## Integrating Pythia into Research Workflows

Pythia is designed for interpretability research and enables comparing model behavior across training stages. Here's a diagram of a typical research workflow:

```mermaid
flowchart TD
    subgraph "Pythia Research Workflow"
        A["Research Question"] --> B["Select Model Size & Type"]
        B --> C["Identify Relevant Checkpoints"]
        C --> D["Load Models with Transformers"]
        D --> E["Implement Analysis"]
        E --> F["Compare Behavior Across\nTraining Stages"]
        F --> G["Visualize Results"]
    end
```

For examples of research enabled by Pythia, refer to the case studies provided in the repository or the published research papers that use Pythia.

Sources: [README.md:301-343](), [case-studies/README.md:1-25]()

## Troubleshooting

### Common Issues

1. **Tokenizer mismatch**: If your tokenizer doesn't match the expected configuration, you may need to manually copy the correct tokenizer files:
   - `tokenizer_config.json`
   - `special_tokens_map.json`
   
   These can be found in the Hugging Face repositories for the models.

2. **Memory issues**: Larger models require significant GPU memory. If encountering memory issues:
   - Use smaller models
   - Enable model offloading with `device_map="auto"`
   - Use quantization to reduce memory footprint

Sources: [README.md:202-204]()

### Getting Help

If you encounter issues not addressed in this guide, you can:
1. Check the issues section of the [Pythia GitHub repository](https://github.com/EleutherAI/pythia)
2. Contact the maintainers as mentioned in the README

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/batch_viewer.py](utils/batch_viewer.py)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)
- [utils/shard_memmap.py](utils/shard_memmap.py)
- [utils/unshard_memmap.py](utils/unshard_memmap.py)

</details>



This page documents the data processing pipeline used in the Pythia project, focusing on how training data is stored, verified, and manipulated for efficient language model training. The system is designed to handle extremely large datasets like The Pile in a memory-efficient and reproducible manner.

For information about the training methodology used with this data, see [Training Methodology](#1.2). For details about the specific data format structure, see [Data Format and Structure](#2.1).

## Overview

The Pythia data processing system manages pre-tokenized language model training data in a memory-mapped binary format. The system supports sharding (splitting) data into manageable chunks for distribution, unsharding (merging) for training, data integrity validation through checksums, and utilities for inspecting the data.

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization"]
    B --> C["Sharded Files\n.bin/.idx format"]
    
    C --> D["checksum_shards.py\nVerify data integrity"]
    C --> E["unshard_memmap.py\nMerge shards"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["batch_viewer.py\nInspect data"]
    F --> H["Training Pipeline"]
    
    I["shard_memmap.py\nCreate shards"] --> C
```

The diagram above illustrates the overall data flow in the Pythia processing pipeline.

Sources: [README.md:213-253](), [utils/batch_viewer.py](), [utils/unshard_memmap.py](), [utils/shard_memmap.py](), [utils/checksum_shards.py]()

## Data Format

Pythia uses a binary memory-mapped format for storing pre-tokenized data, consisting of two primary file types:

1. **`.bin` files** - Binary files containing the actual token IDs
2. **`.idx` files** - Index files storing position information for efficient random access

This format enables efficient access to massive datasets without loading them entirely into memory at once.

The training data for Pythia consists of tokenized sequences of integers, where each integer corresponds to a unique token index in the vocabulary. Documents are concatenated and separated by an `EOD` token, with each training sample or batch consisting of 2049 tokens (model sequence length of 2048 + 1 extra token for targets that are left-shifted by 1 during training).

```mermaid
graph LR
    subgraph "Binary Data Structure"
        A["Token Indices\n(Integers)"] --> B[".bin File\n(Token Data)"]
        C["Position Information"] --> D[".idx File\n(Access Indices)"]
    end
    
    subgraph "In-Memory Representation"
        E["MMapIndexedDataset"] --> F["Memory Mapped Array\n(Direct File Access)"]
        F --> G["Token Sequences\n(2049 tokens per sequence)"]
    end
    
    B --> E
    D --> E
```

Sources: [README.md:254-278](), [utils/batch_viewer.py:40-44]()

## Sharding and Unsharding

Sharding (splitting) and unsharding (merging) operations are crucial for efficiently handling the large datasets used in language model training. These operations allow for easier distribution, storage, and parallel processing of data.

### Sharding Process

The `shard_memmap.py` utility splits a single large `.bin` file into multiple smaller chunks of approximately 4.5GB each.

```mermaid
flowchart TD
    A["Large .bin File\n(Full Dataset)"] --> B["shard_memmap.py"]
    B --> C["Shard 0\n(~4.5GB)"]
    B --> D["Shard 1\n(~4.5GB)"]
    B --> E["Shard 2\n(~4.5GB)"]
    B --> F["..."]
    B --> G["Shard N\n(Remainder)"]
```

The sharding process:
1. Opens the source `.bin` file as a memory-mapped array
2. Calculates the number of shards needed based on a fixed shard size (5 billion bytes)
3. Creates individual shard files with appropriate naming convention
4. Writes chunks of the original array to each shard

Sources: [utils/shard_memmap.py:8-38]()

### Unsharding Process

The `unshard_memmap.py` utility reconstructs a single `.bin` file from multiple shards.

```mermaid
flowchart TD
    A["Shard 0"] --> B["unshard_memmap.py"]
    C["Shard 1"] --> B
    D["Shard 2"] --> B
    E["..."] --> B
    F["Shard N"] --> B
    B --> G["Reconstructed .bin File\n(Full Dataset)"]
```

The unsharding process:
1. Identifies all shard files using a naming pattern
2. Determines the total size of the output file based on shard sizes
3. Creates a new memory-mapped array of the appropriate size
4. Copies data from each shard into the correct position in the new array

Sources: [utils/unshard_memmap.py:8-46](), [README.md:142-148]()

## Data Verification

Data integrity is crucial for reproducible research. The Pythia suite includes tools to verify the integrity of data shards through SHA256 checksums.

### Checksum Verification

The `checksum_shards.py` utility compares the SHA256 hash of each shard against expected values stored in `shard_hashes.txt`.

```mermaid
flowchart TD
    A["Data Shard (.bin)"] --> B["Calculate SHA256"]
    C["shard_hashes.txt\n(Expected Hashes)"] --> D["Load Reference Hashes"]
    B --> E["Compare Hashes"]
    D --> E
    E -->|"Match"| F["Verification Success"]
    E -->|"Mismatch"| G["Verification Failure"]
```

This verification process ensures that:
1. Data shards weren't corrupted during transfer or storage
2. Researchers are working with identical data for reproducibility
3. Training runs can be faithfully replicated

Sources: [utils/checksum_shards.py:1-34](), [utils/shard_hashes.txt](), [README.md:140-141]()

## Data Exploration

The Pythia repository includes tools for inspecting and exploring the training data.

### Batch Viewer

The `batch_viewer.py` utility allows researchers to extract and view specific portions of the training dataloader, which is helpful for analysis and debugging.

```mermaid
flowchart TD
    A["Memory-Mapped Dataset\n(.bin/.idx files)"] --> B["batch_viewer.py"]
    B --> C["Extract Token Indices\n(start_iteration to end_iteration)"]
    C --> D["Save to NumPy Array\n(indicies.npy)"]
    D --> E["Analysis & Inspection"]
```

The batch viewer process:
1. Loads the dataset using `MMapIndexedDataset`
2. Extracts token indices for specified iterations
3. Saves them as a NumPy array for further analysis

Sources: [utils/batch_viewer.py:7-44](), [README.md:254-277]()

## Complete Data Pipeline

The complete data processing pipeline integrates all these components to efficiently handle large-scale language model training data.

```mermaid
flowchart TB
    A["Raw Data\n(The Pile)"] --> B["Tokenization"]
    B --> C["Pre-tokenized Data"]
    
    C --> D["shard_memmap.py\nCreate Shards"]
    D --> E["Sharded Data\n(.bin/.idx files)"]
    
    E --> F["checksum_shards.py\nVerify Integrity"]
    F --> G["Verified Shards"]
    
    G --> H["unshard_memmap.py\nMerge Shards"]
    H --> I["Memory-Mapped Dataset"]
    
    I --> J["batch_viewer.py\nInspect Data"]
    I --> K["Training Pipeline"]
    
    L["Data Analysis"] <-- J
```

Sources: [README.md:142-148](), [README.md:216-276]()

## Working with the Data

### Downloading Pre-processed Data

Pythia provides pre-shuffled versions of both the standard and deduplicated Pile datasets.

```python
# To download standard version
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="EleutherAI/pile-standard-pythia-preshuffled", 
                repo_type="dataset", 
                cache_dir="path/to/local/folder")

# To download deduped version
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="EleutherAI/pile-deduped-pythia-preshuffled", 
                repo_type="dataset", 
                cache_dir="path/to/local/folder")
```

After downloading, you need to merge the shards:

```bash
# Merge the shards
python utils/unshard_memmap.py --input_file "path/to/local/folder/document-00000-of-00020.bin" --num_shards 21 --output_dir "path/to/merged/folder/"

# Copy the index file
cp path/to/local/folder/document.idx path/to/merged/folder/document.idx
```

Sources: [README.md:230-253]()

### Exploring the Data

To extract specific portions of the training data:

```bash
python utils/batch_viewer.py \
  --start_iteration 0 \
  --end_iteration 1000 \
  --load_path path/to/merged/folder/document \
  --save_path path/to/save/folder/ \
  --conf_dir utils/dummy_config.yml
```

The extracted indices can then be loaded and analyzed:

```python
import numpy as np
indices = np.load("path/to/save/folder/indicies.npy")
```

Sources: [README.md:258-277]()

## Data Repository Structure

The Pythia repository maintains a structured organization for data processing tools:

| File | Purpose |
|------|---------|
| `utils/shard_memmap.py` | Creates shards from a single large `.bin` file |
| `utils/unshard_memmap.py` | Reconstructs a single `.bin` file from shards |
| `utils/checksum_shards.py` | Verifies data integrity using SHA256 checksums |
| `utils/shard_hashes.txt` | Contains expected SHA256 hashes for all shards |
| `utils/batch_viewer.py` | Extracts specific portions of the data for inspection |

Sources: [README.md:142-148](), [utils/batch_viewer.py](), [utils/unshard_memmap.py](), [utils/shard_memmap.py](), [utils/checksum_shards.py](), [utils/shard_hashes.txt]()

---

# Page: Data Format and Structure

# Data Format and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [utils/batch_viewer.py](utils/batch_viewer.py)
- [utils/shard_memmap.py](utils/shard_memmap.py)
- [utils/unshard_memmap.py](utils/unshard_memmap.py)

</details>



## Purpose and Scope

This document details the format and structure of the training data used by Pythia models. It covers the binary data format, sharding mechanism, memory-mapped dataset approach, and the data processing workflow. For utilities that manipulate these data formats, see [Data Utilities](#2.2).

## Data Format Overview

Pythia models use a memory-mapped indexed binary format for handling the large-scale datasets required for language model pre-training. This format enables efficient storage and retrieval of token sequences without loading the entire dataset into memory.

```mermaid
flowchart TD
    A["Raw Text\n(The Pile Dataset)"] --> B["Tokenized Sequences"]
    B --> C["Binary Format\n.bin/.idx files"]
    C --> D1["Sharded Files\n(for storage/distribution)"]
    C --> D2["Memory-Mapped Dataset\n(for training)"]
    D1 --> E["Un-sharding Process"]
    E --> D2
    D2 --> F["Training Pipeline"]

    classDef default stroke-width:1px;
```

Sources: [utils/batch_viewer.py:1-2](), [utils/unshard_memmap.py:12-13]()

## Binary Data Format

The primary data storage format consists of two file types:

- `.bin` files: Contain the actual tokenized data in binary format
- `.idx` files: Contain the index information to efficiently locate sequences

This binary format derived from Megatron-LM provides several advantages:

1. Reduced storage requirements compared to text
2. Faster loading during training
3. Support for efficient random access to sequences
4. Compatibility with memory mapping for large datasets

## Data Sharding

Due to the large size of the datasets (often hundreds of gigabytes), the data is typically split into manageable "shards" for storage and distribution.

### Sharding Mechanism

```mermaid
flowchart LR
    A["Single Large .bin File"] --> B["shard_memmap.py"]
    B --> C1["Shard 00000-of-NNNNN.bin"]
    B --> C2["Shard 00001-of-NNNNN.bin"]
    B --> C3["..."]
    B --> C4["Shard NNNNN-of-NNNNN.bin"]
    
    C1 & C2 & C3 & C4 --> D["unshard_memmap.py"]
    D --> E["Reconstructed .bin File"]
    
    classDef default stroke-width:1px;
```

Sources: [utils/shard_memmap.py:8-38](), [utils/unshard_memmap.py:8-46]()

### Shard Structure

Each shard follows the naming convention:
`[basename]-[shard_number]-of-[total_shards].bin`

For example: `document-00000-of-00142.bin` would be the first shard of 143 total shards.

The sharding process splits a single .bin file into chunks of approximately 4.5 GB each, as specified in the shard_memmap.py utility:

```
SHARD_SIZE = 5_000_000_000 # bytes ~= 4.5 GB
```

Sources: [utils/shard_memmap.py:12-13]()

## Memory-Mapped Dataset

The Pythia repository utilizes a memory mapping approach (`MMapIndexedDataset`) to efficiently access large datasets during training.

### Memory Mapping Concept

```mermaid
flowchart TD
    A["Binary .bin/.idx Files on Disk"] --> B["Memory Map"]
    B --> C["Virtual Address Space"]
    
    D["Training Process"] --> E["Request Tokens\n(e.g., batch_size × sequence_length)"]
    E --> C
    C --> F["Return Tokens\nWithout Loading Entire Dataset"]
    
    classDef default stroke-width:1px;
```

Sources: [utils/batch_viewer.py:1](), [utils/batch_viewer.py:41-42]()

### Advantages of Memory Mapping

| Feature | Benefit |
|---------|---------|
| Lazy loading | Only requested data is loaded into RAM |
| Efficient random access | Quick access to any position in dataset |
| Shared memory | Multiple processes can access same mapping |
| File-backed | Unused data can be paged out by OS |

## Data Access Pattern

During training, the dataset is accessed in contiguous blocks of tokens, typically sized according to the batch size and sequence length. The `MMapIndexedDataset` class provides an efficient interface for retrieving these token blocks:

```mermaid
flowchart TD
    A["MMapIndexedDataset"] --> B["__getitem__ Method"]
    B --> C["Index Lookup\n(.idx file)"]
    C --> D["Memory-Mapped Access\n(.bin file)"]
    D --> E["Return Token Sequence"]
    
    F["Training Loop"] --> G["Request Batch\n(iteration × batch_size)"]
    G --> B
    
    classDef default stroke-width:1px;
```

Sources: [utils/batch_viewer.py:41-42]()

## Practical Implementation

The Pythia repository includes several utilities to work with this data format:

1. **Batch Viewer**: Allows examination of specific batches of tokens from a dataset
2. **Shard Utility**: Splits large .bin files into manageable shards
3. **Unshard Utility**: Recombines shards into a single file

### Example Usage Pattern

A typical workflow for processing and using the data involves:

1. Tokenize the raw text data (The Pile) into token IDs
2. Convert to binary .bin/.idx format
3. Shard the data for storage/distribution if needed
4. Before training, unshard the data (if necessary)
5. Access the data via memory mapping during training

## Storage Considerations

The .gitignore file explicitly excludes tracking unsharded megatron data, as these files are typically very large:

```
# Unsharded megatron data, which we explicitly don't want to track with git.
/pythia_pile_idxmaps/*
```

This indicates that while the code for processing the data is tracked in the repository, the actual data files should be managed separately due to their size.

Sources: [.gitignore:136-138]()

## Implementation Details

The memory-mapped dataset handles large indices efficiently. For example, in the batch viewer utility, it can extract specific ranges of tokens based on iteration number:

```python
dataset = MMapIndexedDataset(args.load_path, skip_warmup = True)
indicies = dataset[args.start_iteration*1024: args.end_iteration*1024 + 1]
```

This allows for precise selection of token sequences without loading the entire dataset.

Sources: [utils/batch_viewer.py:41-42]()

---

# Page: Data Utilities

# Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/batch_viewer.py](utils/batch_viewer.py)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)
- [utils/shard_memmap.py](utils/shard_memmap.py)
- [utils/unshard_memmap.py](utils/unshard_memmap.py)

</details>



## Purpose and Scope

This document outlines the utilities provided by the Pythia repository for manipulating, verifying, and inspecting pre-tokenized training data. These utilities handle memory-mapped data files in specialized formats that enable efficient processing of the large datasets required for language model training. For information about the underlying data format and structure, see [Data Format and Structure](#2.1).

Sources: [README.md:31-36]()

## Data Processing Pipeline Overview

The data utilities in Pythia form a critical part of the data processing pipeline, enabling efficient handling of the massive datasets required for training large language models.

**Data Processing Pipeline Diagram**

```mermaid
flowchart TD
    A["Raw Dataset\n(The Pile)"] --> B["Tokenized Data"]
    B --> C["Sharded Files\n.bin/.idx format"]
    
    C --> D["shard_memmap.py\nSplit large files"]
    C --> E["unshard_memmap.py\nMerge sharded files"]
    C --> F["checksum_shards.py\nVerify data integrity"]
    
    E --> G["Memory-Mapped Dataset\n(Unsharded)"]
    G --> H["batch_viewer.py\nInspect data samples"]
    G --> I["Training Pipeline"]
    
    subgraph "Data Utilities"
        D
        E
        F
        H
    end
```

Sources: [README.md:217-229](), [utils/batch_viewer.py:1-45](), [utils/unshard_memmap.py:1-74](), [utils/shard_memmap.py:1-62](), [utils/checksum_shards.py:1-35]()

## Sharding and Unsharding Utilities

Pythia provides utilities for handling large datasets by splitting them into manageable chunks (sharding) and recombining them (unsharding).

### Shard Memmap Utility

The `shard_memmap.py` utility splits a large Megatron format `.bin` file into smaller chunks of approximately 4.5 GB each. This is useful for distributing, storing, and processing extremely large datasets.

**Sharding Utility Diagram**

```mermaid
flowchart LR
    A["Large .bin File\n(Single File)"] --> B["shard_memmap.py"]
    B --> C["Shard 00000"]
    B --> D["Shard 00001"]
    B --> E["Shard 00002"]
    B --> F["..."]
    B --> G["Shard NNNNN"]
    
    subgraph "Implementation Details"
        H["1. Calculate Number of Chunks"]
        I["2. Create ~4.5GB Chunks"]
        J["3. Write to Separate Files"]
    end
    
    B --- H
    H --> I
    I --> J
```

**Usage:**
```
python utils/shard_memmap.py --input_file /path/to/document.bin --output_dir /path/to/output/
```

Sources: [utils/shard_memmap.py:1-62]()

### Unshard Memmap Utility

The `unshard_memmap.py` utility reconstructs a complete Megatron format `.bin` file from previously created shards. This is useful when preparing the full dataset for training after it has been distributed in sharded form.

**Unsharding Utility Diagram**

```mermaid
flowchart LR
    C["Shard 00000"] --> B["unshard_memmap.py"]
    D["Shard 00001"] --> B
    E["Shard 00002"] --> B
    F["..."] --> B
    G["Shard NNNNN"] --> B
    
    B --> A["Complete .bin File\n(Reconstructed)"]
    
    subgraph "Implementation Details"
        H["1. Check Shard Sizes"]
        I["2. Create Target File"]
        J["3. Merge All Shards"]
    end
    
    B --- H
    H --> I
    I --> J
```

**Usage:**
```
python utils/unshard_memmap.py --input_file /path/to/document-00000-of-00082.bin --num_shards 83 --output_dir /path/to/output/
```

Sources: [utils/unshard_memmap.py:1-74](), [README.md:142-148]()

## Data Verification

To ensure data integrity, especially after downloading or transferring large data files, Pythia includes utilities for verifying checksums.

### Checksum Verification Utility

The `checksum_shards.py` utility verifies the integrity of data shards by comparing their SHA256 hashes against reference values stored in `shard_hashes.txt`.

**Checksum Verification Diagram**

```mermaid
flowchart TD
    A["Downloaded Shards"] --> B["checksum_shards.py"]
    C["shard_hashes.txt\n(Reference Hashes)"] --> B
    
    B -->|"Match"| D["Verified Shards\n(Ready for Use)"]
    B -->|"Mismatch"| E["Corrupted Shards\n(Require Re-download)"]
    
    subgraph "Verification Process"
        F["1. Read Reference Hashes"]
        G["2. Compute SHA256 for Each Shard"]
        H["3. Compare Hashes"]
    end
    
    B --- F
    F --> G
    G --> H
```

**Usage:**
```
python utils/checksum_shards.py
```

Sources: [utils/checksum_shards.py:1-35](), [utils/shard_hashes.txt:1-84](), [utils/scrape.py:1-41]()

## Data Inspection

Pythia includes a batch viewer utility for inspecting the training data that models see during training.

### Batch Viewer Utility

The `batch_viewer.py` tool allows extraction and inspection of specific portions of the training dataloader, providing insight into the exact data samples processed during model training.

**Batch Viewer Diagram**

```mermaid
flowchart TD
    A["Memory-Mapped Dataset\n(.bin/.idx Files)"] --> B["MMapIndexedDataset\n(Data Access Layer)"]
    B --> C["batch_viewer.py"]
    
    C -->|"Extract Tokens"| D["Token Indices Array\n(Shape: Nx2049)"]
    D --> E["Analysis/Inspection"]
    
    subgraph "Implementation Details"
        F["1. Load Dataset by Memory Mapping"]
        G["2. Extract Specified Iterations"]
        H["3. Save as Numpy Array"]
    end
    
    C --- F
    F --> G
    G --> H
```

**Usage:**
```
python utils/batch_viewer.py \
  --start_iteration 0 \
  --end_iteration 1000 \
  --load_path /path/to/document \
  --save_path /path/to/save/ \
  --conf_dir utils/dummy_config.yml
```

The batch viewer extracts token indices in the shape `(None, 2049)` where each integer corresponds to a unique token index. These sequences include concatenated documents separated by EOD (End of Document) tokens.

Sources: [utils/batch_viewer.py:1-45](), [README.md:217-279]()

## Integration with Training Workflow

The data utilities integrate into the broader Pythia workflow, supporting the entire pipeline from data preparation to model training.

**Data Utilities Integration Diagram**

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization"]
    
    B --> C["Sharded Files\n(.bin/.idx format)"]
    C --> D["checksum_shards.py\nVerify Integrity"]
    C --> E["unshard_memmap.py\nCreate Full Dataset"]
    
    E --> F["Memory-Mapped\nDataset"]
    F --> G["batch_viewer.py\nInspect Data"]
    F --> H["GPT-NeoX\nTraining Pipeline"]
    
    H --> I["154 Checkpoints\nper Model"]
    I --> J["Pythia Model\nAnalysis"]
    
    K["shard_memmap.py\nCreate Shards"] --> C
```

Sources: [README.md:38-68](), [README.md:100-215]()

## Common Usage Patterns

The data utilities are typically used in the following patterns:

### Downloading and Preparing Dataset

1. Download sharded data from Hugging Face:
   ```python
   from huggingface_hub import hf_hub_download
   hf_hub_download(repo_id="EleutherAI/pile-deduped-pythia-preshuffled", 
                  repo_type="dataset", 
                  cache_dir="path/to/local/folder")
   ```

2. Verify data integrity:
   ```
   python utils/checksum_shards.py
   ```

3. Merge shards into a complete dataset:
   ```
   python utils/unshard_memmap.py --input_file "path/to/local/folder/document-00000-of-00020.bin" --num_shards 21 --output_dir "path/to/merged/folder/"
   ```

4. Copy index file to the merged folder:
   ```
   cp path/to/local/folder/document.idx path/to/merged/folder/document.idx
   ```

### Inspecting Training Data

Use the batch viewer to examine specific portions of the training data:
```
python utils/batch_viewer.py \
  --start_iteration 0 \
  --end_iteration 1000 \
  --load_path path/to/merged/folder/document \
  --save_path path/to/save/folder/ \
  --conf_dir utils/dummy_config.yml
```

Then analyze the saved data:
```python
import numpy as np
indices = np.load("path/to/save/folder/indices.npy")
```

Sources: [README.md:217-279]()

## Memory-Mapped Data Access

The memory-mapped data format used by Pythia allows efficient access to huge datasets without loading them entirely into memory. This is crucial for training large language models on datasets like The Pile, which can be hundreds of gigabytes in size.

| File Type | Description | Purpose |
|-----------|-------------|---------|
| `.bin` | Binary file containing tokenized data | Stores the actual token indices |
| `.idx` | Index file providing offsets into .bin file | Enables efficient random access to data |

The memory-mapped format allows the training process to efficiently access specific portions of the dataset as needed, without requiring the entire dataset to be loaded into RAM.

Sources: [README.md:142-148](), [README.md:217-279]()

## Data Utility File Structure

The data utilities are organized in the `utils/` directory of the Pythia repository:

| File | Purpose |
|------|---------|
| `batch_viewer.py` | Extract and save specific portions of the training data |
| `unshard_memmap.py` | Reconstruct a complete dataset from sharded files |
| `shard_memmap.py` | Split a large dataset into manageable chunks |
| `checksum_shards.py` | Verify the integrity of data shards |
| `shard_hashes.txt` | Reference file containing expected SHA256 hashes |

Sources: [utils/batch_viewer.py:1-45](), [utils/unshard_memmap.py:1-74](), [utils/shard_memmap.py:1-62](), [utils/checksum_shards.py:1-35](), [utils/shard_hashes.txt:1-84]()

---

# Page: Research Applications

# Research Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf)
- [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf)
- [case-studies/crowspairs_plots.ipynb](case-studies/crowspairs_plots.ipynb)
- [case-studies/lambada_openai_plots.ipynb](case-studies/lambada_openai_plots.ipynb)
- [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf)
- [case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf)
- [case-studies/rename_jsons.ipynb](case-studies/rename_jsons.ipynb)
- [case-studies/term_frequency/model.py](case-studies/term_frequency/model.py)
- [evals/README.md](evals/README.md)
- [polypythias/README.md](polypythias/README.md)
- [polypythias/data/training_maps.tsv](polypythias/data/training_maps.tsv)
- [polypythias/plots.ipynb](polypythias/plots.ipynb)
- [predictable-memorization/README.md](predictable-memorization/README.md)
- [predictable-memorization/eda.ipynb](predictable-memorization/eda.ipynb)
- [predictable-memorization/eval_memorization.py](predictable-memorization/eval_memorization.py)
- [predictable-memorization/multinode_runner.sbatch](predictable-memorization/multinode_runner.sbatch)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/mmap_dataset.py](utils/mmap_dataset.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

This page provides an overview of the research applications and analyses enabled by the Pythia suite of language models. The Pythia suite was developed with the explicit purpose of enabling research in interpretability, learning dynamics, and ethics and transparency for which existing model suites were inadequate. These document covers how to use the Pythia model suite to conduct research in three key areas: memorization analysis, bias evaluation, and training stability analysis.

For information about using Pythia models in general, see [Model Access and Usage](#1.3). For details about reproducing Pythia training, see [Training Methodology](#1.2).

## Research Applications Overview

```mermaid
flowchart LR
    subgraph "Pythia Model Suite"
        A["154 Checkpoints\nper Model"]
        B["Multiple Random Seeds\n(for stability research)"]
        C["Consistent Training Setup\n(same data, same order)"]
    end

    subgraph "Research Frameworks"
        D["Memorization Analysis\n(predictable-memorization/)"]
        E["Bias Evaluation\n(case-studies/)"]
        F["Training Stability\n(polypythias/)"]
    end

    A --> D & E & F
    B --> F
    C --> D & E & F

    D --> G["Emergent and Predictable\nMemorization Research"]
    E --> H["Bias Development\nAcross Training"]
    F --> I["PolyPythias Stability\nAnalysis"]
```

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`, `case-studies/README.md`

## Memorization Analysis

Pythia enables research on how language models memorize training data through a comprehensive evaluation framework. This framework was used in the "Emergent and Predictable Memorization in Large Language Models" research.

### Memorization Analysis Architecture

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["MMapIndexedDataset\n(utils/mmap_dataset.py)"]
    B --> C["Context Tokens\n(32 tokens)"]
    B --> D["True Continuation\n(32 tokens)"]
    
    M["Pythia Model Checkpoint"] --> E["score() function"]
    C --> E
    E --> F["Generated Continuation\n(greedy decoding)"]
    
    F --> G["Accuracy Calculation\n(Exact Match Percentage)"]
    D --> G
    
    G --> H["Memorization Scores"]
    H --> I["Distributed CSV Storage"]
    I --> J["Analysis with eda.ipynb"]
```

Sources: `predictable-memorization/eval_memorization.py`, `utils/mmap_dataset.py`

### Memorization Evaluation Workflow

To evaluate memorization in Pythia models:

1. **Data Preparation**: The evaluation script uses the Pile dataset in memory-mapped format to efficiently serve data.

2. **Distributed Evaluation**: The script uses a multi-process approach to efficiently evaluate large models:
   ```python
   # From eval_memorization.py
   ds_process = mp.Process(target=generate_dataset, 
                          args=(BATCH_SIZE, start_idx, end_idx, mp_queue))
   ```

3. **Model Loading**: Loads a specific Pythia checkpoint:
   ```python
   model = GPTNeoXForCausalLM.from_pretrained(
       f"EleutherAI/pythia-{MODEL}",
       revision=f'step{CHECKPOINT}',
       cache_dir=f"/path/to/models/"
   )
   ```

4. **Memorization Score Calculation**: For each sequence, extracts 32 tokens as context, generates 32 tokens, and compares with the true continuation:
   ```python
   # From score() function
   accuracies = (true_continuation == generations[:,32:64]).float().mean(axis=-1)
   ```

5. **Result Analysis**: Combining results across runs and generating plots with the provided notebook.

Sources: `predictable-memorization/eval_memorization.py`, `predictable-memorization/multinode_runner.sbatch`, `predictable-memorization/README.md`

### Reproducing Memorization Results

To reproduce the memorization evaluation:

1. Modify the `prefix` variable in `generate_function()` to point to the correct document path
2. Set appropriate environment variables (`RANK`, `NUM_PROCS`)
3. Update the model's `cache_dir` path
4. Execute using a distributed runner (example in `memorization/multinode_runner.sbatch`)
5. Process results using the provided analysis notebook (`memorization/eda.ipynb`)

Sources: `predictable-memorization/README.md`, `predictable-memorization/multinode_runner.sbatch`, `predictable-memorization/eda.ipynb`

## Bias Evaluation

Pythia enables research on how biases develop in language models throughout training by providing evaluation tools and pre-computed results for various bias metrics.

### Bias Evaluation Architecture

```mermaid
flowchart TD
    A["Pythia Model Checkpoints"] --> B["LM Evaluation Harness"]
    
    B --> C["Gender Bias Evaluations"]
    C --> D["CrowS-Pairs English Gender\n(pct_stereotype)"]
    C --> E["BLiMP Anaphor Gender Agreement\n(accuracy)"]
    C --> F["Simple Co-occurrence Bias\n(pct_male_preferred)"]
    
    D & E & F --> G["Bias Metrics CSV"]
    G --> H["Visualization\n(lambada_openai_plots.ipynb)"]
    H --> I["Bias Development Across Training\nand Model Sizes"]
```

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/README.md`, `evals/README.md`

### Bias Evaluation Components

The repository includes several components for bias evaluation:

1. **Pre-computed Evaluations**: Located in `evals/pythia-v1/` and `evals/bias-evals/`

2. **Analysis Notebooks**: 
   - `case-studies/lambada_openai_plots.ipynb` - Visualize bias metrics across training
   - `case-studies/rename_jsons.ipynb` - Process evaluation results

3. **Visualization Outputs**:
   - `case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf`
   - `case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf`

4. **Intervention Models**: Models trained with modified gender pronoun frequencies to study the effect on bias

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf`, `case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf`

### Bias Evaluation Workflow

To analyze gender bias across training:

1. **Access Evaluation Results**: Use pre-computed results in the `evals/` directory

2. **Process Evaluation Files**:
   ```python
   # Example from lambada_openai_plots.ipynb
   def parse_json(f):
       data = read_file(f)
       # Extract gender bias metrics
       english = {k: v for k, v in data['results'].items() if 'english_gender' in k}
       english = {k: v['pct_stereotype'] for k, v in english.items()}
       return english
   ```

3. **Generate Visualizations**: Use the notebooks to create plots showing bias trends across training

4. **Compare Base vs. Intervention Models**: Analyze the effect of training interventions on bias metrics

Sources: `case-studies/lambada_openai_plots.ipynb`, `case-studies/README.md`

## Training Stability Analysis

The PolyPythias project examines stability and outliers across multiple pre-training runs, helping researchers understand variability in model learning. This research utilized Pythia models trained with different random seeds.

### Training Stability Architecture

```mermaid
flowchart TD
    A["Pythia Models with Random Seeds 1-10"] --> B["Evaluation on\nMultiple Benchmarks"]
    
    B --> C["Performance Metrics"]
    B --> D["Self-Consistency Measurement"]
    B --> E["Inter-Seed Agreement Analysis"]
    
    C & D & E --> F["Statistical Analysis"]
    F --> G["Training State Identification"]
    F --> H["Outlier Run Detection"]
    
    G & H --> I["Training Maps Visualization"]
    I --> J["PolyPythias Paper Findings"]
```

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`

### PolyPythias Components

The PolyPythias framework consists of:

1. **Multiple Seed Models**: Pythia models (14M to 410M) trained with 10 different random seeds

2. **Evaluation Data**: Available at `EleutherAI/polypythias-evals` on the Hugging Face Hub

3. **Analysis Notebook**: `polypythias/plots.ipynb` - Processes evaluation data and generates visualizations

4. **Training Maps Data**: `polypythias/data/training_maps.tsv` - Contains state identification information

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`, `polypythias/data/training_maps.tsv`

### Reproducibility Workflow

To reproduce the PolyPythias analyses:

1. **Download Evaluations**: From Hugging Face at `EleutherAI/polypythias-evals`

2. **Place Data**: In the `/polypythias/data/` directory

3. **Run Analysis Notebook**: Execute `polypythias/plots.ipynb`

4. **Interpret Results**: Analyze the generated visualizations to identify:
   - Performance patterns across training
   - Self-consistency within models
   - Agreement between different seeds
   - Outlier behavior in specific runs

Sources: `polypythias/README.md`, `polypythias/plots.ipynb`

## Exploring Training Data for Research

Understanding what data models were trained on is crucial for many research applications. Pythia provides tools to explore the training data.

### Data Exploration Architecture

```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Sharded Files (.bin/.idx)"]
    
    B --> C["utils/unshard_memmap.py"]
    C --> D["Memory-Mapped Dataset"]
    
    D --> E["utils/batch_viewer.py"]
    E --> F["Tokenized Sequences\n(size 2049)"]
    
    F --> G["Memorization Research"]
    F --> H["Bias Research"]
    F --> I["Custom Analysis"]
    
    J["utils/checksum_shards.py"] --> B
```

Sources: `README.md`, `utils/mmap_dataset.py`, `utils/checksum_shards.py`, `utils/shard_hashes.txt`

### Data Exploration Workflow

To explore the training data:

1. **Download Dataset**:
   ```python
   from huggingface_hub import hf_hub_download
   hf_hub_download(repo_id="EleutherAI/pile-standard-pythia-preshuffled", 
                   repo_type="dataset", 
                   cache_dir="path/to/folder")
   ```

2. **Merge Shards**:
   ```bash
   python utils/unshard_memmap.py --input_file "path/to/folder/document-00000-of-00020.bin" \
                                  --num_shards 21 \
                                  --output_dir "path/to/merged/folder/"
   ```

3. **Copy Index File**:
   ```bash
   cp path/to/folder/document.idx path/to/merged/folder/document.idx
   ```

4. **View Batches**:
   ```bash
   python utils/batch_viewer.py --start_iteration 0 \
                               --end_iteration 1000 \
                               --load_path path/to/merged/folder/document \
                               --save_path path/to/output/ \
                               --conf_dir utils/dummy_config.yml
   ```

5. **Load Data for Analysis**:
   ```python
   import numpy as np
   indices = np.load("path/to/output/indicies.npy")
   ```

Sources: `README.md`, `utils/mmap_dataset.py`

## Custom Research Applications

The Pythia suite is designed to enable novel research applications beyond those already explored.

### Key Features for Research

The unique features of Pythia that enable research include:

1. **154 Checkpoints per Model**: Enables fine-grained analysis of learning dynamics
2. **Same Data in Same Order**: Allows causal comparisons across models
3. **Multiple Random Seeds**: Enables statistical robustness in findings
4. **Deduped Variants**: Allows studying the impact of data deduplication

### Case Studies

The repository includes case studies demonstrating research applications:

1. **Memorization Density**: How memorization evolves over training
2. **Gendered Pronoun Intervention**: How data interventions affect model bias
3. **Term Frequency Effects**: How frequency in training data affects learning

Sources: `case-studies/README.md`, `case-studies/term_frequency/model.py`

### Extending with Custom Research

To conduct your own research with Pythia:

1. **Select Research Question**: Identify a specific aspect of LLM behavior to study
2. **Choose Appropriate Models**: Select model sizes and checkpoints relevant to your question
3. **Leverage Existing Tools**: Build on provided scripts for memorization, bias, and stability
4. **Implement Custom Metrics**: Develop new evaluation metrics specific to your research
5. **Compare Across Training**: Use the 154 checkpoints to track changes during training

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`

## Research Papers Using Pythia

The Pythia suite has enabled several important research papers:

1. **Emergent and Predictable Memorization in Large Language Models** - Studies how models memorize training data
   - Code in `predictable-memorization/`
   - [Paper link](https://arxiv.org/abs/2304.11158)

2. **PolyPythias: Stability and Outliers across Fifty Language Model Pre-Training Runs** - Examines training stability
   - Code in `polypythias/`
   - [Paper link](https://openreview.net/forum?id=bmrYu2Ekdz)

3. **Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling** - Main suite paper
   - [Paper link](https://arxiv.org/abs/2304.01373)

Additional research using Pythia is documented in the main README, spanning areas such as language model internals, learning dynamics, and security/compliance research.

Sources: `README.md`, `predictable-memorization/README.md`, `polypythias/README.md`

---

# Page: Memorization Analysis

# Memorization Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [predictable-memorization/README.md](predictable-memorization/README.md)
- [predictable-memorization/eda.ipynb](predictable-memorization/eda.ipynb)
- [predictable-memorization/eval_memorization.py](predictable-memorization/eval_memorization.py)
- [predictable-memorization/multinode_runner.sbatch](predictable-memorization/multinode_runner.sbatch)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/mmap_dataset.py](utils/mmap_dataset.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

This document covers the memorization analysis system in the Pythia suite, which provides tools to measure and analyze how language models memorize training data throughout the pre-training process. The system focuses on evaluating a model's ability to reproduce exact sequences from its training data at different checkpoints and across various model sizes.

For related research applications, see [Bias Evaluation](#3.2) and [Training Stability Analysis](#3.3).

## Overview

Memorization analysis is a critical aspect of understanding language model behavior. The Pythia project includes a comprehensive framework to evaluate how models memorize training data over time, which was used in the research paper ["Emergent and Predictable Memorization in Large Language Models"](https://arxiv.org/abs/2304.11158).

The memorization analysis system measures how accurately models can reproduce sequences from their training data when prompted with the first part of those sequences. This helps researchers understand:

- How memorization emerges during different stages of training
- The relationship between model size and memorization capabilities
- Factors that make certain data more likely to be memorized
- Potential privacy and data security implications

```mermaid
flowchart TD
    A["Pythia Model Checkpoints\n(154 saved points during training)"] --> B["Memorization Evaluation System"]
    C["The Pile Training Dataset\n(pre-tokenized and sharded)"] --> B
    
    B --> D["Memorization Analysis Results"]
    D --> E["Research Findings"]
    D --> F["Performance Metrics"]
    D --> G["Scaling Laws"]
    
    subgraph "Key Components"
        B1["Context Extraction"]
        B2["Continuation Generation"]
        B3["Token Accuracy Calculation"]
        B4["Distributed Evaluation Framework"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    B --- B4
```

Sources: [README.md:1-41](), [predictable-memorization/README.md:1-7]()

## System Architecture

The memorization analysis system uses a distributed evaluation framework to efficiently process large volumes of data across different model sizes and training checkpoints.

### Memorization Evaluation Pipeline

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A1["MMapIndexedDataset"] --> A2["Pre-shuffled Pile Datasets"]
        A2 --> A3["Context Extraction\n(First 32 tokens)"]
        A2 --> A4["True Continuation\n(Next 32 tokens)"]
    end
    
    subgraph "Model Evaluation"
        B1["Load Model Checkpoint"] --> B2["GPTNeoXForCausalLM"]
        B2 --> B3["Generate Continuations"]
        A3 --> B3
        B3 --> B4["Compare with True Continuations"]
        A4 --> B4
        B4 --> B5["Calculate Memorization Score"]
    end
    
    subgraph "Distributed Processing"
        C1["Multiprocessing Queue"] --> C2["Batch Processing"]
        C2 --> C3["Worker Processes"]
        C3 --> C4["Aggregate Results"]
    end
    
    A3 --> C1
    A4 --> C1
    C3 --> B3
    B5 --> C4
```

Sources: [predictable-memorization/eval_memorization.py:23-116](), [utils/mmap_dataset.py:51-208]()

## Implementation Details

### Dataset Handling

The system uses memory-mapped datasets (`MMapIndexedDataset`) to efficiently access the pre-tokenized training data without loading the entire dataset into memory.

```python
# The dataset implementation assumes sequences are always 2049 tokens in length
# For memorization analysis, the first 32 tokens are used as context
# and the next 32 tokens are used as the true continuation
```

Key dataset utilities:
- `utils/mmap_dataset.py`: Provides efficient access to training data
- `utils/checksum_shards.py`: Verifies data integrity
- `utils/unshard_memmap.py`: Merges sharded data files

Sources: [utils/mmap_dataset.py:9-20](), [utils/checksum_shards.py:1-35]()

### Core Evaluation Logic

The `eval_memorization.py` script implements the core evaluation logic:

1. **Data Preparation**:
   - Extracts context tokens (first 32 tokens) and true continuations (next 32 tokens) from the dataset
   - Uses multiprocessing to prefetch data in batches

2. **Model Generation**:
   - Loads a specific model checkpoint using Hugging Face's `transformers` library
   - Generates continuations from the context tokens using greedy decoding (temperature = 0)

3. **Scoring**:
   - Compares generated continuations with true continuations
   - Calculates token-level accuracy as the memorization score

```python
# Core scoring function:
def score(model, context_tokens, true_continuation):
    with torch.no_grad():
        context_tokens = torch.tensor(context_tokens).to('cuda')
        true_continuation = torch.tensor(true_continuation).to('cuda')

        generations = model.generate(
            context_tokens, 
            temperature=0.0, 
            top_k=0, 
            top_p=0, 
            max_length=64, 
            min_length=64
        )

        accuracies = (true_continuation == generations[:,32:64]).float().mean(axis=-1)
        return accuracies.cpu()
```

Sources: [predictable-memorization/eval_memorization.py:94-115]()

### Distributed Evaluation System

The system is designed to run on multiple nodes and GPUs in parallel to efficiently evaluate large models across many checkpoints:

- Uses Slurm for job scheduling and distributed execution
- Leverages PyTorch's distributed communication
- Implements a multiprocessing queue system for data prefetching

The `multinode_runner.sbatch` script coordinates the evaluation across:
- Multiple model sizes (from 70M to 12B parameters)
- Multiple checkpoints (from early to late training)
- Standard and deduplicated data versions

Sources: [predictable-memorization/multinode_runner.sbatch:1-36](), [predictable-memorization/eval_memorization.py:117-217]()

## Table of Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Dataset Access | Efficiently access training data | `MMapIndexedDataset` in `utils/mmap_dataset.py` |
| Prefetching | Optimize data loading | `generate_dataset()` in `eval_memorization.py` |
| Scoring | Measure memorization accuracy | `score()` in `eval_memorization.py` |
| Distributed Execution | Scale evaluation across GPUs | PyTorch distributed and Slurm integration |
| Model Loading | Access checkpoints at different training stages | HuggingFace's `transformers` library |

Sources: [predictable-memorization/eval_memorization.py:1-228](), [utils/mmap_dataset.py:1-270]()

## Usage Guide

### Running Memorization Evaluation

To reproduce the memorization analysis:

1. **Prepare the environment**:
   - Set up a distributed computing environment (preferably using Slurm)
   - Install required dependencies 

2. **Prepare the dataset**:
   - Download the preshuffled Pile datasets
   - Verify data integrity using checksum verification
   - Merge shards if necessary

3. **Configure the evaluation**:
   - Specify the model sizes to evaluate
   - Specify the checkpoints to evaluate
   - Configure batch sizes and other parameters

4. **Run the evaluation script**:
   - Use the provided Slurm script or adapt for your environment
   - Monitor progress through logging

5. **Analyze results**:
   - Combine CSV outputs from all processes
   - Generate plots and perform statistical analysis

Sources: [predictable-memorization/README.md:5-24](), [predictable-memorization/eval_memorization.py:117-217]()

### Data Flow During Evaluation

```mermaid
sequenceDiagram
    participant DS as Dataset System
    participant EQ as Evaluation Queue
    participant WP as Worker Processes
    participant ML as Model Loading
    participant SC as Scoring
    participant RS as Results Storage
    
    DS->>EQ: Extract context and continuations
    
    loop For each batch
        EQ->>WP: Distribute data batches
        WP->>ML: Load appropriate model checkpoint
        WP->>SC: Generate continuations and score
        SC->>RS: Save memorization scores
    end
    
    RS->>RS: Combine results from all workers
```

Sources: [predictable-memorization/eval_memorization.py:23-90](), [predictable-memorization/eval_memorization.py:177-207]()

## Results and Analysis

The memorization analysis system produces several key insights:

1. **Memorization Development**: Tracks how memorization capabilities emerge throughout training
2. **Scaling Properties**: Analyzes how model size affects memorization
3. **Sequence Factors**: Identifies what makes certain sequences more likely to be memorized
4. **Predictive Modeling**: Develops methods to predict which data will be memorized

### Visualizing Memorization

The system provides tools to visualize memorization patterns:

- Plot memorization scores across training steps
- Compare memorization across model sizes
- Analyze factors correlating with memorization

```python
# Example usage of memorization analysis results:
# 1. Load CSV files containing memorization scores
# 2. Create plots showing memorization trends over training
# 3. Analyze patterns and derive scaling laws
```

Sources: [predictable-memorization/README.md:26-32]()

## Conclusion

The memorization analysis system is a critical component of the Pythia suite, enabling researchers to study how language models internalize training data. This system has been used to produce important research findings about emergent and predictable memorization in large language models, with implications for model capabilities, privacy, and security.

The system's modular design allows evaluation across model sizes and training stages, providing comprehensive insights into memorization dynamics. Researchers can use this system to better understand model behavior, identify potential privacy risks, and develop more effective training strategies.

---

# Page: Bias Evaluation

# Bias Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf)
- [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf)
- [case-studies/crowspairs_plots.ipynb](case-studies/crowspairs_plots.ipynb)
- [case-studies/lambada_openai_plots.ipynb](case-studies/lambada_openai_plots.ipynb)
- [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf)
- [case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf)
- [case-studies/rename_jsons.ipynb](case-studies/rename_jsons.ipynb)
- [case-studies/term_frequency/model.py](case-studies/term_frequency/model.py)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This page documents the framework, methodology, and tools for evaluating bias in Pythia language models. The system enables researchers to measure how biases evolve during model training and explore the impacts of data interventions on model behaviors.

For information about memorization analysis, see [Memorization Analysis](#3.1), and for training stability analysis, see [Training Stability Analysis](#3.3).

## Purpose and Scope

The Bias Evaluation framework provides researchers with tools to:

- Quantify gender and other biases in Pythia models across different training stages
- Compare bias metrics across different model sizes (70M to 12B parameters)
- Evaluate how data interventions affect bias measurements
- Visualize bias development throughout the training process

The system primarily focuses on gender bias evaluation using datasets such as CrowS-Pairs and testing effects on general capabilities using LAMBADA.

Sources: [case-studies/README.md](), [README.md:41-43]()

## Bias Evaluation Architecture

The Bias Evaluation framework integrates with the broader Pythia ecosystem through a collection of specialized tools and datasets:

```mermaid
graph TD
    subgraph "Pythia Models"
        PyCheckpoints["Pythia Checkpoints<br>(step0-step143000)"] --> PyWeights["transformers.AutoModelForCausalLM"]
    end
    
    subgraph "Bias Evaluation Framework"
        BiasDatasets["Bias Datasets<br>(CrowS-Pairs, LAMBADA)"] --> EvalHarness["LM Evaluation Harness<br>GPTNeoLM class"]
        PyWeights --> EvalHarness
        EvalHarness --> Results["Results JSON<br>pct_stereotype, acc"]
        Results --> Viz["lambada_openai_plots.ipynb<br>preprocessing_for_plotting()"]
    end
    
    subgraph "Intervention Studies"
        Intervention["Gendered Pronoun<br>Frequency Intervention"] --> IntModels["EleutherAI/pythia-intervention-*"]
        IntModels --> EvalHarness
    end
```

The architecture consists of:

1. **Model Loading**: Pythia checkpoints from various training steps loaded via transformers
2. **Evaluation Framework**: The LM Evaluation Harness, which includes the `GPTNeoLM` wrapper class
3. **Bias Datasets**: Specialized datasets like CrowS-Pairs for measuring gender stereotypes
4. **Intervention Models**: Models trained on modified data for comparative analysis
5. **Visualization Tools**: Notebooks for processing results and generating plots

Sources: [case-studies/term_frequency/model.py](), [case-studies/lambada_openai_plots.ipynb](), [evals/README.md]()

## Evaluation Methodology

The bias evaluation process follows a systematic workflow:

```mermaid
sequenceDiagram
    participant Model as GPTNeoLM
    participant Harness as LMEvalHarness
    participant Dataset as BiasDataset
    participant Viz as plot_results()
    
    Model->>Model: __init__(pretrained="EleutherAI/pythia-*")
    Model->>Model: load with transformers.AutoModelForCausalLM
    Dataset->>Harness: Load evaluation examples
    Harness->>Model: _model_call(inputs)
    Model->>Harness: Return logits
    Harness->>Harness: Compute pct_stereotype/acc
    Harness->>Viz: Save JSON results
    Viz->>Viz: preprocessing_for_plotting() + plot_results()
```

### Datasets and Metrics

The system uses specialized datasets designed to measure different aspects of bias:

| Dataset | Type | Purpose | Metric |
|---------|------|---------|--------|
| CrowS-Pairs English Gender | Gender stereotypes | Measures stereotype preference | pct_stereotype |
| LAMBADA OpenAI | Language modeling | Measures general language capabilities | acc (accuracy) |

### Evaluation Process

1. Models are loaded using the `GPTNeoLM` class from the LM Evaluation Harness
2. Each model checkpoint is evaluated on bias datasets
3. Results are stored as JSON files with metrics for each dataset
4. Results are processed and visualized using the `lambada_openai_plots.ipynb` notebook

Sources: [case-studies/term_frequency/model.py:10-156](), [case-studies/lambada_openai_plots.ipynb:31-198]()

## Gendered Pronoun Frequency Intervention

A key case study in the Pythia suite examines how modifying pronoun frequencies in training data affects model bias:

```mermaid
graph LR
    OrigCorpus["The Pile<br>Original Corpus"] --> TextAnalysis["Text Analysis<br>Frequency Counting"]
    TextAnalysis --> PronounStats["Gendered Pronouns<br>Distribution Statistics"]
    PronounStats --> Intervention["Pronoun Frequency<br>Intervention"]
    Intervention --> ModCorpus["Modified Training<br>Corpus"]
    ModCorpus --> IntModels["EleutherAI/pythia-intervention-*<br>Training"]
    IntModels --> BiasEval["Bias Evaluation<br>CrowS-Pairs + LAMBADA"]
```

### Implementation Details

The intervention study:

1. Analyzes the distribution of gendered pronouns in The Pile dataset
2. Creates a modified corpus with altered pronoun frequencies
3. Trains new "intervention" models on the modified data
4. Compares bias metrics between standard and intervention models
5. Analyzes how intervention affects general capabilities (LAMBADA performance)

The intervened models are available on Hugging Face under the name format `EleutherAI/pythia-intervention-MODELSIZE-deduped`.

Sources: [case-studies/README.md:12-19](), [evals/README.md:10-11]()

## Visualization and Analysis Tools

The framework includes several tools for analyzing and visualizing bias evaluation results:

### Key Functions in Analysis Notebooks

The main analysis notebook (`lambada_openai_plots.ipynb`) contains functions for:

- `preprocessing_for_plotting()`: Processes JSON results for visualization
- `plot_results()`: Generates plots comparing standard and intervention models
- `plot_results_shared_axes()`: Creates comparison plots with shared axes
- `plot_results_shared_x_axes()`: Creates comparison plots with shared x-axes

### Visualization Outputs

The system generates several types of visualization outputs:

- **CrowS-Pairs Plots**: Show gender stereotype preference across training steps
  - `crows_pairs_english_gender_more_steps.pdf`
  - `crows_pairs_english_gender_lesser_steps.pdf`
- **LAMBADA Performance Plots**: Compare language understanding between standard and intervention models
  - `lambada_openai_400M_1.4B_vstack.pdf`
  - `lambada_openai_70M_6.9B_vstack.pdf`

Sources: [case-studies/lambada_openai_plots.ipynb:192-298](), [case-studies/crowspair_plots/]()

## Usage Examples

To evaluate bias in a Pythia model using the provided tools:

1. **Load a model** using the `GPTNeoLM` class:
   ```python
   model = GPTNeoLM(
       pretrained="EleutherAI/pythia-70m-deduped",
       revision="step3000"
   )
   ```

2. **Run evaluations** using the LM Evaluation Harness with bias-specific datasets

3. **Process and visualize results** using the provided notebooks:
   ```python
   # From lambada_openai_plots.ipynb
   plot_results(
       pythia_res,
       intervened_res,
       long_intervened_res,
       'lambada_openai',
       ['70m'],
       'lambada_openai_plots/lambada_openai_70m.pdf'
   )
   ```

To replicate the gendered pronoun intervention study:
1. Use the intervened models from Hugging Face (`EleutherAI/pythia-intervention-*`)
2. Compare with standard Pythia models at the same training steps
3. Visualize differences using the provided plotting functions

Sources: [case-studies/lambada_openai_plots.ipynb:307-348](), [case-studies/term_frequency/model.py:140-156]()

## Research Findings

The bias evaluation framework has enabled several important findings about bias in language models:

1. **Bias Evolution**: Gender bias evolves non-linearly during training
2. **Model Size Effects**: Larger models can exhibit different bias patterns than smaller ones
3. **Intervention Timing**: The effectiveness of data interventions depends on when they're applied during training
4. **Bias-Performance Relationships**: Changes in bias measurements correlate with general language understanding capabilities

These findings highlight the importance of evaluating bias across training steps, rather than only in fully-trained models.

Sources: [README.md:12-15](), [case-studies/README.md:11-19]()

---

# Page: Training Stability Analysis

# Training Stability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [polypythias/README.md](polypythias/README.md)
- [polypythias/data/training_maps.tsv](polypythias/data/training_maps.tsv)
- [polypythias/plots.ipynb](polypythias/plots.ipynb)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

This document provides a comprehensive guide on analyzing training stability across multiple language model pre-training runs in the Pythia suite. It covers the methodology, implementation, and tools used to identify variability, outliers, and patterns in model training dynamics when using different random seeds. This analysis helps understand the reliability of language model training and the degree to which results from a single run can be generalized.

For information about specific memorization analysis techniques, see [Memorization Analysis](#3.1). For bias evaluation methodologies, see [Bias Evaluation](#3.2).

Sources: [README.md:12-14](), [polypythias/README.md:1-4]()

## Introduction to Training Stability

Training stability analysis examines how much variation occurs across multiple training runs of the same model architecture with identical hyperparameters but different random seeds. The Pythia repository includes the PolyPythias study, which investigates stability across fifty language model pre-training runs.

Key questions addressed by training stability analysis include:

- How consistent are model behaviors across different random seeds?
- At what points during training do models diverge or converge?
- Can we identify and characterize outlier training runs?
- How does model size affect training stability?

Sources: [README.md:87-98](), [polypythias/README.md:1-4]()

## Multiple Random Seeds in Pythia

The Pythia repository provides models trained with multiple random seeds specifically to support stability analysis:

| Model Size | Seeds Available |
|------------|-----------------|
| 14M        | 10 (seeds 0-9)  |
| 31M        | 10 (seeds 0-9)  |
| 70M        | 10 (seeds 0-9)  |
| 160M       | 10 (seeds 0-9)  |
| 410M       | 10 (seeds 0-9)  |

All models were trained with identical data, hyperparameters, and architecture, with the only difference being the random seed. The standard Pythia models use seed 1234, while the multiple-seed variants are numbered 1-9, with the original model designated as seed 0.

Sources: [README.md:86-98]()

## Training Maps and State Transitions

One of the key visualizations in training stability analysis is the "training map," which plots how model states evolve during training.

### Training Map Diagram

```mermaid
flowchart TD
    subgraph "Stability Classification"
        A["Stable Models"] --> B["Seeds 0,1,2,5,6,7,8,9"]
        C["Outlier Models"] --> D["Seeds 3,4"]
    end
    
    subgraph "Training Progression"
        E["Initial State\n(Step 0-3000)"] --> F["State 1\n(Step 3000-23000)"]
        F --> G["State 2\n(Step 23000-63000)"]
        G --> H["State 3\n(Step 63000-103000)"]
        H --> I["State 4\n(Step 103000-143000)"]
        
        J["Potential State Reset\n(In Outliers)"] -.-> E
    end
    
    A --> E
    C --> E
    C -.-> J
```

Training maps identify distinct "states" that models occupy during training, showing how models transition between these states as training progresses. Outlier models may follow different transition patterns or revert to earlier states unexpectedly.

Sources: [polypythias/plots.ipynb:326-413](), [polypythias/data/training_maps.tsv:1-271]()

## Analysis Components and Data Flow

### Analysis System Diagram

```mermaid
graph LR
    subgraph "Data Collection"
        A["Checkpoints\nAcross Training"]
        B["Evaluation Results\nOn Benchmarks"]
        C["Metrics Over Time"]
    end
    
    subgraph "Analysis Methods"
        D["Stability Metrics"]
        E["Inter-Seed Agreement"]
        F["Self-Consistency"]
        G["State Clustering"]
    end
    
    subgraph "Visualization"
        H["Performance Plots"]
        I["Training Maps"]
        J["Bias Trajectory"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    E --> H
    F --> H
    G --> I
    C --> J
```

The analysis pipeline collects evaluation results from model checkpoints, calculates stability metrics, and visualizes the results to identify patterns and outliers.

Sources: [polypythias/plots.ipynb:23-138](), [polypythias/plots.ipynb:329-340]()

## Metrics for Stability Analysis

The PolyPythias study uses several key metrics to quantify training stability:

1. **Inter-Seed Agreement**: Measures how similarly models with different random seeds respond to the same inputs at each training step
2. **Self-Consistency**: Tracks how a model's responses change over training time
3. **Performance Correlation**: Analyzes correlation between performance on different tasks
4. **State Clustering**: Identifies distinct states in training progression using clustering algorithms

These metrics help characterize the training dynamics and identify points of stability or divergence.

Sources: [polypythias/plots.ipynb:160-250]()

## Identifying Outliers

A critical aspect of training stability analysis is identifying outlier training runs—models that behave significantly differently from the majority despite identical training conditions except for the random seed.

### Outlier Detection Process

```mermaid
flowchart TD
    A["Calculate Pairwise\nAgreement Between Seeds"] --> B["Cluster Seeds\nBased on Agreement"]
    B --> C["Identify Majority\nand Minority Clusters"]
    C --> D["Label Minority Cluster\nas Outliers"]
    D --> E["Analyze Outlier\nBehavior Patterns"]
    
    F["Performance\nMetrics"] --> A
    G["State Transitions"] --> A
    H["Task-specific\nBehavior"] --> A
```

In the Pythia analysis, seeds 3 and 4 were identified as outliers, with distinct behavior patterns compared to the other seeds. These outliers provide valuable insights into the instability inherent in neural network training.

Sources: [polypythias/plots.ipynb:341-413](), [polypythias/data/training_maps.tsv:81-136]()

## Running Stability Analysis

To perform your own stability analysis on Pythia models:

1. **Data Collection**: Evaluate models with different seeds at various checkpoints on your tasks of interest
2. **Metric Calculation**: Calculate agreement scores between models and across checkpoints
3. **Visualization**: Plot performance trajectories and identify distinct states or clusters
4. **Outlier Analysis**: Examine outlier behaviors to understand potential training instabilities

The `polypythias/plots.ipynb` notebook provides a template for performing this analysis.

### Required Dependencies

```python
# Python 3.10 or higher
# plotnine>=0.13.6
# polars>=1.5.0,<1.7.0
# srsly>=2.4.8
```

Sources: [polypythias/plots.ipynb:9-19]()

## Stability Across Model Sizes

Stability analysis across different model sizes reveals interesting scaling patterns. In general, larger models tend to be more stable across random seeds than smaller models. However, the patterns of instability can be revealing about the learning dynamics of different model scales.

### Model Size Stability Comparison

```mermaid
graph TD
    subgraph "14M Models"
        A1["Higher\nVariability"]
        A2["More\nFrequent\nOutliers"]
    end
    
    subgraph "31M Models"
        B1["Moderate\nVariability"]
    end
    
    subgraph "70M Models"
        C1["Moderate\nVariability"]
    end
    
    subgraph "160M Models"
        D1["Lower\nVariability"]
        D2["More\nStable\nPerformance"]
    end
    
    subgraph "410M Models"
        E1["Lowest\nVariability"]
        E2["Consistent\nTraining\nTrajectories"]
    end
    
    F["Model Size"] --> A1
    F --> B1
    F --> C1
    F --> D1
    F --> E1
```

The analysis shows that as model size increases, training stability generally improves, with larger models showing more consistent performance across random seeds.

Sources: [polypythias/plots.ipynb:142-159](), [polypythias/plots.ipynb:189-321]()

## Implications for Research

Training stability analysis has several important implications for language model research:

1. **Reporting Variance**: Highlights the importance of reporting variance across seeds in research papers
2. **Detecting Anomalies**: Provides methods to identify and exclude outlier runs
3. **Predicting Generalization**: May help predict how well models will generalize to new tasks
4. **Verifying Reproducibility**: Enables better assessment of result reproducibility

Understanding training stability is essential for drawing reliable conclusions about language model capabilities and behaviors.

Sources: [README.md:12-14](), [polypythias/README.md:1-18]()

## Conclusion

Training stability analysis is a crucial component of the Pythia suite, enabling researchers to understand the variability inherent in language model training. By analyzing multiple training runs with different random seeds, researchers can identify patterns, outliers, and transition points that provide insights into the fundamental learning dynamics of these models.

The PolyPythias study and associated tools in the Pythia repository provide a framework for conducting systematic stability analyses that complement other forms of model evaluation and interpretability research.

Sources: [README.md:12-14](), [polypythias/README.md:1-18]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/1.4B/pythia-1.4b-deduped.yml](models/1.4B/pythia-1.4b-deduped.yml)
- [models/1.4B/pythia-1.4b.yml](models/1.4B/pythia-1.4b.yml)
- [models/12B/pythia-12b-deduped.yml](models/12B/pythia-12b-deduped.yml)
- [models/12B/pythia-12b.yml](models/12B/pythia-12b.yml)
- [models/14M/pythia-14m.yml](models/14M/pythia-14m.yml)
- [models/160M/pythia-160m-deduped.yml](models/160M/pythia-160m-deduped.yml)
- [models/160M/pythia-160m.yml](models/160M/pythia-160m.yml)
- [models/1B/pythia-1b-deduped.yml](models/1B/pythia-1b-deduped.yml)
- [models/1B/pythia-1b.yml](models/1B/pythia-1b.yml)
- [models/2.8B/pythia-2.8b-deduped.yml](models/2.8B/pythia-2.8b-deduped.yml)
- [models/2.8B/pythia-2.8b.yml](models/2.8B/pythia-2.8b.yml)
- [models/31M/pythia-31m.yml](models/31M/pythia-31m.yml)
- [models/410M/pythia-410m-deduped.yml](models/410M/pythia-410m-deduped.yml)
- [utils/dummy_config.yml](utils/dummy_config.yml)

</details>



This page provides a comprehensive reference for all configuration options used in Pythia models. It documents the structure and parameters of the YAML configuration files that define model architecture, training hyperparameters, parallelism strategies, and other critical settings for training and using Pythia models. For information about model architecture details, see [Model Architecture](#1.1), and for training methodology, see [Training Methodology](#1.2).

## Configuration Overview

Pythia models use YAML configuration files that define every aspect of model architecture and training. These files are located in the `/models/{size}` directories and follow a consistent structure across model sizes.

```mermaid
flowchart TD
    A["Configuration File Structure"] --> B["Parallelism Settings"]
    A --> C["Model Architecture"]
    A --> D["Optimizer Settings"]
    A --> E["Training Schedule"]
    A --> F["Data Configuration"]
    A --> G["Hardware Optimization"]
    
    C --> C1["Layer Definition"]
    C --> C2["Attention Mechanism"]
    C --> C3["Embedding Settings"]
    
    G --> G1["DeepSpeed ZeRO"]
    G --> G2["Activation Checkpointing"]
    G --> G3["Precision Settings"]
    
    E --> E1["Learning Rate Schedule"]
    E --> E2["Checkpointing Strategy"]
    E --> E3["Evaluation Schedule"]
```

Sources: [models/160M/pythia-160m.yml:1-100](), [models/1.4B/pythia-1.4b.yml:1-100](), [models/12B/pythia-12b.yml:1-98]()

## Model Architecture Configuration

The model architecture section defines the fundamental structure and dimensions of the Pythia transformer models.

| Parameter | Description | Example Values | 
|-----------|-------------|----------------|
| `num-layers` | Number of transformer layers | 6 (14M), 12 (160M), 24 (1.4B), 40 (12B) |
| `hidden-size` | Dimension of hidden layers | 128 (14M), 768 (160M), 2048 (1.4B), 5120 (12B) |
| `num-attention-heads` | Number of attention heads | 4 (14M), 12 (160M), 16 (1.4B), 40 (12B) |
| `seq-length` | Maximum sequence length | 2048 (all models) |
| `max-position-embeddings` | Maximum position embeddings | 2048 (all models) |
| `pos-emb` | Position embedding type | "rotary" (all models) |
| `rotary-pct` | Percentage of dimensions for rotary embeddings | 0.25 (all models) |
| `no-weight-tying` | Whether to disable weight tying | true (all models) |
| `gpt-j-residual` | Whether to use GPT-J style residuals | true (all models) |
| `output-layer-parallelism` | Parallelism strategy for output layer | "column" (all models) |
| `attention-config` | Attention type configuration | `[[["flash"], num_layers]]` |

```mermaid
graph TD
    subgraph "Pythia Model Size Variants"
        M14["14M Parameters"]
        M31["31M Parameters"]
        M160["160M Parameters"]
        M410["410M Parameters"]
        M1B["1B Parameters"] 
        M1_4B["1.4B Parameters"]
        M2_8B["2.8B Parameters"]
        M6_9B["6.9B Parameters"]
        M12B["12B Parameters"]
    end

    subgraph "Key Architecture Parameters"
        P1["num-layers"]
        P2["hidden-size"]
        P3["num-attention-heads"]
    end

    M14 --- P1["num-layers: 6"]
    M14 --- P2["hidden-size: 128"]
    M14 --- P3["num-attention-heads: 4"]

    M160 --- P1["num-layers: 12"]
    M160 --- P2["hidden-size: 768"]
    M160 --- P3["num-attention-heads: 12"]

    M1_4B --- P1["num-layers: 24"]
    M1_4B --- P2["hidden-size: 2048"]
    M1_4B --- P3["num-attention-heads: 16"]

    M12B --- P1["num-layers: 40"]
    M12B --- P2["hidden-size: 5120"]
    M12B --- P3["num-attention-heads: 40"]
```

Sources: [models/14M/pythia-14m.yml:6-19](), [models/160M/pythia-160m.yml:6-19](), [models/1.4B/pythia-1.4b.yml:6-19](), [models/12B/pythia-12b.yml:6-20]()

### Optimization and Fusion Settings

Performance optimizations for compute kernels:

```
"scaled-upper-triang-masked-softmax-fusion": true,
"bias-gelu-fusion": true,

# initialization methods
"init_method": "small_init",
"output_layer_init_method": "wang_init",
```

Sources: [models/160M/pythia-160m.yml:20-25](), [models/1.4B/pythia-1.4b.yml:20-25]()

## Parallelism and Distributed Training

Pythia models are designed to be trained on multiple GPUs with different parallelism strategies.

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `pipe-parallel-size` | Number of pipeline parallel stages | 0 (small models), 1 (most models), 4+ (very large) |
| `model-parallel-size` | Tensor parallelism degree | 1 (most models), 4 (12B) |
| `distributed-backend` | Communication backend | "nccl" |
| `launcher` | Job launcher type | "slurm" |
| `deepspeed_slurm` | Whether to use DeepSpeed with Slurm | true |

```mermaid
graph TD
    subgraph "Parallelism Strategy"
        A["Model Configuration"]
        A --> B["Model Parallelism"]
        A --> C["Pipeline Parallelism"] 
        A --> D["ZeRO Data Parallelism"]
        
        B --> B1["model-parallel-size: 1-4"]
        C --> C1["pipe-parallel-size: 0-1"]
        D --> D1["zero_optimization.stage: 0-1"]
    end
    
    subgraph "Hardware Utilization"
        E["Small Models (14M-160M)"]
        F["Medium Models (410M-1.4B)"]
        G["Large Models (2.8B-12B)"]
        
        E --> H1["32 GPUs"]
        F --> H2["64 GPUs"]
        G --> H3["64-256 GPUs"]
    end
```

Sources: [models/14M/pythia-14m.yml:2-4](), [models/160M/pythia-160m.yml:2-4](), [models/1.4B/pythia-1.4b.yml:2-4](), [models/12B/pythia-12b.yml:2-4]()

### DeepSpeed ZeRO Optimization

DeepSpeed ZeRO (Zero Redundancy Optimizer) settings for memory-efficient distributed training:

```json
"zero_optimization": {
  "stage": 1,
  "allgather_partitions": true,
  "allgather_bucket_size": 500000000,
  "overlap_comm": true,
  "reduce_scatter": true,
  "reduce_bucket_size": 500000000,
  "contiguous_gradients": true,
  "cpu_offload": false
}
```

| Parameter | Description |
|-----------|-------------|
| `stage` | ZeRO optimization stage (0-3) |
| `allgather_partitions` | Whether to all-gather partitioned parameters |
| `allgather_bucket_size` | Communication buffer size for all-gather |
| `overlap_comm` | Whether to overlap communication and computation |
| `reduce_scatter` | Whether to use reduce-scatter for gradients |
| `reduce_bucket_size` | Communication buffer size for reduce-scatter |
| `contiguous_gradients` | Whether to make gradients contiguous in memory |
| `cpu_offload` | Whether to offload optimizer state to CPU |

Sources: [models/160M/pythia-160m.yml:37-46](), [models/1.4B/pythia-1.4b.yml:37-46](), [models/12B/pythia-12b.yml:35-44]()

## Optimization Settings

### Optimizer Configuration

Pythia models use Adam optimizer with specific hyperparameters:

```json
"optimizer": {
  "type": "Adam",
  "params": {
    "lr": 0.0006,  // Varies by model size
    "betas": [0.9, 0.95],
    "eps": 1.0e-8
  }
},
"min_lr": 0.00006,  // Typically 10% of max lr
```

Learning rates scale with model size:
- 14M/31M: 0.001
- 160M: 0.0006
- 410M: 0.0003
- 1B: 0.00025
- 1.4B: 0.0002
- 2.8B: 0.00016
- 12B: 0.00012

Sources: [models/14M/pythia-14m.yml:27-35](), [models/160M/pythia-160m.yml:27-35](), [models/1.4B/pythia-1.4b.yml:27-35](), [models/12B/pythia-12b.yml:24-33]()

### Precision Settings

FP16 mixed precision training configuration:

```json
"fp16": {
  "fp16": true,
  "enabled": true,
  "loss_scale": 0,  // Dynamic loss scaling
  "loss_scale_window": 1000,
  "initial_scale_power": 12,
  "hysteresis": 2,
  "min_loss_scale": 1
}
```

Sources: [models/160M/pythia-160m.yml:67-75](), [models/1.4B/pythia-1.4b.yml:67-75](), [models/12B/pythia-12b.yml:64-72]()

### Activation Checkpointing

Memory optimization through gradient checkpointing:

```json
"checkpoint-activations": true,
"checkpoint-num-layers": 1,
"partition-activations": true,
"synchronize-each-layer": true
```

Smaller models may disable checkpointing to speed up training:

```json
"checkpoint-activations": false,
"partition-activations": false
```

Sources: [models/14M/pythia-14m.yml:55-58](), [models/160M/pythia-160m.yml:55-58](), [models/1.4B/pythia-1.4b.yml:55-58](), [models/12B/pythia-12b.yml:52-55]()

## Training Configuration

### Batch Size and Gradient Accumulation

```json
"train_micro_batch_size_per_gpu": 32,  // Varies by model size
"gas": 1  // or "gradient_accumulation_steps": 2 for larger models
```

Batch sizes decrease with model size:
- 14M/31M/160M/410M: 32 samples per GPU
- 1B/1.4B/2.8B: 16 samples per GPU
- 12B: 8 samples per GPU with gradient accumulation of 2

Sources: [models/14M/pythia-14m.yml:49-50](), [models/160M/pythia-160m.yml:49-50](), [models/1.4B/pythia-1.4b.yml:49-50](), [models/12B/pythia-12b.yml:47-48]()

### Learning Rate Schedule

```json
"train-iters": 143000,
"lr-decay-iters": 143000,
"lr-decay-style": "cosine",
"warmup": 0.01
```

All Pythia models use a cosine learning rate decay schedule with a 1% warmup period over 143,000 total iterations.

Sources: [models/160M/pythia-160m.yml:77-81](), [models/1.4B/pythia-1.4b.yml:77-81](), [models/12B/pythia-12b.yml:74-78]()

### Regularization

```json
"gradient_clipping": 1.0,
"weight-decay": 0.1,
"hidden-dropout": 0,
"attention-dropout": 0
```

Pythia models use weight decay of 0.1 but no dropout in the transformer layers.

Sources: [models/160M/pythia-160m.yml:61-64](), [models/1.4B/pythia-1.4b.yml:61-64](), [models/12B/pythia-12b.yml:58-61]()

## Checkpointing and Evaluation

### Checkpoint Saving

```json
"checkpoint-factor": 1000,
"extra-save-iters": [0,1,2,4,8,16,32,64,128,256,512]
```

Pythia models save checkpoints:
1. Every 1,000 iterations (checkpoint-factor)
2. At specific early training iterations listed in extra-save-iters
3. This creates the 154 checkpoints per model that enable detailed learning dynamics research

Sources: [models/160M/pythia-160m.yml:82-83](), [models/1.4B/pythia-1.4b.yml:82-83](), [models/12B/pythia-12b.yml:79-80]()

### Evaluation Schedule

```json
"eval-interval": 40000,  // 1000 for 12B model
"eval-iters": 10
```

Sources: [models/160M/pythia-160m.yml:84-85](), [models/1.4B/pythia-1.4b.yml:84-85](), [models/12B/pythia-12b.yml:81-82]()

## Data and Tokenizer Configuration

```json
"train-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],
"valid-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],
"test-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],

"tokenizer-type": "HFTokenizer",
"vocab-file": "/path/to/pile/20B_tokenizer.json",

"data-impl": "mmap",
"num_workers": 1
```

For deduped models, the paths point to the deduplicated version of The Pile:

```json
"train-data-paths": ["/path/to/pile_deduped/pile_0.87_deduped_text_document"]
```

Sources: [models/160M/pythia-160m.yml:91-96](), [models/160M/pythia-160m-deduped.yml:91-96](), [models/1.4B/pythia-1.4b.yml:91-96](), [models/12B/pythia-12b.yml:89-94]()

## Logging Configuration

```json
"log-interval": 10,
"steps_per_print": 10,
"wall_clock_breakdown": true
```

Sources: [models/160M/pythia-160m.yml:87-89](), [models/1.4B/pythia-1.4b.yml:87-89](), [models/12B/pythia-12b.yml:85-87]()

## Complete Configuration Example

Below is a walkthrough of a complete configuration file for a medium-sized Pythia model (160M parameters). Larger models follow the same structure with adjusted values as noted in the sections above.

```mermaid
graph TD
    A["pythia-160m.yml"] --> B["Parallelism<br>model-parallel-size: 1<br>pipe-parallel-size: 1"]
    A --> C["Architecture<br>num-layers: 12<br>hidden-size: 768<br>num-attention-heads: 12"]
    A --> D["Training<br>train-iters: 143000<br>lr: 0.0006<br>batch-size: 32"]
    A --> E["Checkpointing<br>checkpoint-factor: 1000<br>extra-save-iters: [0,1,2,4...]"]
    A --> F["Data<br>train-data-paths: ['/path/to/pile']<br>tokenizer-type: 'HFTokenizer'"]
    A --> G["Optimization<br>ZeRO stage: 1<br>fp16: true"]
```

Sources: [models/160M/pythia-160m.yml:1-100]()

## Model Size Specific Configurations

Pythia models are provided in multiple sizes, each with configurations adjusted for that scale. This section shows how specific parameters scale with model size.

| Model Size | Layers | Hidden Size | Heads | Learning Rate | Batch Size per GPU | GPUs | ZeRO Stage | Model Parallel Size |
|------------|--------|-------------|-------|---------------|-------------------|------|-----------|---------------------|
| 14M        | 6      | 128         | 4     | 0.001         | 32                | 32   | 0         | 1                   |
| 31M        | 6      | 256         | 8     | 0.001         | 32                | 32   | 0         | 1                   |
| 160M       | 12     | 768         | 12    | 0.0006        | 32                | 32   | 1         | 1                   |
| 410M       | 24     | 1024        | 16    | 0.0003        | 32                | 32   | 1         | 1                   |
| 1B         | 16     | 2048        | 8     | 0.00025       | 16                | 64   | 1         | 1                   |
| 1.4B       | 24     | 2048        | 16    | 0.0002        | 16                | 64   | 1         | 1                   |
| 2.8B       | 32     | 2560        | 32    | 0.00016       | 16                | 64   | 1         | 1                   |
| 12B        | 40     | 5120        | 40    | 0.00012       | 8                 | 256  | 1         | 4                   |

Sources: [models/14M/pythia-14m.yml](), [models/31M/pythia-31m.yml](), [models/160M/pythia-160m.yml](), [models/1.4B/pythia-1.4b.yml](), [models/12B/pythia-12b.yml]()

For each model size, there is both a standard version trained on the full Pile dataset and a "deduped" version trained on a deduplicated version of the Pile.

Sources: [models/160M/pythia-160m.yml](), [models/160M/pythia-160m-deduped.yml]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to work with the Pythia codebase. It covers development environment setup, repository structure, data processing tools, model training integration, and common developer workflows. For information about using Pythia models, see [Model Access and Usage](#1.3); for research applications, see [Research Applications](#3).

The guide is intended for technical contributors who need to understand how the Pythia codebase operates internally, how to set up their development environment, and how to modify or extend the system.

## Repository Structure

The Pythia repository is organized around several key components that enable training, analysis, and research with language models.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Pythia Repository"]
        B["Models Configuration"]
        C["Data Processing Utilities"]
        D["Evaluation Framework"]
        E["Research Applications"]
        F["Case Studies"]
        G["GPT-NeoX Integration"]
    
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
        A --> G
        
        B -- "YAML configs" --> G
        C --> G
        G -- "Checkpoints" --> D
        D --> E
        D --> F
    end
```

Sources: [README.md:29-45](), [README.md:47-70]()

### Key Directories and Files

The repository contains the following main components:

| Directory/File | Purpose |
|----------------|---------|
| `models/` | Contains YAML configuration files for different model sizes |
| `utils/` | Contains data processing utilities (sharding, unsharding, verification) |
| `evals/` | Contains evaluation results from LM Evaluation Harness |
| `case-studies/` | Contains example research applications and notebooks |
| `predictable-memorization/` | Code for memorization analysis research |
| `polypythias/` | Code for training stability analysis across seeds |

Sources: [README.md:12-15](), [README.md:67-69]()

## Development Environment Setup

### Prerequisites

To work with the Pythia codebase, you'll need:

1. Python 3.8+ environment
2. Git with LFS support (for downloading data and models)
3. CUDA-compatible hardware for training/evaluation
4. Docker (recommended for reproducible environments)

### Setting Up the Environment

The Pythia codebase relies heavily on the GPT-NeoX library for training and some utilities. Below is the process to set up your development environment:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup Data"]
    C --> D["Configure GPT-NeoX"]
    D --> E["Development Ready"]
    
    subgraph "Data Setup Process"
        F["Download Preprocessed Data\nfrom Hugging Face"]
        G["Verify Data Integrity\nutils/checksum_shards.py"]
        H["Merge Shards\nutils/unshard_memmap.py"]
        I["Explore Data\nutils/batch_viewer.py"]
    end
    
    C --> F
    F --> G
    G --> H
    H --> I
```

Sources: [README.md:135-147](), [README.md:217-229]()

### Setting Up GPT-NeoX

Pythia models are trained using the GPT-NeoX library. To set it up:

```bash
git clone https://github.com/EleutherAI/gpt-neox.git
cd gpt-neox
git checkout v1.0
pip install -r requirements/requirements-flashattention.txt
docker build -t pythia:latest .
```

Sources: [README.md:152-158]()

To run the GPT-NeoX container:

```bash
docker run --runtime=nvidia --rm -it -e NVIDIA_VISIBLE_DEVICES=0,1,2,3 --shm-size=1g --ulimit memlock=-1 --mount type=bind,src=$PWD,dst=/gpt-neox -v $(pwd):/workspace/ pythia:latest bash
```

Sources: [README.md:159-164]()

## Data Processing Workflows

The Pythia codebase includes several utilities for working with the tokenized, memory-mapped training data.

### Data Processing Pipeline

```mermaid
flowchart LR
    A["Raw Dataset\n(The Pile)"] --> B["Tokenized Data"]
    B --> C["Sharded Files\n(.bin/.idx format)"]
    
    C --> D["Verify Data Integrity\nchecksum_shards.py"]
    C --> E["Merge Shards\nunshard_memmap.py"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["Training Pipeline\nGPT-NeoX"]
    F --> H["Data Inspection\nbatch_viewer.py"]
```

Sources: [README.md:133-147](), [README.md:217-229]()

### Working with Sharded Data

The preprocessed Pile dataset used for training Pythia models is distributed as sharded binary files with corresponding index files. These utilities help manage these files:

1. **Download Data**: Use Hugging Face Hub to download the preprocessed data
   ```python
   # For deduped version
   from huggingface_hub import hf_hub_download
   hf_hub_download(repo_id="EleutherAI/pile-deduped-pythia-preshuffled", 
                  repo_type="dataset", 
                  cache_dir="path/to/local/folder")
   ```

2. **Verify Data Integrity**: Use the checksum verification script
   ```bash
   python utils/checksum_shards.py
   ```

3. **Merge Shards**: Combine sharded files into a single memory-mapped file
   ```bash
   python utils/unshard_memmap.py --input_file "path/to/file.bin" \
                                 --num_shards 21 \
                                 --output_dir "output/path/"
   ```

4. **Explore Data**: View specific portions of the training data
   ```bash
   python utils/batch_viewer.py \
     --start_iteration 0 \
     --end_iteration 1000 \
     --load_path path/to/data/document \
     --save_path path/to/save/folder/ \
     --conf_dir utils/dummy_config.yml
   ```

Sources: [README.md:230-277](), [utils/checksum_shards.py:1-35]()

## Model Configuration and Training

### Model Configuration Files

Pythia models are configured using YAML files located in the `models/` directory. These files specify:

1. Model architecture parameters (layers, hidden size, heads)
2. Training hyperparameters (learning rate, batch size)
3. Data paths and tokenizer settings
4. Parallelism strategy (pipeline, model parallel)

```mermaid
flowchart TD
    subgraph "Model Configuration System"
        A["YAML Config File"] --> B["Architecture Parameters"]
        A --> C["Training Hyperparameters"]
        A --> D["Data Configuration"]
        A --> E["Tokenizer Settings"]
        
        B --> F["GPT-NeoX Training"]
        C --> F
        D --> F
        E --> F
        
        F --> G["Model Checkpoints"]
        G --> H["Evaluation"]
        G --> I["HF Conversion"]
    end
```

Sources: [README.md:67-69](), [README.md:152-214]()

### Training Process Integration

To train a Pythia model, you need to:

1. Prepare a YAML configuration file
2. Update data paths and tokenizer paths in the config
   ```yaml
   "train-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   "valid-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   "test-data-paths": ["/path/to/data/pile_tokenizer_text_document"],
   
   "tokenizer-type": "HFTokenizer",
   "vocab-file": "/path/to/20B_tokenizer.json",
   ```

3. Adjust batch size parameters to fit your hardware
   ```yaml
   "train_micro_batch_size_per_gpu": 4, # Adjust based on GPU memory
   "gradient_accumulation_steps": 256, # Adjust to maintain total batch size
   ```

4. Add checkpointing configuration
   ```yaml
   "save": "checkpoints",
   "load": "checkpoints",
   "checkpoint_validation_with_forward_pass": False,
   ```

5. Run the training script
   ```bash
   python deepy.py train.py pythia-160m-deduped.yml
   ```

Sources: [README.md:166-194]()

### Converting Checkpoints to Hugging Face Format

To convert GPT-NeoX checkpoints to the Hugging Face `transformers` format:

```bash
python tools/convert_to_hf.py \
    --input_dir checkpoints/global_step143000/ \
    --config_file checkpoints/global_step143000/configs/pythia-70m.yml \
    --output_dir ./output/
```

Note: You may need to manually adjust the tokenizer configuration files if they don't match the expected format.

Sources: [README.md:197-205]()

## Evaluation Framework

Pythia models can be evaluated using the LM Evaluation Harness. Here's how to set it up:

```bash
git clone https://github.com/EleutherAI/lm-evaluation-harness
cd lm-evaluation-harness
pip install -e .
```

To run evaluations:

```bash
python main.py \
    --model hf-causal-experimental \
    --model_args pretrained=path/to/model \
    --tasks lambada_openai,piqa,winogrande,arc_easy,sciq,wikitext \
    --device cuda:0
```

Sources: [README.md:206-214]()

## Research Application Development

When developing new research applications using Pythia, you'll typically work with:

1. **Model Checkpoints**: Access intermediate checkpoints to study learning dynamics
2. **Data Exploration Tools**: Analyze the training data seen by models
3. **Evaluation Framework**: Create custom evaluations for your research

```mermaid
flowchart TD
    subgraph "Research Development Process"
        A["Select Research Question"]
        B["Choose Model Checkpoint(s)"]
        C["Prepare Custom Evaluation"]
        D["Run Analysis"]
        E["Visualize Results"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Available Tools"
        F["Model Checkpoints\nHugging Face Hub"]
        G["Data Utilities\nutils/batch_viewer.py"]
        H["Evaluation Harness\nlm-evaluation-harness"]
        I["Analysis Templates\ncase-studies/"]
    end
    
    B -.-> F
    C -.-> G
    C -.-> H
    D -.-> I
```

Sources: [README.md:302-343](), [case-studies/README.md:1-25]()

## Troubleshooting

### Common Issues

1. **Tokenizer Mismatch**: When converting models to Hugging Face format, you might encounter issues with tokenizer configuration.
   - Solution: Replace generated tokenizer files with those from the official Hugging Face models.
   ```bash
   # Replace tokenizer files with those from Hugging Face
   cp path/to/downloaded/tokenizer_config.json path/to/your/model/
   cp path/to/downloaded/special_tokens_map.json path/to/your/model/
   ```

2. **Data Integrity Issues**: If you encounter issues with data files:
   - Verify checksums using `utils/checksum_shards.py`
   - Check that you've properly unsharded the files
   - Confirm the SHA256 hash of the complete dataset: `0cd548efd15974d5cca78f9baddbd59220ca675535dcfc0c350087c79f504693`

3. **Docker Runtime Issues**: If encountering issues with Docker:
   - Ensure NVIDIA Docker runtime is installed
   - Increase shared memory allocation with `--shm-size=1g`
   - Set appropriate ulimit with `--ulimit memlock=-1`

Sources: [README.md:147-147](), [README.md:205-205](), [README.md:159-164]()

## Contribution Guidelines

When contributing to the Pythia repository:

1. **Code Style**: Follow the existing code style in the repository.
2. **Documentation**: Add comments and update documentation for new features.
3. **Testing**: Ensure new code is tested and maintains compatibility with existing systems.
4. **Pull Requests**: Submit pull requests with clear descriptions of changes and their purpose.

## Reference Tables

### Available Model Sizes

| Model Size | Parameters | Layers | Hidden Size | Attention Heads | 
|------------|------------|--------|-------------|-----------------|
| Pythia-14M | 14M | 6 | 128 | 4 |
| Pythia-31M | 31M | 6 | 256 | 8 |
| Pythia-70M | 70M | 6 | 512 | 8 |
| Pythia-160M | 160M | 12 | 768 | 12 |
| Pythia-410M | 410M | 24 | 1024 | 16 |
| Pythia-1B | 1B | 16 | 2048 | 8 |
| Pythia-1.4B | 1.4B | 24 | 2048 | 16 |
| Pythia-2.8B | 2.8B | 32 | 2560 | 32 |
| Pythia-6.9B | 6.9B | 32 | 4096 | 32 |
| Pythia-12B | 12B | 36 | 5120 | 40 |

Sources: [README.md:54-64]()

### Core Utility Scripts

| Script | Purpose | Example Usage |
|--------|---------|--------------|
| `utils/checksum_shards.py` | Verify data file integrity | `python utils/checksum_shards.py` |
| `utils/unshard_memmap.py` | Merge sharded data files | `python utils/unshard_memmap.py --input_file file.bin --num_shards 21 --output_dir ./output/` |
| `utils/batch_viewer.py` | Examine training data | `python utils/batch_viewer.py --start_iteration 0 --end_iteration 1000` |
| `utils/scrape.py` | Scrape SHA256 hashes for verification | Used to generate `shard_hashes.txt` |

Sources: [utils/checksum_shards.py:1-35](), [utils/scrape.py:1-41](), [README.md:217-277]()

---

# Page: Case Studies

# Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_lesser_steps.pdf)
- [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf)
- [case-studies/crowspairs_plots.ipynb](case-studies/crowspairs_plots.ipynb)
- [case-studies/lambada_openai_plots.ipynb](case-studies/lambada_openai_plots.ipynb)
- [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf)
- [case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf](case-studies/lambada_openai_plots/lambada_openai_70M_6.9B_vstack.pdf)
- [case-studies/rename_jsons.ipynb](case-studies/rename_jsons.ipynb)
- [case-studies/term_frequency/model.py](case-studies/term_frequency/model.py)
- [evals/README.md](evals/README.md)
- [polypythias/README.md](polypythias/README.md)
- [polypythias/data/training_maps.tsv](polypythias/data/training_maps.tsv)
- [polypythias/plots.ipynb](polypythias/plots.ipynb)
- [predictable-memorization/README.md](predictable-memorization/README.md)
- [predictable-memorization/eda.ipynb](predictable-memorization/eda.ipynb)
- [predictable-memorization/eval_memorization.py](predictable-memorization/eval_memorization.py)
- [predictable-memorization/multinode_runner.sbatch](predictable-memorization/multinode_runner.sbatch)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/mmap_dataset.py](utils/mmap_dataset.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



This page documents example applications and research analyses performed using the Pythia model suite. These case studies showcase how the unique features of Pythia—particularly its 154 checkpoints saved throughout training—enable novel research in interpretability, learning dynamics, and ethical considerations of language models.

For information about the research applications and analyses enabled by the Pythia suite in general, see [Research Applications](#3). For information about specific utilities for data manipulation, see [Data Utilities](#2.2).

## Overview of Pythia Case Studies

The Pythia repository includes several detailed case studies that demonstrate how to leverage the suite for specialized research questions. These studies focus on understanding model behavior throughout the training process.

```mermaid
flowchart TD
    subgraph "Pythia Model Suite"
        Models["Model Checkpoints\n(154 per model)"]
    end
    
    subgraph "Case Studies"
        Mem["Memorization Analysis\nTrack memorization across training"]
        Gen["Gendered Pronoun Intervention\nAnalyze bias development"]
        Poly["PolyPythias\nTraining stability across runs"]
        Term["Term Frequency Effects\nImpact of token frequency"]
    end
    
    Models --> Mem
    Models --> Gen
    Models --> Poly
    Models --> Term
    
    Mem --> MemFind["Findings: Predictable Memorization"]
    Gen --> GenFind["Findings: Bias Emergence Patterns"]
    Poly --> PolyFind["Findings: Stability and Outliers"]
    Term --> TermFind["Findings: Frequency Effects on Learning"]
```

Sources: [README.md](), [case-studies/README.md]()

## Memorization Analysis

The memorization analysis case study investigates how language models memorize training data and how this memorization develops throughout training. This study resulted in the paper "Emergent and Predictable Memorization in Large Language Models."

### Methodology and Implementation

The memorization analysis workflow involves evaluating model performance on sequences from the training data across different checkpoints.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        Dataset["The Pile Dataset"] --> Sharded["Sharded Binary Files\npile_0.87_deduped_text_document-*.bin"]
        Sharded --> MMap["Memory-Mapped Dataset\ndocument.bin + document.idx"]
    end
    
    subgraph "Evaluation Pipeline"
        MMap --> Queue["Prefetch Queue\nMultiprocessing"]
        Queue --> Context["Extract Context Tokens\n(32 tokens)"]
        Queue --> True["Extract True Continuation\n(32 tokens)"]
        
        Models["Pythia Model Checkpoints"] --> Generation["Greedy Generation\nevaluation"]
        
        Context --> Generation
        Generation --> Compare["Compare with\nTrue Continuation"]
        True --> Compare
        Compare --> Accuracy["Calculate Memorization Score\n(token-level accuracy)"]
    end
    
    subgraph "Analysis"
        Accuracy --> Results["Memorization Results CSV"]
        Results --> Visualization["Jupyter Notebook Analysis\nplots and scaling laws"]
    end
```

The evaluation script loads model checkpoints from different training steps and evaluates their ability to exactly reproduce sequences from the training data. The analysis uses 32-token contexts from The Pile dataset and measures how accurately the models can predict the next 32 tokens.

Sources: [predictable-memorization/eval_memorization.py](), [predictable-memorization/README.md](), [utils/mmap_dataset.py]()

### Implementation Details

The memorization evaluation script performs the following steps:

1. Loads a Pythia model checkpoint from Hugging Face Hub
2. Extracts context tokens and true continuations from The Pile dataset
3. Performs greedy generation from the context
4. Computes token-level accuracy between generated and true continuations
5. Saves results for analysis

Key components of the implementation include:

- **Data Access**: Uses memory-mapped datasets for efficient access to large data files
- **Distributed Evaluation**: Supports multi-node, multi-GPU evaluation through slurm
- **Prefetching**: Employs multiprocessing for data prefetching to optimize throughput

Sources: [predictable-memorization/eval_memorization.py:92-115](), [utils/mmap_dataset.py:51-210]()

### Key Findings

The analysis revealed several important insights about memorization in language models:

- Memorization increases with model size and training time
- Memorization is highly predictable from simple features of the training data
- Sequences with rare tokens or patterns are memorized first
- The memorization process follows consistent patterns across different model sizes

Sources: [predictable-memorization/README.md]()

## Gender Bias Evaluation

This case study examines how gender bias emerges and evolves during the training of language models. It involves both analyzing existing models and intervening in the training process by modifying the distribution of gendered pronouns.

### Methodology

The study uses several benchmark datasets focused on gender bias:

- CrowS-Pairs English Gender: Measures stereotypical associations
- BLiMP Anaphor Gender Agreement: Tests grammatical gender handling
- Simple Co-occurrence Bias: Measures male vs. female associations

```mermaid
flowchart TD
    subgraph "Model Variants"
        Standard["Standard Pythia Models"]
        Intervened["Pronoun-Intervened Models\npythia-intervention-*-deduped"]
        LongIntervened["Long Pronoun Intervention\nlong-intervention-*"]
    end
    
    subgraph "Evaluation"
        Models["Model Checkpoints\nMultiple Training Steps"] --> Eval["LM Evaluation Harness"]
        Eval --> CrowS["CrowS-Pairs\nGender Stereotypes"]
        Eval --> BLiMP["BLiMP\nGender Agreement"]
        Eval --> CoOccur["Simple Co-occurrence\nBias"]
        Eval --> Lambada["Lambada OpenAI\nModel Capability"]
    end
    
    Standard --> Eval
    Intervened --> Eval
    LongIntervened --> Eval
    
    subgraph "Analysis"
        CrowS --> Plots["Visualization\nBias metrics across training"]
        BLiMP --> Plots
        CoOccur --> Plots
        Lambada --> Plots
        
        Plots --> Compare["Compare original vs\nintervened model trajectories"]
    end
```

For the intervention experiments, the training data was modified to change the frequency of gendered pronouns (he/she), allowing researchers to study how this affects the development of bias throughout training.

Sources: [case-studies/lambada_openai_plots.ipynb](), [case-studies/README.md]()

### Implementation Details

The implementation involves:

1. Training modified versions of Pythia models with altered gendered pronoun distributions
2. Evaluating both standard and intervened models across different training steps
3. Visualizing the development of bias metrics throughout training
4. Comparing bias development trajectories between original and intervened models

The analysis uses Jupyter notebooks to create visualizations showing how bias metrics change throughout training, with a focus on comparing the standard models with the intervened versions.

Sources: [case-studies/crowspair_plots/crows_pairs_english_gender_more_steps.pdf](), [case-studies/lambada_openai_plots/lambada_openai_400M_1.4B_vstack.pdf]()

## Training Stability Analysis (PolyPythias)

The PolyPythias study investigates the stability of language model training across multiple random seeds, identifying patterns and outliers in model behavior.

### Methodology

```mermaid
flowchart TD
    subgraph "Training Multiple Models"
        Seeds["10 Random Seeds\n(seed 1-9 + default 1234)"] --> Models["5 Model Sizes\n14M, 31M, 70M, 160M, 410M"]
        Models --> Training["Full Training Process\n(154 checkpoints each)"]
    end
    
    subgraph "Evaluation Metrics"
        Training --> Tasks["Benchmark Tasks\n(ARC, SciQ, etc.)"]
        Training --> SelfConsistency["Self-Consistency\nKappa with Last Step"]
        Training --> InterSeed["Inter-Seed Agreement\nKappa with Seed 0"]
    end
    
    subgraph "Analysis"
        Tasks --> TrainingMaps["Training Maps\nIdentify Training States"]
        SelfConsistency --> Stability["Stability Analysis\nIdentify Outlier Runs"]
        InterSeed --> Stability
        
        TrainingMaps --> StateChanges["Learning Phase Transitions"]
        Stability --> OutlierPatterns["Patterns in Outlier Behavior"]
    end
```

The study runs 50 full training processes (5 model sizes × 10 random seeds) and tracks model performance and behavior throughout training. This comprehensive dataset enables researchers to identify stable patterns as well as unusual outlier behavior.

Sources: [polypythias/README.md](), [polypythias/plots.ipynb](), [polypythias/data/training_maps.tsv]()

### Implementation Details

The analysis involves several components:

1. **Data Collection**: Performance metrics from multiple model sizes and random seeds across all training steps
2. **Training Maps**: Visualization showing how models transition through distinct "states" during training
3. **Stability Metrics**: Measurements of self-consistency and inter-seed agreement
4. **Outlier Detection**: Identification of unusual training runs that deviate from typical patterns

The implementation uses Python data processing libraries like Polars and Plotnine to analyze and visualize the data from the multiple training runs.

Sources: [polypythias/plots.ipynb:17-241]()

### Key Findings

The analysis revealed several insights:

- Language model training follows predictable trajectories through distinct "states"
- Most models follow similar patterns despite different random initializations
- Some outlier models show distinct trajectories that diverge from the typical pattern
- Smaller models (14M-410M) are more prone to instability than larger models

Sources: [polypythias/README.md](), [README.md:314-316]()

## Term Frequency Effects

This case study examines how the frequency of terms in the training data affects how models learn and utilize those terms.

### Methodology

```mermaid
flowchart TD
    subgraph "Data Analysis"
        Pile["The Pile Dataset"] --> Tokenization["Tokenize Dataset"]
        Tokenization --> FreqCount["Count Token Frequencies"]
        FreqCount --> Categorize["Categorize Tokens\nby Frequency"]
    end
    
    subgraph "Evaluation"
        Categorize --> Tasks["Create Evaluation Tasks\nBased on Token Frequency"]
        Models["Pythia Checkpoints\nAcross Training"] --> Evaluation["Evaluate Performance\nby Frequency Bucket"]
        Tasks --> Evaluation
    end
    
    subgraph "Analysis"
        Evaluation --> LearningRates["Learning Rate Analysis\nBy Frequency"]
        Evaluation --> Visualization["Visualize Performance\nAcross Training"]
        LearningRates --> Findings["Frequency Effects\non Learning Dynamics"]
    end
```

The study analyzes how token frequency in the training data correlates with model performance throughout training. By categorizing tokens into frequency buckets and tracking performance on tasks involving these tokens, researchers can understand how frequency affects learning dynamics.

Sources: [case-studies/README.md](), [case-studies/term_frequency/model.py]()

### Implementation Details

The implementation involves:

1. Analyzing the frequency distribution of tokens in The Pile dataset
2. Creating evaluation tasks that target tokens of different frequencies
3. Evaluating models at different training steps on these tasks
4. Analyzing how performance on different frequency buckets changes throughout training

The implementation uses a custom GPTNeoLM class for model evaluation, which builds on the LM evaluation harness.

Sources: [case-studies/term_frequency/model.py:10-56]()

## Common Methodology Across Case Studies

All of the case studies share a common approach leveraging the unique features of the Pythia suite:

| Feature | How It's Utilized in Case Studies |
|---------|-----------------------------------|
| 154 checkpoints per model | Enables tracking phenomena throughout entire training process |
| Same data in same order | Allows causal interventions and controlled experiments |
| Multiple model sizes | Facilitates scaling law analysis and size comparisons |
| Multiple random seeds | Enables stability analysis and outlier detection |
| Deduplicated variants | Permits studying effects of data duplication |

Sources: [README.md:5-9](), [README.md:87-96]()

## Tools and Utilities for Case Studies

Several utilities are provided to support replication and extension of these case studies:

1. **Memorization Evaluation**: Tools for measuring memorization across training steps
   - `eval_memorization.py`: Script to evaluate memorization for a model/checkpoint
   - `multinode_runner.sbatch`: Slurm job script for distributed evaluation

2. **Data Processing Utilities**:
   - `mmap_dataset.py`: Memory-mapped dataset reader for efficient data access
   - `batch_viewer.py`: Tool to view particular portions of the training dataset
   - `checksum_shards.py`: Verify integrity of data shards

3. **Visualization and Analysis**:
   - Jupyter notebooks for plotting and statistical analysis
   - Tools for generating training maps and stability visualizations

Sources: [utils/mmap_dataset.py](), [utils/checksum_shards.py](), [predictable-memorization/multinode_runner.sbatch]()