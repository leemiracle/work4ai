<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page ELECTRA Pre-training Architecture · fetched 2026-11-24 -->

# ELECTRA Pre-training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain/pretrain_helpers.py](pretrain/pretrain_helpers.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document provides a detailed technical explanation of the ELECTRA pre-training architecture, focusing on the generator-discriminator framework that defines ELECTRA's approach to language representation learning. For information about token masking and replacement strategies, see [Token Masking and Replacement](#2.3.2). For the overall pre-training process, see [The Pre-training Process](#2.3).

## Architecture Overview

The ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately) architecture introduces a novel pre-training approach that differs from traditional masked language modeling (MLM) methods like BERT. Instead of training a model to predict masked tokens directly, ELECTRA uses a two-part architecture:

1. **Generator**: A smaller transformer model that performs masked language modeling to generate plausible replacements for masked tokens
2. **Discriminator**: A transformer model that learns to distinguish between original tokens and tokens replaced by the generator

This approach creates a more sample-efficient learning signal as all tokens in the sequence (not just masked ones) are used for learning.

Sources: [run_pretraining.py:37-108]()

## Generator-Discriminator Framework

```mermaid
flowchart TD
    subgraph "ELECTRA Pre-training Architecture"
        A["Masked Inputs"] --> B["Generator"]
        B --> C["Token Replacements"]
        C --> D["Fake Data"]
        D --> E["Discriminator"]
        E --> F["Detection Predictions"]
        
        G["Original Inputs"] --> D
        
        H["MLM Loss"] -->|"Backpropagation"| B
        I["Detection Loss"] -->|"Backpropagation"| E
    end
```

The core of ELECTRA is its generator-discriminator framework implemented in the `PretrainingModel` class. The workflow consists of:

1. Input text is masked according to the masking strategy
2. The generator predicts replacements for masked tokens
3. The original sequence is corrupted by replacing masked tokens with the generator's predictions
4. The discriminator receives this corrupted sequence and must classify each token as either "original" or "replaced"

This architecture is fundamentally different from BERT's approach, as it treats pre-training as a replaced token detection problem rather than a token prediction problem.

Sources: [run_pretraining.py:40-108](), [run_pretraining.py:220-241]()

## Generator Architecture Details

```mermaid
flowchart LR
    A["Masked Input"] --> B["Generator Transformer"]
    B --> C["Generator Output Representations"]
    C --> D["Token Logits Layer"]
    D --> E["Sampling Layer"]
    E --> F["Replacement Tokens"]
    
    subgraph "Generator Options"
        G["Uniform Generator"]
        H["Small Generator<br/>(reduced parameters)"]
        I["Full-Size Generator<br/>(tied with discriminator)"]
        J["Two-Tower Generator<br/>(for Electric objective)"]
    end
```

The generator in ELECTRA can be configured in multiple ways based on the configuration:

| Generator Type | Description | Configuration |
|----------------|-------------|--------------|
| Uniform Generator | Generates replacements uniformly at random | `uniform_generator=True` |
| Small Generator | Reduced-size transformer with fewer parameters | `untied_generator=True` |
| Full-Size Generator | Same architecture as discriminator with tied weights | Default setting |
| Two-Tower Generator | Special architecture for the Electric objective | `two_tower_generator=True` |

The default approach uses a smaller generator (typically 1/3 to 1/4 the size of the discriminator) to produce token replacements. The generator size is controlled by `generator_hidden_size` and `generator_layers` parameters which determine what fraction of the discriminator's size to use.

The generator transformer is implemented using the same BERT architecture as the discriminator but with reduced dimensions:

```
generator_config.hidden_size = bert_config.hidden_size * config.generator_hidden_size
generator_config.num_hidden_layers = bert_config.num_hidden_layers * config.generator_layers
```

Sources: [run_pretraining.py:56-94](), [run_pretraining.py:338-348]()

## Discriminator Architecture

