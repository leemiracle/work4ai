<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/P-tuning-v2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



P-tuning v2 is a parameter-efficient prompt tuning strategy that applies continuous prompts to every layer of pre-trained transformer models. This implementation enables comparable performance to full fine-tuning while updating only a small subset of parameters (approximately 0.1-3%). The approach is particularly effective for small/medium-sized models and challenging sequence tagging tasks.

For installation instructions and environment setup, see [Installation and Setup](#1.1).
For detailed explanation of the theoretical foundations, see [Key Concepts](#1.2).

## Core Technical Approach

P-tuning v2 implements "deep prompt tuning" - adding trainable continuous prompt vectors to every layer of a pre-trained transformer model rather than just the input layer. While the backbone pre-trained model parameters remain frozen, only the prompt parameters are updated during training.

```mermaid
graph TD
    subgraph "P-tuning v2 Technical Implementation"
        Input["input_ids, attention_mask"] --> Embeddings["Model Embeddings"]
        
        PrefixEncoder["PrefixEncoder.forward()"] --> |"prefix_tuning.key_values"| Layer1
        
        Embeddings --> Layer1["Transformer Layer 1"]
        Layer1 --> Layer2["Transformer Layer 2"]
        PrefixEncoder --> |"prefix_tuning.key_values"| Layer2
        
        Layer2 --> LayerN["..."]
        LayerN --> LastLayer["Transformer Layer N"]
        PrefixEncoder --> |"prefix_tuning.key_values"| LastLayer
        
        LastLayer --> TaskHead["Task-Specific Head"]
        TaskHead --> Outputs["logits, loss"]
    end
```

Sources: [README.md:14-15]()

## System Architecture

The implementation is built around a set of core components that integrate with Hugging Face Transformers:

```mermaid
classDiagram
    class PrefixEncoder {
        +embedding: nn.Embedding
        +trans: nn.Sequential
        +prefix_hidden_size: int
        +hidden_size: int
        +forward(prefix: Tensor): Tensor
    }
    
    class BertPrefixForSequenceClassification {
        +bert: BertModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    class RobertaPrefixForSequenceClassification {
        +roberta: RobertaModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    class DebertaPrefixForSequenceClassification {
        +deberta: DebertaModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    BertPrefixForSequenceClassification o-- PrefixEncoder: contains
    RobertaPrefixForSequenceClassification o-- PrefixEncoder: contains
    DebertaPrefixForSequenceClassification o-- PrefixEncoder: contains
```

Sources: Based on the system architecture diagrams provided

The central component is the `PrefixEncoder`, which transforms learnable embeddings into continuous prompts for each transformer layer. Model-specific implementations (BERT, RoBERTa, DeBERTa) integrate these prompts into their forward passes.

## P-tuning v2 vs. Traditional Fine-tuning

P-tuning v2 differs fundamentally from traditional fine-tuning in its approach to parameter updates:

```mermaid
graph LR
    subgraph "Traditional Fine-tuning"
        A1["Pre-trained Model"] --> B1["Update All Parameters"]
        B1 --> C1["Fine-tuned Model"]
    end
    
    subgraph "P-tuning v2"
        A2["Pre-trained Model"] --> B2["Freeze Model Parameters"]
        B2 --> C2["Add Continuous Prompts to Each Layer"]
        C2 --> D2["Update Only Prompt Parameters"]
        D2 --> E2["Efficiently Tuned Model"]
    end
```

Sources: [README.md:14-15](), [README.md:21-22]()

| Aspect | Traditional Fine-tuning | P-tuning v2 |
|--------|-------------------------|-------------|
| Parameters updated | All model parameters | Only prompt parameters (~0.1-3% of total) |
| Storage requirements | One full model copy per task | One shared model + small prompt parameters per task |
| Memory efficiency | Lower (requires full gradients) | Higher (requires gradients only for prompts) |
| Performance on large models | Strong | Comparable |
| Performance on small models | Strong | Improved compared to other prompt methods |

## Model Implementations and Task Adaptations

The repository supports multiple model architectures and NLP tasks:

```mermaid
graph TD
    subgraph "Model Architectures"
        BERT["BertModel"]
        RoBERTa["RobertaModel"]
        DeBERTa["DebertaModel"]
    end
    
    subgraph "Task-Specific Implementations"
        SeqClass["ForSequenceClassification"]
        TokenClass["ForTokenClassification"]
        QA["ForQuestionAnswering"]
        MultiChoice["ForMultipleChoice"]
    end
    
    BERT --> BertModels["BertPrefixFor*"]
    RoBERTa --> RobertaModels["RobertaPrefixFor*"]
    DeBERTa --> DebertaModels["DebertaPrefixFor*"]
    
    BertModels --> BertSeqClass["BertPrefixForSequenceClassification"]
    BertModels --> BertTokenClass["BertPrefixForTokenClassification"]
    BertModels --> BertQA["BertPrefixForQuestionAnswering"]
    BertModels --> BertMultiChoice["BertPrefixForMultipleChoice"]
    
    RobertaModels --> RobertaSeqClass["RobertaPrefixForSequenceClassification"]
    RobertaModels --> RobertaTokenClass["RobertaPrefixForTokenClassification"]
    RobertaModels --> RobertaQA["RobertaPrefixForQuestionAnswering"]
    RobertaModels --> RobertaMultiChoice["RobertaPrefixForMultipleChoice"]
    
    SeqClass --- BertSeqClass & RobertaSeqClass
    TokenClass --- BertTokenClass & RobertaTokenClass
    QA --- BertQA & RobertaQA
    MultiChoice --- BertMultiChoice & RobertaMultiChoice
```

Sources: Based on the system architecture diagrams provided

## Training Data Flow

During training, P-tuning v2 follows this data flow pattern:

```mermaid
flowchart TD
    InputData["Task Dataset"] --> DataLoader["DataLoader"]
    DataLoader --> BatchData["Batch: input_ids, attention_mask, labels"]
    
    BatchData --> ModelForward["Model.forward()"]
    BatchSize["batch_size from input_ids"] --> GetPrompt["get_prompt(batch_size)"]
    GetPrompt --> PrefixEncoder["PrefixEncoder.forward()"]
    PrefixEncoder --> |"prefix_tuning.key_values"| ModelForward
    
    ModelForward --> ForwardOutput["Output: loss, logits"]
    ForwardOutput --> Backward["loss.backward()"]
    Backward --> OptimizerStep["optimizer.step()"]
    OptimizerStep --> |"Update Only"| PrefixEncoder
```

Sources: Based on the system architecture diagrams provided

Key implementation aspects:
1. The `get_prompt` method generates prompts for all layers in a single forward pass
2. Prompts are prepended to the key and value states in each transformer layer's attention mechanism
3. Backpropagation updates only the `PrefixEncoder` parameters

## Supported Tasks and Datasets

P-tuning v2 has been implemented and evaluated on:

| Model Architecture | Task Types | Datasets |
|--------------------|------------|----------|
| BERT-large | Sequence Classification, Token Classification | BoolQ, COPA, RTE, WiC, WSC, CoNLL04, OntoNotes 5.0, CoNLL12 |
| RoBERTa-large | Sequence Classification, Token Classification, Question Answering | BoolQ, COPA, RTE, WiC, WSC, CoNLL03, CoNLL04, OntoNotes 5.0, CoNLL12, CoNLL05 WSJ/Brown, SQuAD 1.1/2.0 |

Sources: [README.md:73-87]()

## PT-Retrieval Extension

The repository includes PT-Retrieval, a specialized extension that applies P-tuning v2 to neural text retrievers:

```mermaid
graph TD
    subgraph "PT-Retrieval System"
        DPRImplementation["DPR Implementation"]
        ColBERTImplementation["ColBERT Implementation"]
        
        PEFTMethods["Parameter-Efficient Tuning Methods"]
        PEFTMethods --> PTuningV2["P-tuning v2"]
        PEFTMethods --> BitFit["BitFit"]
        PEFTMethods --> Adapter["Adapter"]
        PEFTMethods --> LesterPT["Lester et al. & P-tuning"]
        
        PTuningV2 --> DPRImplementation & ColBERTImplementation
        BitFit & Adapter & LesterPT --> DPRImplementation & ColBERTImplementation
        
        Training["Training Module"] --> DPRImplementation & ColBERTImplementation
        DPRImplementation & ColBERTImplementation --> Evaluation["Evaluation Module"]
        Evaluation --> Calibration["Calibration Module"]
    end
```

Sources: Based on the system architecture diagrams provided

PT-Retrieval extends the core P-tuning v2 approach to neural text retrievers, supporting both Dense Passage Retrieval (DPR) and ColBERT architectures. For more details on this specialized implementation, see [PT-Retrieval System](#4).

## Key Configuration Parameters

The P-tuning v2 implementation is configured through several important parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `pre_seq_len` | Length of the continuous prompt sequence | 5-100 |
| `prefix_projection` | Whether to use MLP projection | True/False |
| `prefix_hidden_size` | Hidden size of the prefix projection | 512, 768 |
| `hidden_dropout_prob` | Dropout probability in prefix encoder | 0.0-0.2 |

Sources: [README.md:64-68]()

For detailed information on training, hyperparameter selection, and usage examples, see [Training and Usage](#5).

---

