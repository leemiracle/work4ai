<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 4 Core Framework · fetched 2026-11-22 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/framework.py](util/framework.py)
- [util/word_encoder.py](util/word_encoder.py)

</details>



## Purpose and Scope

The Core Framework provides the foundational architecture for few-shot Named Entity Recognition (NER) training and evaluation. It consists of two main components: the abstract `FewShotNERModel` base class that defines the interface for few-shot models, and the `FewShotNERFramework` orchestrator that manages the training and evaluation pipeline.

This framework handles episode-based training, entity-level evaluation metrics, and optional structured decoding through Viterbi algorithms. For specific model implementations that inherit from this framework, see [Models](#5). For data processing and episode sampling, see [Data Management](#3).

## Framework Architecture

The core framework follows a modular design with clear separation between model definition, training orchestration, and word encoding.

### Core Framework Class Hierarchy

```mermaid
classDiagram
    class FewShotNERModel {
        <<abstract>>
        +word_encoder: DataParallel
        +cost: CrossEntropyLoss
        +ignore_index: int
        +forward(support, query, N, K, Q)
        +loss(logits, label)
        +accuracy(pred, label)
        +metrics_by_entity(pred, label)
        +error_analysis(pred, label, query)
    }
    
    class FewShotNERFramework {
        +train_data_loader: DataLoader
        +val_data_loader: DataLoader
        +test_data_loader: DataLoader
        +viterbi: bool
        +viterbi_decoder: ViterbiDecoder
        +train(model, model_name, ...)
        +eval(model, eval_iter, ckpt)
        +viterbi_decode(logits, query_tags)
    }
    
    class BERTWordEncoder {
        +bert: BertModel
        +forward(words, masks)
    }
    
    class ProtoModel {
        +forward(support, query, N, K, Q)
    }
    
    class NNShotModel {
        +forward(support, query, N, K, Q)
    }
    
    class StructShotModel {
        +forward(support, query, N, K, Q)
    }
    
    FewShotNERModel <|-- ProtoModel
    FewShotNERModel <|-- NNShotModel
    FewShotNERModel <|-- StructShotModel
    FewShotNERModel --> BERTWordEncoder
    FewShotNERFramework --> FewShotNERModel
    FewShotNERFramework --> ViterbiDecoder
```

**Sources:** [util/framework.py:67-284](), [util/framework.py:286-568](), [util/word_encoder.py:10-23]()

### Abstract Model Interface

The `FewShotNERModel` class defines the standard interface that all few-shot NER models must implement:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `forward` | `support, query, N, K, Q` | Main prediction logic for N-way K-shot episodes |
| `loss` | `logits, label` | Compute cross-entropy loss with ignore_index handling |
| `accuracy` | `pred, label` | Token-level accuracy computation |
| `metrics_by_entity` | `pred, label` | Entity-level precision/recall/F1 metrics |
| `error_analysis` | `pred, label, query` | Detailed error breakdown analysis |

The abstract base class handles common functionality like loss computation, accuracy calculation, and entity-level metrics while leaving the core `forward` method to be implemented by specific model architectures.

**Sources:** [util/framework.py:67-89](), [util/framework.py:91-98](), [util/framework.py:106-113]()

## Training and Evaluation Pipeline

The `FewShotNERFramework` orchestrates the complete training and evaluation process through a unified interface.

### Training Pipeline Flow

```mermaid
flowchart TD
    A["FewShotNERFramework.train()"] --> B["Initialize AdamW optimizer"]
    B --> C["Load checkpoint if specified"]
    C --> D["Enable FP16 with Apex if requested"]
    D --> E["Training loop: iterate episodes"]
    E --> F["Forward pass: model(support, query)"]
    F --> G["Compute loss and entity metrics"]
    G --> H["Backward pass with gradient scaling"]
    H --> I["Update parameters every grad_iter steps"]
    I --> J["Validation every val_step steps"]
    J --> K{"F1 > best_f1?"}
    K -->|Yes| L["Save checkpoint"]
    K -->|No| M["Continue training"]
    L --> M
    M --> N{"Training complete?"}
    N -->|No| E
    N -->|Yes| O["Training finished"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#9f9,stroke:#333,stroke-width:2px
    style O fill:#99f,stroke:#333,stroke-width:2px
```

**Sources:** [util/framework.py:324-452]()

### Training Configuration

The training process supports multiple configuration options:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `learning_rate` | float | 1e-1 | Initial learning rate for optimizer |
| `train_iter` | int | 30000 | Total number of training iterations |
| `val_step` | int | 2000 | Validation frequency in steps |
| `warmup_step` | int | 300 | Linear warmup steps for learning rate |
| `grad_iter` | int | 1 | Gradient accumulation steps |
| `fp16` | bool | False | Enable mixed precision training |
| `use_sgd_for_bert` | bool | False | Use SGD instead of AdamW |

**Sources:** [util/framework.py:324-336]()

### Evaluation Pipeline

```mermaid
flowchart TD
    A["FewShotNERFramework.eval()"] --> B["Load checkpoint if specified"]
    B --> C["Set model to eval mode"]
    C --> D["Initialize metric counters"]
    D --> E["Iterate through eval episodes"]
    E --> F["Forward pass: model(support, query)"]
    F --> G{"Viterbi decoding enabled?"}
    G -->|Yes| H["viterbi_decode(logits, query_tags)"]
    G -->|No| I["Use model predictions directly"]
    H --> I
    I --> J["Compute entity metrics"]
    J --> K["Compute error analysis"]
    K --> L["Accumulate counters"]
    L --> M{"More episodes?"}
    M -->|Yes| E
    M -->|No| N["Calculate final metrics"]
    N --> O["Return precision, recall, F1, errors"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#9f9,stroke:#333,stroke-width:2px
    style O fill:#99f,stroke:#333,stroke-width:2px
```

**Sources:** [util/framework.py:481-568]()

## Word Encoding

The `BERTWordEncoder` provides contextualized word embeddings using pre-trained BERT models.

### BERT Encoding Architecture

```mermaid
flowchart LR
    A["Input tokens"] --> B["BertModel.from_pretrained()"]
    B --> C["Forward pass with attention_mask"]
    C --> D["Extract last 4 hidden layers"]
    D --> E["Sum layers: torch.sum(last_four_hidden_states, 0)"]
    E --> F["Output embeddings [num_sent, tokens, 768]"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#9f9,stroke:#333,stroke-width:2px
```

The encoder uses the sum of the last 4 BERT layers to create rich contextual representations, following the approach commonly used in few-shot learning scenarios.

**Sources:** [util/word_encoder.py:10-23]()

## Metrics and Analysis

The framework provides comprehensive evaluation metrics at both token and entity levels.

### Entity-Level Metrics

The `metrics_by_entity` method computes precision, recall, and F1 scores by identifying entity spans:

```mermaid
flowchart TD
    A["predictions and labels"] --> B["__get_class_span_dict()"]
    B --> C["Extract entity spans by class"]
    C --> D["Count predicted entities: __get_cnt()"]
    C --> E["Count true entities: __get_cnt()"]
    C --> F["Count correct entities: __get_intersect_by_entity()"]
    D --> G["Calculate precision = correct/predicted"]
    E --> H["Calculate recall = correct/true"]
    F --> G
    F --> H
    G --> I["F1 = 2 * precision * recall / (precision + recall)"]
    H --> I
```

**Sources:** [util/framework.py:253-267]()

### Error Analysis

The framework provides detailed error analysis through multiple metrics:

| Metric | Description | Computation |
|--------|-------------|-------------|
| False Positive Rate | Tokens incorrectly classified as entities | `fp_cnt / total_token_cnt` |
| False Negative Rate | Entity tokens classified as O | `fn_cnt / total_token_cnt` |
| Within-Type Error | Correct span, wrong fine-grained type | `within_cnt / total_span_cnt` |
| Outer-Type Error | Correct span, wrong coarse-grained type | `outer_cnt / total_span_cnt` |

**Sources:** [util/framework.py:269-283]()

### Viterbi Decoding Support

For structured prediction models, the framework supports Viterbi decoding through integration with the `ViterbiDecoder`:

```mermaid
flowchart TD
    A["Model logits"] --> B["__get_emmissions()"]
    B --> C["Split by sentence lengths"]
    C --> D["Apply softmax to get probabilities"]
    D --> E["ViterbiDecoder.forward()"]
    E --> F["ViterbiDecoder.viterbi()"]
    F --> G["Convert labels (subtract 1)"]
    G --> H["Return decoded predictions"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#9f9,stroke:#333,stroke-width:2px
```

The decoder uses abstract transition probabilities computed from the training data via `get_abstract_transitions()`.

**Sources:** [util/framework.py:19-59](), [util/framework.py:454-479]()

---