```mermaid
flowchart LR
    A["Corrupted Input<br/>(with replaced tokens)"] --> B["Discriminator Transformer"]
    B --> C["Sequence Output Representations"]
    C --> D["Dense Layer"]
    D --> E["Binary Classification Layer"]
    E --> F["Token-level Real/Fake Predictions"]
    
    G["Original Input<br/>(ground truth)"] -.->|"Compare for loss calculation"| F
```

The discriminator is a transformer model that processes the entire input sequence (with some tokens replaced by the generator) and classifies each token as either original or fake. Key components include:

1. **Input Processing**: Receives corrupted input where masked tokens have been replaced with generator predictions
2. **Transformer Encoder**: Standard BERT architecture processes the input sequence 
3. **Classification Head**: A binary classifier on top of token representations that predicts whether each token is original or replaced

The discriminator outputs logits representing the probability of each token being "fake" (replaced by the generator). These are compared with the ground truth (which tokens were actually replaced) to calculate the loss.

Sources: [run_pretraining.py:99-108](), [run_pretraining.py:183-218]()

## Token Replacement Mechanism

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Apply Masking"]
    B --> C["Generate Replacements"]
    
    C --> D{"For each<br/>masked token"}
    D -->|"Generator prediction"| E["Replace with<br/>generator token"]
    
    E --> F["Corrupted Sequence"]
    F --> G["Discriminator"]
    
    H["Original Sequence"] --> I["Create Labels<br/>(1=replaced, 0=original)"]
    I --> J["Detection Labels"]
    
    G --> K["Detection Predictions"]
    J --> L["Calculate Detection Loss"]
    K --> L
```

The token replacement mechanism is a critical part of ELECTRA's architecture:

1. Tokens in the input are randomly selected for masking based on the masking probability
2. The generator produces predictions for these masked positions
3. The masked tokens are replaced with the generator's predictions
4. The discriminator receives this corrupted sequence
5. Labels are created indicating which tokens are original (0) and which are replacements (1)

This process is implemented in `_get_fake_data` method, which:
- Takes the masked input and generator logits
- Samples replacement tokens from the generator's probability distribution
- Creates a corrupted sequence by replacing the masked tokens with sampled tokens
- Returns the corrupted sequence and a mask indicating which tokens were replaced

Sources: [run_pretraining.py:220-241](), [pretrain_helpers.py:62-115]()

## Pre-training Objectives

ELECTRA supports multiple training objectives that can be configured:

| Objective | Description |
|-----------|-------------|
| ELECTRA | Standard replaced token detection (default) |
| Electric | An enhanced version using log probabilities from the generator |
| MLM | Traditional masked language modeling like BERT |

The main ELECTRA objective combines:

1. **Generator Loss**: Standard masked language modeling loss
2. **Discriminator Loss**: Binary classification loss for detecting replaced tokens

The total loss is a weighted combination:
```
total_loss = config.gen_weight * generator_loss + config.disc_weight * discriminator_loss
```

For the Electric objective, the discriminator's predictions are enhanced with the generator's log probabilities, helping it better identify which tokens might be replacements.

Sources: [run_pretraining.py:95-108](), [run_pretraining.py:183-218]()

## Implementation Architecture

```mermaid
classDiagram
    class PretrainingModel {
        -_config: PretrainingConfig
        -_bert_config: BertConfig
        -total_loss
        -mlm_output
        +__init__(config, features, is_training)
        -_get_masked_lm_output()
        -_get_discriminator_output()
        -_get_fake_data()
        -_get_cloze_outputs()
    }
    
    class BertModel {
        +get_sequence_output()
        +get_embedding_table()
    }
    
    class TwoTowerClozeTransformer {
        -_sequence_output
        -_embedding_table
        +get_sequence_output()
        +get_embedding_table()
    }
    
    PretrainingModel --> BertModel : uses for generator
    PretrainingModel --> BertModel : uses for discriminator
    PretrainingModel --> TwoTowerClozeTransformer : optional
