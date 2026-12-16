<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ERNIE · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/example.py](code/example.py)
- [code/knowledge_bert/modeling.py](code/knowledge_bert/modeling.py)

</details>



This document covers the core BERT model implementations and knowledge integration mechanisms that form the foundation of the ERNIE system. These components handle the dual-stream processing of textual tokens and knowledge graph entities, enabling knowledge-enhanced language understanding.

For information about data preparation and training instance creation, see [Data Preparation Pipeline](#3). For details about training procedures and fine-tuning, see [Training and Fine-tuning](#4).

## Architecture Overview

The ERNIE core components implement a dual-stream architecture that processes both textual representations and entity embeddings in parallel through transformer layers. The system extends the standard BERT architecture by adding entity-aware processing capabilities throughout the model stack.

### Dual-Stream Processing Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        A["BertEmbeddings"] --> B["768d Token Embeddings"]
        C["Entity Embeddings"] --> D["100d Entity Embeddings"]
    end
    
    subgraph "Transformer Stack"
        B --> E["BertEncoder"]
        D --> E
        E --> F["BertLayer (x12)"]
        F --> G["BertAttention"]
        F --> H["BertIntermediate"]
        F --> I["BertOutput"]
        G --> J["BertSelfAttention (text)"]
        G --> K["BertSelfAttention (entity)"]
    end
    
    subgraph "Output Layer"
        I --> L["BertPooler"]
        I --> M["Sequence Output"]
        L --> N["Pooled Output"]
    end
    
    subgraph "Task Heads"
        N --> O["BertForSequenceClassification"]
        N --> P["BertForEntityTyping"] 
        M --> Q["BertForQuestionAnswering"]
        M --> R["BertLMPredictionHead"]
        M --> S["BertEntPredictionHead"]
    end
```

Sources: [code/knowledge_bert/modeling.py:174-202](), [code/knowledge_bert/modeling.py:417-449](), [code/knowledge_bert/modeling.py:270-289]()

## Core Model Classes

The ERNIE implementation centers around several key classes that extend standard BERT functionality with entity processing capabilities. These classes form a hierarchy that enables knowledge-enhanced language understanding.

### Model Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        A["PreTrainedBertModel"] --> B["BertModel"]
        C["BertConfig"] --> B
    end
    
    subgraph "Core Components"
        B --> D["BertEmbeddings"]
        B --> E["BertEncoder"] 
        B --> F["BertPooler"]
        E --> G["BertLayer"]
        G --> H["BertAttention"]
        G --> I["BertIntermediate"]
        G --> J["BertOutput"]
    end
    
    subgraph "Task-Specific Models"
        B --> K["BertForPreTraining"]
        B --> L["BertForSequenceClassification"]
        B --> M["BertForEntityTyping"]
        B --> N["BertForQuestionAnswering"]
        B --> O["BertForMaskedLM"]
    end
    
    subgraph "Prediction Heads"
        K --> P["BertPreTrainingHeads"]
        P --> Q["BertLMPredictionHead"]
        P --> R["BertEntPredictionHead"]
        L --> S["Linear Classifier"]
        M --> T["Linear Typing Head"]
    end
```

Sources: [code/knowledge_bert/modeling.py:550-682](), [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:774-847]()

### Key Model Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `BertModel` | Core knowledge-enhanced BERT | Dual-stream processing, entity integration |
| `BertForPreTraining` | Pre-training with MLM, NSP, entity prediction | Three-task joint training |
| `BertForSequenceClassification` | Sequence-level classification | Entity-aware pooled representations |
| `BertForEntityTyping` | Entity type classification | Multi-label entity typing with BCELoss |
| `BertForQuestionAnswering` | Span extraction for QA | Entity-enhanced context understanding |

Sources: [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:774-847](), [code/knowledge_bert/modeling.py:1023-1086]()

## Knowledge Integration Mechanism

The core innovation of ERNIE is the integration of structured knowledge through entity embeddings that flow alongside textual representations through the transformer stack. This is implemented through a dual-attention mechanism and entity-aware feed-forward networks.

### Entity Processing Flow

```mermaid
graph LR
    subgraph "Input Processing"
        A["input_ids"] --> B["BertEmbeddings"]
        C["input_ent"] --> D["Entity Embeddings (100d)"]
        E["ent_mask"] --> F["Entity Masking"]
    end
    
    subgraph "Dual Attention"
        B --> G["BertSelfAttention (768d)"]
        D --> H["BertSelfAttention (100d, 4 heads)"]
        F --> I["Attention Mask Processing"]
    end
    
    subgraph "Feed-Forward Integration"
        G --> J["BertIntermediate"]
        H --> J
        J --> K["dense (768d -> 3072d)"]
        J --> L["dense_ent (100d -> 3072d)"]
        K --> M["Combined Activation"]
        L --> M
    end
    
    subgraph "Output Processing"
        M --> N["BertOutput"]
        N --> O["dense (3072d -> 768d)"]
        N --> P["dense_ent (3072d -> 100d)"]
        O --> Q["LayerNorm + Residual"]
        P --> R["LayerNorm_ent + Residual"]
    end
```

Sources: [code/knowledge_bert/modeling.py:270-289](), [code/knowledge_bert/modeling.py:302-324](), [code/knowledge_bert/modeling.py:338-356]()

### Entity Attention Configuration

The entity processing stream uses a separate attention configuration optimized for the lower-dimensional entity embeddings:

- **Entity Hidden Size**: 100 dimensions (vs 768 for text)
- **Entity Attention Heads**: 4 heads (vs 12 for text)  
- **Integration Point**: Feed-forward layer combines both streams
- **Masking**: `ent_mask` controls which positions have valid entities

Sources: [code/knowledge_bert/modeling.py:276-281](), [code/knowledge_bert/modeling.py:435-444]()

## Layer Type Variants

The ERNIE implementation supports different layer types that can be mixed within the same model to optimize for different processing requirements:

| Layer Type | Class | Description |
|------------|-------|-------------|
| `"sim"` | `BertLayer_simple` | Text-only processing, no entity stream |
| `"norm"` | `BertLayer` | Full dual-stream processing |
| `"mix"` | `BertLayerMix` | Simplified entity integration |

The layer configuration is specified in `BertConfig.layer_types` and allows for flexible architectures where some layers focus on text processing while others perform knowledge integration.

Sources: [code/knowledge_bert/modeling.py:403-414](), [code/knowledge_bert/modeling.py:373-386](), [code/knowledge_bert/modeling.py:423-433]()

## Pre-training Head Architecture

The pre-training model implements three prediction tasks simultaneously through specialized heads:

### Pre-training Tasks

```mermaid
graph TB
    subgraph "Input"
        A["BertModel Output"] --> B["sequence_output"]
        A --> C["pooled_output"]
        D["candidate entities"] --> E["Entity Candidates"]
    end
    
    subgraph "Prediction Heads"
        B --> F["BertLMPredictionHead"]
        C --> G["NSP Linear Layer"]
        B --> H["BertEntPredictionHead"]
        E --> H
    end
    
    subgraph "Outputs"
        F --> I["MLM Logits (vocab_size)"]
        G --> J["NSP Logits (2)"]
        H --> K["Entity Logits (candidate_size)"]
    end
    
    subgraph "Loss Functions"
        I --> L["CrossEntropyLoss (ignore_index=-1)"]
        J --> M["CrossEntropyLoss"]
        K --> N["CrossEntropyLoss"]
        L --> O["total_loss"]
        M --> O
        N --> O
    end
```

Sources: [code/knowledge_bert/modeling.py:536-547](), [code/knowledge_bert/modeling.py:500-513](), [code/knowledge_bert/modeling.py:830-844]()

The entity prediction head performs similarity computation between contextualized entity representations and candidate entity embeddings, enabling the model to predict masked entities based on their context.

Sources: [code/knowledge_bert/modeling.py:507-513](), [code/knowledge_bert/modeling.py:841-842]()

---

