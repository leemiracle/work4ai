<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/P-tuning-v2 · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



This document provides a detailed overview of the P-tuning v2 model architecture, focusing on how continuous prompts are applied at each transformer layer to achieve parameter-efficient fine-tuning. For more detailed information about the specific implementations for different models (BERT, RoBERTa, DeBERTa), see [Model Implementations](#2.2). For an explanation of the core PrefixEncoder component, see [Prefix Encoder](#2.1).

## Core Architecture Concept

P-tuning v2 implements deep prompt tuning, where continuous prompts are applied to every layer of the pre-trained transformer, not just the input layer. This approach significantly increases the capacity of the prompts while keeping the number of trainable parameters small compared to full fine-tuning.

The key characteristics of the P-tuning v2 architecture are:

1. **Frozen pre-trained model parameters**: The original parameters of models like BERT, RoBERTa, or DeBERTa are kept frozen
2. **Trainable prefix/prompt tokens**: Only the parameters of the continuous prompts are updated during training
3. **Multi-layer prompting**: Prompts are injected at each transformer layer, not just at the input

```mermaid
graph TD
    subgraph "P-tuning v2 Model Architecture"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        PrefixEncoder["PrefixEncoder Module"] --> |"Generated Prompts"| Layer1

        Embedding --> Layer1["Transformer Layer 1"]
        Layer1 --> Layer2["Transformer Layer 2"]
        PrefixEncoder --> |"Generated Prompts"| Layer2

        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["Transformer Layer N"]
        PrefixEncoder --> |"Generated Prompts"| LayerN

        LayerN --> TaskHead["Task-Specific Head"]
        TaskHead --> Output["Output"]
    end

    classDef frozen fill:#f9f9f9,stroke:#333,stroke-dasharray: 5 5
    classDef trainable fill:#f9f9f9,stroke:#333
    
    class Embedding,Layer1,Layer2,LayerDots,LayerN,TaskHead frozen
    class PrefixEncoder trainable
```

Sources: [model/sequence_classification.py:101-214](), [README.md:14-15]()

## Prefix Generation Process

The P-tuning v2 architecture relies on a prefix generation process that transforms a small set of trainable parameters into layer-specific prompts that can modify the behavior of each transformer layer.

```mermaid
flowchart LR
    subgraph "Prefix Generation Process"
        direction LR
        PT["Prefix Tokens"] --> PE["PrefixEncoder"]
        PE --> PEV["Encoded Vectors"]
        PEV --> RS["Reshape & Rearrange"]
        RS --> Split["Split for Layers"]
        Split --> KV["Key-Value Pairs"]
        KV --> Inject["Inject into Attention Layers"]
    end
```

Sources: [model/sequence_classification.py:130-143](), [model/sequence_classification.py:357-369](), [model/sequence_classification.py:587-600]()

## Model Components and Interaction

The P-tuning v2 architecture consists of these key components that interact during both training and inference:

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class BertPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class TransformerLayer {
        +forward(hidden_states, attention_mask, past_key_values)
    }
    
    BertPrefixModel --> PrefixEncoder: uses
    RobertaPrefixModel --> PrefixEncoder: uses
    DebertaPrefixModel --> PrefixEncoder: uses
    
    BertPrefixModel --> TransformerLayer: injects prompts
    RobertaPrefixModel --> TransformerLayer: injects prompts
    DebertaPrefixModel --> TransformerLayer: injects prompts
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Detailed Data Flow

The following diagram illustrates how data flows through the P-tuning v2 model during a forward pass:

```mermaid
flowchart TD
    Input["Input IDs"] --> Model["P-tuned Model"]
    Mask["Attention Mask"] --> Model
    TokenType["Token Type IDs"] --> Model
    
    subgraph "Model Forward Pass"
        GetPrompt["get_prompt() Method"] --> |"past_key_values"| Layers
        CatMask["Concatenate Prefix Attention Mask"] --> Layers["Transformer Layers"]
        Layers --> Pooler["Pooler"]
        Pooler --> TaskHead["Task-Specific Head"]
    end
    
    PEncoder["PrefixEncoder"] --> GetPrompt
    Model --> Output["Output Logits"]
```

Sources: [model/sequence_classification.py:145-214](), [model/sequence_classification.py:371-440](), [model/sequence_classification.py:602-668]()

## Implementation Architecture

The P-tuning v2 implementation for sequence classification provides variants for multiple base models:

| Base Model | P-tuning v2 Implementation | Key Components |
|------------|----------------------------|----------------|
| BERT | `BertPrefixForSequenceClassification` | `PrefixEncoder`, BERT model, classifier |
| RoBERTa | `RobertaPrefixForSequenceClassification` | `PrefixEncoder`, RoBERTa model, classifier |
| DeBERTa | `DebertaPrefixForSequenceClassification` | `PrefixEncoder`, DeBERTa model, pooler, classifier |

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Core Methods

Each P-tuning v2 model implementation contains two critical methods:

1. **get_prompt**: Generates continuous prompts for each layer
```
get_prompt(batch_size):
  1. Create prefix tokens of length pre_seq_len
  2. Pass prefix tokens through PrefixEncoder
  3. Reshape output to match transformer layer dimensions
  4. Apply dropout for regularization
  5. Permute dimensions and split for key-value pairs
  6. Return processed prompts as past_key_values
```

2. **forward**: Processes input with injected prompts
```
forward(input_ids, attention_mask, ...):
  1. Generate prompts using get_prompt()
  2. Create prefix attention mask and concatenate with input attention mask
  3. Pass inputs and prompts to transformer model
  4. Process model output through task-specific head
  5. Calculate loss if labels are provided
  6. Return output with logits, loss, etc.
```

Sources: [model/sequence_classification.py:130-214](), [model/sequence_classification.py:357-440](), [model/sequence_classification.py:587-668]()

## Prompt Structure and Dimensions

The continuous prompts in P-tuning v2 have specific dimensions to match the transformer architecture:

```mermaid
graph TD
    subgraph "Prompt Dimensions"
        direction TB
        PT["Prompt Tensor"]
        PT --> |"Shape: [batch_size, pre_seq_len, n_layer*2, n_head, n_embd]"| Reshaped
        Reshaped --> |"After permute & split"| PKV["past_key_values Format"]
        PKV --> |"For each layer"| Layer["Layer-specific K-V pairs"]
    end
```

The dimensions are:
- `batch_size`: Number of examples in batch
- `pre_seq_len`: Length of the continuous prompt sequence
- `n_layer`: Number of transformer layers
- `n_head`: Number of attention heads
- `n_embd`: Embedding dimension per head

Sources: [model/sequence_classification.py:134-142](), [model/sequence_classification.py:360-368](), [model/sequence_classification.py:591-599]()

## Parameter Efficiency Analysis

P-tuning v2 achieves parameter efficiency by:

1. Freezing all parameters of the pre-trained model
2. Only training the PrefixEncoder and classifier parameters

For example, in a BERT-large model:
- Total BERT parameters (frozen): ~340M
- P-tuning v2 parameters (trainable): ~10M (~3% of total)

This significantly reduces the number of parameters that need to be updated during training while still achieving performance comparable to full fine-tuning.

Sources: [model/sequence_classification.py:110-128](), [model/sequence_classification.py:336-354](), [model/sequence_classification.py:567-585]()

## Integration with Transformer Layers

The continuous prompts are passed to the transformer layers as `past_key_values`, which are directly integrated into the attention mechanism of each layer. This allows the prompts to modify the behavior of the transformer while keeping the original parameters frozen.

```mermaid
graph TD
    subgraph "Transformer Layer with Prompt Integration"
        Input["Layer Input"] --> SelfAtt["Self-Attention"]
        PKV["Prompt Key-Values"] --> SelfAtt
        SelfAtt --> FF["Feed Forward"]
        FF --> Output["Layer Output"]
    end
```

Sources: [model/sequence_classification.py:165-176](), [model/sequence_classification.py:391-402](), [model/sequence_classification.py:622-632]()

This architecture enables P-tuning v2 to achieve efficient fine-tuning across a variety of NLP tasks while using only a small number of trainable parameters.

---