```

The implementation uses the following key components:

1. **PretrainingModel**: Main class implementing the ELECTRA pre-training architecture
   - Handles both generator and discriminator initialization
   - Calculates losses and manages the training process
   - Configures different model variants based on the configuration

2. **BertModel**: Underlying transformer architecture from BERT
   - Used for both generator and discriminator with different configurations
   - Can be configured with different sizes and parameter counts

3. **Helper Methods**:
   - `build_transformer`: Creates transformer models with the specified configuration
   - `get_generator_config`: Creates a reduced-size configuration for the generator
   - `get_token_logits`: Converts transformer outputs to token predictions
   - `get_softmax_output`: Calculates softmax probabilities and losses

The implementation supports different model sizes (small, base, large) controlled through the configuration system, with smaller models useful for debugging and larger models for state-of-the-art performance.

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:318-330]()

## Training Workflow

```mermaid
flowchart TD
    A["TFRecord Files"] --> B["pretrain_data.Inputs"]
    B --> C["PretrainingModel"]
    
    C --> D["Generator"]
    C --> E["Discriminator"]
    
    F["Generator Loss"] --> G["Total Loss"]
    H["Discriminator Loss"] --> G
    
    G --> I["Optimizer"]
    I --> J["Update Generator Parameters"]
    I --> K["Update Discriminator Parameters"]
    
    L["Evaluation Metrics"] --> M["Model Checkpoints"]
```

The complete training workflow for ELECTRA pre-training:

1. **Data Loading**: TFRecord files containing tokenized text are loaded using `pretrain_data.get_input_fn`
2. **Model Initialization**: A `PretrainingModel` instance is created
3. **Forward Pass**:
   - The generator creates token replacements
   - Corrupted sequence is created by replacing tokens
   - The discriminator predicts which tokens are replaced
4. **Loss Calculation**:
   - Generator loss from masked language modeling
   - Discriminator loss from token detection
   - Weighted total loss combining both components
5. **Optimization**: The optimizer updates both models' parameters
6. **Evaluation**: Metrics like accuracy and AUC are calculated
7. **Checkpointing**: Model weights are saved periodically

The pre-training loop handles this process repeatedly over large amounts of text data until convergence.

Sources: [run_pretraining.py:351-387](), [run_pretraining.py:392-436]()

## Performance Metrics and Evaluation

ELECTRA's pre-training architecture tracks several metrics to evaluate performance:

| Metric | Description |
|--------|-------------|
| masked_lm_accuracy | Accuracy of the generator on masked token prediction |
| masked_lm_loss | Loss of the generator on masked token prediction |
| sampled_masked_lm_accuracy | Accuracy of the sampled tokens from the generator |
| disc_loss | Loss of the discriminator on token detection |
| disc_auc | Area under ROC curve for discriminator predictions |
| disc_accuracy | Overall accuracy of discriminator on token detection |
| disc_precision | Precision of discriminator's "fake" predictions |
| disc_recall | Recall of discriminator's "fake" predictions |

These metrics provide insights into both the generator's ability to create plausible replacements and the discriminator's ability to detect them, helping track pre-training progress.

Sources: [run_pretraining.py:110-162]()

## Configuration Options

The ELECTRA pre-training architecture can be configured with numerous options that affect its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| uniform_generator | Use uniform random sampling instead of learned generator | False |
| untied_generator | Use a separate smaller generator instead of weight sharing | True (recommended) |
| generator_hidden_size | Size of generator as a proportion of discriminator | 0.25-0.33 |
| generator_layers | Layers in generator as a proportion of discriminator | 0.25-1.0 |
| disc_weight | Weight of discriminator loss in total loss | 50.0 |
| gen_weight | Weight of generator loss in total loss | 1.0 |
| electra_objective | Use the ELECTRA replaced token detection objective | True |
| electric_objective | Use the enhanced Electric objective | False |
| two_tower_generator | Use the two-tower generator architecture | False |

These options allow for extensive customization of the pre-training architecture to achieve different performance/efficiency trade-offs.

Sources: [run_pretraining.py:40-49](), [run_pretraining.py:56-108]()

---

