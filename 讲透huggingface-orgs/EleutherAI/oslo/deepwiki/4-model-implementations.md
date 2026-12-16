<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 4 Model Implementations · fetched 2026-11-18 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/nn/modules/loss.py](oslo/torch/nn/modules/loss.py)
- [oslo/transformers/__init__.py](oslo/transformers/__init__.py)
- [oslo/transformers/modeling_utils.py](oslo/transformers/modeling_utils.py)
- [oslo/transformers/models/albert/modeling_albert.py](oslo/transformers/models/albert/modeling_albert.py)
- [oslo/transformers/models/bart/modeling_bart.py](oslo/transformers/models/bart/modeling_bart.py)
- [oslo/transformers/models/bert/modeling_bert.py](oslo/transformers/models/bert/modeling_bert.py)
- [oslo/transformers/models/distilbert/modeling_distilbert.py](oslo/transformers/models/distilbert/modeling_distilbert.py)
- [oslo/transformers/models/electra/modeling_electra.py](oslo/transformers/models/electra/modeling_electra.py)
- [oslo/transformers/models/gpt2/modeling_gpt2.py](oslo/transformers/models/gpt2/modeling_gpt2.py)
- [oslo/transformers/models/roberta/modeling_roberta.py](oslo/transformers/models/roberta/modeling_roberta.py)

</details>



This document covers OSLO's enhanced transformer model implementations that integrate optimized neural network operations, parallelization strategies, and performance improvements while maintaining compatibility with Hugging Face Transformers. These implementations replace standard PyTorch operations with OSLO's optimized equivalents and provide built-in support for various parallelization modes.

For information about applying parallelization strategies to these models, see [Parallelization Strategies](#2). For details about the underlying optimized operations, see [Performance Optimizations](#5).

## Architecture Overview

OSLO's model implementations serve as the integration point between Hugging Face Transformers compatibility and OSLO's optimization framework:

```mermaid
graph TB
    subgraph "User Interface"
        HF["Hugging Face<br/>Transformers API"]
        USER["User Code"]
    end
    
    subgraph "OSLO Model Layer"
        GPT2["GPT2Model<br/>GPT2LMHeadModel"]
        BERT["BertModel<br/>BertForMaskedLM"]
        BART["BartModel<br/>BartForConditionalGeneration"]
        ROB["RobertaModel"]
        DIST["DistilBertModel"]
        ELECTRA["ElectraModel"]
        ALBERT["AlbertModel"]
    end
    
    subgraph "OSLO Integration"
        BASE["OsloModel<br/>Marker Interface"]
        ONN["oslo.torch.nn<br/>Optimized Modules"]
        LOSS["VocabParallelCrossEntropy<br/>Loss Functions"]
        PC["ParallelContext<br/>Coordination"]
    end
    
    subgraph "Optimized Operations"
        FUSED["FusedBiasDropout<br/>FusedBiasGelu"]
        CONV1D["Conv1D<br/>Skip Bias Add"]
        LINEAR["Linear<br/>Skip Bias Add"]
    end
    
    USER --> HF
    HF --> GPT2
    HF --> BERT
    HF --> BART
    HF --> ROB
    HF --> DIST
    HF --> ELECTRA
    HF --> ALBERT
    
    GPT2 --> BASE
    BERT --> BASE
    BART --> BASE
    ROB --> BASE
    DIST --> BASE
    ELECTRA --> BASE
    ALBERT --> BASE
    
    GPT2 --> ONN
    BERT --> ONN
    BART --> ONN
    ROB --> ONN
    DIST --> ONN
    ELECTRA --> ONN
    ALBERT --> ONN
    
    ONN --> FUSED
    ONN --> CONV1D
    ONN --> LINEAR
    
    GPT2 --> LOSS
    BERT --> LOSS
    BART --> LOSS
    ROB --> LOSS
    DIST --> LOSS
    ELECTRA --> LOSS
    ALBERT --> LOSS
    
    BASE --> PC
    LOSS --> PC
```

**Architecture Diagram: OSLO Model Implementations Integration**

Sources: [oslo/transformers/__init__.py:1-167](), [oslo/transformers/modeling_utils.py:1-3]()

## Available Model Implementations

OSLO provides enhanced implementations for major transformer model families:

| Model Family | Base Model | Task-Specific Models | Key Features |
|--------------|------------|---------------------|--------------|
| **GPT-2** | `GPT2Model` | `GPT2LMHeadModel`, `GPT2DoubleHeadsModel`, `GPT2ForSequenceClassification`, `GPT2ForTokenClassification` | Causal LM, Conv1D layers, fused activations |
| **BERT** | `BertModel` | `BertForMaskedLM`, `BertForSequenceClassification`, `BertForTokenClassification`, `BertForQuestionAnswering` | Bidirectional attention, pooling, LightSeq2 integration |
| **RoBERTa** | `RobertaModel` | `RobertaForMaskedLM`, `RobertaForSequenceClassification`, `RobertaForTokenClassification`, `RobertaForQuestionAnswering` | Enhanced BERT with different training |
| **BART** | `BartModel` | `BartForConditionalGeneration`, `BartForSequenceClassification`, `BartForQuestionAnswering` | Encoder-decoder, sequence-to-sequence |
| **DistilBERT** | `DistilBertModel` | `DistilBertForMaskedLM`, `DistilBertForSequenceClassification`, `DistilBertForTokenClassification` | Compressed BERT, knowledge distillation |
| **ELECTRA** | `ElectraModel` | `ElectraForMaskedLM`, `ElectraForSequenceClassification`, `ElectraForTokenClassification` | Replaced token detection |
| **ALBERT** | `AlbertModel` | `AlbertForMaskedLM`, `AlbertForSequenceClassification`, `AlbertForTokenClassification` | Parameter sharing, factorized embeddings |

Sources: [oslo/transformers/__init__.py:98-166]()

## Model Architecture Pattern

All OSLO model implementations follow a consistent architecture pattern that integrates optimized operations and parallelization support:

```mermaid
graph TD
    subgraph "Model Class Structure"
        PRETRAINED["PreTrainedModel<br/>(from transformers)"]
        OSLO["OsloModel<br/>(marker interface)"]
        MODEL["ModelImplementation<br/>(e.g., GPT2Model)"]
    end
    
    subgraph "Core Components"
        EMB["Embeddings<br/>word_embeddings<br/>position_embeddings"]
        LAYERS["Transformer Layers<br/>attention + ffn"]
        HEAD["Task Heads<br/>lm_head, classifier"]
    end
    
    subgraph "Optimized Operations"
        ATTN["Attention Modules<br/>onn.Linear projections"]
        FFN["Feed Forward<br/>onn.Linear + fused_bias_gelu"]
        NORM["Layer Normalization<br/>nn.LayerNorm"]
        DROP["Dropout Operations<br/>FusedBiasDropout"]
    end
    
    subgraph "Parallel Integration"
        CONTEXT["parallel_context<br/>attribute"]
        LOSSES["VocabParallelCrossEntropy<br/>Loss Functions"]
        MODES["ParallelMode<br/>Detection Logic"]
    end
    
    PRETRAINED --> MODEL
    OSLO --> MODEL
    
    MODEL --> EMB
    MODEL --> LAYERS
    MODEL --> HEAD
    
    LAYERS --> ATTN
    LAYERS --> FFN
    LAYERS --> NORM
    LAYERS --> DROP
    
    MODEL --> CONTEXT
    HEAD --> LOSSES
    LOSSES --> MODES
    
    CONTEXT --> MODES
```

**Diagram: OSLO Model Architecture Pattern**

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-420](), [oslo/transformers/models/bert/modeling_bert.py:54-66]()

## Key Optimizations Applied

### Fused Operations Integration

OSLO models replace standard PyTorch operations with fused equivalents for improved performance:

```python
# Standard PyTorch (original transformers)
self.dense = nn.Linear(config.hidden_size, config.hidden_size)
self.dropout = nn.Dropout(config.hidden_dropout_prob)

# OSLO optimized version
self.dense = onn.Linear(config.hidden_size, config.hidden_size, skip_bias_add=True)
self.dropout = onn.FusedBiasDropout(config.hidden_dropout_prob)
```

### Optimized Layer Components

| Component | Standard Implementation | OSLO Implementation | Benefits |
|-----------|------------------------|-------------------|-----------|
| **Linear Layers** | `nn.Linear` | `onn.Linear(skip_bias_add=True)` | Fused bias addition, reduced memory |
| **Activations** | `F.gelu + bias add` | `F.fused_bias_gelu` | Single kernel operation |
| **Dropout** | `nn.Dropout` | `onn.FusedBiasDropout` | Combined bias+dropout |
| **Convolutions** | `nn.Conv1d` | `onn.Conv1D(skip_bias_add=True)` | Optimized 1D convolution |

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:80-89](), [oslo/transformers/models/bert/modeling_bert.py:334-346]()

### Attention Mechanism Optimizations

OSLO attention implementations include several optimizations:

```python
# GPT2Attention with optimized projections
self.c_attn = onn.Conv1D(3 * self.embed_dim, self.embed_dim)
self.c_proj = onn.Conv1D(self.embed_dim, self.embed_dim, skip_bias_add=True)
self.resid_dropout = onn.FusedBiasDropout(config.resid_pdrop)

# BERT attention with optimized dense layers  
self.query = onn.Linear(config.hidden_size, self.all_head_size)
self.key = onn.Linear(config.hidden_size, self.all_head_size)
self.value = onn.Linear(config.hidden_size, self.all_head_size)
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:80-89](), [oslo/transformers/models/bert/modeling_bert.py:184-186]()

## Parallel-Aware Loss Functions

OSLO models automatically select appropriate loss functions based on the active parallelization mode:

```mermaid
graph LR
    subgraph "Loss Function Selection"
        CHECK{"parallel_context.tensor_parallel_size > 1?"}
        STANDARD["CrossEntropyLoss<br/>(standard PyTorch)"]
        MODE{"Tensor Parallel Mode"}
    end
    
    subgraph "Parallel Loss Functions"
        LOSS1D["VocabParallelCrossEntropyLoss1D<br/>TENSOR_1D mode"]
        LOSS2D["VocabParallelCrossEntropyLoss2D<br/>TENSOR_2D mode"]
        LOSS2P5D["VocabParallelCrossEntropyLoss2p5D<br/>TENSOR_2P5D mode"]
        LOSS3D["CrossEntropyLoss<br/>TENSOR_3D mode"]
    end
    
    CHECK -->|No| STANDARD
    CHECK -->|Yes| MODE
    
    MODE -->|TENSOR_1D| LOSS1D
    MODE -->|TENSOR_2D| LOSS2D
    MODE -->|TENSOR_2P5D| LOSS2P5D
    MODE -->|TENSOR_3D| LOSS3D
```

**Diagram: Parallel Loss Function Selection Logic**

The loss function selection is implemented in model forward methods:

```python
# Example from GPT2LMHeadModel.forward()
if (hasattr(self, "parallel_context") 
    and self.parallel_context.tensor_parallel_size > 1):
    if self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_1D:
        loss_lm = VocabParallelCrossEntropyLoss1D(parallel_context=self.parallel_context)
    elif self.parallel_context.tensor_parallel_mode == ParallelMode.TENSOR_2D:
        loss_lm = VocabParallelCrossEntropyLoss2D(parallel_context=self.parallel_context)
    # ... other modes
else:
    loss_lm = CrossEntropyLoss()
```

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:846-873](), [oslo/torch/nn/modules/loss.py:103-133]()

## LightSeq2 Integration

BERT family models include optional LightSeq2 integration for accelerated attention computation:

```python
# BertAttention with LightSeq2 option
class BertAttention(nn.Module):
    def __init__(self, config, position_embedding_type=None, use_lightseq2=True):
        super().__init__()
        self.use_lightseq2 = use_lightseq2
        
        if use_lightseq2:
            self.layer = LSMultiheadAttentionLayer(config)
        else:
            self.self = BertSelfAttention(config, position_embedding_type=position_embedding_type)
            self.output = BertSelfOutput(config)
```

Sources: [oslo/transformers/models/bert/modeling_bert.py:350-361]()

## Model Initialization and Integration

OSLO models maintain full compatibility with Hugging Face Transformers while adding optimization features:

```python
# All OSLO models inherit from both PreTrainedModel and OsloModel
class GPT2PreTrainedModel(PreTrainedModel, OsloModel):
    config_class = GPT2Config
    base_model_prefix = "transformer"
    is_parallelizable = True
    supports_gradient_checkpointing = True
```

The `OsloModel` serves as a marker interface for identifying OSLO-enhanced models, enabling the framework to apply appropriate optimizations and parallelization strategies.

Sources: [oslo/transformers/models/gpt2/modeling_gpt2.py:406-417](), [oslo/transformers/modeling_utils.py:1-3]()

---

